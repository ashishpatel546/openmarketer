#!/usr/bin/env python3
"""SEO drift monitor: save baselines of key SEO elements per URL, compare later, list history.

    python3 scripts/drift.py baseline https://example.com/ https://example.com/services
    python3 scripts/drift.py compare https://example.com/ https://example.com/services
    python3 scripts/drift.py compare --from-file urls.txt
    python3 scripts/drift.py history [URL ...]

Storage (as in the seo-drift skill): <client>/snapshots/drift/<url-slug>/YYYY-MM-DDTHHMM-baseline.json
and ...-compare.json, where <client> is the active client in the .openmarketer workspace. Without a
workspace, pass --dir DIR (the folder that holds the <url-slug> folders). <url-slug> comes from the
normalised URL: lowercase scheme and host, no default port, query sorted, utm_* removed, no
trailing slash, non-alphanumerics turned into '-'.

baseline: fetches each URL once (4xx/5xx is captured too) and saves status_code, final_url,
title, meta_description, canonical, meta_robots, x_robots_tag, h1/h2/h3, full JSON-LD blocks
(schema; invalid JSON kept as text), schema_hash (sorted per-block hashes), schema_types,
open_graph, hreflang, word_count, internal_links, response_ms, html_hash, text_hash (visible
text) and cwv (null unless --pagespeed: PageSpeed Insights mobile, field data if present else lab).

compare: loads the latest baseline per URL (or --baseline FILE), fetches the page again and
applies the skill's 17 rules (references/comparison-rules.md): critical 1-8, warning 9-14,
info 15-17. Speed rules 11-12 run only when both sides have speed data. Content rules are
skipped when either side isn't a 2xx page (rule 8 covers it). Extra observations outside the
17 rules are listed separately under `extra` (final URL changed, hreflang removed or changed,
X-Robots-Tag changed, word count +/-30%, response time x2, small H1 edits). Saves the compare
JSON next to the baseline and prints a summary JSON {verdict, counts, pages: [...]}.

history: lists baselines and comparisons per URL, newest first, with change counts.

Options: --dir DIR, --from-file FILE (one URL per line, # comments), --pagespeed (baseline and
compare; uses GOOGLE_API_KEY if set), --allow-private, --timeout. Exit 0 on success, 2 on errors
(no workspace and no --dir, no baseline for any URL).
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import re
import sys
import pathlib
import urllib.parse
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

PSI_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
JSONLD_RE = re.compile(r"<script\b[^>]*\btype\s*=\s*[\"']?application/ld\+json[\"']?[^>]*>(.*?)</script\s*>", re.I | re.S)
EMPTY_CWV = {"lcp_ms": None, "inp_ms": None, "cls": None, "lighthouse_performance": None, "source": "none"}
SEVERITY_ORDER = {"critical": 0, "warning": 1, "info": 2}


# --------------------------------------------------------------------------- URLs and storage

def normalize(url: str) -> str:
    """The skill's normalised URL: used for slugs and for comparing canonicals."""
    n = omlib.normalize_url(url) or url.strip()
    p = urllib.parse.urlsplit(n)
    query = sorted((k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_"))
    path = p.path.rstrip("/")
    return urllib.parse.urlunsplit((p.scheme, p.netloc, path, urllib.parse.urlencode(query), ""))


def url_slug(url: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", normalize(url).lower()).strip("-") or "page"
    if len(s) > 150:
        s = s[:140].rstrip("-") + "-" + hashlib.sha1(s.encode()).hexdigest()[:8]
    return s


def drift_root(dir_arg: str | None) -> pathlib.Path:
    if dir_arg:
        return pathlib.Path(dir_arg)
    if not omlib.find_workspace():
        raise omlib.OMError("no .openmarketer workspace found; run /om start first, or pass --dir FOLDER for the snapshots")
    try:
        return omlib.client_dir() / "snapshots" / "drift"
    except (omlib.OMError, OSError, ValueError) as e:
        raise omlib.OMError(f"{e}; or pass --dir FOLDER for the snapshots") from None


def stamp() -> str:
    return dt.datetime.now().strftime("%Y-%m-%dT%H%M")


def latest(folder: pathlib.Path, kind: str = "baseline") -> pathlib.Path | None:
    files = sorted(folder.glob(f"*-{kind}.json")) if folder.is_dir() else []
    return files[-1] if files else None


# --------------------------------------------------------------------------- snapshot

def _sha(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def schema_blocks(html: str) -> list[Any]:
    out: list[Any] = []
    for raw in JSONLD_RE.findall(html):
        try:
            out.append(json.loads(raw))
        except json.JSONDecodeError:
            out.append({"_invalid_json": raw.strip()[:5000]})
    return out


def schema_hash(blocks: list[Any]) -> str | None:
    """Hash of each block's minified JSON, sorted (block order ignored, order inside a block counts)."""
    if not blocks:
        return None
    parts = sorted(_sha(json.dumps(b, separators=(",", ":"), ensure_ascii=False).encode()) for b in blocks)
    return _sha("\n".join(parts).encode())


def pagespeed(url: str) -> dict[str, Any]:
    """Mobile PageSpeed Insights: field data (CrUX p75) if present, else lab. Never raises."""
    params = {"url": url, "strategy": "mobile", "category": "performance", "key": omlib.google_api_key()}
    try:
        data = omlib.api_json(PSI_URL, params=params, timeout=120)
    except omlib.OMError as e:
        return {**EMPTY_CWV, "error": str(e)}
    cwv = dict(EMPTY_CWV)
    m = (data.get("loadingExperience") or {}).get("metrics") or {}
    if m:
        cwv["lcp_ms"] = (m.get("LARGEST_CONTENTFUL_PAINT_MS") or {}).get("percentile")
        cwv["inp_ms"] = (m.get("INTERACTION_TO_NEXT_PAINT") or {}).get("percentile")
        cls = (m.get("CUMULATIVE_LAYOUT_SHIFT_SCORE") or {}).get("percentile")
        cwv["cls"] = cls / 100 if isinstance(cls, (int, float)) else None
        cwv["source"] = "field"
    lh = data.get("lighthouseResult") or {}
    score = ((lh.get("categories") or {}).get("performance") or {}).get("score")
    if isinstance(score, (int, float)):
        cwv["lighthouse_performance"] = round(score * 100)
    if cwv["source"] != "field" and lh:
        audits = lh.get("audits") or {}
        cwv["lcp_ms"] = (audits.get("largest-contentful-paint") or {}).get("numericValue")
        cwv["cls"] = (audits.get("cumulative-layout-shift") or {}).get("numericValue")
        cwv["source"] = "lab"
    return cwv


def snapshot(url: str, *, allow_private: bool = False, timeout: float = 20, with_pagespeed: bool = False) -> dict[str, Any]:
    """Fetch a URL once and capture the tracked fields (the skill's baseline format plus extras)."""
    r = omlib.fetch(url, allow_private=allow_private, timeout=timeout)
    snap: dict[str, Any] = {
        "url": url, "normalized_url": normalize(url), "captured": omlib.now_iso(),
        "status_code": r.status, "final_url": r.final_url, "redirect_hops": len(r.chain), "error": r.error,
        "title": None, "meta_description": None, "canonical": None, "meta_robots": None,
        "x_robots_tag": r.headers.get("x-robots-tag"), "h1": [], "h2": [], "h3": [],
        "schema": [], "schema_types": [], "schema_hash": None, "open_graph": {}, "hreflang": [],
        "word_count": None, "internal_links": None, "response_ms": r.elapsed_ms,
        "html_hash": _sha(r.body) if r.body else None, "text_hash": None, "cwv": dict(EMPTY_CWV),
    }
    if r.body and r.is_html:
        html = r.text()
        d = omlib.parse_html(html, r.final_url)
        blocks = schema_blocks(html)
        snap.update({
            "title": d["title"], "meta_description": d["meta_description"],
            "canonical": d["canonical"][0] if d["canonical"] else None,
            "meta_robots": d["meta_robots"] or None,
            "h1": [h["text"] for h in d["headings"] if h["level"] == 1],
            "h2": [h["text"] for h in d["headings"] if h["level"] == 2],
            "h3": [h["text"] for h in d["headings"] if h["level"] == 3],
            "schema": blocks, "schema_types": d["schema_types"], "schema_hash": schema_hash(blocks),
            "open_graph": {k: v for k, v in d["meta"].items() if k.startswith("og:")},
            "hreflang": sorted((h["hreflang"], h["href"]) for h in d["hreflang"]),
            "word_count": d["word_count"],
            "internal_links": len({lk["url"] for lk in d["links"] if lk.get("url") and lk["internal"]}),
            "text_hash": _sha(d["text"].encode()),
        })
        snap["hreflang"] = [{"hreflang": a, "href": b} for a, b in snap["hreflang"]]
    if with_pagespeed and r.ok:
        snap["cwv"] = pagespeed(r.final_url)
    return snap


# --------------------------------------------------------------------------- compare

def _norm_text(s: str | None) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def _noindex(snap: dict[str, Any]) -> bool:
    return bool(re.search(r"\b(noindex|none)\b", f"{snap.get('meta_robots') or ''},{snap.get('x_robots_tag') or ''}", re.I))


def _ok(status: Any) -> bool:
    return isinstance(status, int) and 200 <= status < 300


RULES = {
    1: ("critical", "Schema/JSON-LD removed", "Restore the structured data; eligible rich results can drop quickly.", "schema-markup"),
    2: ("critical", "Canonical URL changed", "Check the new canonical is intended; a wrong one sends ranking signals elsewhere.", "seo-technical"),
    3: ("critical", "Canonical URL removed", "Restore the canonical tag; Google will otherwise guess.", "seo-technical"),
    4: ("critical", "Noindex added", "If unintended, remove it now: the page will drop out of the index.", "seo-technical"),
    5: ("critical", "H1 removed", "Restore the H1 heading (main topic signal).", "content-quality"),
    6: ("critical", "H1 changed significantly", "Check the new H1 still matches the target keyword.", "content-quality"),
    7: ("critical", "Title removed", "Restore the title tag; Google will write its own, often poorly.", "seo-page"),
    8: ("critical", "Status changed to error", "Fix the server error or missing page, or 301-redirect it.", "seo-technical"),
    9: ("warning", "Title changed", "Check the new title keeps the target keyword; watch CTR in Search Console for 2 weeks.", "seo-page"),
    10: ("warning", "Meta description changed", "Check the new description; watch CTR.", "seo-page"),
    11: ("warning", "Core Web Vital worse by more than 20%", "Look for new scripts, images or third-party tags.", "seo-technical"),
    12: ("warning", "Lighthouse performance down 10+ points", "Run a full PageSpeed analysis.", "google-data"),
    13: ("warning", "Open Graph tags removed", "Restore og: tags so shared links show a proper preview.", "seo-page"),
    14: ("warning", "Schema/JSON-LD modified", "Validate the changed structured data.", "schema-markup"),
    15: ("info", "Schema/JSON-LD added", "Validate the new structured data.", "schema-markup"),
    16: ("info", "H2 structure changed", "Check sections still cover the target topics.", "content-quality"),
    17: ("info", "Content hash changed", "The HTML changed; review if no other rule explains it.", "seo-page"),
}


def compare_snapshots(old: dict[str, Any], new: dict[str, Any]) -> dict[str, Any]:
    """Apply the 17 drift rules. Returns {changes, extra, skipped, counts}."""
    changes: list[dict[str, Any]] = []
    extra: list[dict[str, Any]] = []
    skipped: list[str] = []

    def hit(rule: int, field: str, before: Any, after: Any, detail: str = "") -> None:
        sev, name, action, xref = RULES[rule]
        changes.append({"rule": rule, "severity": sev, "name": name, "field": field, "before": before,
                        "after": after, "detail": detail, "action": action, "cross_ref": xref})

    def note(sev: str, name: str, before: Any, after: Any) -> None:
        extra.append({"severity": sev, "name": name, "before": before, "after": after})

    if _ok(old.get("status_code")) and not _ok(new.get("status_code")):
        hit(8, "status_code", old.get("status_code"), new.get("status_code") or new.get("error"))
    elif old.get("status_code") != new.get("status_code"):
        note("warning" if not _ok(new.get("status_code")) else "info", "Status code changed",
             old.get("status_code"), new.get("status_code"))
    if normalize(old.get("final_url") or "") != normalize(new.get("final_url") or ""):
        note("warning", "Final URL changed (new or removed redirect)", old.get("final_url"), new.get("final_url"))

    content = _ok(old.get("status_code")) and _ok(new.get("status_code"))
    if not content:
        skipped.append("content rules 1-7, 9-10, 13-17: one side is not a 2xx page")
    else:
        ob, nb = old.get("schema") or [], new.get("schema") or []
        if ob and not nb:
            hit(1, "schema", old.get("schema_types"), [])
        elif nb and not ob:
            hit(15, "schema", [], new.get("schema_types"))
        elif ob and nb and old.get("schema_hash") != new.get("schema_hash"):
            hit(14, "schema_hash", old.get("schema_hash"), new.get("schema_hash"),
                f"types {old.get('schema_types')} -> {new.get('schema_types')}")
        oc, nc = old.get("canonical"), new.get("canonical")
        if oc and not nc:
            hit(3, "canonical", oc, None)
        elif oc and nc and normalize(oc) != normalize(nc):
            hit(2, "canonical", oc, nc)
        if not _noindex(old) and _noindex(new):
            hit(4, "meta_robots/x_robots_tag", f"{old.get('meta_robots')} | {old.get('x_robots_tag')}",
                f"{new.get('meta_robots')} | {new.get('x_robots_tag')}")
        oh, nh = old.get("h1") or [], new.get("h1") or []
        if oh and not nh:
            hit(5, "h1", oh, [])
        elif oh and nh:
            ratio = difflib.SequenceMatcher(None, _norm_text(oh[0]), _norm_text(nh[0])).ratio()
            if ratio < 0.5:
                hit(6, "h1", oh[0], nh[0], f"similarity {ratio:.2f}")
            elif _norm_text(oh[0]) != _norm_text(nh[0]):
                note("info", "H1 edited (similarity >= 0.5)", oh[0], nh[0])
        ot, nt = _norm_text(old.get("title")), _norm_text(new.get("title"))
        if ot and not nt:
            hit(7, "title", ot, None)
        elif nt and ot != nt:
            hit(9, "title", ot or None, nt)
        od, nd = _norm_text(old.get("meta_description")), _norm_text(new.get("meta_description"))
        if od != nd:
            hit(10, "meta_description", od or None, nd or None)
        if old.get("open_graph") and not new.get("open_graph"):
            hit(13, "open_graph", old.get("open_graph"), {})
        if [_norm_text(x) for x in old.get("h2") or []] != [_norm_text(x) for x in new.get("h2") or []]:
            hit(16, "h2", old.get("h2"), new.get("h2"))
        if old.get("html_hash") != new.get("html_hash"):
            hit(17, "html_hash", old.get("html_hash"), new.get("html_hash"),
                "visible text also changed" if old.get("text_hash") != new.get("text_hash") else
                "visible text unchanged (markup, scripts or tokens changed)")
        # extras outside the 17 rules
        ohl = {h["hreflang"]: h["href"] for h in old.get("hreflang") or []}
        nhl = {h["hreflang"]: h["href"] for h in new.get("hreflang") or []}
        if ohl and not nhl:
            note("warning", "hreflang removed", ohl, {})
        elif ohl != nhl:
            note("info", "hreflang changed", ohl, nhl)
        if (old.get("x_robots_tag") or None) != (new.get("x_robots_tag") or None):
            note("info", "X-Robots-Tag changed", old.get("x_robots_tag"), new.get("x_robots_tag"))
        ow, nw = old.get("word_count"), new.get("word_count")
        if ow and nw is not None and abs(nw - ow) / ow > 0.3:
            note("info", "Word count changed by more than 30%", ow, nw)
        if (old.get("internal_links") or 0) and new.get("internal_links") is not None \
                and abs(new["internal_links"] - old["internal_links"]) / old["internal_links"] > 0.3:
            note("info", "Internal links changed by more than 30%", old["internal_links"], new["internal_links"])
    ort, nrt = old.get("response_ms"), new.get("response_ms")
    if ort and nrt and nrt > 2 * ort and nrt > 500:
        note("info", "Response time more than doubled (single measurement; recheck)", ort, nrt)

    ocwv, ncwv = old.get("cwv") or {}, new.get("cwv") or {}
    if ocwv.get("source", "none") == "none" or ncwv.get("source", "none") == "none":
        skipped.append("speed rules 11-12: no speed data on one side (use --pagespeed on both runs)")
    else:
        for key in ("lcp_ms", "inp_ms", "cls"):
            a, b = ocwv.get(key), ncwv.get(key)
            if isinstance(a, (int, float)) and isinstance(b, (int, float)) and a > 0 and b > a * 1.2:
                hit(11, f"cwv.{key}", a, b, f"{(b / a - 1) * 100:.0f}% worse ({ocwv.get('source')} -> {ncwv.get('source')})")
        a, b = ocwv.get("lighthouse_performance"), ncwv.get("lighthouse_performance")
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and a - b >= 10:
            hit(12, "cwv.lighthouse_performance", a, b)
    changes.sort(key=lambda c: (SEVERITY_ORDER[c["severity"]], c["rule"]))
    counts = {s: sum(1 for c in changes if c["severity"] == s) for s in SEVERITY_ORDER}
    return {"changes": changes, "extra": extra, "skipped": skipped, "counts": counts}


# --------------------------------------------------------------------------- commands

def _write(path: pathlib.Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


def cmd_baseline(urls: list[str], root: pathlib.Path, **kw: Any) -> dict[str, Any]:
    out = []
    for u in urls:
        snap = snapshot(u, **kw)
        path = root / url_slug(u) / f"{stamp()}-baseline.json"
        _write(path, snap)
        out.append({"url": u, "status_code": snap["status_code"], "title": snap["title"],
                    "canonical": snap["canonical"], "noindex": _noindex(snap), "schema_types": snap["schema_types"],
                    "error": snap["error"], "file": str(path)})
        print(f"baseline {snap['status_code'] or snap['error']} {u}", file=sys.stderr)
    return {"dir": str(root), "captured": out}


def cmd_compare(urls: list[str], root: pathlib.Path, baseline_file: str | None = None, **kw: Any) -> dict[str, Any]:
    if baseline_file and len(urls) != 1:
        raise omlib.OMError("--baseline FILE works with exactly one URL")
    pages = []
    total = {s: 0 for s in SEVERITY_ORDER}
    for u in urls:
        folder = root / url_slug(u)
        bpath = pathlib.Path(baseline_file) if baseline_file else latest(folder)
        if not bpath or not bpath.is_file():
            pages.append({"url": u, "error": "no baseline yet; run `drift.py baseline` for this URL first"})
            continue
        try:
            old = json.loads(bpath.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            pages.append({"url": u, "error": f"can't read baseline {bpath}: {e}"})
            continue
        new = snapshot(u, **kw)
        res = compare_snapshots(old, new)
        doc = {"url": u, "compared": new["captured"], "baseline_file": str(bpath),
               "baseline_captured": old.get("captured"), **res, "current": new}
        cpath = folder / f"{stamp()}-compare.json"
        _write(cpath, doc)
        for s in total:
            total[s] += res["counts"][s]
        pages.append({"url": u, "counts": res["counts"], "compare_file": str(cpath), "baseline_file": str(bpath),
                      "changes": [{k: c[k] for k in ("severity", "rule", "name", "before", "after", "detail")}
                                  for c in res["changes"]],
                      "extra": res["extra"], "skipped": res["skipped"]})
        print(f"compare {u}: {res['counts']['critical']} critical, {res['counts']['warning']} warning, "
              f"{res['counts']['info']} info", file=sys.stderr)
    if pages and all("error" in p for p in pages):
        raise omlib.OMError("no baseline found for any URL; run `drift.py baseline <url>...` first")
    hit_pages = sum(1 for p in pages if p.get("counts", {}).get("critical"))
    verdict = (f"{total['critical']} critical change(s) on {hit_pages} page(s)" if total["critical"] else
               f"no critical changes; {total['warning']} warning(s), {total['info']} info")
    return {"verdict": verdict, "counts": total, "pages": pages}


def cmd_history(urls: list[str], root: pathlib.Path) -> dict[str, Any]:
    folders = [root / url_slug(u) for u in urls] if urls else sorted(p for p in root.glob("*") if p.is_dir())
    out = []
    for f in folders:
        entries = []
        for p in sorted(f.glob("*.json"), reverse=True) if f.is_dir() else []:
            kind = "baseline" if p.name.endswith("-baseline.json") else "compare" if p.name.endswith("-compare.json") else None
            if not kind:
                continue
            e: dict[str, Any] = {"file": p.name, "kind": kind}
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                e["date"] = data.get("captured") or data.get("compared")
                if kind == "compare":
                    e["counts"] = data.get("counts")
                else:
                    e["status_code"] = data.get("status_code")
                    e["title"] = data.get("title")
                url = data.get("url")
            except (OSError, json.JSONDecodeError):
                e["error"] = "unreadable"
                url = None
            entries.append(e)
            if url:
                e.setdefault("url", url)
        out.append({"slug": f.name, "url": next((e.get("url") for e in entries if e.get("url")), None),
                    "entries": [{k: v for k, v in e.items() if k != "url"} for e in entries]})
    return {"dir": str(root), "pages": out}


def read_urls(args: argparse.Namespace) -> list[str]:
    urls = list(args.urls or [])
    if args.from_file:
        try:
            for line in pathlib.Path(args.from_file).read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.append(line)
        except OSError as e:
            raise omlib.OMError(f"can't read {args.from_file}: {e}")
    for u in urls:
        if not omlib.normalize_url(u):
            raise omlib.OMError(f"not an http(s) URL: {u}")
    return list(dict.fromkeys(urls))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["baseline", "compare", "history"])
    ap.add_argument("urls", nargs="*", help="pages to capture or compare")
    ap.add_argument("--from-file", help="file with one URL per line")
    ap.add_argument("--dir", help="snapshots folder (default: <active client>/snapshots/drift)")
    ap.add_argument("--baseline", help="compare against this baseline file instead of the latest (one URL)")
    ap.add_argument("--pagespeed", action="store_true", help="also record PageSpeed Insights mobile data (slow; uses quota)")
    ap.add_argument("--allow-private", action="store_true", help="allow local or private addresses (your own dev site)")
    ap.add_argument("--timeout", type=float, default=20, help="seconds per request (default 20)")
    ap.add_argument("--out", help="also write the printed summary JSON to this file")
    args = ap.parse_args()
    urls = read_urls(args)
    root = drift_root(args.dir)
    kw = {"allow_private": args.allow_private, "timeout": args.timeout, "with_pagespeed": args.pagespeed}
    if args.command == "history":
        result = cmd_history(urls, root)
    elif not urls:
        raise omlib.OMError(f"give at least one URL (or --from-file) to {args.command}")
    elif args.command == "baseline":
        result = cmd_baseline(urls, root, **kw)
    else:
        result = cmd_compare(urls, root, args.baseline, **kw)
    omlib.emit(result)
    if args.out:
        omlib.emit(result, args.out, "json")
    return 0


if __name__ == "__main__":
    omlib.run(main)
