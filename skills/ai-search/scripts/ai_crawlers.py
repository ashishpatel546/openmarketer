#!/usr/bin/env python3
"""Check which AI crawlers a site's robots.txt lets in, token by token, plus /llms.txt.

For each AI user-agent token in the CRAWLERS table below (vendor, purpose group, doc URL and the
date it was last checked), reports whether robots.txt allows the homepage and any --path you give.
Groups follow the vendors' own docs and are never merged:
  training        content may be used to train models (GPTBot, ClaudeBot, CCBot, ...)
  search          builds an AI search index that cites pages (OAI-SearchBot, Claude-SearchBot, ...)
  user-triggered  fetches a page because a person asked (ChatGPT-User, Claude-User, ...); several
                  of these say robots.txt may not apply to them
  control         a robots.txt token with no crawler of its own (Google-Extended, Applebot-Extended)

robots.txt is read the RFC 9309 way: the most specific group naming the token wins (a named group
replaces `*` entirely), tokens match whole and case-insensitively, the longest matching rule wins
and Allow wins a tie. A robots.txt 4xx means allow-all; 5xx means disallow-all; 429 or a network
failure means "not tested". Non-standard user-agent lines (GPTBot/1.1, ClaudeBot*) and outdated
tokens (anthropic-ai, Claude-Web) are listed as notes; so are Content-Signal lines.

/llms.txt: status, size, type and first heading. Informational only: Google Search ignores it.

--probe-ua re-fetches the homepage once with a browser user agent and once with each crawler's
user-agent string, to spot a firewall or CDN that blocks a bot (403, 429, 503, a challenge page)
while robots.txt allows it. Spoofing a user agent does not reproduce IP or Web Bot Auth checks:
a "blocked" result is strong evidence, an "ok" result is not proof the real bot gets through.

Usage:
    python3 ai_crawlers.py https://example.com
    python3 ai_crawlers.py https://example.com --path /pricing --path /contact --probe-ua
    python3 ai_crawlers.py https://example.com --out ai-crawlers.json

Output: JSON (robots status, one row per token with allowed/blocked per path, llms.txt, probes,
notes) to stdout or --out; a short human summary on stderr. --out FILE.csv writes the token rows.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
import pathlib
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

CHECKED = "2026-12-22"
_OAI = "https://developers.openai.com/api/docs/bots"
_ANT = "https://support.claude.com/en/articles/8896518"
_PPLX = "https://docs.perplexity.ai/guides/bots"
_GOOG_EXT = "https://developers.google.com/crawling/docs/google-extended"
_GOOG_COMMON = "https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers"
_GOOG_USER = "https://developers.google.com/crawling/docs/crawlers-fetchers/google-user-triggered-fetchers"
_APPLE = "https://support.apple.com/en-us/119829"
_META = "https://developers.facebook.com/docs/sharing/webmasters/web-crawlers"
_AMZN = "https://developer.amazon.com/amazonbot"
_CC = "https://commoncrawl.org/ccbot"
_DDG = "https://duckduckgo.com/duckduckgo-help-pages/results/duckassistbot"
_MISTRAL = "https://docs.mistral.ai/robots"

# token, vendor, group, robots (what the vendor says about robots.txt), ua (for --probe-ua; None
# for control tokens), doc, purpose. Edit this table when vendors change their docs; keep CHECKED.
# UA strings are the vendors' published examples where they publish one (OpenAI, Perplexity, Amazon,
# Common Crawl, DuckDuckGo, Mistral, Meta). Anthropic and Google's user-triggered fetchers name only
# the token, so those strings are commonly observed forms; firewalls match on the token anyway.
CRAWLERS: list[dict] = [
    {"token": "GPTBot", "vendor": "OpenAI", "group": "training", "robots": "obeys", "doc": _OAI,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.4; +https://openai.com/gptbot",
     "purpose": "content that may train OpenAI foundation models; not ChatGPT search"},
    {"token": "OAI-SearchBot", "vendor": "OpenAI", "group": "search", "robots": "obeys", "doc": _OAI,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.4; +https://openai.com/searchbot",
     "purpose": "surfaces and cites sites in ChatGPT search"},
    {"token": "ChatGPT-User", "vendor": "OpenAI", "group": "user-triggered", "robots": "may not apply", "doc": _OAI,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot",
     "purpose": "fetches a page when a ChatGPT user or GPT action asks"},
    {"token": "ClaudeBot", "vendor": "Anthropic", "group": "training", "robots": "obeys (incl. Crawl-delay)",
     "doc": _ANT, "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; ClaudeBot/1.0; +claudebot@anthropic.com)",
     "purpose": "content that may train Anthropic models"},
    {"token": "Claude-SearchBot", "vendor": "Anthropic", "group": "search", "robots": "obeys", "doc": _ANT,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0; +https://www.anthropic.com)",
     "purpose": "indexes pages to improve Claude's search results"},
    {"token": "Claude-User", "vendor": "Anthropic", "group": "user-triggered", "robots": "obeys", "doc": _ANT,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-User/1.0; +https://www.anthropic.com)",
     "purpose": "fetches a page when a Claude user asks"},
    {"token": "PerplexityBot", "vendor": "Perplexity", "group": "search", "robots": "obeys", "doc": _PPLX,
     "ua": "Mozilla/5.0 (compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
     "purpose": "Perplexity search index and links; not model training"},
    {"token": "Perplexity-User", "vendor": "Perplexity", "group": "user-triggered", "robots": "generally ignores",
     "doc": _PPLX, "ua": "Mozilla/5.0 (compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)",
     "purpose": "fetches a page when a Perplexity user asks"},
    {"token": "Googlebot", "vendor": "Google", "group": "search", "robots": "obeys", "doc": _GOOG_COMMON,
     "ua": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
     "purpose": "Google Search, incl. AI Overviews and AI Mode (those also follow the Search Console "
                "'Search generative AI' control)"},
    {"token": "Google-Extended", "vendor": "Google", "group": "control", "robots": "obeys (control token)",
     "doc": _GOOG_EXT, "ua": None,
     "purpose": "whether Google-crawled content trains future foundation models and grounds Google products "
                "other than Search; no effect on Search inclusion, ranking or AI Overviews"},
    {"token": "Google-CloudVertexBot", "vendor": "Google", "group": "other", "robots": "obeys",
     "doc": _GOOG_COMMON, "ua": "Google-CloudVertexBot",
     "purpose": "crawls at the site owner's request to build Vertex AI agents; no effect on Search"},
    {"token": "Google-Agent", "vendor": "Google", "group": "user-triggered", "robots": "generally ignores",
     "doc": _GOOG_USER, "ua": "Google-Agent",
     "purpose": "agents on Google infrastructure browsing and acting for a user"},
    {"token": "Google-GeminiNotebook", "vendor": "Google", "group": "user-triggered", "robots": "generally ignores",
     "doc": _GOOG_USER, "ua": "Google-GeminiNotebook",
     "purpose": "URLs a user adds as sources in Gemini Notebook (formerly Google-NotebookLM)"},
    {"token": "Applebot", "vendor": "Apple", "group": "search", "robots": "obeys", "doc": _APPLE,
     "ua": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) "
           "Version/17.4 Safari/605.1.15 (Applebot/0.1; +http://www.apple.com/go/applebot)",
     "purpose": "Siri, Spotlight and Safari search; its data may also train Apple models unless Applebot-Extended is disallowed"},
    {"token": "Applebot-Extended", "vendor": "Apple", "group": "control", "robots": "obeys (control token)",
     "doc": _APPLE, "ua": None,
     "purpose": "whether Applebot's data trains Apple's generative models; not search"},
    {"token": "meta-externalagent", "vendor": "Meta", "group": "training", "robots": "obeys", "doc": _META,
     "ua": "meta-externalagent/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
     "purpose": "trains foundation AI models or improves products by indexing content"},
    {"token": "meta-webindexer", "vendor": "Meta", "group": "search", "robots": "obeys", "doc": _META,
     "ua": "meta-webindexer/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
     "purpose": "Meta AI search results, citations and links"},
    {"token": "meta-externalfetcher", "vendor": "Meta", "group": "user-triggered", "robots": "may bypass",
     "doc": _META, "ua": "meta-externalfetcher/1.1 (+https://developers.facebook.com/docs/sharing/webmasters/crawler)",
     "purpose": "fetches links a user asks Meta AI about"},
    {"token": "CCBot", "vendor": "Common Crawl", "group": "training", "robots": "obeys", "doc": _CC,
     "ua": "CCBot/2.0 (https://commoncrawl.org/faq/)",
     "purpose": "open web archive widely used as AI training data"},
    {"token": "Amazonbot", "vendor": "Amazon", "group": "training", "robots": "obeys", "doc": _AMZN,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amazonbot/0.1) Chrome/119.0.6045.214 Safari/537.36",
     "purpose": "improves Amazon products and may train Amazon AI models"},
    {"token": "Amzn-SearchBot", "vendor": "Amazon", "group": "search", "robots": "obeys", "doc": _AMZN,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amzn-SearchBot/0.1) Chrome/119.0.6045.214 Safari/537.36",
     "purpose": "Alexa and other Amazon search experiences; not training"},
    {"token": "Amzn-User", "vendor": "Amazon", "group": "user-triggered", "robots": "may not apply", "doc": _AMZN,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Amzn-User/0.1) Chrome/119.0.6045.214 Safari/537.36",
     "purpose": "live fetches to answer an Alexa user's question"},
    {"token": "DuckAssistBot", "vendor": "DuckDuckGo", "group": "search", "robots": "obeys", "doc": _DDG,
     "ua": "DuckAssistBot/1.2; (+http://duckduckgo.com/duckassistbot.html)",
     "purpose": "real-time fetches for DuckDuckGo's cited AI answers; not training"},
    {"token": "MistralAI-User", "vendor": "Mistral", "group": "user-triggered", "robots": "obeys", "doc": _MISTRAL,
     "ua": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; MistralAI-User/1.0; +https://docs.mistral.ai/robots)",
     "purpose": "fetches a page when a Mistral user asks; not training"},
    {"token": "Bytespider", "vendor": "ByteDance", "group": "training", "robots": "unverified", "doc": "",
     "ua": "Mozilla/5.0 (Linux; Android 5.0) AppleWebKit/537.36 (KHTML, like Gecko) Mobile Safari/537.36 "
           "(compatible; Bytespider; spider-feedback@bytedance.com)",
     "purpose": "ByteDance crawler (no official doc found; third parties report AI training use and "
                "uneven robots.txt compliance)"},
]
OUTDATED_TOKENS = {"anthropic-ai": "not in Anthropic's docs; use ClaudeBot",
                   "claude-web": "not in Anthropic's docs; use ClaudeBot / Claude-User",
                   "google-notebooklm": "renamed Google-GeminiNotebook"}
BLOCK_STATUSES = {401, 403, 406, 429, 451, 503}
CHALLENGE_RE = re.compile(rb"cf-chl|challenge-platform|captcha|attention required|access denied|"
                          rb"just a moment|px-captcha|perimeterx|datadome", re.I)


# --------------------------------------------------------------------------- robots.txt (RFC 9309)

RobotsTxt = omlib.RobotsTxt  # RFC 9309 rules (shared helper)


def robots_state(resp: omlib.Response) -> str:
    if resp.ok:
        return "found"
    if resp.status == 429 or resp.status is None:
        return "not_tested"
    if 400 <= resp.status < 500:
        return "missing_allow_all"
    if resp.status >= 500:
        return "server_error_disallow_all"
    return "not_tested"


# --------------------------------------------------------------------------- checks

def check_crawlers(base: str, robots_resp: omlib.Response, paths: list[str]) -> tuple[list[dict], dict]:
    state = robots_state(robots_resp)
    rt = RobotsTxt(robots_resp.text() if state == "found" else "")
    urls = [urllib.parse.urljoin(base, p) for p in ["/", *paths]]
    rows = []
    for c in CRAWLERS:
        row = {k: c[k] for k in ("token", "vendor", "group", "purpose")}
        row["vendor_says_robots"] = c["robots"]
        if state == "found":
            results = {u: rt.allowed(c["token"], u) for u in urls}
            row["rules_from"] = next(iter(results.values()))[1]
            row["named_in_robots"] = rt.named(c["token"])
            row["paths"] = {urllib.parse.urlsplit(u).path or "/": ("allowed" if ok else "blocked")
                            for u, (ok, _, _) in results.items()}
            row["matched_rules"] = {urllib.parse.urlsplit(u).path or "/": rule
                                    for u, (_, _, rule) in results.items() if rule}
        else:
            verdict = {"missing_allow_all": "allowed", "server_error_disallow_all": "blocked"}.get(state, "not_tested")
            row["rules_from"], row["named_in_robots"] = "(no robots.txt rules)", False
            row["paths"] = {urllib.parse.urlsplit(u).path or "/": verdict for u in urls}
            row["matched_rules"] = {}
        vals = set(row["paths"].values())
        row["homepage"] = row["paths"]["/"]
        row["summary"] = vals.pop() if len(vals) == 1 else "partly blocked"
        row["doc"], row["last_checked"] = c["doc"], CHECKED
        rows.append(row)
    notes = []
    ours = {c["token"].lower() for c in CRAWLERS}
    for v in rt.nonstandard:
        bare = re.match(r"[A-Za-z_-]*", v).group(0)
        if bare.lower() in ours:
            notes.append(f"non-standard user-agent line {v!r}: RFC 9309 tokens are letters, _ and -; "
                         f"write {bare!r} (Google ignores the extra text, stricter crawlers may not)")
    for a, *_ in rt.groups:
        for tok in a:
            if tok in OUTDATED_TOKENS:
                notes.append(f"robots.txt names {tok!r}: {OUTDATED_TOKENS[tok]}")
    if rt.content_signals:
        named_groups = [a for a, *_ in rt.groups if "*" not in a]
        only_star = all(cs["groups"] == ["*"] for cs in rt.content_signals)
        if named_groups and only_star:
            notes.append("Content-Signal is only in the * group, but named groups exist: bots with a named group "
                         "don't read it; repeat the line in each named group")
    meta = {"robots_url": robots_resp.url, "robots_status": robots_resp.status, "robots_state": state,
            "robots_error": robots_resp.error, "content_signal": rt.content_signals, "notes": notes,
            "sitemaps": [ln.split(":", 1)[1].strip() for ln in (robots_resp.text() if state == "found" else "").splitlines()
                         if ln.lower().startswith("sitemap:")]}
    return rows, meta


def check_llms(url: str, allow_private: bool = False) -> dict:
    """Presence of llms.txt: status, size, type, first heading, and a soft-404 hint."""
    r = omlib.fetch(url, allow_private=allow_private, max_bytes=2_000_000)
    out = {"url": url, "status": r.status, "error": r.error, "bytes": len(r.body), "content_type": r.content_type,
           "present": False, "first_heading": None, "links": 0, "problem": None,
           "note": "informational only: Google Search ignores llms.txt; no major AI search provider confirms using it"}
    if not r.ok:
        return out
    text = r.text()
    if r.is_html or text.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
        out["problem"] = "served as HTML (soft 404 or challenge page?), not plain text or Markdown"
        return out
    out["present"] = True
    for line in text.splitlines():
        if line.startswith("# "):
            out["first_heading"] = line[2:].strip()
            break
    out["links"] = len(re.findall(r"\]\((https?://[^)\s]+)\)", text))
    if not out["first_heading"]:
        out["problem"] = "no H1 ('# Name') line; llmstxt.org makes it the one required part"
    return out


def probe(base: str, allow_private: bool, delay: float, sleep=time.sleep) -> dict:
    """Fetch the homepage as a browser, then as each crawler UA, and compare."""
    ref = omlib.fetch(base, user_agent=omlib.BROWSER_UA, allow_private=allow_private)
    out = {"browser": {"status": ref.status, "bytes": len(ref.body), "error": ref.error},
           "note": "user-agent spoofing can't reproduce IP or Web Bot Auth verification; 'ok' is not proof",
           "bots": []}
    for c in CRAWLERS:
        if not c["ua"]:
            continue
        sleep(delay)
        r = omlib.fetch(base, user_agent=c["ua"], allow_private=allow_private)
        challenge = bool(CHALLENGE_RE.search(r.body[:20000])) and not CHALLENGE_RE.search(ref.body[:20000])
        if r.error:
            verdict = "error"
        elif r.status in BLOCK_STATUSES and ref.ok:
            verdict = "blocked"
        elif challenge:
            verdict = "challenge"
        elif r.ok and ref.ok and len(ref.body) > 2000 and len(r.body) < 0.3 * len(ref.body):
            verdict = "different (much smaller page)"
        elif r.ok:
            verdict = "ok"
        else:
            verdict = f"HTTP {r.status}"
        out["bots"].append({"token": c["token"], "group": c["group"], "status": r.status, "bytes": len(r.body),
                            "verdict": verdict, "error": r.error})
    return out


def summarise(site: str, rows: list[dict], meta: dict, llms: dict, probes: dict | None) -> str:
    lines = [f"{site}: robots.txt {meta['robots_state'].replace('_', ' ')} (HTTP {meta['robots_status']})"]
    for g in ("search", "user-triggered", "training", "control", "other"):
        items = [f"{r['token']} {r['summary']}" for r in rows if r["group"] == g]
        if items:
            lines.append(f"  {g}: " + ", ".join(items))
    lines += [f"  note: {n}" for n in meta["notes"]]
    lines.append(f"  llms.txt: {'present' if llms['present'] else 'not present'} (HTTP {llms['status']})"
                 + (f", '{llms['first_heading']}'" if llms["first_heading"] else "")
                 + (f"; {llms['problem']}" if llms["problem"] else "") + " [informational]")
    if probes:
        bad = [f"{b['token']} {b['verdict']}" for b in probes["bots"] if b["verdict"] != "ok"]
        lines.append(f"  UA probe (browser HTTP {probes['browser']['status']}): "
                     + (", ".join(bad) if bad else "no bot UA blocked"))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site", help="site URL, e.g. https://example.com")
    ap.add_argument("--path", action="append", default=[], help="extra path to check (repeatable), e.g. /pricing")
    ap.add_argument("--probe-ua", action="store_true", help="re-fetch the homepage with each crawler's UA string")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between probe requests (default 1)")
    ap.add_argument("--allow-private", action="store_true", help="allow local or private addresses (testing)")
    ap.add_argument("--out", help="write JSON (or the token rows as CSV if FILE ends in .csv)")
    args = ap.parse_args(argv)

    base = omlib.normalize_url(args.site if "://" in args.site else "https://" + args.site)
    if not base:
        raise omlib.OMError(f"not a site URL: {args.site}")
    p = urllib.parse.urlsplit(base)
    root = f"{p.scheme}://{p.netloc}/"
    paths = [x if x.startswith("/") else "/" + x for x in args.path]
    robots = omlib.Robots(root, allow_private=args.allow_private)
    if robots.response.error and "private" in robots.response.error:
        raise omlib.OMError(robots.response.error + " (use --allow-private for a local test site)")
    rows, meta = check_crawlers(root, robots.response, paths)
    llms = check_llms(root + "llms.txt", args.allow_private)
    probes = probe(root, args.allow_private, args.delay) if args.probe_ua else None
    print(summarise(root, rows, meta, llms, probes), file=sys.stderr)
    if args.out and args.out.endswith(".csv"):
        omlib.emit([{**r, "paths": r["paths"], "matched_rules": r["matched_rules"]} for r in rows], args.out, "csv")
    else:
        omlib.emit({"site": root, "checked": omlib.now_iso(), "crawler_table_checked": CHECKED, **meta,
                    "crawlers": rows, "llms_txt": llms, "ua_probe": probes}, args.out, "json")
    return 0


if __name__ == "__main__":
    omlib.run(main)
