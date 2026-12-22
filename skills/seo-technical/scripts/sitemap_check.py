#!/usr/bin/env python3
"""Find and check a site's XML sitemaps; optionally sample listed URLs.

    python3 scripts/sitemap_check.py https://example.com
    python3 scripts/sitemap_check.py https://example.com/sitemap_index.xml --sample 20
    python3 scripts/sitemap_check.py https://example.com --out urls.csv

Discovery: every Sitemap: line in robots.txt, plus /sitemap.xml, /sitemap_index.xml,
/sitemap-index.xml and /wp-sitemap.xml. Give a sitemap URL (ending .xml or .xml.gz) to check
only that file. A sitemap index is followed one level down; an index inside an index is
reported, not followed. .gz files are inflated.

Per file: status, content type, kind (urlset or sitemapindex), URL count, <lastmod> coverage,
bytes (uncompressed), and errors/warnings: unreachable or invalid XML, more than 50,000 URLs or
50 MB, URLs on another host, malformed URLs, duplicates, session IDs in URLs, invalid lastmod.
Across files: totals, lastmod freshness (newest, oldest, within 30/90/365 days, future dates,
suspiciously uniform dates) and whether robots.txt declares a sitemap.

--sample N fetches N listed URLs (spread across sections, --delay seconds apart, robots.txt
respected; never URLs on another host or with session IDs) and reports non-200 status, redirects, noindex and canonical mismatches.

Output: JSON report on stdout ({site, robots, sitemaps: [...], totals, lastmod, issues:
[{severity, id, message}], sample, examples}). --out FILE.csv writes one row per listed URL
(url, lastmod, sitemap, plus sample results) and still prints the report; --out FILE.json
writes the report. --allow-private for a local site you own. Exit 2 if no sitemap content
could be read and nothing was found.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import gzip
import io
import re
import sys
import pathlib
import time
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

MAX_URLS = 50_000
MAX_BYTES = 52_428_800  # 50 MB uncompressed, per sitemaps.org
COMMON_PATHS = ["/sitemap.xml", "/sitemap_index.xml", "/sitemap-index.xml", "/wp-sitemap.xml"]
W3C_DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2}(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:\d{2}))?)?)?$")
SESSION_RE = re.compile(r"[?&;](phpsessid|jsessionid|sid|sessionid|session_id|token|auth)=", re.I)


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def decode_body(data: bytes, url: str = "") -> tuple[bytes, bool, str | None]:
    """Inflate gzip content (by magic bytes) with a 50 MB cap. Returns (xml bytes, was_gzip, error)."""
    if data[:2] != b"\x1f\x8b":
        return data, False, None
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as g:
            out = g.read(MAX_BYTES + 1)
        return out, True, None
    except (OSError, EOFError) as e:
        return b"", True, f"bad gzip data: {e}"


def parse_sitemap(data: bytes) -> dict[str, Any]:
    """Parse sitemap XML. Returns {kind, entries: [{loc, lastmod}], error}."""
    head = data[:5000].lower()
    if b"<!entity" in head:
        return {"kind": None, "entries": [], "error": "XML entity declarations are not allowed in sitemaps"}
    if b"<html" in head and b"<urlset" not in head and b"<sitemapindex" not in head:
        return {"kind": None, "entries": [], "error": "got an HTML page, not XML"}
    try:
        root = ET.fromstring(data)
    except ET.ParseError as e:
        return {"kind": None, "entries": [], "error": f"invalid XML: {e}"}
    kind = _local(root.tag)
    if kind not in ("urlset", "sitemapindex"):
        return {"kind": kind, "entries": [], "error": f"root element is <{kind}>, not <urlset> or <sitemapindex>"}
    child = "url" if kind == "urlset" else "sitemap"
    entries = []
    for el in root:
        if _local(el.tag) != child:
            continue
        rec: dict[str, Any] = {"loc": None, "lastmod": None}
        for sub in el:
            name = _local(sub.tag)
            if name in ("loc", "lastmod"):
                rec[name] = (sub.text or "").strip() or None
        entries.append(rec)
    return {"kind": kind, "entries": entries, "error": None}


def parse_lastmod(value: str | None) -> dt.date | None:
    if not value or not W3C_DATE.match(value):
        return None
    try:
        parts = value[:10].split("-")
        return dt.date(int(parts[0]), int(parts[1]) if len(parts) > 1 else 1, int(parts[2]) if len(parts) > 2 else 1)
    except ValueError:
        return None


def load_sitemap(url: str, *, allow_private: bool = False, timeout: float = 30) -> dict[str, Any]:
    """Fetch and parse one sitemap file and check its own rules."""
    r = omlib.fetch(url, allow_private=allow_private, timeout=timeout, max_bytes=MAX_BYTES)
    info: dict[str, Any] = {"url": url, "status": r.status, "final_url": r.final_url, "content_type": r.content_type,
                            "kind": None, "gzip": False, "bytes": 0, "url_count": 0, "lastmod_count": 0,
                            "errors": [], "warnings": [], "entries": []}
    if r.error or r.status != 200:
        info["errors"].append(r.error or f"HTTP {r.status}")
        return info
    if r.chain:
        info["warnings"].append(f"redirects to {r.final_url}; list the final URL instead")
    data, was_gz, err = decode_body(r.body, url)
    info["gzip"] = was_gz
    if err:
        info["errors"].append(err)
        return info
    info["bytes"] = len(data)
    if len(data) > MAX_BYTES or (r.truncated and not was_gz):
        info["warnings"].append("larger than 50 MB uncompressed (the limit); split it and list the parts in an index")
    parsed = parse_sitemap(data[:MAX_BYTES] if len(data) > MAX_BYTES else data)
    if parsed["error"]:
        info["errors"].append(parsed["error"])
        return info
    info["kind"] = parsed["kind"]
    entries = parsed["entries"]
    info["entries"] = entries
    info["url_count"] = len(entries)
    info["lastmod_count"] = sum(1 for e in entries if e["lastmod"])
    if len(entries) > MAX_URLS:
        info["errors"].append(f"{len(entries)} entries; the limit is {MAX_URLS} per file")
    if not entries:
        info["warnings"].append("no entries")
    bad_lastmod = [e["lastmod"] for e in entries if e["lastmod"] and not parse_lastmod(e["lastmod"])]
    if bad_lastmod:
        info["warnings"].append(f"{len(bad_lastmod)} invalid <lastmod> values (e.g. {bad_lastmod[0]!r}); "
                                "use W3C Datetime like 2026-12-01 or 2026-12-01T10:00:00+05:30")
    if "html" in r.content_type:
        info["warnings"].append(f"served as {r.content_type}; use application/xml or text/xml")
    return info


def discover(site: str, *, allow_private: bool = False, timeout: float = 30) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Find candidate sitemaps from robots.txt and common paths, follow indexes one level.

    Returns (robots info, list of sitemap file results with a `source`)."""
    robots = omlib.Robots(site, allow_private=allow_private, timeout=timeout)
    rinfo = {"url": robots.url, "status": robots.response.status, "found": robots.found, "declared": robots.sitemaps,
             "error": robots.response.error}
    base = urllib.parse.urlsplit(robots.url)
    root = f"{base.scheme}://{base.netloc}"
    direct = urllib.parse.urlsplit(site).path.lower().endswith((".xml", ".xml.gz", ".gz"))
    if direct:
        candidates = [(omlib.normalize_url(site) or site, "given")]
    else:
        candidates = [(omlib.normalize_url(s) or s, "robots.txt") for s in robots.sitemaps]
        candidates += [(root + p, "common path") for p in COMMON_PATHS]
    files: list[dict[str, Any]] = []
    seen: set[str] = set()
    for url, source in candidates:
        if url in seen:
            continue
        seen.add(url)
        info = load_sitemap(url, allow_private=allow_private, timeout=timeout)
        info["source"] = source
        if source == "common path" and info["errors"] and info["status"] in (404, 410, None, 403):
            continue  # an absent common path is not a finding
        files.append(info)
        if info["kind"] == "sitemapindex":
            for e in info["entries"]:
                child = omlib.normalize_url(e["loc"] or "")
                if not child or child in seen:
                    continue
                seen.add(child)
                ci = load_sitemap(child, allow_private=allow_private, timeout=timeout)
                ci["source"] = f"index {url}"
                if ci["kind"] == "sitemapindex":
                    ci["errors"].append("a sitemap index inside an index is not allowed; not followed")
                files.append(ci)
    return rinfo, files


