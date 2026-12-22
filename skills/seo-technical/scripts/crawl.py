#!/usr/bin/env python3
"""Crawl one website politely and report technical SEO issues per page and site-wide.

    python3 scripts/crawl.py https://example.com --out-dir reports/2026-12-22-technical/crawl
    python3 scripts/crawl.py https://example.com --max-pages 500 --include-sitemap --out-dir crawl/
    python3 scripts/crawl.py https://example.com --max-pages 50          # summary JSON to stdout

Breadth-first from the start URL, same site only (www and bare domain count as one site),
robots.txt respected (its Crawl-delay too), one request at a time, --delay seconds apart
(default 1.0), --max-pages (default 200, hard cap 5000), optional --max-depth. Links to
obvious non-HTML files (images, PDFs, CSS, JS...) are not crawled; --check-assets requests
their headers to find broken ones. Canonical targets on the site are crawled too. Stops on
3 refusals in a row (403/429/503) instead of pushing past a block.

--include-sitemap also loads the sitemaps (robots.txt, /sitemap.xml...; or --sitemap URL),
crawls listed URLs that links didn't reach, and reports orphan sitemap URLs (listed, not
linked) and non-indexable URLs in the sitemap.

Per page (pages.csv): url, status, final_url, redirect_hops, depth, content_type, title,
title_len, meta_description, meta_description_len, h1_count, canonical, canonical_status
(self/other/missing), noindex (meta or X-Robots-Tag), word_count, internal_links_out,
inlinks (internal pages linking to it), response_ms, bytes, schema_types, lang, issues, error.

Site-wide (summary.json): counts by status and by issue, redirect chains of more than one hop,
broken internal links (source -> target, also in links-broken.csv), URLs blocked by
robots.txt, duplicate titles and descriptions, noindex pages, canonicals pointing at non-200
URLs, slowest pages, and sitemap findings. Counts are lower bounds when `partial` is true.

Output: --out-dir DIR writes pages.csv, links-broken.csv and summary.json; without it the
summary JSON goes to stdout (--out FILE.json/.csv also works: summary or pages). Ctrl-C stops
the crawl and still writes what was collected (exit 130). --allow-private for a local site.
"""
from __future__ import annotations

import argparse
import collections
import re
import sys
import pathlib
import time
import urllib.parse
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402
import sitemap_check  # noqa: E402

HARD_CAP = 5000
ASSET_EXT = re.compile(r"\.(jpe?g|png|gif|webp|avif|svg|ico|bmp|tiff?|pdf|zip|gz|rar|7z|tar|css|js|mjs|map|json|"
                       r"xml|txt|csv|mp4|webm|mov|avi|mp3|wav|ogg|woff2?|ttf|otf|eot|docx?|xlsx?|pptx?|apk|exe|dmg)$", re.I)
THIN_WORDS = 200
SLOW_MS = 2000
GOOGLEBOT_UA = ("Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html) "
                + omlib.USER_AGENT)
USER_AGENTS = {"default": (omlib.USER_AGENT, "OpenMarketer"), "browser": (omlib.BROWSER_UA, "OpenMarketer"),
               "googlebot-smartphone": (GOOGLEBOT_UA, "Googlebot")}
PAGE_COLUMNS = ["url", "status", "final_url", "redirect_hops", "depth", "content_type", "title", "title_len",
                "meta_description", "meta_description_len", "h1_count", "canonical", "canonical_status", "noindex",
                "word_count", "internal_links_out", "inlinks", "response_ms", "bytes", "schema_types", "lang",
                "issues", "found_from", "error"]


def _noindex(meta_robots: str, header: str | None) -> bool:
    """noindex from the meta robots value or an X-Robots-Tag header that applies to Googlebot."""
    return "noindex" in omlib.robots_directives(meta_robots) | omlib.robots_directives(header)


def _same_page(a: str, b: str) -> bool:
    return a.rstrip("/") == b.rstrip("/")


