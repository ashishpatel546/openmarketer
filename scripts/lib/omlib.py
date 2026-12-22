"""Shared helpers for OpenMarketer skill scripts (Python 3.9+, standard library only).

The source lives in scripts/lib/omlib.py. scripts/build.py copies it into the
scripts/ folder of every skill that has Python scripts, so each skill works on
its own after `npx skills add` or a plain copy. Edit the source, then run
`python3 scripts/build.py`; never edit a copied omlib.py.

What is here:
  fetch()            HTTP GET with redirect chain, size cap, timing and a safety check
  parse_html()       title, meta, canonical, hreflang, headings, links, images,
                     JSON-LD, language and visible text from an HTML page
  Robots             robots.txt for a site (RFC 9309 matching, fetch state, crawl-delay)
  RobotsTxt          the RFC 9309 rule engine on its own, for robots.txt text you already have
  robots_directives  directives in a meta robots or X-Robots-Tag value that apply to one bot
  read_table         rows of a CSV/TSV export in any common encoding and delimiter
  find_workspace()   the .openmarketer/ folder and the active client's folder
  google_token()     an OAuth access token for Google APIs, without storing secrets
  api_json()         JSON request to an API with readable errors
  emit()             print or save results as JSON or CSV
"""
from __future__ import annotations

import csv
import datetime as _dt
import io
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Iterable

VERSION = "0.1.0"
USER_AGENT = f"OpenMarketer/{VERSION} (+https://github.com/ashishpatel546/openmarketer)"
BROWSER_UA = ("Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/131.0 Mobile Safari/537.36 " + USER_AGENT)
MAX_BYTES = 5_000_000
MAX_REDIRECTS = 10


class OMError(Exception):
    """An error to show the user in one line (bad input, network, auth). `status` is the HTTP status, if any."""

    def __init__(self, msg: str = "", status: int | None = None) -> None:
        super().__init__(msg)
        self.status = status


# --------------------------------------------------------------------------- URLs

def normalize_url(url: str, base: str | None = None) -> str | None:
    """Absolute http(s) URL without fragment, with lowercase scheme and host and no default port."""
    if base:
        url = urllib.parse.urljoin(base, url.strip())
    p = urllib.parse.urlsplit(url.strip())
    if p.scheme.lower() not in ("http", "https") or not p.hostname:
        return None
    host = p.hostname.lower()
    port = p.port
    netloc = host if port is None or (p.scheme == "http" and port == 80) or (p.scheme == "https" and port == 443) \
        else f"{host}:{port}"
    path = p.path or "/"
    return urllib.parse.urlunsplit((p.scheme.lower(), netloc, path, p.query, ""))


def site_key(url: str) -> str:
    """Host without a leading www., for same-site checks."""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def same_site(a: str, b: str) -> bool:
    return site_key(a) == site_key(b)


def slugify(text: str, max_len: int = 60) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s[:max_len].rstrip("-")) or "page"


def _is_private_host(host: str) -> bool:
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        return False  # let the request fail with a normal DNS error
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return True
    return False


# --------------------------------------------------------------------------- fetch

@dataclass
class Response:
    url: str
    final_url: str
    status: int | None
    headers: dict[str, str] = field(default_factory=dict)
    body: bytes = b""
    chain: list[dict[str, Any]] = field(default_factory=list)
    elapsed_ms: int = 0
    error: str | None = None
    truncated: bool = False

    @property
    def ok(self) -> bool:
        return self.error is None and self.status is not None and 200 <= self.status < 300

    @property
    def content_type(self) -> str:
        return self.headers.get("content-type", "").split(";")[0].strip().lower()

    @property
    def is_html(self) -> bool:
        return self.content_type in ("text/html", "application/xhtml+xml") or \
            (not self.content_type and self.body.lstrip()[:15].lower().startswith((b"<!doctype", b"<html")))

    def text(self) -> str:
        m = re.search(r"charset=([\w-]+)", self.headers.get("content-type", ""), re.I)
        enc = m.group(1) if m else None
        if not enc:
            m2 = re.search(rb"<meta[^>]+charset=[\"']?([\w-]+)", self.body[:4096], re.I)
            enc = m2.group(1).decode("ascii", "ignore") if m2 else "utf-8"
        try:
            return self.body.decode(enc, errors="replace")
        except LookupError:
            return self.body.decode("utf-8", errors="replace")

    def summary(self) -> dict[str, Any]:
        return {"url": self.url, "final_url": self.final_url, "status": self.status,
                "content_type": self.content_type, "bytes": len(self.body), "elapsed_ms": self.elapsed_ms,
                "redirects": self.chain, "error": self.error, "truncated": self.truncated,
                "x_robots_tag": self.headers.get("x-robots-tag")}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):  # noqa: D401 - urllib API
        return None


