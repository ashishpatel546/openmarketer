#!/usr/bin/env python3
"""Cluster keywords by SERP overlap from top-10 organic results you already collected (no scraping).

Implements references/serp-overlap-methodology.md exactly: URL normalisation, a SERP is usable
with at least 5 unique valid URLs among its first 10 and no error, a pair is compared at depth
max(A, B) and scored score = 10 x shared / depth (one decimal at most), bands at 70% / 40% / 20%
of the depth (same_post 7-10, same_cluster 4-6, interlink 2-3, separate 0-1), and needs_review
for shares from 3 up to 5 in 10, depths below 7, and band changes from scaling or unequal depths.

Input (one of):
  CSV with columns keyword, rank, url (one row per organic result, rank 1-10), optional volume
  (a number, or est:high / est:medium / est:low) and optional error (collection failed for that
  keyword; give one row with an empty url). Export from any tool or fill in by hand.
  JSON serp-results.json: {"serps": [{"keyword": "...", "urls": [...], "error": "..."}]}.

Clustering: keywords join a cluster only when their score with EVERY member is at least
--min-score (default 4, the methodology's same_cluster band; A-B and B-C overlapping doesn't
prove A-C). Keywords with an unusable SERP stay alone, marked inconclusive. The primary keyword
of a cluster is the one with the highest volume (measured numbers beat est: tiers), else the
first in the input. Inside a cluster, same_post_groups lists keywords that one page can target.

Usage:
    python3 serp_overlap.py serps.csv                       # JSON: matrix, pairs, coverage, clusters
    python3 serp_overlap.py serp-results.json --min-score 7 # cluster only same-post pairs
    python3 serp_overlap.py serps.csv --out clusters.csv    # CSV: keyword, cluster_id, primary, ...
    python3 serp_overlap.py serps.csv --out plan.json --csv clusters.csv

Adapted from AgriciDaniel/claude-seo scripts/serp_overlap.py (MIT): normalisation, scoring and
review rules. CSV input, clustering and primary keywords are OpenMarketer's. Host names are
IDNA-encoded with Python's built-in codec (IDNA 2003), not the idna package.
"""
from __future__ import annotations

import argparse
import csv
import ipaddress
import json
import re
import sys
import pathlib
from fractions import Fraction
from urllib.parse import quote, unquote_plus, urlsplit, urlunsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

TOP_RESULTS = 10
MIN_RESULTS = 5
SHALLOW_DEPTH = 7
_SAME_POST = Fraction(7, 10)
_SAME_CLUSTER = Fraction(4, 10)
_INTERLINK = Fraction(2, 10)
_REVIEW_LOW = Fraction(3, 10)
MAX_KEYWORDS = 500
_TRACKING_KEYS = {"gclid", "dclid", "fbclid", "msclkid", "mc_cid", "mc_eid", "_ga"}
_UNRESERVED = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
_PERCENT_ESCAPE = re.compile(r"%([0-9a-fA-F]{2})")
_TIERS = {"est:high": 3, "est:medium": 2, "est:low": 1, "high": 3, "medium": 2, "low": 1}


def _normalise_escapes(value: str) -> str:
    def replace(m: re.Match) -> str:
        char = chr(int(m.group(1), 16))
        return char if char in _UNRESERVED else m.group(0).upper()
    return _PERCENT_ESCAPE.sub(replace, value)


