"""Offline tests for skills/ads-strategy/scripts/wasted_spend.py."""
from __future__ import annotations

import csv
import json

import pytest

from conftest import load_script

ws = load_script("ads-strategy", "wasted_spend")

GOOGLE = """Search terms report
"1 November 2026 - 30 November 2026"
Search term,Match type,Campaign,Ad group,Currency code,Clicks,Impr.,Cost,Conversions
dentist pune,Exact match,Search - Non-Brand,General,INR,120,2000,"₹12,000.00",10.00
dentist jobs pune,Phrase match,Search - Non-Brand,General,INR,40,500,"₹4,000.00",0.00
free dental checkup pune,Broad match,Search - Non-Brand,General,INR,60,800,"₹5,000.00",0.00
free teeth cleaning,Broad match,Search - Non-Brand,General,INR,30,400,"₹2,600.00",0.00
root canal cost,Phrase match,Search - Non-Brand,General,INR,30,300,"₹4,500.00",1.00
how to whiten teeth at home,Broad match,Search - Non-Brand,General,INR,5,100,₹300.00,0.00
दांत दर्द का इलाज मुफ्त,Broad match,Search - Non-Brand,General,INR,26,200,"₹2,800.00",0.00
Total: Search terms,,,,,311,4300,"₹31,200.00",11.00
"""


def write(tmp_path, text, name="export.csv", encoding="utf-8"):
    p = tmp_path / name
    p.write_text(text, encoding=encoding)
    return str(p)


def test_parse_number():
    assert ws.parse_number("₹1,23,456.78") == 123456.78
    assert ws.parse_number("$1,234") == 1234
    assert ws.parse_number("R$ 1.234,56", decimal_comma=True) == 1234.56
    assert ws.parse_number("€ 12,5", decimal_comma=True) == 12.5
    assert ws.parse_number("--") == 0
    assert ws.parse_number("") == 0
    assert ws.parse_number("(12.00)") == -12


def test_google_export_flags_and_summary(tmp_path, capsys):
    src = write(tmp_path, GOOGLE)
    out, neg = tmp_path / "flagged.csv", tmp_path / "neg.csv"
    assert ws.main([src, "--target-cpa", "1000", "--out", str(out), "--negatives", str(neg), "--days", "30"]) == 0
    summary = json.loads(capsys.readouterr().out)
    assert summary["currency"] == "INR"
    assert summary["rows"] == 7  # title lines and the total row skipped
    assert summary["total_spend"] == 31200
    assert summary["multiplier"] == 3.0 and summary["min_clicks"] == 25
    assert summary["zero_conv_threshold"] == 3000
    rows = {r["term"]: r for r in csv.DictReader(out.open(encoding="utf-8"))}
    # zero conversions, >= 3x CPA, 40 clicks -> MEDIUM (needs 50+ clicks for HIGH)
    assert "zero-conv" in rows["dentist jobs pune"]["flags"]
    assert rows["dentist jobs pune"]["confidence"] == "MEDIUM"
    assert "intent:Job or career searches" in rows["dentist jobs pune"]["flags"]
    assert rows["free dental checkup pune"]["confidence"] == "HIGH"
    # under the threshold but irrelevant intent -> flagged only by intent
    assert rows["how to whiten teeth at home"]["flags"] == "intent:Informational intent"
    assert rows["दांत दर्द का इलाज मुफ्त"]["theme"] == "Free or cheap intent"
    # CPA 4,500 > 3x 1,000 -> review, not kill
    assert "high-cpa" in rows["root canal cost"]["flags"]
    assert "not a pause rule" in rows["root canal cost"]["note"]
    assert "sample size" in rows["root canal cost"]["note"]
    assert all(r["action"] == "review" for r in rows.values())
    assert "dentist pune" not in rows
    assert summary["flagged_share"] == round(summary["flagged_spend"] / 31200, 4)
    assert "est_monthly_savings" in summary
    negs = list(csv.DictReader(neg.open(encoding="utf-8")))
    assert list(negs[0].keys()) == ["Keyword", "Match Type", "Campaign", "Ad Group", "Spend Wasted", "Clicks", "Theme"]
    kw = {n["Keyword"]: n for n in negs}
    assert kw["free"]["Match Type"] == "Phrase" and kw["free"]["Theme"] == "Free or cheap intent"
    assert float(kw["free"]["Spend Wasted"]) == 7600
    # n-grams from converting terms are never suggested
    assert "dentist" not in kw and "pune" not in kw
    assert "dentist jobs pune" in kw and kw["dentist jobs pune"]["Match Type"] == "Exact"