_opener = urllib.request.build_opener(_NoRedirect)


def fetch(url: str, *, timeout: float = 20, user_agent: str = USER_AGENT, max_bytes: int = MAX_BYTES,
          headers: dict[str, str] | None = None, method: str = "GET", allow_private: bool = False,
          follow_redirects: bool = True) -> Response:
    """Fetch a URL, following up to 10 redirects and recording each hop.

    Refuses non-http(s) URLs, and private or local addresses unless allow_private is
    True (a page could link to an internal service; only the user should send us there).
    Never raises for HTTP or network errors: check Response.error and Response.status.
    """
    start = time.monotonic()
    first = normalize_url(url)
    if not first:
        return Response(url, url, None, error="not an http(s) URL")
    current, chain = first, []
    for _ in range(MAX_REDIRECTS + 1):
        host = urllib.parse.urlsplit(current).hostname or ""
        if not allow_private and _is_private_host(host):
            return Response(first, current, None, chain=chain, error=f"refused private or local address: {host}")
        req = urllib.request.Request(current, method=method, headers={
            "User-Agent": user_agent, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Encoding": "identity", **(headers or {})})
        try:
            resp = _opener.open(req, timeout=timeout)
            status, hdrs, stream = resp.status, resp.headers, resp
        except urllib.error.HTTPError as e:
            status, hdrs, stream = e.code, e.headers, e
        except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as e:
            reason = getattr(e, "reason", e)
            return Response(first, current, None, chain=chain, error=f"network error: {reason}",
                            elapsed_ms=int((time.monotonic() - start) * 1000))
        hdict = {k.lower(): v for k, v in hdrs.items()} if hdrs else {}
        if status in (301, 302, 303, 307, 308) and follow_redirects and hdict.get("location"):
            nxt = normalize_url(hdict["location"], current)
            chain.append({"url": current, "status": status, "location": nxt})
            if not nxt:
                return Response(first, current, status, hdict, chain=chain, error="redirect to a non-http(s) URL")
            if nxt in [c["url"] for c in chain]:
                return Response(first, nxt, status, hdict, chain=chain, error="redirect loop")
            current = nxt
            continue
        body = b""
        truncated = False
        try:
            body = stream.read(max_bytes + 1) if method != "HEAD" else b""
            if len(body) > max_bytes:
                body, truncated = body[:max_bytes], True
        except (OSError, socket.timeout) as e:
            return Response(first, current, status, hdict, chain=chain, error=f"read error: {e}",
                            elapsed_ms=int((time.monotonic() - start) * 1000))
        return Response(first, current, status, hdict, body, chain, int((time.monotonic() - start) * 1000),
                        truncated=truncated)
    return Response(first, current, None, chain=chain, error=f"more than {MAX_REDIRECTS} redirects")


# --------------------------------------------------------------------------- HTML

_SKIP_TEXT = {"script", "style", "noscript", "template", "svg", "head"}
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.d: dict[str, Any] = {"lang": None, "title": None, "meta": {}, "canonical": [], "hreflang": [],
                                  "headings": [], "links": [], "images": [], "jsonld_raw": [], "base": None}
        self._stack: list[str] = []
        self._skip = 0
        self._buf: list[str] | None = None      # current title/heading/link text
        self._buf_kind: str | None = None
        self._link: dict[str, Any] | None = None
        self._jsonld: list[str] | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag not in _VOID:
            self._stack.append(tag)
        if tag in _SKIP_TEXT:
            self._skip += 1
        if tag == "html" and a.get("lang"):
            self.d["lang"] = a["lang"]
        elif tag == "base" and a.get("href") and not self.d["base"]:
            self.d["base"] = a["href"]
        elif tag == "title" and self.d["title"] is None:
            self._buf, self._buf_kind = [], "title"
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.d["meta"].setdefault(key, a.get("content", ""))
            if a.get("charset"):
                self.d["meta"].setdefault("charset", a["charset"])
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.d["canonical"].append(a.get("href", ""))
            if "alternate" in rel and a.get("hreflang"):
                self.d["hreflang"].append({"hreflang": a["hreflang"], "href": a.get("href", "")})
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._buf, self._buf_kind = [], tag
        elif tag == "a":
            self._link = {"href": a.get("href", ""), "rel": a.get("rel", "").lower(), "text": ""}
            if self._buf is None:
                self._buf, self._buf_kind = [], "a"
        elif tag == "img":
            self.d["images"].append({k: a.get(k) for k in ("src", "alt", "width", "height", "loading", "srcset")}
                                    | {"has_alt": "alt" in a})
            if self._link is not None and a.get("alt"):
                self._link["text"] += " " + a["alt"]
        elif tag == "script" and a.get("type", "").lower() == "application/ld+json":
            self._jsonld = []

    def handle_endtag(self, tag: str) -> None:
        if tag in _VOID:
            return
        if tag in self._stack:
            while self._stack:
                t = self._stack.pop()
                if t in _SKIP_TEXT:
                    self._skip = max(0, self._skip - 1)
                if t == tag:
                    break
        if tag == "script" and self._jsonld is not None:
            self.d["jsonld_raw"].append("".join(self._jsonld))
            self._jsonld = None
        if self._buf is not None and tag == self._buf_kind and tag != "a":
            text = _clean(" ".join(self._buf))
            if tag == "title":
                self.d["title"] = text
            elif tag.startswith("h"):
                self.d["headings"].append({"level": int(tag[1]), "text": text})
            self._buf, self._buf_kind = None, None
        if tag == "a" and self._link is not None:
            if self._buf_kind == "a" and self._buf is not None:
                self._link["text"] += " " + " ".join(self._buf)
                self._buf, self._buf_kind = None, None
            self._link["text"] = _clean(self._link["text"])
            self.d["links"].append(self._link)
            self._link = None

    def handle_data(self, data: str) -> None:
        if self._jsonld is not None:
            self._jsonld.append(data)
            return
        if self._buf is not None:
            self._buf.append(data)
        if self._link is not None and self._buf_kind != "a":
            self._link["text"] += " " + data
        if not self._skip:
            self._text.append(data)


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def parse_html(html: str, base_url: str = "") -> dict[str, Any]:
    """Extract SEO-relevant parts of a page. Links and canonicals are made absolute when base_url is given."""
    p = _PageParser()
    try:
        p.feed(html)
        p.close()
    except Exception as e:  # html.parser is lenient; keep whatever was parsed
        p.d.setdefault("parse_warnings", []).append(str(e))
    d = p.d
    base = urllib.parse.urljoin(base_url, d["base"]) if d["base"] and base_url else base_url
    text = _clean(" ".join(p._text))
    d["text"] = text
    d["word_count"] = len(re.findall(r"\w+", text))
    d["meta_robots"] = (d["meta"].get("robots", "") + "," + d["meta"].get("googlebot", "")).strip(",").lower()
    d["meta_description"] = d["meta"].get("description")
    if base:
        d["canonical"] = [normalize_url(c, base) or c for c in d["canonical"]]
        for h in d["hreflang"]:
            h["href"] = normalize_url(h["href"], base) or h["href"]
        for link in d["links"]:
            link["url"] = normalize_url(link["href"], base)
            link["internal"] = bool(link["url"]) and same_site(link["url"], base)
        for img in d["images"]:
            img["url"] = normalize_url(img["src"], base) if img.get("src") else None
    jsonld, errors = [], []
    for raw in d.pop("jsonld_raw"):
        try:
            jsonld.append(json.loads(raw))
        except json.JSONDecodeError as e:
            errors.append(f"invalid JSON-LD: {e.msg} at line {e.lineno}")
            d.setdefault("jsonld_invalid_raw", []).append(raw.strip()[:5000])
    d["jsonld"], d["jsonld_errors"] = jsonld, errors
    d["schema_types"] = sorted(set(_schema_types(jsonld)))
    del d["base"]
    return d


def _schema_types(node: Any) -> Iterable[str]:
    if isinstance(node, list):
        for n in node:
            yield from _schema_types(n)
    elif isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            yield t
        elif isinstance(t, list):
            yield from (x for x in t if isinstance(x, str))
        for k, v in node.items():
            if k != "@type":
                yield from _schema_types(v)


# --------------------------------------------------------------------------- robots.txt

def _product_token(agent: str) -> str:
    """'Googlebot/2.1 (+http://…)' -> 'googlebot'. RFC 9309 matches the product token, case-insensitively."""
    m = re.match(r"\s*([A-Za-z_-]+)", agent or "")
    return m.group(1).lower() if m else "*"


class RobotsTxt:
    """RFC 9309 robots.txt rules.

    Unlike urllib.robotparser it matches the product token exactly (a GPTBot group doesn't
    apply to GPTBot-Extended), merges every group naming the token, supports * and $
    wildcards, and applies the longest matching rule (Allow wins a tie).
    """

    def __init__(self, text: str) -> None:
        self.groups: list[tuple[list[str], list[tuple[bool, str]], float | None]] = []
        self.nonstandard: list[str] = []
        self.content_signals: list[dict[str, Any]] = []
        agents: list[str] = []
        rules: list[tuple[bool, str]] = []
        delay: float | None = None
        last_was_agent = False
        for raw in text.splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" not in line:
                continue
            key, val = (x.strip() for x in line.split(":", 1))
            key = key.lower()
            if key == "user-agent":
                if not last_was_agent and agents:
                    self.groups.append((agents, rules, delay))
                    agents, rules, delay = [], [], None
                if val != "*" and not re.fullmatch(r"[A-Za-z_-]+", val):
                    self.nonstandard.append(val)
                    val = re.match(r"[A-Za-z_-]*", val).group(0)
                agents.append(val.lower())
                last_was_agent = True
                continue
            last_was_agent = False
            if key in ("allow", "disallow") and agents:
                if val:
                    rules.append((key == "allow", val))
            elif key == "crawl-delay" and agents:
                try:
                    delay = float(val)
                except ValueError:
                    pass
            elif key == "content-signal":
                self.content_signals.append({"groups": list(agents) or ["(none)"], "value": val})
        if agents:
            self.groups.append((agents, rules, delay))

    def named(self, agent: str) -> bool:
        t = _product_token(agent)
        return any(t in a for a, _, _ in self.groups)

    def rules_for(self, agent: str) -> tuple[list[tuple[bool, str]], str]:
        """Rules of every group naming the token (merged), else of the * groups, else none."""
        t = _product_token(agent)
        if self.named(t):
            m = re.match(r"\s*([A-Za-z_-]+)", agent or "")
            label = m.group(1) if m else t  # caller's spelling, for reports
            return [r for a, rs, _ in self.groups if t in a for r in rs], label
        star = [r for a, rs, _ in self.groups if "*" in a for r in rs]
        return star, "*" if any("*" in a for a, _, _ in self.groups) else "(none)"

    def crawl_delay(self, agent: str = "*") -> float | None:
        t = _product_token(agent)
        key = t if self.named(t) else "*"
        delays = [d for a, _, d in self.groups if key in a and d is not None]
        return max(delays) if delays else None

    @staticmethod
    def _match(pattern: str, path: str) -> bool:
        rx = "".join(".*" if c == "*" else re.escape(c) for c in pattern.rstrip("$"))
        return re.match(rx + ("$" if pattern.endswith("$") else ""), path) is not None

    def allowed(self, agent: str, url: str) -> tuple[bool, str, str | None]:
        """(allowed, group used, matching rule) for a URL."""
        p = urllib.parse.urlsplit(url)
        path = (p.path or "/") + (f"?{p.query}" if p.query else "")
        if path == "/robots.txt":
            return True, "*", None
        rules, group = self.rules_for(agent)
        best: tuple[int, bool, str] | None = None
        for allow, pat in rules:
            if self._match(pat, path):
                cand = (len(pat), allow, pat)
                if best is None or cand[0] > best[0] or (cand[0] == best[0] and allow and not best[1]):
                    best = cand
        if best is None:
            return True, group, None
        return best[1], group, f"{'Allow' if best[1] else 'Disallow'}: {best[2]}"


class Robots:
    """robots.txt for one site, fetched once.

    state: "found"; "allow_all" (4xx: no robots.txt, Google crawls everything);
    "disallow_all" (5xx: Google stops crawling); "not_tested" (429, network error).
    allowed() returns True for not_tested, so check .state before reporting a result.
    """

    def __init__(self, site_url: str, *, allow_private: bool = False, timeout: float = 15) -> None:
        p = urllib.parse.urlsplit(normalize_url(site_url) or site_url)
        self.url = f"{p.scheme}://{p.netloc}/robots.txt"
        self.response = fetch(self.url, allow_private=allow_private, timeout=timeout)
        st = self.response.status
        self.found = self.response.ok
        self.state = ("found" if self.found else "not_tested" if st in (None, 429)
                      else "disallow_all" if st >= 500 else "allow_all")
        self.text = self.response.text() if self.found else ""
        self.rules = RobotsTxt(self.text)
        self.sitemaps = [s.split(":", 1)[1].strip() for s in self.text.splitlines()
                         if s.lower().startswith("sitemap:")]

    def allowed(self, url: str, agent: str = "*") -> bool:
        if self.state == "disallow_all":
            return False
        if self.state != "found":
            return True
        return self.rules.allowed(agent, url)[0]

    def crawl_delay(self, agent: str = "*") -> float | None:
        return self.rules.crawl_delay(agent) if self.found else None


_ROBOTS_WORDS = {"all", "noindex", "nofollow", "none", "noarchive", "nosnippet", "noimageindex", "notranslate",
                 "indexifembedded", "unavailable_after", "max-snippet", "max-image-preview", "max-video-preview",
                 "index", "follow", "nocache"}


def robots_directives(value: str | None, bot: str = "googlebot") -> set[str]:
    """Directives in a meta robots or X-Robots-Tag value that apply to `bot` (or to all bots).

    "googlebot: noindex" applies to googlebot; "otherbot: noindex" doesn't. "none" means noindex + nofollow.
    Parameterised directives (max-snippet:50) are returned by name.
    """
    flags: set[str] = set()
    agent: str | None = None
    for part in (value or "").lower().split(","):
        part = part.strip()
        if ":" in part:
            head, rest = part.split(":", 1)
            if head.strip() not in _ROBOTS_WORDS:
                agent, part = head.strip(), rest.strip()
            else:
                part = head.strip()
        if agent not in (None, bot.lower()):
            continue
        for word in part.split():
            if word == "none":
                flags |= {"noindex", "nofollow"}
            elif word:
                flags.add(word)
    return flags


# --------------------------------------------------------------------------- workspace

def find_workspace(start: str | os.PathLike | None = None) -> Path | None:
    """The .openmarketer folder in start or a parent, else ~/.openmarketer, else None."""
    here = Path(start or os.getcwd()).resolve()
    for d in [here, *here.parents]:
        if (d / ".openmarketer").is_dir():
            return d / ".openmarketer"
        if d == Path.home():
            break
    home = Path.home() / ".openmarketer"
    return home if home.is_dir() else None


def client_dir(workspace: Path | None = None, slug: str | None = None) -> Path:
    """The active (or named) client's folder. Raises OMError if there is no workspace."""
    ws = workspace or find_workspace()
    if not ws:
        raise OMError("no .openmarketer workspace found; run /om start first, or give an explicit output path")
    if not slug:
        cfg = json.loads((ws / "config.json").read_text(encoding="utf-8"))
        slug = cfg.get("active_client")
    if not slug or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
        raise OMError(f"bad or missing client slug: {slug!r}")
    return ws / "clients" / slug


def today() -> str:
    return _dt.date.today().isoformat()


def now_iso() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


# --------------------------------------------------------------------------- Google auth and APIs

def google_api_key() -> str | None:
    """GOOGLE_API_KEY (as in the google-data setup guide), or OM_GOOGLE_API_KEY."""
    return os.environ.get("GOOGLE_API_KEY") or os.environ.get("OM_GOOGLE_API_KEY") or None


def google_token(scopes: list[str]) -> str:
    """An OAuth access token, tried in this order (no secret is ever written to the workspace):

    1. OM_GOOGLE_ACCESS_TOKEN environment variable (any valid token, e.g. from the OAuth Playground)
    2. GOOGLE_APPLICATION_CREDENTIALS service-account file, if the optional google-auth package is installed
    3. `gcloud auth application-default print-access-token`, if the Google Cloud CLI is installed and logged in
    """
    tok = os.environ.get("OM_GOOGLE_ACCESS_TOKEN")
    if tok:
        return tok.strip()
    cred = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if cred:
        try:
            from google.oauth2 import service_account  # type: ignore
            from google.auth.transport.requests import Request  # type: ignore
        except ImportError:
            raise OMError("GOOGLE_APPLICATION_CREDENTIALS is set but google-auth isn't installed: "
                          "pip install google-auth requests")
        creds = service_account.Credentials.from_service_account_file(cred, scopes=scopes)
        creds.refresh(Request())
        return creds.token
    gcloud = shutil.which("gcloud")
    if gcloud:
        try:
            out = subprocess.run([gcloud, "auth", "application-default", "print-access-token"],
                                 capture_output=True, text=True, timeout=60, check=True)
            if out.stdout.strip():
                return out.stdout.strip()
        except (subprocess.SubprocessError, OSError):
            pass
    raise OMError("no Google credentials found. Set OM_GOOGLE_ACCESS_TOKEN, or GOOGLE_APPLICATION_CREDENTIALS "
                  "(service account, needs google-auth), or log in with `gcloud auth application-default login "
                  "--scopes=...`. Setup steps: the google-data skill's references/setup.md")


def api_json(url: str, *, method: str = "GET", body: Any = None, token: str | None = None,
             params: dict[str, Any] | None = None, timeout: float = 60,
             extra_headers: dict[str, str] | None = None) -> Any:
    """JSON request to an API. Raises OMError with the API's own message on failure."""
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(
            {k: v for k, v in params.items() if v is not None}, doseq=True)
    data = json.dumps(body).encode() if body is not None else None
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    headers.update(extra_headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        try:
            detail = json.loads(detail).get("error", {}).get("message", detail)
        except (json.JSONDecodeError, AttributeError):
            pass
        raise OMError(f"API error {e.code}: {str(detail)[:500]}", status=e.code)
    except (urllib.error.URLError, socket.timeout, TimeoutError, OSError) as e:
        raise OMError(f"network error calling API: {getattr(e, 'reason', e)}")
    return json.loads(raw.decode("utf-8")) if raw else {}


# --------------------------------------------------------------------------- output

def read_table(path: str) -> list[list[str]]:
    """Rows of a CSV/TSV export: UTF-8 (BOM ok), UTF-16 or cp1252; comma, tab or semicolon delimited."""
    raw = Path(path).read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252", errors="replace")
    sample = "\n".join(text.splitlines()[:15])
    delim = max([",", "\t", ";"], key=sample.count)
    return list(csv.reader(io.StringIO(text), delimiter=delim))


def emit(data: Any, out: str | None = None, fmt: str | None = None) -> None:
    """Print JSON (default) or CSV to stdout, or write it to `out` (format from the extension)."""
    fmt = fmt or ("csv" if out and out.endswith(".csv") else "json")
    if fmt == "csv":
        rows = data if isinstance(data, list) else [data]
        cols: list[str] = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v)
                        for k, v in r.items()})
        text = buf.getvalue()
    else:
        text = json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text, encoding="utf-8")
        print(f"wrote {out}", file=sys.stderr)
    else:
        sys.stdout.write(text)


def run(main) -> None:
    """Run a script's main(), turning OMError and Ctrl-C into a one-line message and exit code."""
    try:
        sys.exit(main() or 0)
    except OMError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(2)
    except KeyboardInterrupt:
        print("stopped", file=sys.stderr)
        sys.exit(130)
