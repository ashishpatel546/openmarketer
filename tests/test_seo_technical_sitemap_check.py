"""Tests for skills/seo-technical/scripts/sitemap_check.py (offline: local test site and bytes)."""
import csv
import datetime as dt
import gzip
import json
import subprocess
import sys

from conftest import ROOT, load_script

sc = load_script("seo-technical", "sitemap_check")
SCRIPT = ROOT / "skills" / "seo-technical" / "scripts" / "sitemap_check.py"

URLSET = b"""<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://a.test/</loc><lastmod>2026-12-01</lastmod></url><url><loc> https://a.test/b </loc></url></urlset>"""


def test_parse_and_gzip():
    p = sc.parse_sitemap(URLSET)
    assert p["kind"] == "urlset" and p["entries"] == [{"loc": "https://a.test/", "lastmod": "2026-12-01"},
                                                      {"loc": "https://a.test/b", "lastmod": None}]
    data, was_gz, err = sc.decode_body(gzip.compress(URLSET))
    assert was_gz and err is None and data == URLSET
    assert sc.decode_body(b"\x1f\x8bnot gzip")[2]
    assert "invalid XML" in sc.parse_sitemap(b"<urlset><url>")["error"]
    assert "HTML" in sc.parse_sitemap(b"<!doctype html><html><body>404</body></html>")["error"]
    assert "entity" in sc.parse_sitemap(b'<!DOCTYPE x [<!ENTITY a "b">]><urlset/>')["error"]


def test_lastmod():
    assert sc.parse_lastmod("2026-12-01") == dt.date(2026, 12, 1)
    assert sc.parse_lastmod("2026-12-01T10:00:00+05:30") == dt.date(2026, 12, 1)
    assert sc.parse_lastmod("2026") == dt.date(2026, 1, 1)
    assert sc.parse_lastmod("last week") is None and sc.parse_lastmod("2026-13-01") is None


def test_analyse_uniform_and_limits():
    entries = [{"loc": f"https://a.test/p{i}", "lastmod": "2026-12-01"} for i in range(12)]
    files = [{"url": "https://a.test/s.xml", "final_url": "https://a.test/s.xml", "kind": "urlset",
              "entries": entries, "errors": [], "warnings": [], "source": "robots.txt"}]
    a = sc.analyse(files, today=dt.date(2026, 12, 22))
    assert a["lastmod"]["uniform"] and a["lastmod"]["within_30_days"] == 12
    assert any(i["id"] == "lastmod-uniform" for i in a["issues"])


def test_pick_sample_spreads_sections():
    urls = [f"https://a.test/blog/{i}" for i in range(10)] + ["https://a.test/shop/1", "https://a.test/"]
    s = sc.pick_sample(urls, 3)
    assert {u.split("/")[3] for u in s} == {"blog", "shop", ""}


def test_discover_site(site):
    r = sc.check(site, allow_private=True)
    assert r["robots"]["declared"] == [site + "/sitemap.xml"]
    assert [f["url"] for f in r["sitemaps"]] == [site + "/sitemap.xml"]  # absent common paths aren't findings
    assert r["totals"]["urls"] == 3 and r["lastmod"]["with_lastmod"] == 1
    assert r["sample"] is None


def test_index_and_sample(site):
    r = sc.check(site + "/sm/index.xml", sample=10, allow_private=True, delay=0)
    by_url = {f["url"]: f for f in r["sitemaps"]}
    assert by_url[site + "/sm/index.xml"]["kind"] == "sitemapindex"
    assert any("inside an index" in e for e in by_url[site + "/sm/nested.xml"]["errors"])
    assert by_url[site + "/sm/missing.xml"]["errors"] == ["HTTP 404"]
    t = r["totals"]
    assert t["foreign_host"] == 1 and t["invalid"] == 1 and t["session_ids"] == 1 and t["duplicate_urls"] == 1
    ids = {i["id"] for i in r["issues"]}
    assert {"foreign-host", "invalid-url", "session-ids", "duplicates", "sitemap-error", "sample-problems"} <= ids
    s = r["sample"]
    sampled = {x["url"] for x in s["results"]}
    assert "https://other-host.example/page" not in sampled  # never fetched
    assert not any("PHPSESSID" in u for u in sampled)
    assert s["noindex"] == 1 and s["redirects"] == 1 and s["non_200"] == 1 and s["canonical_mismatch"] >= 1
    assert s["errors"] == 0


def test_cli(site, tmp_path):
    out = tmp_path / "urls.csv"
    res = subprocess.run([sys.executable, str(SCRIPT), site + "/sm/index.xml", "--allow-private", "--sample", "2",
                          "--delay", "0", "--out", str(out)], capture_output=True, text=True, cwd=tmp_path, timeout=120)
    assert res.returncode == 0, res.stderr
    report = json.loads(res.stdout)
    assert report["sample"]["checked"] == 2 and "_urls" not in report
    rows = list(csv.DictReader(out.open()))
    assert len(rows) == report["totals"]["urls"] and {"url", "lastmod", "sitemap", "sample_status"} <= set(rows[0])
    res = subprocess.run([sys.executable, str(SCRIPT), "ftp://x"], capture_output=True, text=True, timeout=60)
    assert res.returncode == 2 and "Traceback" not in res.stderr
