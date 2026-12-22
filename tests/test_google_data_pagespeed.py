"""Offline tests for skills/google-data/scripts/pagespeed.py (saved PSI v5 responses, no network)."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT, load_script

API = Path(__file__).resolve().parent / "fixtures" / "api"
SCRIPT = ROOT / "skills" / "google-data" / "scripts" / "pagespeed.py"


def fixture(name):
    return json.loads((API / name).read_text())


@pytest.fixture
def ps(monkeypatch):
    mod = load_script("google-data", "pagespeed")
    monkeypatch.setattr(mod.gapi, "_sleep", lambda s: None)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("OM_GOOGLE_API_KEY", raising=False)
    return mod


def fake_api(monkeypatch, mod, responder):
    calls = []

    def api_json(url, **kw):
        calls.append({"url": url, **kw})
        return responder(url, kw)
    monkeypatch.setattr(mod.omlib, "api_json", api_json)
    return calls


def test_summarize_lab_field_cwv_and_opportunities(ps):
    r = ps.summarize(fixture("google_psi_mobile.json"), "https://example.com/", "mobile", 5)
    lab = r["lab"]
    assert lab["performance_score"] == 72
    assert lab["metrics"]["LCP"]["value"] == 3812 and lab["metrics"]["LCP"]["rating"] == "needs-improvement"
    assert lab["metrics"]["CLS"]["value"] == 0.021
    assert lab["metrics"]["TBT"]["value"] == 340
    assert lab["lab_check"]["passed"] is False and lab["lab_check"]["checks"]["CLS"] is True
    f = r["field"]["url"]["metrics"]
    assert f["CLS"]["p75"] == 0.05  # PSI sends CLS x 100
    assert f["INP"] == {"p75": 180, "category": "FAST", "rating": "good"}
    assert f["TTFB"]["rating"] == "needs-improvement"
    assert r["field"]["origin"]["metrics"]["CLS"]["p75"] == 0.08
    assert r["cwv"]["source"] == "url"
    assert r["cwv"]["passed"] is False
    assert r["cwv"]["checks"] == {"LCP": False, "INP": True, "CLS": True}
    ids = [o["id"] for o in r["opportunities"]]
    assert ids == ["render-blocking-insight", "unused-javascript", "image-delivery-insight"]
    assert r["opportunities"][0]["savings_ms"] == 750
    assert r["opportunities"][2]["savings_bytes"] == 245000


def test_no_field_data_is_clear(ps):
    r = ps.summarize(fixture("google_psi_nofield.json"), "https://tiny.example/", "mobile", 5)
    assert r["field"]["url"]["available"] is False
    assert "no field data" in r["field"]["url"]["note"]
    assert r["field"]["origin"]["available"] is False
    assert r["cwv"] == {"source": None, "passed": None, "checks": {}, "note": ps.NO_FIELD}
    assert r["lab"]["lab_check"]["passed"] is True
    assert r["opportunities"] == []


def test_origin_fallback_uses_origin_for_cwv(ps):
    resp = fixture("google_psi_mobile.json")
    resp["loadingExperience"]["origin_fallback"] = True
    r = ps.summarize(resp, "https://example.com/x", "mobile", 5)
    assert r["field"]["url"]["available"] is False
    assert r["cwv"]["source"] == "origin" and r["cwv"]["passed"] is True


def test_cwv_without_inp_uses_lcp_and_cls(ps):
    resp = fixture("google_psi_mobile.json")
    del resp["loadingExperience"]["metrics"]["INTERACTION_TO_NEXT_PAINT"]
    resp["loadingExperience"]["metrics"]["LARGEST_CONTENTFUL_PAINT_MS"]["percentile"] = 2500
    r = ps.summarize(resp, "https://example.com/", "mobile", 5)
    assert r["cwv"]["passed"] is True and "INP" in r["cwv"]["note"]


def test_main_both_strategies_without_key(ps, monkeypatch, capsys):
    calls = fake_api(monkeypatch, ps, lambda url, kw: fixture("google_psi_mobile.json"))
    assert ps.main(["example.com", "--category", "seo"]) == 0
    assert [c["params"]["strategy"] for c in calls] == ["mobile", "desktop"]
    assert calls[0]["url"] == ps.ENDPOINT
    assert calls[0]["params"]["url"] == "https://example.com/"
    assert calls[0]["params"]["category"] == ["performance", "seo"]
    assert calls[0]["params"]["key"] is None
    out = json.loads(capsys.readouterr().out)
    assert out["api_key_used"] is False and len(out["results"]) == 2


def test_save_snapshot_and_no_key_leak(ps, monkeypatch, workspace, capsys):
    monkeypatch.setenv("GOOGLE_API_KEY", "SECRET-KEY-123")
    calls = fake_api(monkeypatch, ps, lambda url, kw: fixture("google_psi_mobile.json"))
    assert ps.main(["https://example.com/", "--strategy", "mobile", "--save"]) == 0
    assert calls[0]["params"]["key"] == "SECRET-KEY-123"
    snaps = list((workspace / "snapshots" / "google").glob("*-pagespeed.json"))
    assert len(snaps) == 1
    text = snaps[0].read_text()
    assert "SECRET-KEY-123" not in text and "SECRET-KEY-123" not in capsys.readouterr().out
    assert json.loads(text)["api_key_used"] is True


def test_csv_out(ps, monkeypatch, tmp_path):
    fake_api(monkeypatch, ps, lambda url, kw: fixture("google_psi_mobile.json"))
    out = tmp_path / "ps.csv"
    ps.main(["https://example.com/", "--strategy", "mobile", "--out", str(out)])
    rows = list(csv.DictReader(out.open()))
    assert rows[0]["performance_score"] == "72" and rows[0]["field_url_CLS"] == "0.05"
    assert rows[0]["cwv_passed"] == "False"


def test_429_without_key_retries_then_suggests_key(ps, monkeypatch):
    def boom(url, kw):
        raise ps.omlib.OMError("API error 429: Quota exceeded for quota metric 'Queries'")
    calls = fake_api(monkeypatch, ps, boom)
    with pytest.raises(ps.omlib.OMError) as e:
        ps.main(["https://example.com/", "--strategy", "mobile"])
    assert len(calls) == 4  # first try + 3 retries
    assert "GOOGLE_API_KEY" in str(e.value) and "429" in str(e.value)


def test_daily_quota_429_is_not_retried(ps, monkeypatch):
    def boom(url, kw):
        raise ps.omlib.OMError("API error 429: Quota exceeded for quota metric 'Queries' and limit 'Queries per day'")
    calls = fake_api(monkeypatch, ps, boom)
    with pytest.raises(ps.omlib.OMError):
        ps.main(["https://example.com/", "--strategy", "mobile"])
    assert len(calls) == 1


def test_partial_failure_keeps_other_results(ps, monkeypatch, capsys):
    def mixed(url, kw):
        if kw["params"]["strategy"] == "desktop":
            raise ps.omlib.OMError("API error 400: Lighthouse returned error: FAILED_DOCUMENT_REQUEST")
        return fixture("google_psi_mobile.json")
    fake_api(monkeypatch, ps, mixed)
    assert ps.main(["https://example.com/"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert "error" in out["results"][1] and "performance_score" not in out["results"][1]


def test_bad_url_is_user_error(ps):
    with pytest.raises(ps.omlib.OMError):
        ps.main(["ftp://example.com/"])


def test_help_via_subprocess():
    r = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "PageSpeed Insights v5" in r.stdout and "--strategy" in r.stdout


def test_bad_url_exits_2_one_line(tmp_path):
    # An invalid scheme fails before any network call.
    env = {"PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path)}
    r = subprocess.run([sys.executable, str(SCRIPT), "notaurl://x"], capture_output=True, text=True, env=env)
    assert r.returncode == 2 and r.stderr.startswith("error:") and "Traceback" not in r.stderr
