#!/usr/bin/env python3
"""Check one page's on-page SEO: fetch it, parse the raw HTML, and list issues with a fix each.

    python3 scripts/page_check.py https://example.com/services/plumbing
    python3 scripts/page_check.py https://example.com/ --user-agent googlebot-smartphone --out page.json

What it checks (raw HTML only; JavaScript is not run, so a JS-built page may look empty):
fetch status, redirect chain, X-Robots-Tag; title and meta description (presence, length);
H1 count and skipped heading levels; canonical (missing, several, points elsewhere, other
domain); meta robots and X-Robots-Tag noindex/nofollow; meta refresh; doctype, lang, viewport,
charset; hreflang (valid codes, self-reference, x-default); images (alt, width/height, lazy
first image); links (internal, external, nofollow, empty or generic anchor text); mixed
content on HTTPS pages; JSON-LD types and parse errors; word count; Open Graph basics;
URL shape; placeholder text.

Output (JSON on stdout, or --out FILE.json):
  {url, checked_at, user_agent, fetch: {status, final_url, redirects, elapsed_ms, x_robots_tag, ...},
   page: {title, title_len, meta_description, h1, canonical, links, images, schema_types, ...},
   checks: [{id, severity, message, fix}], counts: {critical, high, medium, low}, notes: [...]}

There is no invented score: `counts` is the number of checks per severity. Severities are
defaults from the skill's on-page checklist; judge whether each matters for this page (a
noindex on a thank-you page is intended). Length limits are display heuristics: Google
truncates by pixel width (about 600 px for titles), not characters.

Options: --user-agent default|browser|googlebot-smartphone, --allow-private (for local or
intranet sites you own), --timeout SECONDS, --out FILE. Exit 0 with a report (even for a 404
page), 2 if the page could not be fetched at all.
"""
from __future__ import annotations

import argparse
import re
import sys
import pathlib
import urllib.parse
from html.parser import HTMLParser
from typing import Any

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

USER_AGENTS = {
    "default": omlib.USER_AGENT,
    "browser": omlib.BROWSER_UA,
    "googlebot-smartphone": ("Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X Build/MMB29P) AppleWebKit/537.36 "
                             "(KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36 (compatible; Googlebot/2.1; "
                             "+http://www.google.com/bot.html) " + omlib.USER_AGENT),
}
SEVERITIES = ("critical", "high", "medium", "low")
TITLE_MIN, TITLE_MAX = 30, 60
DESC_MIN, DESC_MAX = 70, 160
THIN_WORDS = 200
GOOGLEBOT_HTML_LIMIT = 2 * 1024 * 1024
GENERIC_ANCHORS = {"click here", "here", "read more", "more", "learn more", "link", "this", "this page",
                   "continue", "details", "go"}
HREFLANG_RE = re.compile(r"^(x-default|[a-z]{2,3}(-[a-z]{4})?(-([a-z]{2}|\d{3}))?)$", re.I)
PLACEHOLDER_RE = re.compile(r"\blorem ipsum\b|\bTODO\b|\[(name|company|city|insert[^\]]*)\]", re.I)

