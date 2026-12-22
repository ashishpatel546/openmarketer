"""Tests for skills/seo-drift/scripts/drift.py (offline: local test site and saved snapshots)."""
import json
import os
import re
import subprocess
import sys

import pytest

from conftest import ROOT, load_script

drift = load_script("seo-drift", "drift")
SCRIPT = ROOT / "skills" / "seo-drift" / "scripts" / "drift.py"


def test_normalize_and_slug():
    n = drift.normalize("HTTPS://Example.com:443/Services/?utm_source=x&b=2&a=1")
    assert n == "https://example.com/Services?a=1&b=2"
    assert drift.url_slug("https://example.com/services/plumbing/") == "https-example-com-services-plumbing"
    assert drift.url_slug("https://example.com/") == drift.url_slug("https://example.com")
    assert len(drift.url_slug("https://example.com/" + "x" * 300)) <= 150


def test_schema_hash_ignores_block_order():
    a, b = {"@type": "A"}, {"@type": "B"}
    assert drift.schema_hash([a, b]) == drift.schema_hash([b, a])
    assert drift.schema_hash([{"@type": "A", "x": 1}]) != drift.schema_hash([{"x": 1, "@type": "A"}])
    assert drift.schema_hash([]) is None
    blocks = drift.schema_blocks('<script type="application/ld+json">{bad</script>'
                                 '<script type=application/ld+json>{"@type":"X"}</script>')
    assert blocks == [{"_invalid_json": "{bad"}, {"@type": "X"}]


def test_snapshot(site):
    s = drift.snapshot(site + "/", allow_private=True)
    assert s["status_code"] == 200 and s["title"].startswith("Sharma")
    assert s["canonical"] == site + "/" and s["h1"] == ["Dentist in Kothrud, Pune"] and s["h2"] == ["Services"]
    assert s["schema_types"] == ["Dentist", "PostalAddress"] and s["schema"][0]["@type"] == "Dentist"
    assert s["schema_hash"].startswith("sha256:") and s["html_hash"] and s["text_hash"]
    assert {h["hreflang"] for h in s["hreflang"]} == {"en-IN", "mr-IN"}
    assert s["cwv"]["source"] == "none"
    gone = drift.snapshot(site + "/missing.html", allow_private=True)
    assert gone["status_code"] == 404


def base_snap(**kw):
    s = {"status_code": 200, "final_url": "https://x.test/p", "title": "Plumber in Pune | X",
         "meta_description": "Fast plumbers.", "canonical": "https://x.test/p", "meta_robots": "index,follow",
         "x_robots_tag": None, "h1": ["Plumber in Pune"], "h2": ["Prices"], "schema": [{"@type": "LocalBusiness"}],
         "schema_types": ["LocalBusiness"], "schema_hash": "sha256:1", "open_graph": {"og:title": "x"},
         "hreflang": [{"hreflang": "en", "href": "https://x.test/p"}], "word_count": 500, "internal_links": 10,
         "response_ms": 200, "html_hash": "sha256:h", "text_hash": "sha256:t", "cwv": dict(drift.EMPTY_CWV)}
    s.update(kw)
    return s


def rules(res):
    return {c["rule"] for c in res["changes"]}


def test_compare_rules():
    old = base_snap()
    assert drift.compare_snapshots(old, base_snap())["changes"] == []
    new = base_snap(schema=[], schema_types=[], schema_hash=None, canonical="https://x.test/other",
                    meta_robots="noindex", h1=["Something else entirely"], title="New title",
                    meta_description="Other.", open_graph={}, h2=[], html_hash="sha256:z", hreflang=[],
                    word_count=100, response_ms=900)
    res = drift.compare_snapshots(old, new)
    assert rules(res) == {1, 2, 4, 6, 9, 10, 13, 16, 17}
    assert res["counts"] == {"critical": 4, "warning": 3, "info": 2}
    assert [c["severity"] for c in res["changes"]][:4] == ["critical"] * 4
    extras = {e["name"] for e in res["extra"]}
    assert "hreflang removed" in extras and any("Word count" in e for e in extras)
    assert any("Response time" in e for e in extras)
    # removals
    res = drift.compare_snapshots(old, base_snap(canonical=None, h1=[], title=""))
    assert {3, 5, 7} <= rules(res)
    # schema added / modified, noindex via header
    res = drift.compare_snapshots(base_snap(schema=[], schema_hash=None), base_snap())
    assert rules(res) == {15}
    res = drift.compare_snapshots(old, base_snap(schema_hash="sha256:2", x_robots_tag="noindex"))
    assert rules(res) == {4, 14}