def test_average_cpa_used_without_target(tmp_path, capsys):
    ws.main([write(tmp_path, GOOGLE)])
    s = json.loads(capsys.readouterr().out)
    assert s["cpa_source"].startswith("export average")
    assert s["cpa_used"] == round(31200 / 11, 2)


def test_protect_words(tmp_path, capsys):
    out = tmp_path / "f.json"
    ws.main([write(tmp_path, GOOGLE), "--target-cpa", "1000", "--protect", "free", "--out", str(out)])
    s = json.loads(capsys.readouterr().out)
    assert all("free" not in n["Keyword"] for n in s["top_negatives"])
    rows = json.loads(out.read_text())
    assert any("protected" in r["note"] for r in rows if "free" in r["term"])


def test_meta_spanish_decimal_comma_and_map(tmp_path, capsys):
    text = ("Nombre del conjunto de anuncios;Importe gastado (EUR);Resultados;Clics en el enlace;Impresiones\n"
            "Lookalike 5%;1.250,50;0;40;9000\n"
            "Intereses gratis;300,00;0;30;5000\n"
            "Retargeting;800,00;8;200;4000\n")
    src = write(tmp_path, text)
    out = tmp_path / "f.json"
    assert ws.main([src, "--decimal-comma", "--out", str(out)]) == 0
    s = json.loads(capsys.readouterr().out)
    assert s["campaign_type"] == "meta-feed" and s["currency"] == "EUR"
    assert s["total_spend"] == 2350.5
    assert s["ngrams"].startswith("skipped")
    rows = {r["term"]: r for r in json.loads(out.read_text())}
    assert "zero-conv" in rows["Lookalike 5%"]["flags"]  # 1250.5 >= 2.5 x 293.81
    assert "zero-conv" not in rows["Intereses gratis"]["flags"]
    assert rows["Intereses gratis"]["theme"] == "Free or cheap intent"
    # --map by hand
    ws.main([src, "--decimal-comma", "--map", "term=Nombre del conjunto de anuncios",
             "--map", "conversions=Resultados", "--min-spend", "100"])
    assert json.loads(capsys.readouterr().out)["zero_conv_threshold"] == 100


def test_utf16_tab_export(tmp_path, capsys):
    text = "Search term\tClicks\tCost\tConversions\nfoo bar\t30\t$1,000.00\t0\nbaz\t10\t$500.00\t5\n"
    p = tmp_path / "e.csv"
    p.write_bytes(text.encode("utf-16"))
    ws.main([str(p)])
    assert json.loads(capsys.readouterr().out)["total_spend"] == 1500


def test_no_conversions_stops(tmp_path):
    src = write(tmp_path, "Search term,Cost,Conversions,Clicks\na,10,0,5\nb,20,0,9\n")
    with pytest.raises(ws.omlib.OMError, match="tracking"):
        ws.main([src])


def test_missing_columns_and_bad_map(tmp_path):
    src = write(tmp_path, "Foo,Bar\n1,2\n")
    with pytest.raises(ws.omlib.OMError):
        ws.main([src, "--target-cpa", "5"])
    src = write(tmp_path, GOOGLE)
    with pytest.raises(ws.omlib.OMError, match="no such column"):
        ws.main([src, "--map", "cost=Nope"])


def test_patterns_file_and_online_only(tmp_path, capsys):
    pats = tmp_path / "p.json"
    pats.write_text(json.dumps({"Competitor terms": ["smileco"], "Job or career searches": []}))
    text = ("Search term,Cost,Conversions,Clicks\nsmileco dentist,100,0,3\ndentist jobs,100,0,3\n"
            "dentist near me,100,0,3\nimplants,1000,5,100\n")
    out = tmp_path / "f.json"
    ws.main([write(tmp_path, text), "--patterns", str(pats), "--online-only", "--out", str(out)])
    capsys.readouterr()
    rows = {r["term"]: r for r in json.loads(out.read_text())}
    assert rows["smileco dentist"]["theme"] == "Competitor terms"
    assert "dentist jobs" not in rows
    assert rows["dentist near me"]["theme"] == "Geographic irrelevance"


def test_print_patterns(capsys):
    ws.main(["--print-patterns"])
    data = json.loads(capsys.readouterr().out)
    assert "gratis" in data["Free or cheap intent"] and "नौकरी" in data["Job or career searches"]
