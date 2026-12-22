"""Chrome UX Report (CrUX): real-user Core Web Vitals at p75 for an origin or a page, plus weekly history.

Usage:
  python3 crux.py https://example.com            # origin (no path) -> origin record
  python3 crux.py https://example.com/pricing    # page URL -> URL record
  python3 crux.py example.com --scope origin --form-factor DESKTOP
  python3 crux.py https://example.com --history [--periods 25] [--trend-periods 8]
  options: --form-factor PHONE|DESKTOP|TABLET|ALL (default PHONE), --out FILE.json|.csv, --save

Needs GOOGLE_API_KEY (free; setup: references/setup.md, Step 2). APIs: records:queryRecord
(latest 28 days, updated daily) and, with --history, records:queryHistoryRecord (weekly
28-day windows ending on Sundays, up to 40 periods, default 25).

Output (JSON):
  current  per metric: p75 (CLS as a number), rating against web.dev thresholds
           (LCP 2500/4000 ms, INP 200/500 ms, CLS 0.1/0.25, FCP 1800/3000 ms, TTFB 800/1800 ms),
           good/needs-improvement/poor shares, and the collection period
  history  per metric: weekly p75 series (period end date, value; null where ineligible) and a
           trend: improving / worsening / flat, comparing the mean p75 of the last half of the
           last N periods with the first half (lower is better; within 5% = flat). Weekly windows
           overlap by three weeks, so read trends over 4+ periods, not week to week.
  cwv      pass/fail at p75 (LCP, INP, CLS; a missing INP is skipped)
When Google has no data (404: too little Chrome traffic) the output says so with "data": false
and the script exits 0. A .csv --out gets one row per metric. --save writes
snapshots/google/YYYY-MM-DD-crux.json in the active client's workspace folder.
"""
from __future__ import annotations

import argparse
import sys
import urllib.parse
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omlib  # noqa: E402
import gapi  # noqa: E402

BASE = "https://chromeuxreport.googleapis.com/v1/records:"
SHORT = {"largest_contentful_paint": "LCP", "interaction_to_next_paint": "INP", "cumulative_layout_shift": "CLS",
         "first_contentful_paint": "FCP", "experimental_time_to_first_byte": "TTFB",
         "round_trip_time": "RTT"}
THRESHOLDS = {"LCP": (2500, 4000), "INP": (200, 500), "CLS": (0.1, 0.25), "FCP": (1800, 3000),
              "TTFB": (800, 1800)}
FLAT_PCT = 5.0


def num(v: Any) -> float | None:
    """CrUX numbers: CLS arrives as a string, ineligible periods as null or 'NaN'."""
    if v is None:
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if f != f else f  # NaN


def rating(short: str | None, v: float | None) -> str | None:
    if v is None or short not in THRESHOLDS:
        return None
    good, poor = THRESHOLDS[short]
    return "good" if v <= good else ("poor" if v > poor else "needs-improvement")


def ymd(d: dict | None) -> str | None:
    return f"{d['year']:04d}-{d['month']:02d}-{d['day']:02d}" if d else None


def target_body(target: str, scope: str, form_factor: str) -> dict[str, Any]:
    url = omlib.normalize_url(target if "://" in target else "https://" + target)
    if not url:
        raise omlib.OMError(f"not an http(s) URL or origin: {target}")
    p = urllib.parse.urlsplit(url)
    origin = f"{p.scheme}://{p.netloc}"
    if scope == "auto":
        scope = "origin" if p.path in ("", "/") and not p.query else "url"
    body: dict[str, Any] = {"origin": origin} if scope == "origin" else {"url": url}
    if form_factor != "ALL":
        body["formFactor"] = form_factor
    return body


def parse_current(rec: dict[str, Any]) -> dict[str, Any]:
    metrics: dict[str, Any] = {}
    for name, m in (rec.get("metrics") or {}).items():
        short = SHORT.get(name)
        if "fractions" in m:
            metrics[name] = {"fractions": m["fractions"]}
            continue
        p75 = num((m.get("percentiles") or {}).get("p75"))
        entry: dict[str, Any] = {"metric": short or name, "p75": p75, "rating": rating(short, p75)}
        hist = m.get("histogram") or []
        if len(hist) == 3:
            entry["distribution"] = {k: round((num(b.get("density")) or 0) * 100, 1)
                                     for k, b in zip(("good", "needs_improvement", "poor"), hist)}
        metrics[short or name] = entry
    cp = rec.get("collectionPeriod") or {}
    return {"collection_period": {"first": ymd(cp.get("firstDate")), "last": ymd(cp.get("lastDate"))},
            "metrics": metrics}


def trend(values: list[float | None], n: int) -> dict[str, Any]:
    """Lower is better for every CrUX timing and CLS."""
    window = [v for v in values[-n:] if v is not None]
    if len(window) < 4:
        return {"direction": "unknown", "note": f"fewer than 4 eligible periods in the last {n}"}
    half = len(window) // 2
    before = sum(window[:half]) / half
    after = sum(window[-half:]) / half
    change = ((after - before) / before * 100) if before else 0.0
    direction = "flat" if abs(change) < FLAT_PCT else ("improving" if change < 0 else "worsening")
    return {"direction": direction, "change_pct": round(change, 1), "periods_used": len(window),
            "earlier_mean": round(before, 3), "recent_mean": round(after, 3),
            "first": window[0], "latest": window[-1]}


