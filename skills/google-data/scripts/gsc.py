"""Google Search Console: properties, Search Analytics, URL Inspection and CTR quick wins.

Usage:
  python3 gsc.py sites
  python3 gsc.py query --site sc-domain:example.com [--start YYYY-MM-DD --end YYYY-MM-DD | --days 28]
                 [--dimensions query,page] [--filter 'page~/blog/'] [--filter country=ind]
                 [--type web|image|video|news|discover|googleNews] [--row-limit 1000]
                 [--compare previous|year] [--data-state final|all]
  python3 gsc.py inspect https://example.com/page [more URLs] --site sc-domain:example.com
  python3 gsc.py quick-wins --site sc-domain:example.com [--min-impressions 100] [--min-position 4 --max-position 20]
  every subcommand: --out FILE.json|.csv, --save

Auth: OAuth, scope https://www.googleapis.com/auth/webmasters.readonly, from OM_GOOGLE_ACCESS_TOKEN,
GOOGLE_APPLICATION_CREDENTIALS (service account; needs pip install google-auth requests) or
`gcloud auth application-default login` (setup: references/setup.md). --site defaults to
google.search_console.property in the client's connectors.json. Property forms:
sc-domain:example.com or https://example.com/ (with the trailing slash).

Dates default to the last 28 days ending 3 days ago (Search Console lags 2-3 days).
Filters: DIM~TEXT contains, DIM!~TEXT not contains, DIM=TEXT equals, DIM!=TEXT not equals,
DIM=~RE2 matches regex, DIM!=~RE2 doesn't match; DIM is query, page, country (ISO alpha-3,
e.g. ind), device (DESKTOP, MOBILE, TABLET) or searchAppearance. Repeat --filter to AND them.
--row-limit is the total rows wanted; the script pages with startRow, 25,000 rows a request.

Output (JSON): query -> totals (site totals from a request without dimensions, the only right
way to total), rows (keys by dimension, clicks, impressions, ctr as a 0-1 fraction, position),
and with --compare the previous period's totals and per-row deltas (position delta < 0 = better).
inspect -> per URL: verdict, coverage, robots, indexing and fetch state, last crawl, crawled as,
Google vs declared canonical (canonical_mismatch), sitemaps, mobile usability (deprecated; only if
present), rich result types and issues. quick-wins -> query+page rows at average position 4-20 with
impressions above the threshold and CTR below a rough expected CTR for their position (see
EXPECTED_CTR: a labelled assumption, not Google data), sorted by extra clicks if CTR reached it.
A .csv --out gets the rows. --save writes snapshots/google/YYYY-MM-DD-gsc-<kind>.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omlib  # noqa: E402
import gapi  # noqa: E402

SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
WEBMASTERS = "https://www.googleapis.com/webmasters/v3/sites"
INSPECT = "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect"
PAGE_SIZE = 25000
DIMENSIONS = ("query", "page", "country", "device", "date", "searchAppearance")
SEARCH_TYPES = ("web", "image", "video", "news", "discover", "googleNews")
OPS = [("!=~", "excludingRegex"), ("=~", "includingRegex"), ("!~", "notContains"), ("!=", "notEquals"),
       ("~", "contains"), ("=", "equals")]
LOGGING_ERROR = (dt.date(2025, 5, 13), dt.date(2026, 4, 27))

# ROUGH ASSUMPTION, not Google data: typical organic CTR by average position, a blend of public
# click-curve studies with no SERP features. Real CTR varies a lot with brand queries, ads, AI
# Overviews and rich results. Used only to rank quick wins; never report it as a benchmark.
EXPECTED_CTR = {1: 0.28, 2: 0.16, 3: 0.11, 4: 0.08, 5: 0.06, 6: 0.045, 7: 0.035, 8: 0.03, 9: 0.025, 10: 0.02,
                11: 0.015, 12: 0.013, 13: 0.012, 14: 0.011, 15: 0.01, 16: 0.009, 17: 0.008, 18: 0.007,
                19: 0.006, 20: 0.005}


def expected_ctr(position: float) -> float:
    """Linear interpolation on EXPECTED_CTR; clamps outside 1-20."""
    if position <= 1:
        return EXPECTED_CTR[1]
    if position >= 20:
        return EXPECTED_CTR[20]
    lo = int(position)
    frac = position - lo
    return EXPECTED_CTR[lo] + (EXPECTED_CTR[lo + 1] - EXPECTED_CTR[lo]) * frac


def parse_filter(s: str) -> dict[str, str]:
    m = re.match(r"^(" + "|".join(DIMENSIONS) + r")(.*)$", s.strip())
    if m:
        rest = m.group(2)
        for sym, op in OPS:
            if rest.startswith(sym) and rest[len(sym):]:
                dim, expr = m.group(1), rest[len(sym):]
                if dim == "country":
                    expr = expr.lower()
                elif dim == "device":
                    expr = expr.upper()
                return {"dimension": dim, "operator": op, "expression": expr}
    raise omlib.OMError(f"bad --filter {s!r}; use e.g. page~/blog/, query!~brand, country=ind, page=~^/en/")


def site_path(site: str) -> str:
    return urllib.parse.quote(site, safe="")


def resolve_site(site: str | None) -> str:
    site = site or gapi.connector("google", "search_console", "property")
    if not site:
        raise omlib.OMError("--site is required (sc-domain:example.com or https://example.com/); "
                            "or record it in connectors.json")
    if not site.startswith("sc-domain:") and not re.match(r"^https?://", site):
        raise omlib.OMError(f"--site {site!r}: use sc-domain:example.com or a URL prefix like https://example.com/")
    return site


def round_row(r: dict[str, Any], dims: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = dict(zip(dims, r.get("keys") or []))
    out.update({"clicks": r.get("clicks", 0), "impressions": r.get("impressions", 0),
                "ctr": round(r.get("ctr", 0), 4)})
    if "position" in r:
        out["position"] = round(r["position"], 1)
    return out


def search_analytics(site: str, token: str, extra: dict, start: dt.date, end: dt.date, dims: list[str],
                     filters: list[dict], stype: str, row_limit: int, data_state: str | None = None,
                     page_size: int = PAGE_SIZE) -> list[dict[str, Any]]:
    """All rows up to row_limit, paging with startRow until a short page comes back."""
    url = f"{WEBMASTERS}/{site_path(site)}/searchAnalytics/query"
    rows: list[dict[str, Any]] = []
    while len(rows) < row_limit:
        n = min(page_size, row_limit - len(rows))
        body: dict[str, Any] = {"startDate": start.isoformat(), "endDate": end.isoformat(), "dimensions": dims,
                                "type": stype, "rowLimit": n, "startRow": len(rows)}
        if filters:
            body["dimensionFilterGroups"] = [{"groupType": "and", "filters": filters}]
        if data_state:
            body["dataState"] = data_state
        page = gapi.call(url, method="POST", body=body, token=token, params=extra).get("rows") or []
        rows += [round_row(r, dims) for r in page]
        if len(page) < n:
            break
    return rows


def totals(site: str, token: str, extra: dict, start: dt.date, end: dt.date, filters: list[dict], stype: str,
           data_state: str | None) -> dict[str, Any]:
    rows = search_analytics(site, token, extra, start, end, [], filters, stype, 1, data_state)
    return rows[0] if rows else {"clicks": 0, "impressions": 0, "ctr": 0.0}


def add_deltas(rows: list[dict], prev: list[dict], dims: list[str]) -> list[dict]:
    index = {tuple(r.get(d) for d in dims): r for r in prev}
    for r in rows:
        p = index.get(tuple(r.get(d) for d in dims))
        r["prev_clicks"] = p["clicks"] if p else 0
        r["prev_impressions"] = p["impressions"] if p else 0
        r["clicks_delta"] = r["clicks"] - r["prev_clicks"]
        r["impressions_delta"] = r["impressions"] - r["prev_impressions"]
        r["clicks_change_pct"] = round(r["clicks_delta"] / r["prev_clicks"] * 100, 1) if r["prev_clicks"] else None
        r["ctr_delta"] = round(r["ctr"] - p["ctr"], 4) if p else None
        r["position_delta"] = round(r["position"] - p["position"], 1) if p and "position" in r and "position" in p \
            else None
    return rows


def notes_for(start: dt.date, end: dt.date, stype: str) -> list[str]:
    notes = ["Search Console data lags 2-3 days; rows with query/page leave out anonymised queries, "
             "so use totals for site totals"]
    if start <= LOGGING_ERROR[1] and end >= LOGGING_ERROR[0]:
        notes.append("range overlaps 2025-05-13..2026-04-27: impressions, CTR and position were affected by "
                     "Google's logging error (clicks were not); compare clicks across it")
    if stype in ("discover", "googleNews"):
        notes.append(f"type {stype} has no query dimension and no position")
    return notes


# --------------------------------------------------------------------------- subcommands

def cmd_sites(a, token: str, extra: dict) -> tuple[dict, list[dict]]:
    entries = gapi.call(WEBMASTERS, token=token, params=extra).get("siteEntry") or []
    rows = [{"site": e.get("siteUrl"), "permission": e.get("permissionLevel")} for e in entries]
    return {"generated": omlib.now_iso(), "sites": rows}, rows


def cmd_query(a, token: str, extra: dict) -> tuple[dict, list[dict]]:
    site = resolve_site(a.site)
    start, end = gapi.date_range(a.start, a.end, a.days, 3)
    dims = [d.strip() for d in a.dimensions.split(",") if d.strip()]
    bad = [d for d in dims if d not in DIMENSIONS]
    if bad:
        raise omlib.OMError(f"unknown dimension(s) {', '.join(bad)}; use {', '.join(DIMENSIONS)}")
    filters = [parse_filter(f) for f in a.filter or []]
    rows = search_analytics(site, token, extra, start, end, dims, filters, a.type, a.row_limit, a.data_state)
    data: dict[str, Any] = {"site": site, "type": a.type, "start": start.isoformat(), "end": end.isoformat(),
                            "dimensions": dims, "filters": filters, "generated": omlib.now_iso()}
    if not a.no_totals:
        data["totals"] = totals(site, token, extra, start, end, filters, a.type, a.data_state)
    if a.compare:
        ps, pe = gapi.previous_period(start, end, a.compare)
        prev = search_analytics(site, token, extra, ps, pe, dims, filters, a.type, a.row_limit, a.data_state)
        data["previous"] = {"start": ps.isoformat(), "end": pe.isoformat(), "row_count": len(prev)}
        if not a.no_totals:
            pt = totals(site, token, extra, ps, pe, filters, a.type, a.data_state)
            data["previous"]["totals"] = pt
            data["totals_delta"] = {k: round(data["totals"].get(k, 0) - pt.get(k, 0), 4)
                                    for k in ("clicks", "impressions", "ctr", "position") if k in pt}
        rows = add_deltas(rows, prev, dims)
        notes = notes_for(ps, end, a.type)
    else:
        notes = notes_for(start, end, a.type)
    data.update({"row_count": len(rows), "rows": rows, "notes": notes})
    return data, rows


def summarize_inspection(url: str, res: dict[str, Any]) -> dict[str, Any]:
    r = res.get("inspectionResult") or {}
    ix = r.get("indexStatusResult") or {}
    out: dict[str, Any] = {
        "url": url, "verdict": ix.get("verdict"), "coverage_state": ix.get("coverageState"),
        "robots_txt_state": ix.get("robotsTxtState"), "indexing_state": ix.get("indexingState"),
        "page_fetch_state": ix.get("pageFetchState"), "last_crawl": ix.get("lastCrawlTime"),
        "crawled_as": ix.get("crawledAs"), "google_canonical": ix.get("googleCanonical"),
        "user_canonical": ix.get("userCanonical"),
        "canonical_mismatch": bool(ix.get("googleCanonical") and ix.get("userCanonical")
                                   and ix["googleCanonical"] != ix["userCanonical"]),
        "sitemaps": ix.get("sitemap") or [], "referring_urls": ix.get("referringUrls") or [],
        "link": r.get("inspectionResultLink")}
    if r.get("mobileUsabilityResult"):
        mu = r["mobileUsabilityResult"]
        out["mobile_usability"] = {"verdict": mu.get("verdict"), "deprecated": True,
                                   "issues": [i.get("message") or i.get("issueType") for i in mu.get("issues") or []]}
    rr = r.get("richResultsResult")
    if rr:
        types, issues = [], []
        for d in rr.get("detectedItems") or []:
            types.append(d.get("richResultType"))
            for item in d.get("items") or []:
                for i in item.get("issues") or []:
                    issues.append({"type": d.get("richResultType"), "item": item.get("name"),
                                   "severity": i.get("severity"), "message": i.get("issueMessage")})
        out["rich_results"] = {"verdict": rr.get("verdict"), "types": types, "issues": issues}
    else:
        out["rich_results"] = None
    return out


def cmd_inspect(a, token: str, extra: dict) -> tuple[dict, list[dict]]:
    site = resolve_site(a.site)
    results = []
    for u in a.urls:
        body = {"inspectionUrl": u, "siteUrl": site, "languageCode": a.language}
        try:
            res = gapi.call(INSPECT, method="POST", body=body, token=token, params=extra)
            results.append(summarize_inspection(u, res))
        except omlib.OMError as e:
            if len(a.urls) == 1:
                raise
            results.append({"url": u, "error": str(e)})
    data = {"site": site, "generated": omlib.now_iso(), "results": results,
            "notes": ["URL Inspection quota: 2,000 a day and 600 a minute per property"]}
    rows = [dict(r, rich_results=(r.get("rich_results") or {}).get("types")) for r in results]
    return data, rows


def cmd_quick_wins(a, token: str, extra: dict) -> tuple[dict, list[dict]]:
    site = resolve_site(a.site)
    start, end = gapi.date_range(a.start, a.end, a.days, 3)
    filters = [parse_filter(f) for f in a.filter or []]
    rows = search_analytics(site, token, extra, start, end, ["query", "page"], filters, "web", a.row_limit)
    wins = []
    for r in rows:
        pos = r.get("position")
        if pos is None or not a.min_position <= pos <= a.max_position or r["impressions"] < a.min_impressions:
            continue
        exp = expected_ctr(pos)
        if r["ctr"] >= exp:
            continue
        wins.append(dict(r, expected_ctr=round(exp, 4), ctr_gap=round(exp - r["ctr"], 4),
                         extra_clicks_if_expected=round(r["impressions"] * (exp - r["ctr"]))))
    wins.sort(key=lambda w: w["extra_clicks_if_expected"], reverse=True)
    wins = wins[:a.top]
    data = {"site": site, "start": start.isoformat(), "end": end.isoformat(), "generated": omlib.now_iso(),
            "criteria": {"position": [a.min_position, a.max_position], "min_impressions": a.min_impressions,
                         "ctr_below": "expected CTR for the position"},
            "expected_ctr_assumption": {"note": "rough click curve from public CTR studies, not Google data; "
                                                "for ranking opportunities only", "by_position": EXPECTED_CTR},
            "rows_scanned": len(rows), "count": len(wins), "quick_wins": wins, "notes": notes_for(start, end, "web")}
    return data, wins


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--out", help="write JSON, or CSV rows if the name ends in .csv")
    common.add_argument("--save", action="store_true", help="also save snapshots/google/YYYY-MM-DD-gsc-<kind>.json")
    dates = argparse.ArgumentParser(add_help=False)
    dates.add_argument("--site", help="sc-domain:example.com or https://example.com/ (default: connectors.json)")
    dates.add_argument("--start", help="YYYY-MM-DD (default: --days before --end)")
    dates.add_argument("--end", help="YYYY-MM-DD (default: 3 days ago)")
    dates.add_argument("--days", type=int, default=28, help="period length when --start is not given (default 28)")
    dates.add_argument("--filter", action="append", help="e.g. page~/blog/ or country=ind (repeatable)")

    sub.add_parser("sites", parents=[common], help="list properties this account can read")
    q = sub.add_parser("query", parents=[common, dates], help="Search Analytics rows")
    q.add_argument("--dimensions", default="query", help="comma list of " + ", ".join(DIMENSIONS))
    q.add_argument("--type", choices=SEARCH_TYPES, default="web")
    q.add_argument("--row-limit", type=int, default=1000, help="total rows wanted (paged 25,000 at a time)")
    q.add_argument("--compare", choices=["previous", "year"], help="add the previous period (or a year earlier)")
    q.add_argument("--data-state", choices=["final", "all"], help="all = include fresh, not yet final data")
    q.add_argument("--no-totals", action="store_true", help="skip the extra request for site totals")
    i = sub.add_parser("inspect", parents=[common], help="URL Inspection for one or more URLs")
    i.add_argument("urls", nargs="+")
    i.add_argument("--site", help="property the URLs belong to (default: connectors.json)")
    i.add_argument("--language", default="en-US", help="language for issue messages (default en-US)")
    w = sub.add_parser("quick-wins", parents=[common, dates], help="position 4-20 queries with CTR below expected")
    w.add_argument("--min-impressions", type=int, default=100)
    w.add_argument("--min-position", type=float, default=4)
    w.add_argument("--max-position", type=float, default=20)
    w.add_argument("--row-limit", type=int, default=5000, help="query+page rows to scan (default 5000)")
    w.add_argument("--top", type=int, default=50, help="rows to return (default 50)")
    a = ap.parse_args(argv)
    if getattr(a, "row_limit", 1) < 1:
        raise omlib.OMError("--row-limit must be at least 1")

    token, extra = gapi.oauth(SCOPE)
    handler = {"sites": cmd_sites, "query": cmd_query, "inspect": cmd_inspect, "quick-wins": cmd_quick_wins}[a.cmd]
    data, rows = handler(a, token, extra)
    if a.save:
        gapi.save_snapshot(f"gsc-{a.cmd}", data)
    gapi.output(data, rows, a.out)
    return 0


if __name__ == "__main__":
    omlib.run(main)