def normalise_url(url: str) -> str:
    """Normalise syntax and attribution parameters without merging page identities.

    Keeps scheme, path case, trailing slash and non-tracking query parameters (merging those needs
    redirect or canonical evidence). Raises ValueError for anything that isn't a clean http(s) URL.
    """
    if not isinstance(url, str) or not url or "\\" in url or \
            any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
        raise ValueError("expected an absolute http(s) URL without whitespace or backslashes")
    if re.search(r"%(?![0-9a-fA-F]{2})", url):
        raise ValueError("invalid percent escape")
    p = urlsplit(url)
    if p.scheme.lower() not in {"http", "https"} or not p.hostname:
        raise ValueError("expected an absolute http(s) URL")
    if p.username is not None or p.password is not None:
        raise ValueError("URLs containing credentials are not accepted")
    scheme, host = p.scheme.lower(), p.hostname
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        try:
            host = host.encode("idna").decode("ascii").lower()
        except UnicodeError as e:
            raise ValueError(f"bad host name: {e}")
    else:
        host = f"[{addr.compressed}]" if addr.version == 6 else str(addr)
    try:
        port = p.port
    except ValueError:
        raise ValueError("bad port")
    if port is not None and port != {"http": 80, "https": 443}[scheme]:
        host = f"{host}:{port}"
    path = _normalise_escapes(quote(p.path or "/", safe="/%:@!$&'()*+,;=-._~"))
    params = []
    for param in p.query.split("&") if p.query else []:
        name = unquote_plus(param.partition("=")[0]).lower()
        if not name.startswith("utm_") and name not in _TRACKING_KEYS:
            params.append(_normalise_escapes(quote(param, safe="/?%:@!$'()*+,;=-._~")))
    return urlunsplit((scheme, host, path, "&".join(params), ""))


def relationship(share: Fraction) -> str:
    if share >= _SAME_POST:
        return "same_post"
    if share >= _SAME_CLUSTER:
        return "same_cluster"
    if share >= _INTERLINK:
        return "interlink"
    return "separate"


def _scaled(share: Fraction) -> int | float:
    v = share * TOP_RESULTS
    return int(v) if v.denominator == 1 else round(float(v), 1)


# --------------------------------------------------------------------------- input

def _clean_volume(v) -> str:
    return str(v).strip() if v is not None else ""


def load_csv(text: str) -> list[dict]:
    reader = csv.DictReader(text.splitlines())
    fields = {(f or "").strip().lower(): f for f in reader.fieldnames or []}
    for need in ("keyword", "url"):
        if need not in fields:
            raise omlib.OMError(f"CSV needs a '{need}' column (columns: keyword, rank, url, optional volume, error)")
    serps: dict[str, dict] = {}
    order: list[str] = []
    for i, row in enumerate(reader, 2):
        get = lambda k: (row.get(fields[k]) or "").strip() if k in fields else ""  # noqa: E731
        kw = get("keyword")
        if not kw:
            continue
        ident = " ".join(kw.casefold().split())
        if ident not in serps:
            serps[ident] = {"keyword": kw, "results": [], "volume": "", "error": None}
            order.append(ident)
        s = serps[ident]
        if get("volume") and not s["volume"]:
            s["volume"] = get("volume")
        if get("error"):
            s["error"] = get("error")
        url = get("url")
        if url:
            rank_txt = get("rank")
            try:
                rank = int(float(rank_txt)) if rank_txt else len(s["results"]) + 1
            except ValueError:
                raise omlib.OMError(f"line {i}: rank {rank_txt!r} isn't a number")
            s["results"].append((rank, url))
    out = []
    for ident in order:
        s = serps[ident]
        # Organic ranking order; only positions 1-10 count (never backfill from rank 11+).
        urls = [u for r, u in sorted(s["results"], key=lambda x: x[0]) if 1 <= r <= TOP_RESULTS]
        out.append({"keyword": s["keyword"], "urls": urls, "volume": s["volume"], "error": s["error"]})
    return out


def load_json(text: str) -> list[dict]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise omlib.OMError(f"bad JSON: {e.msg} at line {e.lineno}")
    if not isinstance(data, dict) or not isinstance(data.get("serps"), list):
        raise omlib.OMError('JSON input must be an object with a "serps" list')
    out = []
    for i, row in enumerate(data["serps"], 1):
        if not isinstance(row, dict) or not isinstance(row.get("keyword"), str):
            raise omlib.OMError(f"SERP {i} needs a keyword string")
        urls, err = row.get("urls", []), row.get("error")
        if not isinstance(urls, list) or (err is not None and not isinstance(err, str)):
            raise omlib.OMError(f"SERP {i} needs a urls list and an optional error string")
        out.append({"keyword": row["keyword"], "urls": urls, "volume": _clean_volume(row.get("volume")),
                    "error": err})
    return out


