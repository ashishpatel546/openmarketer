"""Tests for skills/seo-technical/scripts/crawl.py (offline: local test site)."""
import csv
import json
import signal
import subprocess
import sys
import time

import pytest

from conftest import ROOT, load_script

crawl = load_script("seo-technical", "crawl")
SCRIPT = ROOT / "skills" / "seo-technical" / "scripts" / "crawl.py"


def run_crawl(site, **kw):
    kw.setdefault("delay", 0)
    c = crawl.Crawler(site + "/crawl/start.html", allow_private=True, log=lambda m: None, **kw).crawl()
    return c, c.finish()


def test_crawl_site(site):
    c, s = run_crawl(site, sitemaps=[site + "/crawl/sitemap.xml"], include_sitemap=True)
    pages = c.pages
    assert not s["partial"]
    start = pages[site + "/crawl/start.html"]
    assert start["depth"] == 0 and start["canonical_status"] == "self" and start["inlinks"] == 2
    # linked pages keep their click depth even though the sitemap lists them too
    assert pages[site + "/crawl/b.html"]["depth"] == 1
    assert pages[site + "/crawl/deep.html"]["noindex"] and pages[site + "/crawl/deep.html"]["depth"] == 2
    assert pages[site + "/crawl/orphan.html"]["found_from"] == "sitemap"
    assert pages[site + "/hop1"]["redirect_hops"] == 2 and pages[site + "/hop1"]["final_url"] == site + "/about.html"
    assert "redirect-chain" in pages[site + "/hop1"]["issues"]
    # robots.txt and non-HTML links
    assert site + "/private/secret.html" not in pages
    assert s["blocked_by_robots"]["examples"] == [site + "/private/secret.html"]
    assert site + "/crawl/file.pdf" not in pages
    # summary
    assert s["status_counts"]["404"] >= 2 and s["status_counts"]["500"] == 1
    broken = {(b["source"], b["target"]) for b in s["broken_internal_links"]["examples"]}
    assert (site + "/crawl/start.html", site + "/missing.html") in broken
    assert (site + "/crawl/a.html", site + "/error500") in broken
    assert [r["url"] for r in s["redirect_chains"]] == [site + "/hop1"]
    dup_titles = {d["title"]: d["urls"] for d in s["duplicate_titles"]}
    assert sorted(dup_titles["Same title on two pages"]) == [site + "/crawl/a.html", site + "/crawl/b.html"]
    assert "About Sharma Dental Care" not in dup_titles  # redirects aren't duplicates
    assert any(d["meta_description"] == "Same description." for d in s["duplicate_descriptions"])
    assert {"url": site + "/crawl/b.html", "canonical": site + "/crawl/gone.html", "canonical_status": 404} \
        in s["canonical_to_non_200"]
    assert site + "/crawl/deep.html" in s["noindex_pages"]
    sm = s["sitemap"]
    assert sm["checked"] and sm["urls"] == 4
    assert sm["orphans"] == [site + "/crawl/orphan.html"]
    assert {n["url"] for n in sm["non_indexable"]} == {site + "/crawl/b.html", site + "/crawl/deep.html"}


def test_limits_and_assets(site):
    c, s = run_crawl(site, max_pages=3)
    assert len(c.pages) == 3 and s["partial"] and "page limit" in s["stopped_reason"]
    c, s = run_crawl(site, max_depth=1)
    assert max(p["depth"] for p in c.pages.values()) == 1
    assert s["sitemap"] == {"checked": False}
    c, s = run_crawl(site, max_depth=0, check_assets=True)
    assert set(c.pages) == {site + "/crawl/start.html"}
    assert c.assets[site + "/crawl/file.pdf"]["status"] == 404
    assert any(b["target"].endswith("file.pdf") for b in s["broken_internal_links"]["examples"])


def test_noindex_detection():
    assert crawl._noindex("noindex, follow", None)
    assert crawl._noindex("", "noindex")
    assert crawl._noindex("", "googlebot: noindex")
    assert not crawl._noindex("", "otherbot: noindex")
    assert not crawl._noindex("index,follow", "max-snippet:50")


def test_robots_errors(site):
    with pytest.raises(crawl.omlib.OMError, match="disallows"):
        crawl.Crawler(site + "/private/secret.html", allow_private=True, log=lambda m: None).crawl()
    with pytest.raises(crawl.omlib.OMError, match="allow-private"):
        crawl.Crawler(site + "/", log=lambda m: None).crawl()


def test_cli_out_dir(site, tmp_path):
    out = tmp_path / "crawl"
    res = subprocess.run([sys.executable, str(SCRIPT), site + "/crawl/start.html", "--allow-private", "--delay", "0",
                          "--sitemap", site + "/crawl/sitemap.xml", "--out-dir", str(out)],
                         capture_output=True, text=True, cwd=tmp_path, timeout=120)
    assert res.returncode == 0, res.stderr
    rows = list(csv.DictReader((out / "pages.csv").open()))
    assert rows[0]["url"] == site + "/crawl/start.html" and rows[0]["status"] == "200"
    assert set(crawl.PAGE_COLUMNS) <= set(rows[0])
    broken = list(csv.DictReader((out / "links-broken.csv").open()))
    assert any(b["target"] == site + "/error500" for b in broken)
    summary = json.loads((out / "summary.json").read_text())
    assert summary["pages_crawled"] == len(rows) and "_broken" not in summary
    # default: summary JSON on stdout
    res = subprocess.run([sys.executable, str(SCRIPT), site + "/crawl/start.html", "--allow-private", "--delay", "0",
                          "--max-pages", "2"], capture_output=True, text=True, cwd=tmp_path, timeout=120)
    assert res.returncode == 0 and json.loads(res.stdout)["pages_crawled"] == 2


def test_cli_ctrl_c_writes_partial(site, tmp_path):
    out = tmp_path / "crawl"
    proc = subprocess.Popen([sys.executable, str(SCRIPT), site + "/", "--allow-private", "--delay", "0.5",
                             "--out-dir", str(out)], stderr=subprocess.PIPE, stdout=subprocess.PIPE,
                            text=True, cwd=tmp_path)
    first = proc.stderr.readline()  # progress line for the first page
    assert first.startswith("[1/")
    time.sleep(0.1)
    proc.send_signal(signal.SIGINT)
    _, err = proc.communicate(timeout=60)
    assert proc.returncode == 130, err
    summary = json.loads((out / "summary.json").read_text())
    assert summary["partial"] and summary["stopped_reason"].startswith("interrupted")
    assert summary["pages_crawled"] >= 1 and (out / "pages.csv").exists()
