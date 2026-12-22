"""Tests for skills/seo-page/scripts/page_check.py (offline: local test site and HTML strings)."""
import json
import subprocess
import sys

from conftest import ROOT, load_script

pc = load_script("seo-page", "page_check")
SCRIPT = ROOT / "skills" / "seo-page" / "scripts" / "page_check.py"


def ids(checks):
    return {c["id"] for c in checks}


def test_home_page(site):
    r = pc.check_page(site + "/", allow_private=True)
    assert r["fetch"]["status"] == 200
    p = r["page"]
    assert p["title"].startswith("Sharma Dental Care") and p["title_len"] == 45
    assert p["h1"] == ["Dentist in Kothrud, Pune"]
    assert p["canonical"] == [site + "/"]
    assert p["schema_types"] == ["Dentist", "PostalAddress"]
    assert p["images"] == {"total": 2, "missing_alt": 1, "missing_dimensions": 1, "lazy": 0}
    assert p["links"]["external"] == 1 and p["links"]["nofollow"] == 1
    found = ids(r["checks"])
    assert {"viewport-missing", "img-alt-missing", "img-dimensions-missing", "open-graph-missing"} <= found
    assert not found & {"title-missing", "h1-missing", "canonical-elsewhere", "hreflang-no-self", "noindex-meta"}
    assert "hreflang-no-x-default" in found
    assert any("return links" in n for n in r["notes"])
    assert r["counts"] == {s: sum(1 for c in r["checks"] if c["severity"] == s) for s in pc.SEVERITIES}
    # sorted most severe first
    order = [pc.SEVERITIES.index(c["severity"]) for c in r["checks"]]
    assert order == sorted(order)


def test_about_page_canonical_and_h1(site):
    r = pc.check_page(site + "/about.html", allow_private=True)
    found = ids(r["checks"])
    assert {"canonical-cross-domain", "h1-multiple", "description-missing"} <= found
    sev = {c["id"]: c["severity"] for c in r["checks"]}
    assert sev["canonical-cross-domain"] == "high"


def test_noindex_and_heading_skip(site):
    r = pc.check_page(site + "/blog/whitening.html", allow_private=True)
    sev = {c["id"]: c["severity"] for c in r["checks"]}
    assert sev["noindex-meta"] == "critical"
    assert "heading-skip" in sev


def test_redirect_and_404(site):
    r = pc.check_page(site + "/hop1", allow_private=True)
    assert "redirect-chain" in ids(r["checks"]) and len(r["fetch"]["redirects"]) == 2
    r = pc.check_page(site + "/missing.html", allow_private=True)
    assert r["checks"][0]["id"] == "status" and r["checks"][0]["severity"] == "critical"


def test_refuses_private_without_flag(site):
    import pytest
    with pytest.raises(pc.omlib.OMError, match="allow-private"):
        pc.check_page(site + "/")


def test_analyze_https_page_html():
    html = """<html><head><title>T</title><title>Dup</title>
    <link rel="canonical" href="/a"><link rel="canonical" href="/b">
    <link rel="stylesheet" href="http://cdn.example.com/x.css">
    <meta http-equiv="refresh" content="0;url=/x">
    <meta property="og:title" content="x"><meta property="og:url" content="https://site.test/a">
    <script type="application/ld+json">{oops</script></head>
    <body><img src="http://cdn.example.com/hero.jpg" loading="lazy" alt="Hero">
    <a href="http://site.test/a">click here</a><a href="/c"><span></span></a>
    <p>Lorem ipsum dolor</p></body></html>"""
    page, checks, notes = pc.analyze(html, "https://site.test/Page_1?x=1",
                                     {"X-Robots-Tag": "googlebot: noindex, nofollow"})
    sev = {c["id"]: c["severity"] for c in checks}
    for cid in ("title-multiple", "canonical-multiple", "mixed-content", "meta-refresh", "jsonld-invalid",
                "first-img-lazy", "link-text-generic", "link-text-missing", "internal-http-links",
                "noindex-header", "nofollow-page", "placeholder-text", "url-format", "doctype-missing",
                "lang-missing"):
        assert cid in sev, cid
    assert sev["mixed-content"] == "high" and sev["noindex-header"] == "critical"
    assert page["title_tags"] == 2 and len(page["mixed_content"]) == 2
    assert "not-https" not in sev


def test_robots_flags_scoping():
    assert pc.robots_flags("noindex, follow") == {"noindex", "follow"}
    assert pc.robots_flags("none") == {"noindex", "nofollow"}
    assert pc.robots_flags("otherbot: noindex") == set()
    assert "noindex" in pc.robots_flags("googlebot: noindex")
    assert "noindex" not in pc.robots_flags("max-snippet:50, unavailable_after: 2030-01-01")


def test_cli(site, tmp_path):
    out = tmp_path / "p.json"
    res = subprocess.run([sys.executable, str(SCRIPT), site + "/about.html", "--allow-private",
                          "--user-agent", "googlebot-smartphone", "--out", str(out)],
                         capture_output=True, text=True, cwd=tmp_path, timeout=60)
    assert res.returncode == 0, res.stderr
    data = json.loads(out.read_text())
    assert data["user_agent"] == "googlebot-smartphone" and data["checks"]
    res = subprocess.run([sys.executable, str(SCRIPT), site + "/"], capture_output=True, text=True,
                         cwd=tmp_path, timeout=60)
    assert res.returncode == 2 and "private" in res.stderr and "Traceback" not in res.stderr
    res = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0 and "Open Graph" in res.stdout