def load(path: str) -> list[dict]:
    try:
        raw = sys.stdin.read() if path == "-" else pathlib.Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as e:
        raise omlib.OMError(f"can't read {path}: {e}")
    return load_json(raw) if raw.lstrip().startswith("{") else load_csv(raw)


# --------------------------------------------------------------------------- analysis

def analyse(serps: list[dict]) -> dict:
    """Every pair once, from page-one organic results (the methodology's matrix, pairs and coverage)."""
    if not 1 <= len(serps) <= MAX_KEYWORDS:
        raise omlib.OMError(f"provide between 1 and {MAX_KEYWORDS} keywords")
    keywords, coverage, url_sets, seen = [], [], [], set()
    for i, row in enumerate(serps, 1):
        kw = row["keyword"].strip()
        ident = " ".join(kw.casefold().split())
        if not ident:
            raise omlib.OMError(f"SERP {i} has an empty keyword")
        if ident in seen:
            raise omlib.OMError(f"keyword repeated: {kw!r}")
        seen.add(ident)
        normalized: set[str] = set()
        invalid, duplicates = [], 0
        for rank, url in enumerate(row["urls"][:TOP_RESULTS], 1):
            try:
                n = normalise_url(url)
            except ValueError as e:
                invalid.append({"rank": rank, "error": str(e)})
                continue
            if n in normalized:
                duplicates += 1
            normalized.add(n)
        error = row.get("error") or None
        keywords.append(kw)
        url_sets.append(normalized)
        coverage.append({"keyword": kw, "provided_results": len(row["urls"]),
                         "unique_top_ten_urls": len(normalized), "duplicate_results": duplicates,
                         "invalid_results": invalid, "error": error,
                         "complete": len(normalized) == TOP_RESULTS and not error,
                         "usable": len(normalized) >= MIN_RESULTS and not error})
    n = len(keywords)
    scores: list[list] = [[None] * n for _ in range(n)]
    pairs = []
    for a in range(n):
        if coverage[a]["usable"]:
            scores[a][a] = TOP_RESULTS
        for b in range(a + 1, n):
            shared = sorted(url_sets[a] & url_sets[b])
            usable = coverage[a]["usable"] and coverage[b]["usable"]
            shorter = min(len(url_sets[a]), len(url_sets[b]))
            depth = max(len(url_sets[a]), len(url_sets[b]))
            share = Fraction(len(shared), depth) if usable else None
            score = _scaled(share) if share is not None else None
            rel = relationship(share) if share is not None else "inconclusive"
            needs_review = (share is None or _REVIEW_LOW <= share < Fraction(5, 10) or depth < SHALLOW_DEPTH
                            or (depth < TOP_RESULTS and relationship(Fraction(len(shared), TOP_RESULTS)) != rel)
                            or (shorter != depth and relationship(Fraction(len(shared), shorter)) != rel))
            scores[a][b] = scores[b][a] = score
            pairs.append({"keywords": [keywords[a], keywords[b]], "score": score,
                          "observed_shared_count": len(shared), "compared_depth": depth,
                          "depths": [len(url_sets[a]), len(url_sets[b])],
                          "scaled": bool(usable and depth < TOP_RESULTS), "shared_urls": shared,
                          "relationship": rel, "needs_review": needs_review})
    return {"serp_matrix": {"keywords": keywords, "scores": scores}, "pairs": pairs, "coverage": coverage,
            "complete": all(c["complete"] for c in coverage), "usable": all(c["usable"] for c in coverage),
            "min_results": MIN_RESULTS, "comparisons": len(pairs)}


def volume_rank(v: str) -> tuple[int, float]:
    """Sort key: measured numbers above est: tiers above nothing."""
    v = (v or "").strip().lower().replace(",", "")
    try:
        return (2, float(v))
    except ValueError:
        return (1, float(_TIERS[v])) if v in _TIERS else (0, 0.0)


