"""Offline tests for skills/google-data/scripts/ga4.py (saved GA4 Data API responses, no network)."""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT, load_script

API = Path(__file__).resolve().parent / "fixtures" / "api"
SCRIPT = ROOT / "skills" / "google-data" / "scripts" / "ga4.py"


def fixture(name):
    return json.loads((API / name).read_text())


@pytest.fixture
def ga(monkeypatch):
    mod = load_script("google-data", "ga4")
    monkeypatch.setattr(mod.gapi, "_sleep", lambda s: None)
    monkeypatch.setenv("OM_GOOGLE_ACCESS_TOKEN", "ya29.TEST")
    monkeypatch.delenv("OM_GOOGLE_QUOTA_PROJECT", raising=False)
    monkeypatch.delenv("GOOGLE_CLOUD_QUOTA_PROJECT", raising=False)
    return mod


def fake_api(monkeypatch, mod, responder):
    calls = []

    def api_json(url, **kw):
        calls.append({"url": url, **kw})
        return responder(url, kw)
    monkeypatch.setattr(mod.omlib, "api_json", api_json)
    return calls


def test_organic_request_and_parsing(ga, monkeypatch, capsys, workspace):
    calls = fake_api(monkeypatch, ga, lambda url, kw: fixture("google_ga4_organic.json"))
    assert ga.main(["organic", "--property", "properties/123456789", "--start", "2026-11-01",
                    "--end", "2026-11-28", "--save"]) == 0
    c = calls[0]
    assert c["url"] == "https://analyticsdata.googleapis.com/v1beta/properties/123456789:runReport"
    assert c["method"] == "POST" and c["token"] == "ya29.TEST"
    b = c["body"]
    assert b["dimensions"] == [{"name": "landingPagePlusQueryString"}]
    assert {"name": "keyEvents"} in b["metrics"] and {"name": "engagedSessions"} in b["metrics"]
    assert b["dimensionFilter"] == {"filter": {"fieldName": "sessionDefaultChannelGroup",
                                               "stringFilter": {"matchType": "EXACT", "value": "Organic Search"}}}
    assert b["dateRanges"] == [{"startDate": "2026-11-01", "endDate": "2026-11-28"}]
    assert b["returnPropertyQuota"] is True
    out = json.loads(capsys.readouterr().out)
    assert out["rows"][0] == {"landingPagePlusQueryString": "/", "sessions": 1200, "engagedSessions": 800,
                              "engagementRate": 0.6667, "keyEvents": 35.0, "totalUsers": 1000}
    assert out["totals"]["sessions"] == 1500 and out["row_count"] == 2
    assert out["quota"]["tokensPerDay"] == {"consumed": 5, "remaining": 24995}
    assert "ya29.TEST" not in json.dumps(out)
    assert next((workspace / "snapshots" / "google").glob("*-ga4-organic.json"))


def test_key_events_with_channel_uses_and_group(ga, monkeypatch, capsys):
    calls = fake_api(monkeypatch, ga, lambda url, kw: {"rowCount": 0})
    ga.main(["key-events", "--property", "42", "--channel", "Organic Search"])
    f = calls[0]["body"]["dimensionFilter"]["andGroup"]["expressions"]
    assert f[0]["filter"]["fieldName"] == "isKeyEvent" and f[0]["filter"]["stringFilter"]["value"] == "true"
    assert f[1]["filter"]["fieldName"] == "sessionDefaultChannelGroup"
    assert calls[0]["body"]["dimensions"] == [{"name": "eventName"}]
    assert json.loads(capsys.readouterr().out)["rows"] == []


def test_custom_and_conversions_refused(ga, monkeypatch):
    calls = fake_api(monkeypatch, ga, lambda url, kw: {"rowCount": 0})
    ga.main(["custom", "--property", "42", "--dimensions", "country,deviceCategory", "--metrics", "sessions"])
    assert calls[0]["body"]["dimensions"] == [{"name": "country"}, {"name": "deviceCategory"}]
    assert "dimensionFilter" not in calls[0]["body"]
    with pytest.raises(ga.omlib.OMError, match="keyEvents"):
        ga.main(["custom", "--property", "42", "--metrics", "conversions"])
    with pytest.raises(ga.omlib.OMError, match="--metrics"):
        ga.main(["custom", "--property", "42"])


def test_pagination_offset(ga, monkeypatch):
    monkeypatch.setattr(ga, "PAGE_MAX", 10)

    def respond(url, kw):
        b = kw["body"]
        n = min(b["limit"], 30 - b["offset"])
        return {"dimensionHeaders": [{"name": "pagePath"}], "metricHeaders": [{"name": "sessions",
                                                                               "type": "TYPE_INTEGER"}],
                "rows": [{"dimensionValues": [{"value": f"/p{b['offset'] + i}"}], "metricValues": [{"value": "1"}]}
                         for i in range(n)], "rowCount": 30}
    calls = fake_api(monkeypatch, ga, respond)
    resp = ga.run_report("42", "t", {}, ga.build_request(["pagePath"], ["sessions"], "a", "b", [], 25), 25)
    assert [(c["body"]["offset"], c["body"]["limit"]) for c in calls] == [(0, 10), (10, 10), (20, 5)]
    assert len(resp["parsed_rows"]) == 25 and resp["parsed_rows"][-1]["pagePath"] == "/p24"


def test_property_and_dates(ga, monkeypatch, workspace):
    assert ga.property_id("properties/987") == "987" and ga.property_id(" 123 ") == "123"
    with pytest.raises(ga.omlib.OMError):
        ga.property_id("G-ABC123")
    (workspace / "connectors.json").write_text(json.dumps({"google": {"ga4": {"property_id": "properties/555"}}}))
    assert ga.property_id(None) == "555"
    s, e = ga.resolve_dates(None, None, 28)
    yesterday = dt.date.today() - dt.timedelta(days=1)
    assert e == yesterday.isoformat() and s == (yesterday - dt.timedelta(days=27)).isoformat()
    assert ga.resolve_dates("90daysAgo", None, 28) == ("90daysAgo", "yesterday")
    with pytest.raises(ga.omlib.OMError):
        ga.resolve_dates("last month", None, 28)


def test_notes_for_sampling_and_other_row(ga, monkeypatch, capsys):
    fake_api(monkeypatch, ga, lambda url, kw: {"rowCount": 0, "metadata": {
        "samplingMetadatas": [{"samplesReadCount": "1"}], "dataLossFromOtherRow": True}})
    ga.main(["channels", "--property", "42"])
    notes = json.loads(capsys.readouterr().out)["notes"]
    assert any("sampled" in n for n in notes) and any("(other)" in n for n in notes)
    assert any("AI Assistants" in n for n in notes)


def test_401_hint(ga, monkeypatch):
    def expired(url, kw):
        raise ga.omlib.OMError("API error 401: Request had invalid authentication credentials.")
    calls = fake_api(monkeypatch, ga, expired)
    with pytest.raises(ga.omlib.OMError, match="expired"):
        ga.main(["channels", "--property", "42"])
    assert len(calls) == 1  # 401 is not retried


def test_missing_credentials_subprocess(tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}
    r = subprocess.run([sys.executable, str(SCRIPT), "organic", "--property", "1"], capture_output=True, text=True,
                       env=env)
    assert r.returncode == 2 and len(r.stderr.strip().splitlines()) == 1 and "credentials" in r.stderr


def test_help_subprocess():
    r = subprocess.run([sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True)
    assert r.returncode == 0 and "keyEvents" in r.stdout and "landing-pages" in r.stdout
