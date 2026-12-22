"""Tests for skills/keyword-research/scripts/autocomplete.py (fetch is faked; no network)."""
import json

import pytest

from conftest import load_script

ac = load_script("keyword-research", "autocomplete")


def fake_response(payload, charset="UTF-8", status=200):
    body = json.dumps(payload, ensure_ascii=False).encode(charset)
    return ac.omlib.Response("u", "u", status, {"content-type": f"text/javascript; charset={charset}"}, body)


def test_build_queries_modifiers_and_expand():
    qs = ac.build_queries("dentist", "en", True, "a-z")
    texts = [q for q, _ in qs]
    assert texts[0] == "dentist"
    assert "how dentist" in texts and "dentist near me" in texts and "dentist cost" in texts
    assert "dentist a" in texts and "dentist z" in texts
    assert len(texts) == 1 + len(ac.MODIFIERS["en"]) + 26
    hi = [q for q, _ in ac.build_queries("dant dard", "hi", True, None)]
    assert "dant dard kaise" in hi and "sabse achha dant dard" in hi
    assert [q for q, _ in ac.build_queries("x", "zz", True, None)] == ["x"]  # unknown language: seed only


def test_parse_latin1_charset():
    r = fake_response(["como", ["cómo hacer", "cómo está"]], charset="ISO-8859-1")
    assert ac.parse_response(r) == ["cómo hacer", "cómo está"]


def test_parse_bad_shape():
    with pytest.raises(ac.omlib.OMError):
        ac.parse_response(ac.omlib.Response("u", "u", 200, {}, b"<html>nope</html>"))


def test_collect_dedupes_and_labels(monkeypatch):
    calls = []

    def fake_fetch(url, **kw):
        calls.append(url)
        assert "client=firefox" in url and "hl=es" in url and "gl=mx" in url
        if "q=c%C3%B3mo" in url:
            return fake_response(["cómo dentista", ["Dentista  Cerca", "dentista precio"]])
        return fake_response(["dentista", ["dentista cerca", "dentista 24 horas"]])

    monkeypatch.setattr(ac.omlib, "fetch", fake_fetch)
    slept = []
    rows, stats = ac.collect(["dentista"], hl="es", gl="mx", mod_lang="es", questions=True, expand=None,
                             youtube=False, delay=1.0, max_requests=2, sleep=slept.append)
    assert stats["requests"] == 2 and "max-requests" in stats["stopped"]
    assert slept == [1.0]
    assert [r["keyword"] for r in rows] == ["dentista cerca", "dentista 24 horas", "dentista precio"]
    assert rows[2]["modifier"] == "cómo" and rows[0]["source"] == "autocomplete"
    assert rows[0]["language"] == "es" and rows[0]["country"] == "mx"


def test_rate_limit_stops(monkeypatch):
    monkeypatch.setattr(ac.omlib, "fetch", lambda url, **kw: ac.omlib.Response(url, url, 429, {}, b""))
    rows, stats = ac.collect(["a", "b"], hl="en", gl=None, mod_lang="en", questions=False, expand=None,
                             youtube=False, delay=1, max_requests=10, sleep=lambda s: None)
    assert rows == [] and "429" in stats["stopped"] and stats["requests"] == 1


def test_main_csv(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(ac.omlib, "fetch", lambda url, **kw: fake_response(["x", ["root canal cost pune"]]))
    monkeypatch.setattr(ac.time, "sleep", lambda s: None)
    out = tmp_path / "ac.csv"
    assert ac.main(["root canal", "--hl", "en", "--gl", "in", "--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8").splitlines()
    assert text[0] == "keyword,seed,modifier,query,rank,language,country,source"
    assert text[1].startswith("root canal cost pune,root canal,")


def test_main_needs_seed():
    with pytest.raises(ac.omlib.OMError):
        ac.main([])