def analyse(files: list[dict[str, Any]], *, today: dt.date | None = None) -> dict[str, Any]:
    """Cross-file totals, URL checks, lastmod freshness and issues."""
    today = today or dt.date.today()
    urls: list[dict[str, Any]] = []
    foreign, invalid, session, issues = [], [], [], []
    per_file_dupes = 0
    for f in files:
        if f["kind"] != "urlset":
            continue
        host = (urllib.parse.urlsplit(f["final_url"] or f["url"]).hostname or "").lower()
        local_seen: set[str] = set()
        for e in f["entries"]:
            loc = e["loc"] or ""
            norm = omlib.normalize_url(loc) if loc and not re.search(r"\s", loc) else None
            if not norm:
                invalid.append(loc)
                continue
            is_foreign = (urllib.parse.urlsplit(norm).hostname or "") != host
            is_session = bool(SESSION_RE.search(norm))
            if is_foreign:
                foreign.append(loc)
            if is_session:
                session.append(loc)
            if norm in local_seen:
                per_file_dupes += 1
            local_seen.add(norm)
            urls.append({"url": norm, "lastmod": e["lastmod"], "sitemap": f["url"],
                         "skip_sample": is_foreign or is_session})
    counter = collections.Counter(u["url"] for u in urls)
    dupes = [u for u, n in counter.items() if n > 1]
    dates = [parse_lastmod(u["lastmod"]) for u in urls]
    valid_dates = [d for d in dates if d]
    with_lastmod = sum(1 for u in urls if u["lastmod"])
    lastmod: dict[str, Any] = {"with_lastmod": with_lastmod, "valid": len(valid_dates),
                               "coverage_pct": round(100 * with_lastmod / len(urls), 1) if urls else None}
    if valid_dates:
        common, n = collections.Counter(valid_dates).most_common(1)[0]
        ages = [(today - d).days for d in valid_dates]
        lastmod.update({
            "newest": max(valid_dates).isoformat(), "oldest": min(valid_dates).isoformat(),
            "future": sum(1 for a in ages if a < 0), "within_30_days": sum(1 for a in ages if 0 <= a <= 30),
            "within_90_days": sum(1 for a in ages if 0 <= a <= 90), "within_365_days": sum(1 for a in ages if 0 <= a <= 365),
            "older_than_365_days": sum(1 for a in ages if a > 365),
            "most_common_date": common.isoformat(), "most_common_share": round(n / len(valid_dates), 2),
            "uniform": len(valid_dates) >= 10 and n / len(valid_dates) >= 0.8,
        })
    for f in files:
        for e in f["errors"]:
            sev = "medium" if f["source"] == "common path" else "high"
            issues.append({"severity": sev, "id": "sitemap-error", "message": f"{f['url']}: {e}"})
        for w in f["warnings"]:
            issues.append({"severity": "low", "id": "sitemap-warning", "message": f"{f['url']}: {w}"})
    if not any(f["kind"] for f in files):
        issues.append({"severity": "high", "id": "no-sitemap", "message": "No working sitemap found (robots.txt and common paths tried)."})
    if foreign:
        issues.append({"severity": "medium", "id": "foreign-host", "message": f"{len(foreign)} URLs on a different host than their sitemap (e.g. {foreign[0]})."})
    if invalid:
        issues.append({"severity": "medium", "id": "invalid-url", "message": f"{len(invalid)} malformed or non-http(s) <loc> values (e.g. {invalid[0]!r})."})
    if dupes:
        issues.append({"severity": "low", "id": "duplicates", "message": f"{len(dupes)} URLs listed more than once (e.g. {dupes[0]})."})
    if session:
        issues.append({"severity": "medium", "id": "session-ids", "message": f"{len(session)} URLs contain session IDs or tokens (e.g. {session[0]}); don't request them."})
    if lastmod.get("future"):
        issues.append({"severity": "low", "id": "lastmod-future", "message": f"{lastmod['future']} <lastmod> dates are in the future."})
    if lastmod.get("uniform"):
        issues.append({"severity": "low", "id": "lastmod-uniform", "message": f"{int(lastmod['most_common_share'] * 100)}% of URLs share lastmod {lastmod['most_common_date']}: probably the build date, not real changes; Google then ignores lastmod."})
    if urls and lastmod["coverage_pct"] is not None and lastmod["coverage_pct"] < 50:
        issues.append({"severity": "low", "id": "lastmod-coverage", "message": f"Only {lastmod['coverage_pct']}% of URLs have <lastmod>."})
    totals = {"files": len(files), "files_ok": sum(1 for f in files if f["kind"] and not f["errors"]),
              "urls": len(urls), "unique_urls": len(counter), "duplicate_urls": len(dupes),
              "duplicates_within_a_file": per_file_dupes, "foreign_host": len(foreign), "invalid": len(invalid),
              "session_ids": len(session)}
    return {"urls": urls, "totals": totals, "lastmod": lastmod, "issues": issues,
            "examples": {"duplicates": dupes[:20], "foreign_host": foreign[:20], "invalid": invalid[:20],
                         "session_ids": session[:20]}}