def parse_history(rec: dict[str, Any], n: int) -> dict[str, Any]:
    ends = [ymd(p.get("lastDate")) for p in rec.get("collectionPeriods") or []]
    metrics: dict[str, Any] = {}
    for name, m in (rec.get("metrics") or {}).items():
        short = SHORT.get(name)
        if short is None or "percentilesTimeseries" not in m:
            continue
        series = [num(v) for v in m["percentilesTimeseries"].get("p75s") or []]
        metrics[short] = {"series": [{"period_end": e, "p75": v} for e, v in zip(ends, series)],
                          "trend": trend(series, n), "latest_rating": rating(short, next(
                              (v for v in reversed(series) if v is not None), None))}
    return {"periods": len(ends), "first_period_end": ends[0] if ends else None,
            "last_period_end": ends[-1] if ends else None, "metrics": metrics}


def cwv(metrics: dict[str, Any]) -> dict[str, Any]:
    checks = {m: metrics[m]["p75"] <= THRESHOLDS[m][0] for m in ("LCP", "INP", "CLS")
              if m in metrics and metrics[m].get("p75") is not None}
    return {"passed": all(checks.values()) if checks else None, "checks": checks,
            "note": None if "INP" in checks else "no INP data; assessed on LCP and CLS"}


def query(kind: str, body: dict, key: str) -> dict[str, Any] | None:
    """The record, or None for CrUX's 404 'no data'."""
    try:
        return gapi.call(BASE + kind, method="POST", body=body, params={"key": key},
                         on_429="CrUX and CrUX History share 150 queries a minute")
    except omlib.OMError as e:
        if gapi.status_of(e) == 404:
            return None
        raise


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="origin (https://example.com) or page URL")
    ap.add_argument("--scope", choices=["auto", "origin", "url"], default="auto",
                    help="auto: origin when the target has no path (default)")
    ap.add_argument("--form-factor", type=str.upper, choices=["PHONE", "DESKTOP", "TABLET", "ALL"], default="PHONE")
    ap.add_argument("--history", action="store_true", help="also fetch the weekly history")
    ap.add_argument("--periods", type=int, default=25, help="history periods, 1-40 (default 25)")
    ap.add_argument("--trend-periods", type=int, default=8, help="periods the trend looks at (default 8)")
    ap.add_argument("--out", help="write JSON, or CSV rows if the name ends in .csv")
    ap.add_argument("--save", action="store_true", help="also save snapshots/google/YYYY-MM-DD-crux.json")
    a = ap.parse_args(argv)
    if not 1 <= a.periods <= 40:
        raise omlib.OMError("--periods must be 1-40")
    key = omlib.google_api_key()
    if not key:
        raise omlib.OMError("GOOGLE_API_KEY is not set; the CrUX API needs a free API key "
                            "(see the google-data skill's references/setup.md, Step 2)")
    body = target_body(a.target, a.scope, a.form_factor)
    data: dict[str, Any] = {"source": "Chrome UX Report API", "generated": omlib.now_iso(),
                            "target": body.get("origin") or body.get("url"),
                            "scope": "origin" if "origin" in body else "url", "form_factor": a.form_factor}
    rec = query("queryRecord", body, key)
    if rec is None:
        data.update({"data": False, "message": (
            f"No CrUX data for this {data['scope']} on {a.form_factor}: too little Chrome traffic in the last "
            "28 days (common for small sites). Try the origin (--scope origin), --form-factor ALL, "
            "or PageSpeed lab data.")})
    else:
        data["data"] = True
        r = rec.get("record") or {}
        data["current"] = parse_current(r)
        data["cwv"] = cwv(data["current"]["metrics"])
        if rec.get("urlNormalizationDetails"):
            data["url_normalization"] = rec["urlNormalizationDetails"]
        if a.history:
            hbody = dict(body, collectionPeriodCount=a.periods)
            hist = query("queryHistoryRecord", hbody, key)
            data["history"] = parse_history(hist.get("record") or {}, a.trend_periods) if hist else \
                {"data": False, "message": "no CrUX history for this target and form factor"}
    if a.save:
        gapi.save_snapshot("crux", data)
    rows = []
    for m, v in (data.get("current") or {}).get("metrics", {}).items():
        if "p75" in v:
            t = (data.get("history") or {}).get("metrics", {}).get(m, {}).get("trend", {})
            rows.append({"target": data["target"], "form_factor": a.form_factor, "metric": m, "p75": v["p75"],
                         "rating": v["rating"], "trend": t.get("direction"), "trend_change_pct": t.get("change_pct")})
    gapi.output(data, rows or [{"target": data["target"], "data": data["data"], "message": data.get("message")}],
                a.out)
    return 0


if __name__ == "__main__":
    omlib.run(main)
