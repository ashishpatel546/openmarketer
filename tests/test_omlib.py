"""Tests for scripts/lib/omlib.py (the shared helper copied into skills)."""
import json


def test_normalize_url(omlib):
    n = omlib.normalize_url
    assert n("HTTPS://Example.COM:443/a#frag") == "https://example.com/a"
    assert n("http://example.com:80") == "http://example.com/"
    assert n("page.html", "https://x.com/dir/") == "https://x.com/dir/page.html"
    assert n("mailto:a@b.c") is None
    assert n("javascript:void(0)") is None
    assert omlib.same_site("https://www.x.com/a", "http://x.com/b")


def test_fetch_ok_and_redirect_chain(omlib, site):
    r = omlib.fetch(site + "/hop1", allow_private=True)
    assert r.ok and r.final_url.endswith("/about.html")
    assert [c["status"] for c in r.chain] == [301, 301]
    assert r.is_html


def test_fetch_errors(omlib, site):
    assert omlib.fetch(site + "/loop1", allow_private=True).error == "redirect loop"
    assert omlib.fetch(site + "/missing.html", allow_private=True).status == 404
    assert omlib.fetch(site + "/error500", allow_private=True).status == 500
    assert "private" in omlib.fetch(site + "/", allow_private=False).error
    assert omlib.fetch("ftp://example.com/").error == "not an http(s) URL"


def test_parse_html(omlib, site):
    r = omlib.fetch(site + "/", allow_private=True)
    d = omlib.parse_html(r.text(), r.final_url)
    assert d["title"] == "Sharma Dental Care | Dentist in Kothrud, Pune"
    assert d["lang"] == "en-IN"
    assert d["meta_description"].startswith("Family dental clinic")
    assert d["canonical"] == [site + "/"]
    assert {h["hreflang"] for h in d["hreflang"]} == {"en-IN", "mr-IN"}
    assert [h["text"] for h in d["headings"] if h["level"] == 1] == ["Dentist in Kothrud, Pune"]
    assert d["schema_types"] == ["Dentist", "PostalAddress"]
    links = {l["text"]: l for l in d["links"]}
    assert links["About us"]["internal"] and links["About us"]["url"] == site + "/about.html"
    assert links["Teeth whitening guide"]["url"] == site + "/blog/whitening.html"
    assert not links["WhatsApp us"]["internal"] and "nofollow" in links["WhatsApp us"]["rel"]
    assert links["Email"]["url"] is None
    assert [i["has_alt"] for i in d["images"]] == [True, False]
    assert "not a heading" not in d["text"] and "color:red" not in d["text"]
    assert "Kothrud & Karve Nagar" in d["text"]


def test_parse_bad_jsonld(omlib):
    d = omlib.parse_html('<script type="application/ld+json">{bad</script><p>x</p>')
    assert d["jsonld"] == [] and d["jsonld_errors"]


def test_robots(omlib, site):
    rb = omlib.Robots(site, allow_private=True)
    assert rb.found
    assert rb.allowed(site + "/about.html")
    assert not rb.allowed(site + "/private/secret.html")
    assert not rb.allowed(site + "/", "GPTBot")
    assert rb.sitemaps == [site + "/sitemap.xml"]


def test_workspace(omlib, workspace):
    assert omlib.client_dir() == workspace.resolve() or omlib.client_dir().name == "test-clinic"


def test_emit_csv(omlib, tmp_path):
    out = tmp_path / "x.csv"
    omlib.emit([{"a": 1, "b": [1, 2]}, {"a": 2, "c": "z"}], str(out))
    import csv
    rows = list(csv.DictReader(out.open()))
    assert list(rows[0]) == ["a", "b", "c"]
    assert json.loads(rows[0]["b"]) == [1, 2] and rows[1]["c"] == "z"


def test_robots_rfc9309(omlib):
    rt = omlib.RobotsTxt("""User-agent: Applebot
Disallow: /private/

User-agent: *
Disallow: /tmp/
Allow: /tmp/ok$
Crawl-delay: 2

User-agent: GPTBot
User-agent: CCBot
Disallow: /
Allow: /public/
""")
    # exact product token: an Applebot group does not apply to Applebot-Extended
    assert rt.allowed("Applebot-Extended", "https://x.com/private/a")[0]
    assert not rt.allowed("Applebot/0.1 (+http://www.apple.com/go/applebot)", "https://x.com/private/a")[0]
    # longest match wins; $ anchors
    assert rt.allowed("gptbot", "https://x.com/public/page")[0]
    assert not rt.allowed("CCBot", "https://x.com/other")[0]
    assert rt.allowed("Somebot", "https://x.com/tmp/ok")[0]
    assert not rt.allowed("Somebot", "https://x.com/tmp/ok2")[0]
    assert rt.crawl_delay("Somebot") == 2.0 and rt.crawl_delay("GPTBot") is None
    assert rt.allowed("GPTBot", "https://x.com/robots.txt")[0]


def test_robots_states(omlib, site):
    assert omlib.Robots(site + "/missing-dir/", allow_private=True).state == "found"  # robots.txt is site-wide
    rb = omlib.Robots("http://127.0.0.1:9/", allow_private=True, timeout=2)
    assert rb.state == "not_tested" and rb.allowed("http://127.0.0.1:9/x")


def test_robots_directives(omlib):
    d = omlib.robots_directives
    assert d("noindex, nofollow") == {"noindex", "nofollow"}
    assert d("none") == {"noindex", "nofollow"}
    assert d("otherbot: noindex") == set()
    assert d("googlebot: noindex") == {"noindex"}
    assert "max-snippet" in d("max-snippet:50, index")


def test_read_table(omlib, tmp_path):
    p = tmp_path / "x.csv"
    p.write_bytes("Search term;Cost\nफ्री;1,5\n".encode("utf-16"))
    assert omlib.read_table(str(p)) == [["Search term", "Cost"], ["फ्री", "1,5"]]
    p.write_bytes(b"\xef\xbb\xbfa\tb\n1\t2\n")
    assert omlib.read_table(str(p)) == [["a", "b"], ["1", "2"]]


def test_invalid_jsonld_raw_kept(omlib):
    d = omlib.parse_html('<script type="application/ld+json">{"@type": oops}</script>')
    assert d["jsonld_invalid_raw"] == ['{"@type": oops}']
