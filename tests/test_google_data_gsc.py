"""Offline tests for skills/google-data/scripts/gsc.py (saved Search Console responses, no network)."""
from __future__ import annotations

import csv
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import ROOT, load_script

API = Path(__file__).resolve().parent / "fixtures" / "api"
SCRIPT = ROOT / "skills" / "google-data" / "scripts" / "gsc.py"
TOKEN = "ya29.TEST-TOKEN"


def fixture(name):
    return json.loads((API / name).read_text())


@pytest.fixture
def gsc(monkeypatch):
    mod = load_script("google-data", "gsc")
    monkeypatch.setattr(mod.gapi, "_sleep", lambda s: None)
    monkeypatch.setenv("OM_GOOGLE_ACCESS_TOKEN", TOKEN)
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


def test_date_defaults_and_previous(gsc):
    g = gsc.gapi
    s, e = g.date_range(None, None, 28, 3, today=dt.date(2026, 12, 22))
    assert (s.isoformat(), e.isoformat()) == ("2026-11-22", "2026-12-19")
    assert g.previous_period(s, e) == (dt.date(2026, 10, 25), dt.date(2026, 11, 21))
    assert g.previous_period(dt.date(2024, 2, 29), dt.date(2024, 3, 1), "year") == (dt.date(2023, 2, 28),
                                                                                     dt.date(2023, 3, 1))
    with pytest.raises(gsc.omlib.OMError):
        g.date_range("2026-12-10", "2026-12-01", 28, 3)
    with pytest.raises(gsc.omlib.OMError):
        g.date_range("12/01/2026", None, 28, 3)


def test_parse_filter(gsc):
    assert gsc.parse_filter("page~/blog/") == {"dimension": "page", "operator": "contains", "expression": "/blog/"}
    assert gsc.parse_filter("query!~brand")["operator"] == "notContains"
    assert gsc.parse_filter("country=IND") == {"dimension": "country", "operator": "equals", "expression": "ind"}
    assert gsc.parse_filter("device!=mobile")["expression"] == "MOBILE"
    assert gsc.parse_filter("page=~^/en/")["operator"] == "includingRegex"
    assert gsc.parse_filter("page!=~\\?amp")["operator"] == "excludingRegex"
    for bad in ("pages~x", "page~", "query"):
        with pytest.raises(gsc.omlib.OMError):
            gsc.parse_filter(bad)


def test_pagination_with_startrow(gsc, monkeypatch):
    available = 30000

    def respond(url, kw):
        b = kw["body"]
        n = max(0, min(b["rowLimit"], available - b["startRow"]))
        return {"rows": [{"keys": [f"q{b['startRow'] + i}"], "clicks": 1, "impressions": 2, "ctr": 0.5,
                          "position": 3.0} for i in range(n)]}
    calls = fake_api(monkeypatch, gsc, respond)
    rows = gsc.search_analytics("sc-domain:example.com", TOKEN, {}, dt.date(2026, 1, 1), dt.date(2026, 1, 28),
                                ["query"], [], "web", 60000)
    assert len(rows) == 30000 and rows[-1]["query"] == "q29999"
    assert [(c["body"]["startRow"], c["body"]["rowLimit"]) for c in calls] == [(0, 25000), (25000, 25000)]
    assert calls[0]["url"] == ("https://www.googleapis.com/webmasters/v3/sites/sc-domain%3Aexample.com"
                               "/searchAnalytics/query")
    assert calls[0]["token"] == TOKEN
    calls.clear()
    rows = gsc.search_analytics("https://example.com/", TOKEN, {}, dt.date(2026, 1, 1), dt.date(2026, 1, 28),
                                ["query"], [], "web", 27000)
    assert len(rows) == 27000 and [c["body"]["rowLimit"] for c in calls] == [25000, 2000]
    assert "https%3A%2F%2Fexample.com%2F" in calls[0]["url"]


def test_query_with_compare_totals_and_quota_project(gsc, monkeypatch, capsys):
    monkeypatch.setenv("OM_GOOGLE_QUOTA_PROJECT", "my-proj")

    def respond(url, kw):
        b = kw["body"]
        recent = b["startDate"] == "2026-11-01"
        if not b["dimensions"]:
            return {"rows": [{"clicks": 100 if recent else 80, "impressions": 4000, "ctr": 0.025, "position": 7.0}]}
        return {"rows": [{"keys": ["dentist"], "clicks": 50 if recent else 40, "impressions": 900, "ctr": 0.0556,
                          "position": 4.0 if recent else 5.5}]
                + ([{"keys": ["new query"], "clicks": 5, "impressions": 50, "ctr": 0.1, "position": 9.0}]
                   if recent else [])}
    calls = fake_api(monkeypatch, gsc, respond)
    gsc.main(["query", "--site", "sc-domain:example.com", "--start", "2026-11-01", "--end", "2026-11-28",
              "--compare", "previous", "--filter", "country=ind"])
    out = json.loads(capsys.readouterr().out)
    assert out["previous"]["start"] == "2026-10-04" and out["previous"]["end"] == "2026-10-31"
    assert out["totals"]["clicks"] == 100 and out["totals_delta"]["clicks"] == 20
    dent = out["rows"][0]
    assert dent["clicks_delta"] == 10 and dent["clicks_change_pct"] == 25.0 and dent["position_delta"] == -1.5
    assert out["rows"][1]["prev_clicks"] == 0 and out["rows"][1]["clicks_change_pct"] is None
    assert all(c["params"] == {"$userProject": "my-proj"} for c in calls)
    assert calls[0]["body"]["dimensionFilterGroups"][0]["filters"][0]["expression"] == "ind"
    assert any("logging error" in n for n in out["notes"]) is False
    assert TOKEN not in json.dumps(out)