def pick_sample(urls: list[str], n: int) -> list[str]:
    """Up to n URLs, round-robin across first path segments so each section is represented."""
    groups: dict[str, list[str]] = collections.OrderedDict()
    for u in urls:
        seg = urllib.parse.urlsplit(u).path.strip("/").split("/")[0]
        groups.setdefault(seg, []).append(u)
    out: list[str] = []
    i = 0
    while len(out) < n and any(i < len(g) for g in groups.values()):
        for g in groups.values():
            if i < len(g) and len(out) < n:
                out.append(g[i])
        i += 1
    return out


def sample_urls(urls: list[str], n: int, *, allow_private: bool = False, delay: float = 1.0,
                timeout: float = 20) -> dict[str, Any]:
    """Fetch a sample of listed URLs and report anything a sitemap shouldn't contain."""
    picked = pick_sample(urls, n)
    robots_cache: dict[str, omlib.Robots] = {}
    results = []
    for i, u in enumerate(picked):
        p = urllib.parse.urlsplit(u)
        key = f"{p.scheme}://{p.netloc}"
        if key not in robots_cache:
            robots_cache[key] = omlib.Robots(u, allow_private=allow_private, timeout=timeout)
        rec: dict[str, Any] = {"url": u, "status": None, "final_url": None, "redirect_hops": 0,
                               "noindex": False, "canonical": None, "problem": None}
        if not robots_cache[key].allowed(u, "OpenMarketer"):
            rec["problem"] = "blocked by robots.txt (listed in the sitemap but disallowed)"
            results.append(rec)
            continue
        if i:
            time.sleep(delay)
        r = omlib.fetch(u, allow_private=allow_private, timeout=timeout)
        rec.update({"status": r.status, "final_url": r.final_url, "redirect_hops": len(r.chain)})
        problems = []
        if r.error:
            problems.append(r.error)
        if r.status and r.status != 200 and not r.chain:
            problems.append(f"HTTP {r.status}")
        if r.chain:
            problems.append(f"redirects to {r.final_url} (HTTP {r.status})")
        xrt = (r.headers.get("x-robots-tag") or "").lower()  # any bot; page_check parses per-bot
        if r.ok and r.is_html:
            d = omlib.parse_html(r.text(), r.final_url)
            rec["canonical"] = d["canonical"][0] if d["canonical"] else None
            if {"noindex", "none"} & set(re.split(r"[,\s]+", d["meta_robots"])):
                rec["noindex"] = True
            if rec["canonical"] and rec["canonical"].rstrip("/") != r.final_url.rstrip("/"):
                problems.append(f"canonical points to {rec['canonical']}")
        if "noindex" in xrt:
            rec["noindex"] = True
        if rec["noindex"]:
            problems.append("noindex")
        rec["problem"] = "; ".join(problems) or None
        results.append(rec)
    return {"checked": len(results), "results": results,
            "non_200": sum(1 for r in results if r["status"] not in (None, 200) and not r["redirect_hops"]),
            "redirects": sum(1 for r in results if r["redirect_hops"]),
            "noindex": sum(1 for r in results if r["noindex"]),
            "canonical_mismatch": sum(1 for r in results if r["problem"] and "canonical points" in r["problem"]),
            "blocked": sum(1 for r in results if r["problem"] and "robots.txt" in r["problem"]),
            "errors": sum(1 for r in results if r["status"] is None and not (r["problem"] or "").startswith("blocked"))}