class Crawler:
    def __init__(self, start: str, *, max_pages: int = 200, delay: float = 1.0, max_depth: int | None = None,
                 include_sitemap: bool = False, sitemaps: list[str] | None = None, check_assets: bool = False,
                 allow_private: bool = False, user_agent: str = "default", timeout: float = 20,
                 log=None) -> None:
        s = omlib.normalize_url(start)
        if not s:
            raise omlib.OMError(f"not an http(s) URL: {start}")
        if user_agent not in USER_AGENTS:
            raise omlib.OMError(f"unknown --user-agent {user_agent!r}; use one of {', '.join(USER_AGENTS)}")
        self.start = s
        self.max_pages = max(1, min(int(max_pages), HARD_CAP))
        self.delay = max(0.0, delay)
        self.max_depth = max_depth
        self.include_sitemap = include_sitemap
        self.sitemap_override = sitemaps or []
        self.check_assets = check_assets
        self.allow_private = allow_private
        self.ua, self.robots_agent = USER_AGENTS[user_agent]
        self.timeout = timeout
        self.log = log or (lambda msg: print(msg, file=sys.stderr, flush=True))
        self.pages: dict[str, dict[str, Any]] = {}
        self.assets: dict[str, dict[str, Any]] = {}
        self.edges: list[tuple[str, str, str]] = []  # (source url, target url, anchor text)
        self.blocked: list[str] = []
        self.sitemap_urls: list[str] = []
        self.sitemap_info: dict[str, Any] = {"checked": False}
        self.partial = False
        self.stopped_reason: str | None = None
        self.started = omlib.now_iso()
        self._requests = 0

    # ------------------------------------------------------------------ fetching
    def _wait(self) -> None:
        if self._requests:
            time.sleep(self.delay)
        self._requests += 1

    def _in_scope(self, url: str) -> bool:
        return omlib.same_site(url, self.start)

    def crawl(self) -> "Crawler":
        self.robots = omlib.Robots(self.start, allow_private=self.allow_private, timeout=self.timeout)
        rs = self.robots.response.status
        if self.robots.response.error and rs is None:
            hint = " (add --allow-private only for a local site you own)" if "private" in self.robots.response.error else ""
            raise omlib.OMError(f"could not reach {self.robots.url}: {self.robots.response.error}{hint}")
        if rs is not None and rs >= 500:
            raise omlib.OMError(f"robots.txt returns HTTP {rs}; Google stops crawling a site in this state. "
                                "Fix it first (or report it); no crawl was done")
        if not self.robots.allowed(self.start, self.robots_agent):
            raise omlib.OMError(f"robots.txt disallows the start URL {self.start} for {self.robots_agent}")
        cd = self.robots.crawl_delay(self.robots_agent)
        if cd:
            self.delay = max(self.delay, min(cd, 30.0))
        queue: collections.deque = collections.deque([(self.start, 0, "start")])
        later: collections.deque = collections.deque()  # sitemap-only URLs, after the link graph
        queued = {self.start}
        try:
            if self.include_sitemap:
                self._load_sitemaps()
            sitemap_pending = bool(self.sitemap_urls)
            refusals = 0
            while True:
                if not queue and not later and sitemap_pending:
                    sitemap_pending = False  # links first, so linked pages get their real click depth
                    for u in self.sitemap_urls:
                        if u not in queued and self._in_scope(u):
                            later.append((u, None, "sitemap"))
                            queued.add(u)
                if not queue and not later:
                    break
                if len(self.pages) >= self.max_pages:
                    self.partial, self.stopped_reason = True, f"page limit ({self.max_pages}) reached"
                    break
                url, depth, source = queue.popleft() if queue else later.popleft()
                if not self.robots.allowed(url, self.robots_agent):
                    self.blocked.append(url)
                    continue
                self._wait()
                rec, links, canonical = self._fetch_page(url, depth, source)
                self.pages[url] = rec
                self.log(f"[{len(self.pages)}/{self.max_pages}] {rec['status'] or rec['error']} {url}")
                if rec["status"] in (403, 429, 503):
                    refusals += 1
                    if refusals >= 3:
                        self.partial = True
                        self.stopped_reason = (f"the server refused 3 requests in a row (HTTP {rec['status']}); "
                                               "stopped to respect the block. Retry later, slower, or ask the owner")
                        break
                else:
                    refusals = 0
                nxt = None if depth is None else depth + 1
                if self.max_depth is not None and nxt is not None and nxt > self.max_depth:
                    continue
                for target in links + ([canonical] if canonical else []):
                    if target in queued or not self._in_scope(target):
                        continue
                    queued.add(target)
                    if ASSET_EXT.search(urllib.parse.urlsplit(target).path):
                        continue
                    (queue if nxt is not None else later).append((target, nxt, url))
            if self.check_assets:
                self._check_assets()
        except KeyboardInterrupt:
            self.partial, self.stopped_reason = True, "interrupted (Ctrl-C)"
        return self

    def _fetch_page(self, url: str, depth: int | None, source: str) -> tuple[dict[str, Any], list[str], str | None]:
        r = omlib.fetch(url, user_agent=self.ua, allow_private=self.allow_private, timeout=self.timeout)
        rec: dict[str, Any] = {c: None for c in PAGE_COLUMNS}
        rec.update({"url": url, "status": r.status, "final_url": r.final_url, "redirect_hops": len(r.chain),
                    "depth": depth, "content_type": r.content_type, "response_ms": r.elapsed_ms,
                    "bytes": len(r.body), "error": r.error, "found_from": source, "inlinks": 0,
                    "noindex": False, "_chain": r.chain})
        links: list[str] = []
        canonical = None
        if r.status == 200 and r.is_html and self._in_scope(r.final_url):
            d = omlib.parse_html(r.text(), r.final_url)
            title = d["title"] or ""
            desc = (d["meta_description"] or "").strip()
            canon = [c for c in d["canonical"] if c]
            rec.update({"title": title, "title_len": len(title), "meta_description": desc,
                        "meta_description_len": len(desc),
                        "h1_count": sum(1 for h in d["headings"] if h["level"] == 1),
                        "canonical": canon[0] if canon else None,
                        "canonical_status": "missing" if not canon else
                        ("self" if _same_page(canon[0], r.final_url) else "other"),
                        "noindex": _noindex(d["meta_robots"], r.headers.get("x-robots-tag")),
                        "word_count": d["word_count"], "schema_types": ";".join(d["schema_types"]),
                        "lang": d["lang"]})
            follow = not {"nofollow", "none"} & set(re.split(r"[,\s]+", d["meta_robots"]))
            internal = [lk for lk in d["links"] if lk.get("url") and lk["internal"]]
            rec["internal_links_out"] = len({lk["url"] for lk in internal})
            seen: set[str] = set()
            for lk in internal:
                if lk["url"] not in seen:
                    seen.add(lk["url"])
                    self.edges.append((url, lk["url"], lk["text"][:100]))
                if follow and "nofollow" not in lk["rel"].split():
                    links.append(lk["url"])
            if canon and canon[0] and self._in_scope(canon[0]) and rec["canonical_status"] == "other":
                canonical = canon[0]
        elif r.status is not None:
            rec["noindex"] = _noindex("", r.headers.get("x-robots-tag"))
        return rec, list(dict.fromkeys(links)), canonical

    def _check_assets(self) -> None:
        targets = sorted({t for _, t, _ in self.edges if ASSET_EXT.search(urllib.parse.urlsplit(t).path)
                          and t not in self.pages})
        for t in targets[: self.max_pages]:
            if not self.robots.allowed(t, self.robots_agent):
                continue
            self._wait()
            r = omlib.fetch(t, user_agent=self.ua, allow_private=self.allow_private, timeout=self.timeout, method="HEAD")
            if r.status in (405, 501):
                r = omlib.fetch(t, user_agent=self.ua, allow_private=self.allow_private, timeout=self.timeout,
                                max_bytes=1024)
            self.assets[t] = {"url": t, "status": r.status, "final_url": r.final_url, "redirect_hops": len(r.chain),
                              "content_type": r.content_type, "error": r.error, "response_ms": r.elapsed_ms}
            self.log(f"[asset] {r.status or r.error} {t}")

    def _load_sitemaps(self) -> None:
        files: list[dict[str, Any]] = []
        if self.sitemap_override:
            for sm in self.sitemap_override:
                _, fs = sitemap_check.discover(sm, allow_private=self.allow_private, timeout=self.timeout)
                files += fs
        else:
            _, files = sitemap_check.discover(self.start, allow_private=self.allow_private, timeout=self.timeout)
        a = sitemap_check.analyse(files)
        self.sitemap_urls = list(dict.fromkeys(u["url"] for u in a["urls"]))
        self.sitemap_info = {"checked": True, "files": [f["url"] for f in files if f["kind"]],
                             "file_errors": [f"{f['url']}: {e}" for f in files for e in f["errors"]],
                             "urls": len(self.sitemap_urls)}

    # ------------------------------------------------------------------ results
    def finish(self) -> dict[str, Any]:
        """Compute inlinks, issue flags and the site summary. Returns the summary dict."""
        pages = self.pages
        inl: dict[str, set[str]] = collections.defaultdict(set)
        for src, tgt, _ in self.edges:
            if src != tgt:
                inl[tgt].add(src)
        final_of = {u: p["final_url"] for u, p in pages.items()}
        linked = set(inl)
        linked |= {final_of[u] for u in inl if u in final_of}
        for u, p in pages.items():
            p["inlinks"] = len(inl.get(u, ()))
            p["issues"] = ";".join(self._flags(p))
        status_counts = collections.Counter(str(p["status"]) if p["status"] is not None else "error"
                                            for p in pages.values())
        issue_counts = collections.Counter(f for p in pages.values() for f in p["issues"].split(";") if f)
        lookup = {**{u: a for u, a in self.assets.items()}, **pages}
        broken = []
        for src, tgt, text in self.edges:
            t = lookup.get(tgt)
            if t and (t["status"] is None or t["status"] >= 400):
                broken.append({"source": src, "target": tgt, "status": t["status"], "error": t["error"],
                               "anchor_text": text})
        chains = [{"url": u, "hops": p["redirect_hops"], "final_url": p["final_url"],
                   "chain": [c["status"] for c in p["_chain"]]} for u, p in pages.items() if p["redirect_hops"] > 1]
        ok = [p for p in pages.values() if p["status"] == 200 and p["title"] is not None]
        indexable = [p for p in ok if not p["noindex"] and not p["redirect_hops"]]
        def dupes(key: str) -> list[dict[str, Any]]:
            groups: dict[str, list[str]] = collections.defaultdict(list)
            for p in indexable:
                if p[key]:
                    groups[p[key]].append(p["url"])
            return [{key: k, "urls": v} for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1])) if len(v) > 1]
        canon_bad = []
        for p in ok:
            if p["canonical_status"] == "other" and p["canonical"]:
                t = pages.get(p["canonical"])
                if t is None:
                    if self._in_scope(p["canonical"]):
                        canon_bad.append({"url": p["url"], "canonical": p["canonical"], "canonical_status": "not crawled"})
                elif t["status"] != 200 or t["redirect_hops"]:
                    canon_bad.append({"url": p["url"], "canonical": p["canonical"],
                                      "canonical_status": t["status"] if not t["redirect_hops"] else f"redirects ({t['status']})"})
        sitemap = dict(self.sitemap_info)
        if sitemap.get("checked"):
            sm = set(self.sitemap_urls)
            sitemap["orphans"] = sorted(u for u in sm if u not in linked and not _same_page(u, self.start))
            sitemap["non_indexable"] = []
            for u in sorted(sm):
                p = pages.get(u)
                if not p:
                    continue
                why = []
                if p["status"] != 200 or p["redirect_hops"]:
                    why.append(f"status {p['status']}" + (f" via {p['redirect_hops']} redirect(s)" if p["redirect_hops"] else ""))
                if p["noindex"]:
                    why.append("noindex")
                if p["canonical_status"] == "other":
                    why.append(f"canonical points to {p['canonical']}")
                if why:
                    sitemap["non_indexable"].append({"url": u, "why": "; ".join(why)})
            sitemap["not_crawled"] = sum(1 for u in sm if u not in pages)
            sitemap["orphans_note"] = "orphans are listed in the sitemap but not linked from any crawled page"
        slow = sorted((p for p in pages.values() if p["status"] == 200), key=lambda p: -(p["response_ms"] or 0))[:5]
        cap = 100
        return {
            "start_url": self.start, "started": self.started, "finished": omlib.now_iso(),
            "partial": self.partial, "stopped_reason": self.stopped_reason,
            "settings": {"max_pages": self.max_pages, "max_depth": self.max_depth, "delay": self.delay,
                         "include_sitemap": self.include_sitemap, "check_assets": self.check_assets,
                         "robots_agent": self.robots_agent},
            "robots": {"url": self.robots.url, "status": self.robots.response.status, "found": self.robots.found},
            "pages_crawled": len(pages), "assets_checked": len(self.assets),
            "status_counts": dict(sorted(status_counts.items())), "issue_counts": dict(issue_counts.most_common()),
            "redirect_chains": chains[:cap],
            "broken_internal_links": {"count": len(broken), "examples": broken[:cap]},
            "blocked_by_robots": {"count": len(self.blocked), "examples": self.blocked[:cap]},
            "duplicate_titles": dupes("title")[:cap], "duplicate_descriptions": dupes("meta_description")[:cap],
            "noindex_pages": [p["url"] for p in pages.values() if p["noindex"]][:cap],
            "canonical_to_non_200": canon_bad[:cap],
            "slowest": [{"url": p["url"], "response_ms": p["response_ms"]} for p in slow],
            "sitemap": sitemap,
            "_broken": broken,
        }

    def _flags(self, p: dict[str, Any]) -> list[str]:
        f = []
        if p["status"] is None:
            f.append("fetch-error")
        elif p["status"] >= 500:
            f.append("status-5xx")
        elif p["status"] >= 400:
            f.append("status-4xx")
        if p["redirect_hops"] == 1:
            f.append("redirect")
        elif p["redirect_hops"] > 1:
            f.append("redirect-chain")
        if p["final_url"] and not self._in_scope(p["final_url"]):
            f.append("redirects-off-site")
        if p["status"] == 200 and p["title"] is None and p["content_type"] and "html" not in p["content_type"]:
            f.append("not-html")
        if p["title"] is not None:
            if not p["title"]:
                f.append("title-missing")
            elif p["title_len"] > 60:
                f.append("title-long")
            elif p["title_len"] < 30:
                f.append("title-short")
            if not p["meta_description"]:
                f.append("description-missing")
            if p["h1_count"] == 0:
                f.append("h1-missing")
            elif p["h1_count"] > 1:
                f.append("h1-multiple")
            if p["canonical_status"] == "missing":
                f.append("canonical-missing")
            elif p["canonical_status"] == "other":
                f.append("canonical-other")
            if p["word_count"] is not None and p["word_count"] < THIN_WORDS:
                f.append("thin-content")
            if not p["lang"]:
                f.append("lang-missing")
        if p["noindex"]:
            f.append("noindex")
        if p["status"] == 200 and (p["response_ms"] or 0) > SLOW_MS:
            f.append("slow")
        if p["status"] == 200 and p["inlinks"] == 0 and not _same_page(p["url"], self.start):
            f.append("no-inlinks")
        return f

    def page_rows(self) -> list[dict[str, Any]]:
        return [{c: p.get(c) for c in PAGE_COLUMNS} for p in self.pages.values()] + \
               [{c: a.get(c) for c in PAGE_COLUMNS} | {"found_from": "asset"} for a in self.assets.values()]