def test_logging_error_note(gsc):
    notes = gsc.notes_for(dt.date(2026, 4, 1), dt.date(2026, 4, 28), "discover")
    assert any("logging error" in n for n in notes) and any("no query" in n for n in notes)


def test_quick_wins(gsc, monkeypatch, capsys, workspace):
    fake_api(monkeypatch, gsc, lambda url, kw: fixture("google_gsc_query.json"))
    gsc.main(["quick-wins", "--site", "sc-domain:example.com", "--save"])
    out = json.loads(capsys.readouterr().out)
    assert [w["query"] for w in out["quick_wins"]] == ["dentist near me", "root canal pune", "teeth whitening cost"]
    top = out["quick_wins"][0]
    assert top["expected_ctr"] == 0.042 and top["extra_clicks_if_expected"] == 44
    assert "not Google data" in out["expected_ctr_assumption"]["note"]
    assert next((workspace / "snapshots" / "google").glob("*-gsc-quick-wins.json"))


def test_expected_ctr_curve(gsc):
    assert gsc.expected_ctr(0.5) == gsc.EXPECTED_CTR[1]
    assert gsc.expected_ctr(25) == gsc.EXPECTED_CTR[20]
    assert gsc.expected_ctr(4.5) == pytest.approx(0.07)
    assert all(gsc.EXPECTED_CTR[p] > gsc.EXPECTED_CTR[p + 1] for p in range(1, 20))


def test_inspect(gsc, monkeypatch, capsys):
    calls = fake_api(monkeypatch, gsc, lambda url, kw: fixture("google_gsc_inspect.json"))
    gsc.main(["inspect", "https://example.com/whitening", "--site", "sc-domain:example.com"])
    assert calls[0]["url"] == gsc.INSPECT
    assert calls[0]["body"] == {"inspectionUrl": "https://example.com/whitening", "siteUrl": "sc-domain:example.com",
                                "languageCode": "en-US"}
    r = json.loads(capsys.readouterr().out)["results"][0]
    assert r["verdict"] == "PASS" and r["coverage_state"] == "Submitted and indexed"
    assert r["canonical_mismatch"] is True and r["crawled_as"] == "MOBILE"
    assert r["rich_results"]["types"] == ["Breadcrumbs", "Review snippets"]
    assert r["rich_results"]["issues"][0]["severity"] == "WARNING"
    assert r["mobile_usability"]["deprecated"] is True


def test_sites_csv(gsc, monkeypatch, tmp_path):
    fake_api(monkeypatch, gsc, lambda url, kw: fixture("google_gsc_sites.json"))
    out = tmp_path / "sites.csv"
    gsc.main(["sites", "--out", str(out)])
    rows = list(csv.DictReader(out.open()))
    assert rows[0] == {"site": "sc-domain:example.com", "permission": "siteOwner"}


def test_site_from_connectors(gsc, monkeypatch, workspace, capsys):
    (workspace / "connectors.json").write_text(json.dumps(
        {"google": {"search_console": {"property": "sc-domain:clinic.example"}}}))
    calls = fake_api(monkeypatch, gsc, lambda url, kw: {"rows": []})
    gsc.main(["query", "--no-totals"])
    assert "sc-domain%3Aclinic.example" in calls[0]["url"]


def test_missing_site_and_403_hint(gsc, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    with pytest.raises(gsc.omlib.OMError, match="--site is required"):
        gsc.main(["query"])

    def denied(url, kw):
        raise gsc.omlib.OMError("API error 403: User does not have sufficient permission for site")
    fake_api(monkeypatch, gsc, denied)
    with pytest.raises(gsc.omlib.OMError, match="setup.md"):
        gsc.main(["query", "--site", "sc-domain:example.com"])


def test_missing_credentials_subprocess(tmp_path):
    env = {"PATH": "/usr/bin:/bin", "HOME": str(tmp_path)}  # no token, no service account, no gcloud
    r = subprocess.run([sys.executable, str(SCRIPT), "sites"], capture_output=True, text=True, env=env)
    assert r.returncode == 2
    lines = r.stderr.strip().splitlines()
    assert len(lines) == 1 and "no Google credentials" in lines[0] and "setup.md" in lines[0]