def cluster(result: dict, volumes: list[str], min_score: float) -> list[dict]:
    """Complete-linkage clusters: a keyword joins a cluster only if it scores >= min_score with every member."""
    kws = result["serp_matrix"]["keywords"]
    sc = result["serp_matrix"]["scores"]
    usable = [c["usable"] for c in result["coverage"]]
    order = sorted(range(len(kws)), key=lambda i: (volume_rank(volumes[i]), -i), reverse=True)
    groups: list[list[int]] = []
    for i in order:
        if usable[i]:
            for g in groups:
                if all(usable[j] and sc[i][j] is not None and sc[i][j] >= min_score for j in g):
                    g.append(i)
                    break
            else:
                groups.append([i])
        else:
            groups.append([i])
    groups.sort(key=lambda g: min(g))
    out = []
    for cid, g in enumerate(groups, 1):
        members = sorted(g)
        best = max(members, key=lambda i: (volume_rank(volumes[i]), -i))
        # Keywords one page can target: same_post (score >= 7) with the primary.
        same_post = [kws[i] for i in members if i == best or (sc[i][best] is not None and sc[i][best] >= 7)]
        review = [p for p in result["pairs"] if p["needs_review"]
                  and kws.index(p["keywords"][0]) in members and kws.index(p["keywords"][1]) in members]
        out.append({"cluster_id": cid, "primary": kws[best],
                    "primary_by": "volume" if volume_rank(volumes[best])[0] else "first in input",
                    "keywords": [kws[i] for i in members], "same_post_as_primary": same_post,
                    "inconclusive": not usable[members[0]] if len(members) == 1 else False,
                    "pairs_needing_review": len(review)})
    return out


def csv_rows(clusters: list[dict], result: dict, volumes: list[str]) -> list[dict]:
    kws = result["serp_matrix"]["keywords"]
    sc = result["serp_matrix"]["scores"]
    rows = []
    for c in clusters:
        p = kws.index(c["primary"])
        for k in c["keywords"]:
            i = kws.index(k)
            rows.append({"keyword": k, "cluster_id": c["cluster_id"], "primary": c["primary"],
                         "is_primary": k == c["primary"], "score_with_primary": sc[i][p],
                         "relationship_to_primary": "self" if i == p else next(
                             x["relationship"] for x in result["pairs"] if set(x["keywords"]) == {k, c["primary"]}),
                         "volume": volumes[i], "usable": result["coverage"][i]["usable"]})
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="CSV (keyword, rank, url[, volume, error]) or serp-results.json; - for stdin")
    ap.add_argument("--min-score", type=float, default=4,
                    help="minimum pair score (0-10) to share a cluster (default 4 = same_cluster band)")
    ap.add_argument("--out", help="write JSON (or the cluster CSV if FILE ends in .csv)")
    ap.add_argument("--csv", dest="csv_out", help="also write the cluster CSV here")
    args = ap.parse_args(argv)
    if not 0 < args.min_score <= 10:
        raise omlib.OMError("--min-score must be between 0 and 10")
    serps = load(args.input)
    result = analyse(serps)
    volumes = [s.get("volume") or "" for s in serps]
    clusters = cluster(result, volumes, args.min_score)
    result["clusters"] = clusters
    result["min_score"] = args.min_score
    rows = csv_rows(clusters, result, volumes)
    unusable = [c["keyword"] for c in result["coverage"] if not c["usable"]]
    print(f"{len(serps)} keywords, {result['comparisons']} pairs, {len(clusters)} clusters "
          f"(min score {args.min_score:g}); {sum(p['needs_review'] for p in result['pairs'])} pairs need review"
          + (f"; inconclusive (under {MIN_RESULTS} usable results or error): {', '.join(unusable)}" if unusable else ""),
          file=sys.stderr)
    if args.csv_out:
        omlib.emit(rows, args.csv_out, "csv")
    if args.out and args.out.endswith(".csv"):
        omlib.emit(rows, args.out, "csv")
    else:
        omlib.emit(result, args.out, "json")
    return 0


if __name__ == "__main__":
    omlib.run(main)