def write_outputs(crawler: Crawler, summary: dict[str, Any], out_dir: str | None, out: str | None) -> None:
    broken = summary.pop("_broken")
    if out_dir:
        d = pathlib.Path(out_dir)
        omlib.emit(crawler.page_rows() or [{c: None for c in PAGE_COLUMNS}], str(d / "pages.csv"))
        omlib.emit(broken or [{"source": None, "target": None, "status": None, "error": None, "anchor_text": None}],
                   str(d / "links-broken.csv"))
        omlib.emit(summary, str(d / "summary.json"), "json")
    if out:
        omlib.emit(crawler.page_rows() if out.endswith(".csv") else summary, out)
    if not out_dir and not out:
        omlib.emit(summary)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="start URL (usually the home page)")
    ap.add_argument("--max-pages", type=int, default=200, help=f"pages to fetch (default 200, hard cap {HARD_CAP})")
    ap.add_argument("--max-depth", type=int, default=None, help="click depth limit from the start URL (default none)")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1.0; robots.txt Crawl-delay wins if larger)")
    ap.add_argument("--include-sitemap", action="store_true", help="also crawl sitemap URLs and report orphans")
    ap.add_argument("--sitemap", action="append", default=[], metavar="URL", help="use this sitemap (repeatable) instead of discovering; implies --include-sitemap")
    ap.add_argument("--check-assets", action="store_true", help="check status of linked images, PDFs, CSS, JS (HEAD requests)")
    ap.add_argument("--user-agent", default="default", choices=sorted(USER_AGENTS), help="who to crawl as (robots.txt rules follow it)")
    ap.add_argument("--timeout", type=float, default=20, help="seconds per request (default 20)")
    ap.add_argument("--allow-private", action="store_true", help="allow local or private addresses (your own dev site)")
    ap.add_argument("--out-dir", help="write pages.csv, links-broken.csv and summary.json here")
    ap.add_argument("--out", help="FILE.json: summary; FILE.csv: pages")
    args = ap.parse_args()
    if args.max_pages > HARD_CAP:
        print(f"--max-pages capped at {HARD_CAP}", file=sys.stderr)
    c = Crawler(args.url, max_pages=args.max_pages, delay=args.delay, max_depth=args.max_depth,
                include_sitemap=args.include_sitemap or bool(args.sitemap), sitemaps=args.sitemap,
                check_assets=args.check_assets, allow_private=args.allow_private, user_agent=args.user_agent,
                timeout=args.timeout)
    c.crawl()
    summary = c.finish()
    write_outputs(c, summary, args.out_dir, args.out)
    print(f"crawled {summary['pages_crawled']} pages; {summary['broken_internal_links']['count']} broken internal links"
          + (f"; partial: {c.stopped_reason}" if c.partial else ""), file=sys.stderr)
    return 130 if c.stopped_reason and c.stopped_reason.startswith("interrupted") else 0


if __name__ == "__main__":
    omlib.run(main)