class _ExtraParser(HTMLParser):
    """What omlib.parse_html doesn't collect: sub-resource URLs, title tags in <head>, doctype."""

    _SRC_TAGS = {"img", "script", "iframe", "source", "video", "audio", "embed", "track", "input"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.resources: list[tuple[str, str]] = []  # (tag, url)
        self.head_titles = 0
        self.doctype = False
        self._in_head = True
        self._svg = 0

    def handle_decl(self, decl: str) -> None:
        if decl.lower().startswith("doctype"):
            self.doctype = True

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "body":
            self._in_head = False
        elif tag == "svg":
            self._svg += 1
        elif tag == "title" and self._in_head and not self._svg:
            self.head_titles += 1
        if tag in self._SRC_TAGS and a.get("src"):
            self.resources.append((tag, a["src"]))
        if a.get("srcset"):
            for part in a["srcset"].split(","):
                if part.strip():
                    self.resources.append((tag, part.strip().split()[0]))
        if tag == "link" and a.get("href"):
            rel = a.get("rel", "").lower().split()
            if {"stylesheet", "icon", "preload", "modulepreload"} & set(rel):
                self.resources.append((tag, a["href"]))
        if tag == "object" and a.get("data"):
            self.resources.append((tag, a["data"]))

    def handle_endtag(self, tag: str) -> None:
        if tag == "head":
            self._in_head = False
        elif tag == "svg":
            self._svg = max(0, self._svg - 1)


def robots_flags(value: str | None, bot: str = "googlebot") -> set[str]:
    """Directives in a robots meta or X-Robots-Tag value that apply to Google (or to all bots)."""
    return omlib.robots_directives(value, bot)


def _check(checks: list[dict[str, str]], cid: str, severity: str, message: str, fix: str) -> None:
    checks.append({"id": cid, "severity": severity, "message": message, "fix": fix})


def _strip_slash(u: str) -> str:
    return u[:-1] if u.endswith("/") and urllib.parse.urlsplit(u).path != "/" else u


def analyze(html: str, url: str, headers: dict[str, str] | None = None) -> tuple[dict[str, Any], list[dict[str, str]], list[str]]:
    """Run the on-page checks on HTML served at `url`. Returns (page summary, checks, notes)."""
    headers = {k.lower(): v for k, v in (headers or {}).items()}
    d = omlib.parse_html(html, url)
    extra = _ExtraParser()
    try:
        extra.feed(html)
        extra.close()
    except Exception:  # lenient, like parse_html
        pass
    checks: list[dict[str, str]] = []
    notes: list[str] = []
    meta = d["meta"]
    https = url.lower().startswith("https://")

    # ---- title and description
    title = d["title"]
    if not title:
        _check(checks, "title-missing", "high", "The page has no <title>.",
               "Add a unique title: main topic near the start, then a reason to click or the brand.")
    else:
        n = len(title)
        if n > TITLE_MAX:
            _check(checks, "title-long", "medium", f"Title is {n} characters; it may be cut off in results "
                   f"(Google truncates by pixel width, about {TITLE_MAX} characters).",
                   "Put the main topic first so a cut-off title still makes sense, or shorten it.")
        elif n < TITLE_MIN:
            _check(checks, "title-short", "low", f"Title is only {n} characters.",
                   "Add the main benefit, place or brand if it helps searchers choose this result.")
    if extra.head_titles > 1:
        _check(checks, "title-multiple", "medium", f"{extra.head_titles} <title> tags in <head>.",
               "Keep one title tag; search engines may pick the wrong one.")
    desc = d["meta_description"]
    if desc is None or not desc.strip():
        _check(checks, "description-missing", "medium", "No meta description.",
               "Write a unique 1-2 sentence summary of this page's value; Google may still rewrite it.")
    else:
        n = len(desc.strip())
        if n > DESC_MAX:
            _check(checks, "description-long", "low", f"Meta description is {n} characters; it may be cut off "
                   f"(about {DESC_MAX} shows on desktop, less on mobile).", "Put the key point in the first 120 characters.")
        elif n < DESC_MIN:
            _check(checks, "description-short", "low", f"Meta description is only {n} characters.",
                   "Say what the page offers and why to click, in about 120-160 characters.")
        if title and desc.strip().lower().startswith(title.strip().lower()):
            _check(checks, "description-repeats-title", "low", "The description opens by repeating the title.",
                   "Use the description for new information: benefit, proof, next step.")

    # ---- headings
    h1 = [h["text"] for h in d["headings"] if h["level"] == 1]
    if not h1:
        _check(checks, "h1-missing", "medium", "No H1 heading.", "Add one H1 that states the page's main topic.")
    elif len(h1) > 1:
        _check(checks, "h1-multiple", "low", f"{len(h1)} H1 headings: {', '.join(repr(t[:40]) for t in h1[:3])}.",
               "Usually fine on its own; prefer one H1 for the main topic and H2s for sections.")
    prev, skips = 0, []
    for h in d["headings"]:
        if prev and h["level"] > prev + 1:
            skips.append(f"H{prev} → H{h['level']} ({h['text'][:40]!r})")
        prev = h["level"]
    if skips:
        _check(checks, "heading-skip", "low", "Heading levels skipped: " + "; ".join(skips[:5]) + ".",
               "Use the next level down (H2 under H1, H3 under H2). Ignore skips in nav, aside or footer.")

    # ---- canonical
    canon = [c for c in d["canonical"] if c]
    if not canon:
        _check(checks, "canonical-missing", "low", "No canonical link.",
               "Add <link rel=\"canonical\" href=\"<this page's preferred URL>\"> so duplicates point here.")
    elif len(set(canon)) > 1:
        _check(checks, "canonical-multiple", "high", f"{len(canon)} different canonical links: {', '.join(canon[:3])}.",
               "Keep exactly one; with conflicting canonicals Google ignores them all.")
    else:
        c = canon[0]
        if not omlib.same_site(c, url):
            _check(checks, "canonical-cross-domain", "high", f"Canonical points to another domain: {c}.",
                   "If unintended, point the canonical at this page's own URL; this page won't rank as it is.")
        elif _strip_slash(c) != _strip_slash(url) or urllib.parse.urlsplit(c).scheme != urllib.parse.urlsplit(url).scheme:
            _check(checks, "canonical-elsewhere", "high", f"Canonical points to a different URL: {c}.",
                   "Fine for a duplicate or variant; otherwise make it self-referencing.")
        og_url = meta.get("og:url")
        if og_url and (omlib.normalize_url(og_url, url) or og_url) != c:
            _check(checks, "og-url-mismatch", "low", f"og:url ({og_url}) differs from the canonical ({c}).",
                   "Use the canonical URL in og:url.")

    # ---- robots
    meta_flags = robots_flags(d["meta_robots"])
    header_flags = robots_flags(headers.get("x-robots-tag"))
    if "noindex" in meta_flags:
        _check(checks, "noindex-meta", "critical", "Meta robots says noindex: the page won't appear in search.",
               "If the page should rank, remove noindex. Intended for thank-you, login and filter pages.")
    if "noindex" in header_flags:
        _check(checks, "noindex-header", "critical", f"X-Robots-Tag header says noindex ({headers.get('x-robots-tag')}).",
               "If the page should rank, remove the header in the server or CDN config.")
    if "nofollow" in meta_flags | header_flags:
        _check(checks, "nofollow-page", "medium", "Robots directive nofollow: links on this page pass no signals.",
               "Remove nofollow unless you deliberately don't vouch for any link here.")
    if meta.get("refresh"):
        _check(checks, "meta-refresh", "medium", f"Meta refresh: {meta['refresh'][:80]}.",
               "Use a server-side 301 redirect instead of a meta refresh.")

    # ---- document
    if not extra.doctype:
        _check(checks, "doctype-missing", "low", "No <!doctype html>; browsers use quirks mode.", "Start the file with <!doctype html>.")
    if not d["lang"]:
        _check(checks, "lang-missing", "medium", "No lang attribute on <html>.",
               "Add <html lang=\"..\"> with the page's language (for example en-IN).")
    if not meta.get("viewport"):
        _check(checks, "viewport-missing", "medium", "No viewport meta tag; mobile browsers show a zoomed-out desktop page.",
               "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">.")
    if not meta.get("charset") and "charset=" not in headers.get("content-type", "").lower() \
            and "charset" not in meta.get("content-type", "").lower():
        _check(checks, "charset-missing", "low", "No character set declared.", "Add <meta charset=\"utf-8\"> first in <head>.")
    if PLACEHOLDER_RE.search(d["text"]) or (title and PLACEHOLDER_RE.search(title)):
        m = PLACEHOLDER_RE.search(d["text"]) or PLACEHOLDER_RE.search(title or "")
        _check(checks, "placeholder-text", "medium", f"Placeholder text on the page: {m.group(0)!r}.",
               "Replace template text before the page is indexed.")

    # ---- hreflang
    hl = d["hreflang"]
    if hl:
        bad = [h["hreflang"] for h in hl if not HREFLANG_RE.match(h["hreflang"])]
        if bad:
            _check(checks, "hreflang-invalid", "medium", f"Invalid hreflang codes: {', '.join(bad[:5])}.",
                   "Use ISO 639-1 language (+ optional ISO 3166-1 region), e.g. en-GB, or x-default.")
        targets = {_strip_slash(h["href"]) for h in hl}
        selves = {_strip_slash(url)} | {_strip_slash(c) for c in canon}
        if not targets & selves:
            _check(checks, "hreflang-no-self", "medium", "hreflang set doesn't include this page itself.",
                   "Add a self-referencing hreflang entry for this page's language (see seo-international).")
        if not any(h["hreflang"].lower() == "x-default" for h in hl):
            _check(checks, "hreflang-no-x-default", "low", "No x-default hreflang.",
                   "Add x-default pointing to the page for users whose language isn't listed.")
        notes.append("hreflang return links can't be confirmed from one page: each listed alternate must link "
                     "back to this URL. Check them with seo-international.")

    # ---- images
    imgs = d["images"]
    no_alt = [i.get("src") or "" for i in imgs if not i["has_alt"]]
    no_dims = [i.get("src") or "" for i in imgs if not (i.get("width") and i.get("height"))]
    if no_alt:
        _check(checks, "img-alt-missing", "medium", f"{len(no_alt)} of {len(imgs)} images have no alt attribute "
               f"(e.g. {', '.join(no_alt[:3])}).",
               "Describe content images in alt text; use alt=\"\" for purely decorative ones.")
    if no_dims:
        _check(checks, "img-dimensions-missing", "low", f"{len(no_dims)} images without width and height "
               f"(e.g. {', '.join(no_dims[:3])}).", "Set width and height (or CSS aspect-ratio) to avoid layout shift (CLS).")
    if imgs and (imgs[0].get("loading") or "").lower() == "lazy":
        _check(checks, "first-img-lazy", "high", f"The first image ({imgs[0].get('src')}) is lazy-loaded.",
               "If it's the hero or above the fold, remove loading=\"lazy\" (it delays LCP).")

    # ---- links
    links = [lk for lk in d["links"] if lk.get("url")]
    internal = [lk for lk in links if lk["internal"]]
    external = [lk for lk in links if not lk["internal"]]
    nofollow = [lk for lk in links if {"nofollow", "ugc", "sponsored"} & set(lk["rel"].split())]
    empty = [lk["url"] for lk in links if not lk["text"]]
    generic = [lk["text"] for lk in links if lk["text"].lower().strip(" .!→>") in GENERIC_ANCHORS]
    if empty:
        _check(checks, "link-text-missing", "medium", f"{len(empty)} links have no text (e.g. {', '.join(empty[:3])}).",
               "Give every link visible text, alt text on its image, or an aria-label.")
    if generic:
        _check(checks, "link-text-generic", "low", f"{len(generic)} generic anchors ({', '.join(sorted(set(generic))[:4])}).",
               "Say where the link goes, e.g. 'teeth whitening prices' instead of 'click here'.")
    if https:
        http_links = [lk["url"] for lk in internal if lk["url"].startswith("http://")]
        if http_links:
            _check(checks, "internal-http-links", "low", f"{len(http_links)} internal links use http:// "
                   f"(e.g. {http_links[0]}).", "Link to the https:// URLs directly to skip a redirect.")
        mixed = []
        for tag, src in extra.resources:
            full = omlib.normalize_url(src, url)
            if full and full.startswith("http://"):
                mixed.append(f"<{tag}> {full}")
        if mixed:
            _check(checks, "mixed-content", "high", f"{len(mixed)} resources load over http:// on an https page "
                   f"(e.g. {mixed[0]}).", "Serve them over https://; browsers block or warn on mixed content.")
    else:
        mixed = []
        if url.lower().startswith("http://"):
            _check(checks, "not-https", "high", "The page is served over http://.",
                   "Serve the site over HTTPS and 301-redirect http:// to it.")

    # ---- structured data, content, social, URL
    for e in d["jsonld_errors"]:
        _check(checks, "jsonld-invalid", "high", f"JSON-LD block doesn't parse: {e}.",
               "Fix the JSON syntax; then validate with the schema-markup skill.")
    if not d["schema_types"] and not d["jsonld_errors"]:
        notes.append("No JSON-LD structured data found (microdata/RDFa not checked). See schema-markup if relevant.")
    if d["word_count"] < THIN_WORDS:
        _check(checks, "thin-content", "low", f"Only {d['word_count']} words of visible text in the raw HTML.",
               "Compare with the page-type minimum in quality-gates.md; a JS-built page needs a rendered check.")
    og_missing = [k for k in ("og:title", "og:description", "og:image", "og:url") if not meta.get(k)]
    if og_missing:
        _check(checks, "open-graph-missing", "low", "Open Graph tags missing: " + ", ".join(og_missing) + ".",
               "Add them so shared links show a proper title, text and image.")
    path = urllib.parse.urlsplit(url).path
    url_issues = []
    if len(url) > 100:
        url_issues.append(f"{len(url)} characters")
    if re.search(r"[A-Z]", path):
        url_issues.append("uppercase letters")
    if "_" in path:
        url_issues.append("underscores")
    if "//" in path:
        url_issues.append("double slash")
    if urllib.parse.urlsplit(url).query:
        url_issues.append("query parameters")
    if url_issues:
        _check(checks, "url-format", "low", "URL has " + ", ".join(url_issues) + ".",
               "Prefer short, lowercase, hyphenated paths; don't change a ranking URL without a 301.")

    page = {
        "title": title, "title_len": len(title) if title else 0,
        "title_tags": extra.head_titles,
        "meta_description": desc, "meta_description_len": len(desc.strip()) if desc else 0,
        "h1": h1, "headings": {f"h{i}": sum(1 for h in d["headings"] if h["level"] == i) for i in range(1, 7)},
        "canonical": canon, "meta_robots": d["meta_robots"] or None,
        "x_robots_tag": headers.get("x-robots-tag"),
        "lang": d["lang"], "viewport": meta.get("viewport"),
        "hreflang": hl,
        "images": {"total": len(imgs), "missing_alt": len(no_alt), "missing_dimensions": len(no_dims),
                   "lazy": sum(1 for i in imgs if (i.get("loading") or "").lower() == "lazy")},
        "links": {"internal": len(internal), "internal_unique": len({lk["url"] for lk in internal}),
                  "external": len(external), "nofollow": len(nofollow), "empty_text": len(empty)},
        "schema_types": d["schema_types"], "jsonld_errors": d["jsonld_errors"],
        "word_count": d["word_count"],
        "open_graph": {k: v for k, v in meta.items() if k.startswith("og:")},
        "twitter_card": meta.get("twitter:card"),
        "mixed_content": mixed[:20],
    }
    return page, checks, notes


def counts(checks: list[dict[str, str]]) -> dict[str, int]:
    return {s: sum(1 for c in checks if c["severity"] == s) for s in SEVERITIES}


def check_page(url: str, *, user_agent: str = "default", allow_private: bool = False,
               timeout: float = 20) -> dict[str, Any]:
    """Fetch `url` and return the full report. Raises omlib.OMError if nothing could be fetched."""
    ua = USER_AGENTS.get(user_agent)
    if not ua:
        raise omlib.OMError(f"unknown --user-agent {user_agent!r}; use one of {', '.join(USER_AGENTS)}")
    r = omlib.fetch(url, user_agent=ua, allow_private=allow_private, timeout=timeout)
    if r.status is None:
        hint = " (add --allow-private only for a local site you own)" if r.error and "private" in r.error else ""
        raise omlib.OMError(f"could not fetch {url}: {r.error}{hint}")
    checks: list[dict[str, str]] = []
    notes: list[str] = []
    page: dict[str, Any] = {}
    if r.error:
        _check(checks, "fetch-error", "critical", f"Fetch problem: {r.error}.", "Fix the redirect or server error first.")
    if not (200 <= r.status < 300):
        _check(checks, "status", "critical", f"The page returns HTTP {r.status}.",
               "A page meant to rank must return 200. Fix it or 301-redirect it to the right page.")
    if len(r.chain) > 1:
        _check(checks, "redirect-chain", "medium", f"{len(r.chain)} redirect hops before the page.",
               "Link to and redirect straight to the final URL (one hop at most).")
    elif r.chain:
        _check(checks, "redirected", "low", f"{r.url} redirects ({r.chain[0]['status']}) to {r.final_url}.",
               "Use the final URL in links, sitemaps and canonicals.")
    if r.body and not r.is_html:
        _check(checks, "not-html", "high", f"Content type is {r.content_type or 'unknown'}, not HTML.",
               "Check the URL; on-page checks were skipped.")
    elif r.body:
        if len(r.body) > GOOGLEBOT_HTML_LIMIT or r.truncated:
            _check(checks, "html-size", "high", f"HTML is {len(r.body) // 1024} KB; Googlebot reads only the first 2 MB.",
                   "Move inline scripts, styles and data out of the HTML.")
        page, more, notes = analyze(r.text(), r.final_url, r.headers)
        checks += more
    order = {s: i for i, s in enumerate(SEVERITIES)}
    checks.sort(key=lambda c: order[c["severity"]])
    notes.append("Raw HTML only: JavaScript was not run. If the page builds its content with JavaScript, "
                 "compare with a rendered view in a browser.")
    return {"url": url, "checked_at": omlib.now_iso(), "user_agent": user_agent, "fetch": r.summary(),
            "page": page, "checks": checks, "counts": counts(checks), "notes": notes}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="the page to check")
    ap.add_argument("--user-agent", default="default", choices=sorted(USER_AGENTS),
                    help="who to fetch as (default: the OpenMarketer bot)")
    ap.add_argument("--allow-private", action="store_true", help="allow local or private addresses (your own dev site)")
    ap.add_argument("--timeout", type=float, default=20, help="seconds per request (default 20)")
    ap.add_argument("--out", help="write the JSON report to this file instead of stdout")
    args = ap.parse_args()
    report = check_page(args.url, user_agent=args.user_agent, allow_private=args.allow_private, timeout=args.timeout)
    omlib.emit(report, args.out, "json")
    c = report["counts"]
    print(f"{args.url}: {c['critical']} critical, {c['high']} high, {c['medium']} medium, {c['low']} low",
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    omlib.run(main)
