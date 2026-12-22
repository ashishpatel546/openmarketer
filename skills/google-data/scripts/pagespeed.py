"""PageSpeed Insights v5: Lighthouse lab results and Chrome field data for one or more URLs.

Usage:
  python3 pagespeed.py https://example.com/ [more URLs] [--strategy mobile|desktop|both]
                       [--category seo ...] [--top 5] [--raw] [--out FILE.json|.csv] [--save]

Uses GOOGLE_API_KEY when set. Without a key the API still answers, at a low shared quota:
a 429 means wait, or set GOOGLE_API_KEY (setup: references/setup.md, Level 1).

Output (JSON) per URL and strategy:
  lab            Lighthouse lab data: performance score (0-100), LCP, CLS, TBT, FCP, Speed Index
  field.url      CrUX p75 for this URL (loadingExperience): LCP, INP, CLS, FCP, TTFB with category,
                 or {"available": false, "note": ...} when Google has no field data
  field.origin   the same for the whole origin (originLoadingExperience)
  cwv            Core Web Vitals pass/fail at p75 from field data (LCP <= 2500 ms, INP <= 200 ms,
                 CLS <= 0.1), URL-level first, else origin-level; lab_check is a lab-only stand-in
                 (TBT <= 200 ms in place of INP) and is not the CWV assessment
  opportunities  top audits with estimated savings (id, title, savings_ms, savings_bytes)
A .csv --out gets one flat row per URL and strategy. --save writes
snapshots/google/YYYY-MM-DD-pagespeed.json in the active client's workspace folder.
Exit 2 when every request failed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omlib  # noqa: E402
import gapi  # noqa: E402

ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"

# p75 "good" limits and "poor" floors (web.dev thresholds).
THRESHOLDS = {"LCP": (2500, 4000), "INP": (200, 500), "CLS": (0.1, 0.25), "FCP": (1800, 3000),
              "TTFB": (800, 1800), "TBT": (200, 600)}
FIELD_KEYS = {"LCP": "LARGEST_CONTENTFUL_PAINT_MS", "INP": "INTERACTION_TO_NEXT_PAINT",
              "CLS": "CUMULATIVE_LAYOUT_SHIFT_SCORE", "FCP": "FIRST_CONTENTFUL_PAINT_MS",
              "TTFB": "EXPERIMENTAL_TIME_TO_FIRST_BYTE"}
LAB_AUDITS = {"LCP": "largest-contentful-paint", "CLS": "cumulative-layout-shift", "TBT": "total-blocking-time",
              "FCP": "first-contentful-paint", "SpeedIndex": "speed-index"}
NO_FIELD = "no field data: too little Chrome traffic in the last 28 days; use lab data and the CrUX origin view"


def rating(metric: str, value: float | None) -> str | None:
    if value is None or metric not in THRESHOLDS:
        return None
    good, poor = THRESHOLDS[metric]
    return "good" if value <= good else ("poor" if value > poor else "needs-improvement")


def parse_field(exp: dict[str, Any] | None) -> dict[str, Any]:
    metrics = (exp or {}).get("metrics") or {}
    if not metrics:
        return {"available": False, "note": NO_FIELD}
    out: dict[str, Any] = {"available": True, "overall_category": exp.get("overall_category"),
                           "origin_fallback": bool(exp.get("origin_fallback")), "metrics": {}}
    for name, key in FIELD_KEYS.items():
        m = metrics.get(key)
        if not m or m.get("percentile") is None:
            continue
        p75 = m["percentile"]
        if name == "CLS":
            p75 = round(p75 / 100, 3)  # PSI reports CLS x 100 as an integer (CrUX API sends "0.05"); undocumented, seen in real responses
        out["metrics"][name] = {"p75": p75, "category": m.get("category"), "rating": rating(name, p75)}
    return out


def cwv(field_url: dict, field_origin: dict) -> dict[str, Any]:
    for source, f in (("url", field_url), ("origin", field_origin)):
        if f.get("available"):
            ms = f["metrics"]
            checks = {m: (ms[m]["p75"] <= THRESHOLDS[m][0]) for m in ("LCP", "INP", "CLS") if m in ms}
            if not checks:
                continue
            note = None if "INP" in checks else "no INP data (few interactions); assessed on LCP and CLS"
            return {"source": source, "passed": all(checks.values()), "checks": checks, "note": note}
    return {"source": None, "passed": None, "checks": {}, "note": NO_FIELD}


def parse_lab(lh: dict[str, Any]) -> dict[str, Any]:
    audits = lh.get("audits") or {}
    cats = lh.get("categories") or {}
    lab: dict[str, Any] = {"lighthouse_version": lh.get("lighthouseVersion"),
                           "final_url": lh.get("finalDisplayedUrl") or lh.get("finalUrl"),
                           "scores": {k: (round(v["score"] * 100) if v.get("score") is not None else None)
                                      for k, v in cats.items()},
                           "metrics": {}}
    lab["performance_score"] = lab["scores"].get("performance")
    for name, aid in LAB_AUDITS.items():
        a = audits.get(aid) or {}
        val = a.get("numericValue")
        if val is not None:
            val = round(val, 3) if name == "CLS" else round(val)
        lab["metrics"][name] = {"value": val, "display": a.get("displayValue"), "rating": rating(name, val)}
    checks = {m: lab["metrics"][m]["value"] <= THRESHOLDS[m][0] for m in ("LCP", "CLS", "TBT")
              if lab["metrics"][m]["value"] is not None}
    lab["lab_check"] = {"passed": all(checks.values()) if checks else None, "checks": checks,
                        "note": "lab data from one simulated load; TBT stands in for INP"}
    if lh.get("runWarnings"):
        lab["warnings"] = lh["runWarnings"]
    return lab


def opportunities(lh: dict[str, Any], top: int) -> list[dict[str, Any]]:
    """Audits with estimated savings: classic 'opportunity' details (overallSavingsMs/Bytes) and
    Lighthouse 12+ insight audits (metricSavings), skipping passed ones."""
    out = []
    for aid, a in (lh.get("audits") or {}).items():
        details = a.get("details") or {}
        score = a.get("score")
        if score is not None and score >= 0.9:
            continue
        ms = details.get("overallSavingsMs")
        if ms is None:
            ms = max([v for k, v in (a.get("metricSavings") or {}).items()
                      if k != "CLS" and isinstance(v, (int, float))] or [0])
        by = details.get("overallSavingsBytes")
        if not ms and not by:
            continue
        out.append({"id": aid, "title": a.get("title"), "savings_ms": round(ms or 0),
                    "savings_bytes": round(by) if by else None, "display": a.get("displayValue")})
    out.sort(key=lambda o: (o["savings_ms"], o["savings_bytes"] or 0), reverse=True)
    return out[:top]


def summarize(resp: dict[str, Any], url: str, strategy: str, top: int) -> dict[str, Any]:
    lh = resp.get("lighthouseResult") or {}
    f_url = parse_field(resp.get("loadingExperience"))
    f_origin = parse_field(resp.get("originLoadingExperience"))
    if f_url.get("origin_fallback"):
        f_url = {"available": False, "note": "no URL-level field data; PSI fell back to origin data (see origin)"}
    return {"url": url, "strategy": strategy, "analyzed": resp.get("analysisUTCTimestamp"),
            "lab": parse_lab(lh), "field": {"url": f_url, "origin": f_origin},
            "cwv": cwv(f_url, f_origin), "opportunities": opportunities(lh, top)}


def flat_row(r: dict[str, Any]) -> dict[str, Any]:
    if "error" in r:
        return {"url": r["url"], "strategy": r["strategy"], "error": r["error"]}
    row = {"url": r["url"], "strategy": r["strategy"], "performance_score": r["lab"]["performance_score"]}
    for m, v in r["lab"]["metrics"].items():
        row[f"lab_{m}"] = v["value"]
    for scope in ("url", "origin"):
        f = r["field"][scope]
        for m in FIELD_KEYS:
            row[f"field_{scope}_{m}"] = (f.get("metrics") or {}).get(m, {}).get("p75")
    row.update({"cwv_source": r["cwv"]["source"], "cwv_passed": r["cwv"]["passed"],
                "top_opportunity": r["opportunities"][0]["title"] if r["opportunities"] else None})
    return row


def run_one(url: str, strategy: str, categories: list[str], key: str | None, locale: str | None) -> dict:
    params = {"url": url, "strategy": strategy, "category": categories, "locale": locale, "key": key}
    hint = "set GOOGLE_API_KEY for a higher quota" if not key else ""
    return gapi.call(ENDPOINT, params=params, timeout=120, on_429=hint)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+", help="page URLs (https://...)")
    ap.add_argument("--strategy", choices=["mobile", "desktop", "both"], default="both")
    ap.add_argument("--category", action="append", choices=["performance", "seo", "accessibility", "best-practices"],
                    help="Lighthouse categories (repeatable; performance is always included)")
    ap.add_argument("--locale", help="language for audit titles, e.g. en, hi")
    ap.add_argument("--top", type=int, default=5, help="opportunities to list (default 5)")
    ap.add_argument("--raw", action="store_true", help="include the full API responses (large)")
    ap.add_argument("--out", help="write JSON, or CSV rows if the name ends in .csv")
    ap.add_argument("--save", action="store_true", help="also save snapshots/google/YYYY-MM-DD-pagespeed.json")
    a = ap.parse_args(argv)

    urls = []
    for u in a.urls:
        n = omlib.normalize_url(u if "://" in u else "https://" + u)
        if not n:
            raise omlib.OMError(f"not an http(s) URL: {u}")
        urls.append(n)
    strategies = ["mobile", "desktop"] if a.strategy == "both" else [a.strategy]
    cats = ["performance"] + [c for c in (a.category or []) if c != "performance"]
    key = omlib.google_api_key()
    if not key:
        print("no GOOGLE_API_KEY: using the keyless PageSpeed quota (low; fine for a few URLs)", file=sys.stderr)

    results, raws = [], []
    for url in urls:
        for strat in strategies:
            print(f"PageSpeed {strat}: {url}", file=sys.stderr)
            try:
                resp = run_one(url, strat, cats, key, a.locale)
            except omlib.OMError as e:
                results.append({"url": url, "strategy": strat, "error": str(e)})
                continue
            results.append(summarize(resp, url, strat, a.top))
            if a.raw:
                raws.append(resp)
    data: dict[str, Any] = {"source": "PageSpeed Insights v5", "generated": omlib.now_iso(),
                            "api_key_used": bool(key), "results": results}
    if a.raw:
        data["raw"] = raws
    if a.save:
        gapi.save_snapshot("pagespeed", data)
    gapi.output(data, [flat_row(r) for r in results], a.out)
    failed = [r for r in results if "error" in r]
    if failed and len(failed) == len(results):
        raise omlib.OMError(f"all {len(failed)} PageSpeed requests failed; first: {failed[0]['error']}")
    return 0


if __name__ == "__main__":
    omlib.run(main)
