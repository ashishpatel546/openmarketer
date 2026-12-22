"""GA4 Data API (v1beta runReport): organic traffic, channels, landing pages and key events.

Usage:
  python3 ga4.py organic      --property 123456789 [--start YYYY-MM-DD --end YYYY-MM-DD | --days 28]
  python3 ga4.py channels     --property 123456789
  python3 ga4.py landing-pages --property 123456789 [--channel "Organic Search"]
  python3 ga4.py key-events   --property 123456789
  python3 ga4.py custom       --property 123456789 --dimensions country,deviceCategory --metrics sessions,keyEvents
  options: --channel NAME, --country NAME, --limit 100, --out FILE.json|.csv, --save

Presets:
  organic        landingPagePlusQueryString where sessionDefaultChannelGroup = Organic Search:
                 sessions, engagedSessions, engagementRate, keyEvents, totalUsers
  channels       by sessionDefaultChannelGroup (includes the "AI Assistants" channel, which leaves out
                 Google AI Overviews/AI Mode and misses AI visits that arrive without a referrer)
  landing-pages  by landingPagePlusQueryString, all channels unless --channel
  key-events     by eventName where isKeyEvent = true: keyEvents, totalUsers
                 (keyEvents replaced the old 'conversions' metric)
  custom         your --dimensions and --metrics (API names, see references/ga4-data-api.md)

Auth: OAuth, scope https://www.googleapis.com/auth/analytics.readonly (OM_GOOGLE_ACCESS_TOKEN,
GOOGLE_APPLICATION_CREDENTIALS with google-auth installed, or gcloud application-default login;
setup: references/setup.md). The account needs Viewer on the property. --property defaults to
google.ga4.property_id in the client's connectors.json. Dates default to the 28 days ending yesterday;
GA4 forms like 28daysAgo, yesterday and today work too.

Output (JSON): property, dates, dimensions, metrics, totals, rows (one dict per row, numbers as
numbers), row_count (all matching rows), quota (tokens used and left) and notes (sampling, the
"(other)" row). A .csv --out gets the rows. --save writes snapshots/google/YYYY-MM-DD-ga4-<preset>.json.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import omlib  # noqa: E402
import gapi  # noqa: E402

SCOPE = "https://www.googleapis.com/auth/analytics.readonly"
BASE = "https://analyticsdata.googleapis.com/v1beta/properties/"
PAGE_MAX = 100000  # the API allows up to 250,000 rows a request
ORGANIC = "Organic Search"
TRAFFIC = ["sessions", "totalUsers", "engagedSessions", "engagementRate", "keyEvents"]

PRESETS: dict[str, dict[str, Any]] = {
    "organic": {"dimensions": ["landingPagePlusQueryString"],
                "metrics": ["sessions", "engagedSessions", "engagementRate", "keyEvents", "totalUsers"],
                "channel": ORGANIC},
    "channels": {"dimensions": ["sessionDefaultChannelGroup"], "metrics": TRAFFIC},
    "landing-pages": {"dimensions": ["landingPagePlusQueryString"], "metrics": TRAFFIC},
    "key-events": {"dimensions": ["eventName"], "metrics": ["keyEvents", "totalUsers"],
                   "filters": [("isKeyEvent", "true")]},
}
DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}|today|yesterday|\d+daysAgo)$")


def property_id(p: str | None) -> str:
    p = p or gapi.connector("google", "ga4", "property_id")
    if not p:
        raise omlib.OMError("--property is required (the numeric GA4 property ID from Admin > Property details)")
    m = re.fullmatch(r"(?:properties/)?(\d+)", str(p).strip())
    if not m:
        raise omlib.OMError(f"--property {p!r}: use the numeric ID, e.g. 123456789")
    return m.group(1)


def resolve_dates(start: str | None, end: str | None, days: int) -> tuple[str, str]:
    if (start and not DATE_RE.match(start)) or (end and not DATE_RE.match(end)):
        raise omlib.OMError("dates must be YYYY-MM-DD, today, yesterday or NdaysAgo")
    relative = [d for d in (start, end) if d and not re.match(r"^\d{4}-", d)]
    if relative:  # GA4 resolves these in the property's time zone
        return start or f"{days}daysAgo", end or "yesterday"
    s, e = gapi.date_range(start, end, days, 1)
    return s.isoformat(), e.isoformat()


def string_filter(field: str, value: str) -> dict[str, Any]:
    return {"filter": {"fieldName": field, "stringFilter": {"matchType": "EXACT", "value": value}}}


def build_request(dims: list[str], metrics: list[str], start: str, end: str,
                  filters: list[tuple[str, str]], limit: int, offset: int = 0) -> dict[str, Any]:
    body: dict[str, Any] = {"dimensions": [{"name": d} for d in dims], "metrics": [{"name": m} for m in metrics],
                            "dateRanges": [{"startDate": start, "endDate": end}],
                            "orderBys": [{"metric": {"metricName": metrics[0]}, "desc": True}],
                            "metricAggregations": ["TOTAL"], "limit": limit, "offset": offset,
                            "returnPropertyQuota": True}
    exprs = [string_filter(f, v) for f, v in filters]
    if len(exprs) == 1:
        body["dimensionFilter"] = exprs[0]
    elif exprs:
        body["dimensionFilter"] = {"andGroup": {"expressions": exprs}}
    return body


def value(v: str, mtype: str) -> Any:
    try:
        return int(v) if mtype == "TYPE_INTEGER" else round(float(v), 4)
    except (TypeError, ValueError):
        return v


def parse_rows(resp: dict[str, Any]) -> tuple[list[dict], dict[str, Any]]:
    dh = [h["name"] for h in resp.get("dimensionHeaders") or []]
    mh = [(h["name"], h.get("type", "")) for h in resp.get("metricHeaders") or []]
    rows = []
    for r in resp.get("rows") or []:
        row = {n: d.get("value") for n, d in zip(dh, r.get("dimensionValues") or [])}
        row.update({n: value(m.get("value"), t) for (n, t), m in zip(mh, r.get("metricValues") or [])})
        rows.append(row)
    totals: dict[str, Any] = {}
    for t in resp.get("totals") or []:
        totals = {n: value(m.get("value"), ty) for (n, ty), m in zip(mh, t.get("metricValues") or [])}
        break
    return rows, totals


def run_report(prop: str, token: str, extra: dict, body: dict, limit: int) -> dict[str, Any]:
    """All rows up to limit, paging with offset; returns the last response with every row merged."""
    url = f"{BASE}{prop}:runReport"
    rows: list[dict] = []
    first: dict[str, Any] = {}
    while True:
        page_body = dict(body, limit=min(PAGE_MAX, limit - len(rows)), offset=len(rows))
        resp = gapi.call(url, method="POST", body=page_body, token=token, params=extra)
        page, totals = parse_rows(resp)
        if not first:
            first = dict(resp, parsed_totals=totals)
        first["parsed_quota"] = resp.get("propertyQuota")
        rows += page
        total = resp.get("rowCount") or 0
        if not page or len(rows) >= min(limit, total):
            break
    first["parsed_rows"] = rows
    return first


def quota_summary(q: dict[str, Any] | None) -> dict[str, Any] | None:
    if not q:
        return None
    return {k: {"consumed": v.get("consumed"), "remaining": v.get("remaining")}
            for k, v in q.items() if isinstance(v, dict) and k in ("tokensPerDay", "tokensPerHour",
                                                                    "tokensPerProjectPerHour")}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("preset", choices=[*PRESETS, "custom"])
    ap.add_argument("--property", help="numeric GA4 property ID (default: connectors.json)")
    ap.add_argument("--start", help="YYYY-MM-DD or NdaysAgo (default: --days before --end)")
    ap.add_argument("--end", help="YYYY-MM-DD, yesterday or today (default: yesterday)")
    ap.add_argument("--days", type=int, default=28, help="period length when --start is not given (default 28)")
    ap.add_argument("--dimensions", help="custom: comma list of API dimension names")
    ap.add_argument("--metrics", help="custom: comma list of API metric names")
    ap.add_argument("--channel", help='only this sessionDefaultChannelGroup, e.g. "Organic Search"')
    ap.add_argument("--country", help="only this country (GA4 country name, e.g. India)")
    ap.add_argument("--limit", type=int, default=100, help="rows to return (default 100)")
    ap.add_argument("--out", help="write JSON, or CSV rows if the name ends in .csv")
    ap.add_argument("--save", action="store_true", help="also save snapshots/google/YYYY-MM-DD-ga4-<preset>.json")
    a = ap.parse_args(argv)

    if a.preset == "custom":
        if not a.metrics:
            raise omlib.OMError("custom needs --metrics (and usually --dimensions), e.g. --metrics sessions")
        dims = [d.strip() for d in (a.dimensions or "").split(",") if d.strip()]
        metrics = [m.strip() for m in a.metrics.split(",") if m.strip()]
        filters: list[tuple[str, str]] = []
        channel = None
    else:
        p = PRESETS[a.preset]
        dims = list(p["dimensions"]) + [d.strip() for d in (a.dimensions or "").split(",") if d.strip()]
        metrics = [m.strip() for m in a.metrics.split(",")] if a.metrics else list(p["metrics"])
        filters = list(p.get("filters", []))
        channel = p.get("channel")
    if "conversions" in metrics:
        raise omlib.OMError("GA4 renamed 'conversions' to 'keyEvents'; use --metrics keyEvents")
    channel = a.channel or channel
    if channel:
        filters.append(("sessionDefaultChannelGroup", channel))
    if a.country:
        filters.append(("country", a.country))
    if a.limit < 1:
        raise omlib.OMError("--limit must be at least 1")
    prop = property_id(a.property)
    start, end = resolve_dates(a.start, a.end, a.days)

    token, extra = gapi.oauth(SCOPE)
    resp = run_report(prop, token, extra, build_request(dims, metrics, start, end, filters, a.limit), a.limit)
    rows = resp["parsed_rows"]
    notes = []
    meta = resp.get("metadata") or {}
    if meta.get("samplingMetadatas"):
        notes.append("GA4 sampled this report; treat numbers as estimates")
    if meta.get("dataLossFromOtherRow"):
        notes.append('some rows are grouped into "(other)" because of high cardinality; narrow the dates or filters')
    if meta.get("subjectToThresholding"):
        notes.append("thresholding applied (Google signals or small counts): some rows are withheld")
    if a.preset == "channels":
        notes.append('"AI Assistants" excludes Google AI Overviews/AI Mode and undercounts (no-referrer AI visits '
                     "land in Direct)")
    data = {"source": "GA4 Data API v1beta runReport", "property": f"properties/{prop}", "preset": a.preset,
            "start": start, "end": end, "dimensions": dims, "metrics": metrics,
            "filters": [{"field": f, "equals": v} for f, v in filters], "generated": omlib.now_iso(),
            "totals": resp.get("parsed_totals"), "row_count": resp.get("rowCount", len(rows)),
            "rows": rows, "quota": quota_summary(resp.get("parsed_quota")), "notes": notes}
    if a.save:
        gapi.save_snapshot(f"ga4-{a.preset}", data)
    gapi.output(data, rows, a.out)
    return 0


if __name__ == "__main__":
    omlib.run(main)
