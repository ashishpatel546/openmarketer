#!/usr/bin/env python3
"""Build UTM-tagged links and check existing ones against the taxonomy and GA4's channel rules.

build: tag one URL, or every row of a CSV, following references/utm-taxonomy.md: values
lowercased, spaces and underscores turned into hyphens, existing query parameters and
#fragments kept, platform macros ({keyword}, {{campaign.name}}, __CAMPAIGN_NAME__) left as
they are. Each link gets the GA4 default channel it would land in, plus warnings (medium
outside the allowed list, personal data, missing campaign).

  utm.py build --url https://example.com/offer --source facebook --medium paid-social \\
      --campaign "Diwali Sale 2026" --content video-feed
  utm.py build --csv plan.csv --out runs/<run>/links.csv

  Input CSV columns: base_url (or url), source, medium, campaign, content, term; optional
  channel and any others (kept). utm_source ... utm_term headers work too.
  links.csv columns: channel, base_url, utm_source, utm_medium, utm_campaign, utm_content,
  utm_term, url, ga4_channel, warnings (then any extra input columns).

check: read URLs (arguments, or --file with a CSV url/link column or one URL per line) and
flag missing source/medium/campaign, uppercase, spaces, underscores, mediums outside the
allowed list, duplicate or conflicting parameters, UTMs in the #fragment, personal data,
tagged organic search, UTMs on internal links (--site), and the same source spelt
differently across the list (fb / facebook / Facebook). Each URL gets its GA4 channel.

  utm.py check "https://example.com/?utm_source=FB&utm_medium=Paid Social" --site example.com
  utm.py check --file links.csv --out reports/utm-check.csv

Options for both: --allowed-mediums cpc,paid-social,... (default: the taxonomy's list).
Output: JSON on stdout, or --out FILE (.csv or .json). check exits 0 even when it finds
problems; the summary counts them.

GA4 channel: GA4's default channel group rules for manually tagged traffic, with a short
list of well-known search, social, video and shopping sources (Google's full lists are
longer). Treat the result as "very likely", and confirm in GA4 (Admin, Channel groups).
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import pathlib
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

UTM_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"]
LINK_COLUMNS = ["channel", "base_url", "utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term",
                "url", "ga4_channel", "warnings"]
# references/utm-taxonomy.md, "utm_medium (matches GA4's default channel rules)"
ALLOWED_MEDIUMS = ["cpc", "paid-social", "social", "email", "referral", "display", "video", "affiliate",
                   "sms", "audio"]
MACRO = re.compile(r"\{\{?[^{}]+\}?\}|__[A-Z_]+__")
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[a-z]{2,}", re.I)
PHONE = re.compile(r"(?:\+?\d[\s-]?){9,}")

# ---------------------------------------------------------------------------- GA4 channel rules
# GA4 default channel group, manual-traffic rules in the order Google lists them:
# https://support.google.com/analytics/answer/9756891 (last checked 2026-12-22).
# Google matches sources against its own downloadable site lists; the sets below are a
# short subset of well-known entries, so unusual sources may land differently in GA4.
PAID_MEDIUM = re.compile(r"^(.*cp.*|ppc|retargeting|paid.*)$")
SHOP_CAMPAIGN = re.compile(r"^(.*(([^a-df-z]|^)shop|shopping).*)$")
SEARCH_SITES = {"google", "bing", "yahoo", "baidu", "duckduckgo", "yandex", "ecosia", "naver", "seznam",
                "sogou", "so.com", "ask", "aol", "brave", "qwant", "startpage", "daum", "google.com",
                "bing.com", "yahoo.com", "baidu.com", "duckduckgo.com", "yandex.ru", "yandex.com",
                "ecosia.org", "naver.com", "seznam.cz", "search.yahoo.com", "search.brave.com"}
SOCIAL_SITES = {"facebook", "facebook.com", "m.facebook.com", "l.facebook.com", "lm.facebook.com", "fb",
                "instagram", "instagram.com", "l.instagram.com", "ig", "linkedin", "linkedin.com", "lnkd.in",
                "twitter", "twitter.com", "t.co", "x", "x.com", "pinterest", "pinterest.com", "reddit",
                "reddit.com", "tiktok", "tiktok.com", "snapchat", "snapchat.com", "quora", "quora.com",
                "whatsapp", "whatsapp.com", "web.whatsapp.com", "threads", "threads.net", "tumblr",
                "vk", "vk.com", "weibo", "weibo.com", "line", "kakao", "telegram", "t.me", "discord",
                "sharechat", "moj", "meta"}
VIDEO_SITES = {"youtube", "youtube.com", "m.youtube.com", "youtu.be", "vimeo", "vimeo.com", "dailymotion",
               "dailymotion.com", "twitch", "twitch.tv", "wistia", "bilibili", "iqiyi", "youku"}
SHOPPING_SITES = {"amazon", "amazon.com", "ebay", "ebay.com", "etsy", "etsy.com", "shopify", "shopify.com",
                  "walmart", "walmart.com", "mercadolibre", "mercadolivre", "alibaba", "aliexpress",
                  "flipkart", "igshopping", "shopping.google.com"}
AI_SITES = {"chatgpt.com", "chat.openai.com", "perplexity", "perplexity.ai", "gemini.google.com",
            "copilot.microsoft.com", "claude.ai", "chatgpt"}
DISPLAY_MEDIUMS = {"display", "banner", "expandable", "interstitial", "cpm"}
SOCIAL_MEDIUMS = {"social", "social-network", "social-media", "sm", "social network", "social media"}
EMAIL_VALUES = {"email", "e-mail", "e_mail", "e mail"}
REFERRAL_MEDIUMS = {"referral", "app", "link"}

# spellings of one platform that split reports (taxonomy: "one name per thing")
SOURCE_ALIASES = {"fb": "facebook", "facebook.com": "facebook", "m.facebook.com": "facebook", "meta": "facebook",
                  "ig": "instagram", "insta": "instagram", "instagram.com": "instagram", "li": "linkedin",
                  "linkedin.com": "linkedin", "lnkd.in": "linkedin", "yt": "youtube", "youtube.com": "youtube",
                  "tw": "x", "twitter": "x", "twitter.com": "x", "x.com": "x", "wa": "whatsapp",
                  "whatsapp.com": "whatsapp", "google.com": "google", "adwords": "google", "bing.com": "bing",
                  "microsoft": "bing", "tiktok.com": "tiktok", "tt": "tiktok"}


def _host(source: str) -> str:
    s = source.strip().lower()
    return s[4:] if s.startswith("www.") else s


def ga4_channel(source: str = "", medium: str = "", campaign: str = "") -> str:
    """The GA4 default channel group a source/medium/campaign would most likely land in."""
    s, m, c = _host(source or ""), (medium or "").strip().lower(), (campaign or "").strip().lower()
    paid = bool(PAID_MEDIUM.match(m))
    shop = s in SHOPPING_SITES or bool(SHOP_CAMPAIGN.match(c))
    if s == "(direct)" and m in ("(not set)", "(none)", ""):
        return "Direct"
    if "cross-network" in c:
        return "Cross-network"
    if shop and paid:
        return "Paid Shopping"
    if s in SEARCH_SITES and paid:
        return "Paid Search"
    if s in SOCIAL_SITES and paid:
        return "Paid Social"
    if s in VIDEO_SITES and paid:
        return "Paid Video"
    if m in DISPLAY_MEDIUMS:
        return "Display"
    if paid:
        return "Paid Other"
    if shop:
        return "Organic Shopping"
    if s in SOCIAL_SITES or m in SOCIAL_MEDIUMS:
        return "Organic Social"
    if s in VIDEO_SITES or "video" in m:
        return "Organic Video"
    if s in SEARCH_SITES or m == "organic":
        return "Organic Search"
    if m == "ai-assistant" or s in AI_SITES:
        return "AI Assistant"
    if m in REFERRAL_MEDIUMS:
        return "Referral"
    if s in EMAIL_VALUES or m in EMAIL_VALUES:
        return "Email"
    if m == "affiliate":
        return "Affiliates"
    if m == "audio":
        return "Audio"
    if s == "sms" or m == "sms":
        return "SMS"
    if m.endswith("push") or "mobile" in m or "notification" in m or s == "firebase":
        return "Mobile Push Notifications"
    return "Unassigned"


# ---------------------------------------------------------------------------- build

def normalize_value(value: str) -> str:
    """Lowercase, hyphens between words; platform macros are kept exactly."""
    value = (value or "").strip()
    if not value:
        return ""
    parts, last = [], 0
    for m in MACRO.finditer(value):
        parts.append(_norm_text(value[last:m.start()]))
        parts.append(m.group(0))
        last = m.end()
    parts.append(_norm_text(value[last:]))
    out = "".join(parts)
    return re.sub(r"-{2,}", "-", out).strip("-")


def _norm_text(t: str) -> str:
    t = t.lower()
    t = re.sub(r"[\s_+]+", "-", t)
    t = re.sub(r"[&?#=%/\\'\"<>|,;:!*()\[\]]+", "-", t)
    return re.sub(r"-{2,}", "-", t)


def _quote(v: str) -> str:
    return urllib.parse.quote(v, safe="{}._-~")


def tag_url(base_url: str, params: dict[str, str]) -> tuple[str, list[str]]:
    """Add utm params to base_url, keeping other query parameters and the fragment."""
    warnings = []
    p = urllib.parse.urlsplit(base_url.strip())
    if p.scheme.lower() not in ("http", "https") or not p.netloc:
        raise omlib.OMError(f"not an http(s) URL: {base_url!r}")
    kept = []
    for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True):
        if k.lower() in params and params[k.lower()]:
            warnings.append(f"replaced existing {k}={v}")
            continue
        kept.append((k, v))
    query = "&".join(f"{_quote(k)}={_quote(v)}" for k, v in kept)
    new = "&".join(f"{k}={_quote(v)}" for k, v in params.items() if v)
    query = "&".join(x for x in (query, new) if x)
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path or "/", query, p.fragment)), warnings


def value_warnings(params: dict[str, str], allowed: list[str]) -> list[str]:
    w = []
    for k, v in params.items():
        if v and (EMAIL.search(v) or PHONE.search(v)):
            w.append(f"{k} looks like personal data (email or phone); remove it")
    m = params.get("utm_medium", "")
    if m and not MACRO.search(m) and m not in allowed:
        w.append(f"medium '{m}' is not in the allowed list ({', '.join(allowed)})")
    if m == "organic":
        w.append("do not tag organic search; GA4 classifies it")
    return w


def build_row(row: dict[str, str], allowed: list[str]) -> dict[str, str]:
    def pick(*names):
        for n in names:
            if row.get(n, "").strip():
                return row[n].strip()
        return ""
    base = pick("base_url", "url", "link", "landing_page")
    params = {
        "utm_source": normalize_value(pick("source", "utm_source")),
        "utm_medium": normalize_value(pick("medium", "utm_medium")),
        "utm_campaign": normalize_value(pick("campaign", "utm_campaign")),
        "utm_content": normalize_value(pick("content", "utm_content")),
        "utm_term": normalize_value(pick("term", "utm_term")),
    }
    warnings = []
    missing = [k for k in ("utm_source", "utm_medium", "utm_campaign") if not params[k]]
    if not base:
        missing.insert(0, "base_url")
    url = ""
    if missing:
        warnings.append("missing " + ", ".join(missing))
    else:
        try:
            url, w = tag_url(base, params)
            warnings += w
        except omlib.OMError as e:
            warnings.append(str(e))
    warnings += value_warnings(params, allowed)
    out = {"channel": pick("channel"), "base_url": base, **params, "url": url,
           "ga4_channel": ga4_channel(params["utm_source"], params["utm_medium"], params["utm_campaign"])
           if params["utm_source"] or params["utm_medium"] else "",
           "warnings": "; ".join(warnings)}
    for k, v in row.items():
        if k and k not in out and k not in {"base_url", "url", "link", "landing_page", "source", "medium",
                                            "campaign", "content", "term", *UTM_KEYS}:
            out[k] = v
    return out


# ---------------------------------------------------------------------------- check

def check_url(url: str, allowed: list[str], site: str | None) -> dict:
    url = url.strip()
    issues: list[str] = []
    p = urllib.parse.urlsplit(url)
    pairs = urllib.parse.parse_qsl(p.query, keep_blank_values=True)
    utm: dict[str, str] = {}
    for k, v in pairs:
        kl = k.lower()
        if kl.startswith("utm_"):
            if k != kl:
                issues.append(f"parameter name {k} is not lowercase (GA4 ignores it)")
            if kl in utm:
                issues.append(f"{kl} appears more than once" + (" with different values" if utm[kl] != v else ""))
            utm.setdefault(kl, v)
    if "utm_" in p.fragment:
        issues.append("UTM parameters after # are ignored by GA4 by default; put them before the #")
    tagged = bool(utm)
    if tagged:
        for k in ("utm_source", "utm_medium", "utm_campaign"):
            if not utm.get(k):
                issues.append(f"missing {k}")
        for k, v in utm.items():
            if MACRO.search(v):
                continue
            if v != v.lower():
                issues.append(f"{k}='{v}' has uppercase (GA4 is case-sensitive)")
            if " " in v:  # parse_qsl turns + and %20 into spaces
                issues.append(f"{k}='{v}' has spaces; use hyphens")
            if "_" in v and "-" in v:
                issues.append(f"{k}='{v}' mixes underscores and hyphens")
        issues += value_warnings({k: v.lower() for k, v in utm.items()}, allowed)
    if site and tagged and p.hostname and omlib.site_key(url) == omlib.site_key(
            site if "://" in site else "https://" + site):
        issues.append("UTM on an internal link: it restarts the session and steals credit; remove it")
    if p.scheme not in ("http", "https"):
        issues.append("not an http(s) URL")
    return {"url": url, "utm_source": utm.get("utm_source", ""), "utm_medium": utm.get("utm_medium", ""),
            "utm_campaign": utm.get("utm_campaign", ""), "utm_content": utm.get("utm_content", ""),
            "utm_term": utm.get("utm_term", ""), "tagged": tagged,
            "ga4_channel": ga4_channel(utm.get("utm_source", ""), utm.get("utm_medium", ""),
                                       utm.get("utm_campaign", "")) if tagged else "",
            "issues": "; ".join(issues)}


def inconsistencies(results: list[dict]) -> list[str]:
    out = []
    for key in ("utm_source", "utm_medium"):
        groups: dict[str, set[str]] = {}
        for r in results:
            v = r.get(key, "")
            if not v:
                continue
            canon = v.strip().lower().replace("_", "-").replace(" ", "-")
            if key == "utm_source":
                canon = SOURCE_ALIASES.get(canon, canon)
            groups.setdefault(canon, set()).add(v)
        for canon, spellings in sorted(groups.items()):
            if len(spellings) > 1:
                out.append(f"{key} '{canon}' is written {len(spellings)} ways: {', '.join(sorted(spellings))}")
    return out


# ---------------------------------------------------------------------------- input

def read_csv(path: str) -> list[dict[str, str]]:
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8-sig")
    except OSError as e:
        raise omlib.OMError(f"cannot read {path}: {e.strerror}")
    rows = list(csv.DictReader(io.StringIO(text)))
    return [{(k or "").strip().lower(): (v or "") for k, v in r.items()} for r in rows]


def read_url_list(path: str) -> list[str]:
    try:
        text = pathlib.Path(path).read_text(encoding="utf-8-sig")
    except OSError as e:
        raise omlib.OMError(f"cannot read {path}: {e.strerror}")
    first = text.splitlines()[0] if text.strip() else ""
    if "," in first and not first.lower().startswith("http"):
        rows = list(csv.DictReader(io.StringIO(text)))
        if not rows:
            return []
        cols = {c.strip().lower(): c for c in rows[0].keys() if c}
        col = next((cols[c] for c in ("url", "link", "final_url", "final url", "landing_page", "landing page")
                    if c in cols), None)
        if not col:
            raise omlib.OMError(f"{path}: no url or link column (have {', '.join(cols)})")
        return [r[col] for r in rows if (r.get(col) or "").strip()]
    return [ln.strip() for ln in text.splitlines() if ln.strip() and not ln.startswith("#")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="tag URLs with UTM parameters")
    b.add_argument("--url", help="base URL (existing query and #fragment are kept)")
    b.add_argument("--source")
    b.add_argument("--medium")
    b.add_argument("--campaign")
    b.add_argument("--content")
    b.add_argument("--term")
    b.add_argument("--channel", default="", help="label for the row, e.g. 'Instagram bio'")
    b.add_argument("--csv", help="CSV with base_url, source, medium, campaign, content, term[, channel]")
    c = sub.add_parser("check", help="audit tagged URLs")
    c.add_argument("urls", nargs="*")
    c.add_argument("--file", help="CSV with a url/link column, or a text file with one URL per line")
    c.add_argument("--site", help="the client's own domain: UTMs on links to it are flagged as internal")
    for p in (b, c):
        p.add_argument("--allowed-mediums", help="comma-separated mediums from the client's taxonomy")
        p.add_argument("--out", help="write .csv or .json instead of printing JSON")
    a = ap.parse_args(argv)
    allowed = [m.strip().lower() for m in a.allowed_mediums.split(",")] if a.allowed_mediums else ALLOWED_MEDIUMS

    if a.cmd == "build":
        if a.csv:
            rows = [build_row(r, allowed) for r in read_csv(a.csv)]
            if not rows:
                raise omlib.OMError(f"{a.csv} has no rows")
            bad = sum(1 for r in rows if not r["url"])
            print(f"{len(rows)} links, {bad} not built, {sum(1 for r in rows if r['warnings'])} with warnings",
                  file=sys.stderr)
            omlib.emit(rows, a.out)
            return 0
        if not a.url:
            raise omlib.OMError("give --url with --source, --medium and --campaign, or --csv FILE")
        row = build_row({"base_url": a.url, "source": a.source or "", "medium": a.medium or "",
                         "campaign": a.campaign or "", "content": a.content or "", "term": a.term or "",
                         "channel": a.channel}, allowed)
        if not row["url"]:
            raise omlib.OMError(row["warnings"])
        omlib.emit([row] if a.out and a.out.endswith(".csv") else row, a.out)
        return 0

    urls = list(a.urls)
    if a.file:
        urls += read_url_list(a.file)
    if not urls:
        raise omlib.OMError("give URLs as arguments or --file FILE")
    results = [check_url(u, allowed, a.site) for u in urls]
    notes = inconsistencies(results)
    if a.out and a.out.endswith(".csv"):
        omlib.emit(results, a.out)
        if notes:
            print("\n".join(notes), file=sys.stderr)
        return 0
    summary = {"urls": len(results), "tagged": sum(1 for r in results if r["tagged"]),
               "with_issues": sum(1 for r in results if r["issues"]), "inconsistent_values": notes,
               "by_channel": {}, "results": results}
    for r in results:
        if r["ga4_channel"]:
            summary["by_channel"][r["ga4_channel"]] = summary["by_channel"].get(r["ga4_channel"], 0) + 1
    omlib.emit(summary, a.out)
    return 0


if __name__ == "__main__":
    omlib.run(main)