def test_compare_status_and_speed():
    res = drift.compare_snapshots(base_snap(), base_snap(status_code=500, title=None, h1=[]))
    assert rules(res) == {8} and any("content rules" in s for s in res["skipped"])
    assert any("speed rules" in s for s in res["skipped"])
    fast = {"lcp_ms": 2000, "inp_ms": 100, "cls": 0.05, "lighthouse_performance": 90, "source": "field"}
    slow = {"lcp_ms": 2500, "inp_ms": 110, "cls": 0.05, "lighthouse_performance": 79, "source": "field"}
    res = drift.compare_snapshots(base_snap(cwv=fast), base_snap(cwv=slow))
    assert [c["field"] for c in res["changes"]] == ["cwv.lcp_ms", "cwv.lighthouse_performance"]
    assert rules(res) == {11, 12}


def test_pagespeed_parsing(monkeypatch):
    data = {"loadingExperience": {"metrics": {"LARGEST_CONTENTFUL_PAINT_MS": {"percentile": 2100},
                                              "INTERACTION_TO_NEXT_PAINT": {"percentile": 150},
                                              "CUMULATIVE_LAYOUT_SHIFT_SCORE": {"percentile": 7}}},
            "lighthouseResult": {"categories": {"performance": {"score": 0.83}}}}
    monkeypatch.setattr(drift.omlib, "api_json", lambda *a, **k: data)
    assert drift.pagespeed("https://x.test/") == {"lcp_ms": 2100, "inp_ms": 150, "cls": 0.07,
                                                 "lighthouse_performance": 83, "source": "field"}

    def boom(*a, **k):
        raise drift.omlib.OMError("API error 429: quota")
    monkeypatch.setattr(drift.omlib, "api_json", boom)
    assert drift.pagespeed("https://x.test/")["source"] == "none"


def run(args, cwd, env=None):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, cwd=cwd,
                          timeout=120, env=env)


def test_cli_workspace_flow(site, workspace):
    cwd = workspace.parent.parent.parent  # the folder holding .openmarketer
    res = run(["baseline", site + "/", site + "/blog/whitening.html", "--allow-private"], cwd)
    assert res.returncode == 0, res.stderr
    captured = json.loads(res.stdout)["captured"]
    folder = workspace / "snapshots" / "drift" / drift.url_slug(site + "/")
    files = list(folder.glob("*-baseline.json"))
    assert len(files) == 1 and re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{4}-baseline\.json", files[0].name)
    assert captured[1]["noindex"] is True
    # simulate an older state: different title, no noindex, other canonical
    b = json.loads(files[0].read_text())
    b.update(title="Old title", canonical=site + "/old")
    files[0].write_text(json.dumps(b))
    wl = workspace / "snapshots" / "drift" / drift.url_slug(site + "/blog/whitening.html")
    wb = next(wl.glob("*-baseline.json"))
    d = json.loads(wb.read_text())
    d["meta_robots"] = "index,follow"
    wb.write_text(json.dumps(d))
    urls = workspace.parent / "urls.txt"
    urls.write_text(f"# key pages\n{site}/\n\n{site}/blog/whitening.html\n{site}/about.html\n")
    res = run(["compare", "--from-file", str(urls), "--allow-private"], cwd)
    assert res.returncode == 0, res.stderr
    out = json.loads(res.stdout)
    home, blog, about = out["pages"]
    assert {c["rule"] for c in home["changes"]} == {2, 9}
    assert [c["rule"] for c in blog["changes"]] == [4]
    assert "no baseline" in about["error"]
    assert out["counts"]["critical"] == 2 and out["verdict"].startswith("2 critical change(s) on 2 page(s)")
    saved = json.loads(open(home["compare_file"]).read())
    assert saved["current"]["status_code"] == 200 and saved["baseline_file"].endswith("-baseline.json")
    res = run(["history", site + "/"], cwd)
    hist = json.loads(res.stdout)["pages"][0]
    assert hist["url"] == site + "/" and {e["kind"] for e in hist["entries"]} == {"baseline", "compare"}


def test_cli_errors(site, tmp_path):
    env = {**os.environ, "HOME": str(tmp_path)}  # no ~/.openmarketer
    res = run(["baseline", site + "/", "--allow-private"], tmp_path, env)
    assert res.returncode == 2 and "--dir" in res.stderr and "Traceback" not in res.stderr
    res = run(["compare", site + "/", "--allow-private", "--dir", str(tmp_path / "d")], tmp_path, env)
    assert res.returncode == 2 and "no baseline" in res.stderr
    res = run(["baseline", "--dir", str(tmp_path / "d")], tmp_path, env)
    assert res.returncode == 2
    res = run(["baseline", site + "/", "--allow-private", "--dir", str(tmp_path / "d")], tmp_path, env)
    assert res.returncode == 0 and list((tmp_path / "d").rglob("*-baseline.json"))


@pytest.mark.parametrize("arg", ["--help"])
def test_help(arg):
    res = subprocess.run([sys.executable, str(SCRIPT), arg], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0 and "17 rules" in res.stdout
