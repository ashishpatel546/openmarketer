"""Offline tests for skills/google-data/scripts/crux.py (saved CrUX API responses, no network)."""
from __future__ import annotations

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT, load_script

API = Path(__file__).resolve().parent / "fixtures" / "api"
SCRIPT = ROOT / "skills" / "google-data" / "scripts" / "crux.py"


def fixture(name):
    return json.loads((API / name).read_text())


@pytest.fixture
def cx(monkeypatch):
    mod = load_script("google-data", "crux")
    monkeypatch.setattr(mod.gapi, "_sleep", lambda s: None)
    monkeypatch.setenv("GOOGLE_API_KEY", "TEST-KEY")
    return mod


def fake_api(monkeypatch, mod, responder):
    calls = []

    def api_json(url, **kw):
        calls.append({"url": url, **kw})
        return responder(url, kw)
    monkeypatch.setattr(mod.omlib, "api_json", api_json)
    return calls


def by_kind(url, kw):
    return fixture("google_crux_history.json" if url.endswith("queryHistoryRecord") else "google_crux_record.json")


def test_target_body_auto_scope(cx):
    assert cx.target_body("https://example.com", "auto", "PHONE") == {"origin": "https://example.com",
                                                                      "formFactor": "PHONE"}
    assert cx.target_body("example.com/pricing", "auto", "ALL") == {"url": "https://example.com/pricing"}
    assert cx.target_body("https://example.com/pricing", "origin", "DESKTOP")["origin"] == "https://example.com"
    with pytest.raises(cx.omlib.OMError):
        cx.target_body("ftp://x", "auto", "PHONE")


def test_parse_current(cx):
    cur = cx.parse_current(fixture("google_crux_record.json")["record"])
    m = cur["metrics"]
    assert m["CLS"]["p75"] == 0.04 and m["CLS"]["rating"] == "good"  # string -> number
    assert m["LCP"]["p75"] == 2890 and m["LCP"]["rating"] == "needs-improvement"
    assert m["LCP"]["distribution"] == {"good": 68.1, "needs_improvement": 21.0, "poor": 10.9}
    assert m["TTFB"]["rating"] == "needs-improvement"
    assert "fractions" in m["navigation_types"]
    assert cur["collection_period"] == {"first": "2026-11-20", "last": "2026-12-17"}
    assert cx.cwv(m) == {"passed": False, "checks": {"LCP": False, "INP": True, "CLS": True}, "note": None}


def test_trend_directions_and_nulls(cx):
    h = cx.parse_history(fixture("google_crux_history.json")["record"], 8)
    assert h["periods"] == 8 and h["last_period_end"] == "2026-12-13"
    lcp = h["metrics"]["LCP"]
    assert lcp["series"][2] == {"period_end": "2026-11-08", "p75": None}
    assert lcp["trend"]["direction"] == "improving" and lcp["trend"]["periods_used"] == 7
    assert h["metrics"]["INP"]["trend"]["direction"] == "worsening"
    assert h["metrics"]["INP"]["latest_rating"] == "needs-improvement"
    assert h["metrics"]["CLS"]["trend"]["direction"] == "flat"
    assert cx.trend([None, "NaN", 1, 2], 8)["direction"] == "unknown"
    assert cx.num("NaN") is None and cx.num("0.12") == 0.12


def test_main_with_history(cx, monkeypatch, capsys):
    calls = fake_api(monkeypatch, cx, by_kind)
    assert cx.main(["https://example.com", "--history", "--periods", "8"]) == 0
    assert calls[0]["url"].endswith("records:queryRecord") and calls[0]["method"] == "POST"
    assert calls[0]["body"] == {"origin": "https://example.com", "formFactor": "PHONE"}
    assert calls[0]["params"] == {"key": "TEST-KEY"}
    assert calls[1]["body"]["collectionPeriodCount"] == 8
    out = json.loads(capsys.readouterr().out)
    assert out["data"] is True and out["history"]["metrics"]["LCP"]["trend"]["direction"] == "improving"
    assert "TEST-KEY" not in json.dumps(out)


def test_404_is_friendly_no_data(cx, monkeypatch, capsys):
    def nodata(url, kw):
        raise cx.omlib.OMError("API error 404: chrome ux report data not found")
    fake_api(monkeypatch, cx, nodata)
    assert cx.main(["https://tiny.example/page", "--history"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["data"] is False and "too little Chrome traffic" in out["message"]
    assert out["scope"] == "url"


def test_other_errors_raise(cx, monkeypatch):
    def denied(url, kw):
        raise cx.omlib.OMError("API error 403: API key not valid")
    fake_api(monkeypatch, cx, denied)
    with pytest.raises(cx.omlib.OMError, match="403"):
        cx.main(["https://example.com"])


def test_save_and_csv(cx, monkeypatch, workspace, tmp_path):
    fake_api(monkeypatch, cx, by_kind)
    out = tmp_path / "crux.csv"
    cx.main(["https://example.com", "--history", "--save", "--out", str(out)])
    snap = next((workspace / "snapshots" / "google").glob("*-crux.json"))
    assert "TEST-KEY" not in snap.read_text()
    rows = {r["metric"]: r for r in csv.DictReader(out.open())}
    assert rows["INP"]["trend"] == "worsening" and rows["CLS"]["p75"] == "0.04"


def test_bad_periods(cx):
    with pytest.raises(cx.omlib.OMError):
        cx.main(["https://example.com", "--periods", "41"])


def test_missing_key_subprocess(tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}
    r = subprocess.run([sys.executable, str(SCRIPT), "https://example.com"], capture_output=True, text=True, env=env)
    assert r.returncode == 2
    lines = r.stderr.strip().splitlines()
    assert len(lines) == 1 and "GOOGLE_API_KEY" in lines[0] and "setup.md" in lines[0]


def test_help_subprocess():
    r = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "queryHistoryRecord" in r.stdout
