"""Tests for skills/backlinks/scripts/verify_backlinks.py (local test site, no internet)."""
import json

from conftest import load_script

vb = load_script("backlinks", "verify_backlinks")


def write_csv(tmp_path, site, rows):
    f = tmp_path / "links.csv"
    f.write_text("Source URL,target_url,target_domain,expected_anchor\n" +
                 "\n".join(",".join([site + s if s.startswith("/") else s, *rest]) for s, *rest in rows))
    return f


def test_verify_statuses(site, tmp_path):
    f = write_csv(tmp_path, site, [
        ("/links/followed.html", "https://example.com/pricing", "", "Sharma Dental pricing"),
        ("/links/sponsored.html", "", "example.com", "Example"),
        ("/links/none.html", "", "example.com", ""),
        ("/links/js-only.html", "https://example.com/pricing", "", ""),
        ("/missing.html", "", "example.com", ""),
        ("/error500", "", "example.com", ""),
        ("/private/linker.html", "", "example.com", ""),
        ("/hop1", "", "example.com", ""),
        ("mailto:x@y.z", "", "example.com", ""),
    ])
    out = tmp_path / "out.json"
    assert vb.main([str(f), "--allow-private", "--delay", "0", "--out", str(out)]) == 0
    data = json.loads(out.read_text())
    r = data["results"]
    assert r[0]["status"] == "found" and r[0]["links_to_target"] == 2 and r[0]["anchor_match"] == "exact"
    assert r[0]["anchor"] == "Sharma Dental pricing | see prices" and r[0]["noindex"] is False
    assert r[1]["status"] == "found_sponsored_nofollow" and r[1]["noindex"] is True
    assert r[2]["status"] == "not_found"
    assert r[3]["status"] == "unverifiable_js"
    assert r[4]["status"] == "lost" and r[5]["status"] == "server_error"
    assert r[6]["status"] == "found" and r[6]["robots_blocks_googlebot"] is True
    assert r[7]["status"] == "unverifiable_js" and r[7]["redirects"] == 2  # about.html: tiny page
    assert r[8]["status"] == "error"
    s = data["summary"]
    assert s["live_links"] == 3 and s["on_noindex_pages"] == 1 and s["on_robots_blocked_pages"] == 1


def test_host_cap_default_target_and_csv(site, tmp_path):
    f = write_csv(tmp_path, site, [("/links/followed.html", "", "", ""), ("/links/none.html", "", "", "")])
    out = tmp_path / "out.csv"
    assert vb.main([str(f), "--allow-private", "--delay", "0", "--max-per-host", "1",
                    "--target", "www.example.com", "--out", str(out)]) == 0
    lines = out.read_text().splitlines()
    assert lines[0].startswith("source_url,target_url,target_domain,expected_anchor,status")
    assert ",found," in lines[1] and ",skipped," in lines[2]


def test_delay_per_host(site):
    rows = [{"source_url": site + "/links/none.html", "target_url": "", "target_domain": "example.com",
             "expected_anchor": ""}] * 2
    waits = []
    vb.verify(rows, delay=5, allow_private=True, sleep=waits.append)
    assert len(waits) == 2 and all(0 < w <= 5 for w in waits)  # robots->page1, page1->page2


def test_link_matching():
    m = vb.link_matches
    assert m("https://www.example.com/pricing/", "http://example.com/pricing", "")
    assert not m("https://example.com/pricing?plan=2", "https://example.com/pricing", "")
    assert m("https://blog.example.com/x", "", "example.com")
    assert not m("https://notexample.com/", "", "example.com")
    assert vb.classify_rel({"nofollow", "ugc"}) == "found_ugc_nofollow"