def check(site: str, *, sample: int = 0, allow_private: bool = False, delay: float = 1.0,
          timeout: float = 30) -> dict[str, Any]:
    """Full report for a site (or one sitemap URL)."""
    if not omlib.normalize_url(site):
        raise omlib.OMError(f"not an http(s) URL: {site}")
    robots, files = discover(site, allow_private=allow_private, timeout=timeout)
    if robots["status"] is None and not files:
        hint = " (add --allow-private only for a local site you own)" if "private" in (robots["error"] or "") else ""
        raise omlib.OMError(f"could not reach {robots['url']}: {robots['error']}{hint}")
    a = analyse(files)
    if not robots["declared"] and not urllib.parse.urlsplit(site).path.lower().endswith((".xml", ".gz")):
        a["issues"].append({"severity": "low", "id": "not-in-robots", "message": "robots.txt doesn't declare a sitemap (add a Sitemap: line)."})
    report: dict[str, Any] = {
        "site": site, "checked_at": omlib.now_iso(), "robots": robots,
        "sitemaps": [{k: v for k, v in f.items() if k != "entries"} for f in files],
        "totals": a["totals"], "lastmod": a["lastmod"], "issues": a["issues"], "examples": a["examples"],
        "sample": None,
    }
    if sample:
        # never request URLs on another host or with session IDs/tokens
        s = sample_urls(sorted({u["url"] for u in a["urls"] if not u["skip_sample"]}), sample,
                        allow_private=allow_private, delay=delay)
        report["sample"] = s
        bad = [r for r in s["results"] if r["problem"]]
        if bad:
            report["issues"].append({"severity": "high", "id": "sample-problems",
                                     "message": f"{len(bad)} of {s['checked']} sampled URLs shouldn't be in a sitemap "
                                                f"(non-200, redirect, noindex, canonicalised or blocked)."})
    order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    report["issues"].sort(key=lambda i: order[i["severity"]])
    report["_urls"] = a["urls"]
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="site URL (discover sitemaps) or a sitemap URL (.xml / .xml.gz)")
    ap.add_argument("--sample", type=int, default=0, metavar="N", help="fetch N listed URLs and check them (default 0)")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between sample requests (default 1.0)")
    ap.add_argument("--timeout", type=float, default=30, help="seconds per request (default 30)")
    ap.add_argument("--allow-private", action="store_true", help="allow local or private addresses (your own dev site)")
    ap.add_argument("--out", help="FILE.csv: one row per listed URL (report still printed); FILE.json: the report")
    args = ap.parse_args()
    if args.sample < 0 or args.sample > 500:
        raise omlib.OMError("--sample must be between 0 and 500")
    report = check(args.url, sample=args.sample, allow_private=args.allow_private, delay=max(0.0, args.delay),
                   timeout=args.timeout)
    urls = report.pop("_urls")
    if args.out and args.out.endswith(".csv"):
        by_url = {r["url"]: r for r in (report["sample"] or {}).get("results", [])}
        rows = []
        for u in urls:
            s = by_url.get(u["url"], {})
            rows.append({"url": u["url"], "lastmod": u["lastmod"], "sitemap": u["sitemap"],
                         "sample_status": s.get("status"), "sample_problem": s.get("problem")})
        omlib.emit(rows or [{"url": None, "lastmod": None, "sitemap": None}], args.out)
        omlib.emit(report)
    else:
        omlib.emit(report, args.out, "json")
    t = report["totals"]
    print(f"{t['files_ok']}/{t['files']} sitemap files OK, {t['unique_urls']} unique URLs, "
          f"{len(report['issues'])} issues", file=sys.stderr)
    return 0


if __name__ == "__main__":
    omlib.run(main)
