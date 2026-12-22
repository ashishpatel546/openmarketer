"""Offline tests for skills/whatsapp-business/scripts/wa_link.py."""
from __future__ import annotations

import csv
import json
import sys
import types
import urllib.parse

import pytest

from conftest import load_script

wa = load_script("whatsapp-business", "wa_link")

# the worked example in references/entry-points.md
DOC_LINK = ("https://wa.me/919876543210?text=%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87%2C%20%E0%A4%AE"
            "%E0%A5%81%E0%A4%9D%E0%A5%87%20NEET%20%E0%A4%AC%E0%A5%88%E0%A4%9A%20%E0%A4%95%E0%A5%80%20%E0%A4%AB%E0"
            "%A4%BC%E0%A5%80%E0%A4%B8%20%E0%A4%9C%E0%A4%BE%E0%A4%A8%E0%A4%A8%E0%A5%80%20%E0%A4%B9%E0%A5%88%20%28"
            "WEB%29")


@pytest.mark.parametrize("raw,cc,expected", [
    ("+91 98765 43210", None, "919876543210"),
    ("0091-98765-43210", None, "919876543210"),
    ("098765 43210", "91", "919876543210"),
    ("98765 43210", "+91", "919876543210"),
    ("919876543210", "91", "919876543210"),
    ("(11) 98765-4321", "55", "5511987654321"),
    ("0812-3456-7890", "62", "6281234567890"),
    ("+52 1 55 1234 5678", None, "5215512345678"),
])
def test_normalize_phone(raw, cc, expected):
    assert wa.normalize_phone(raw, cc) == expected


@pytest.mark.parametrize("raw,cc", [("098765 43210", None), ("9876543210", None), ("+91 123", None), ("", None),
                                    ("+1 234 567 890 123 456 78", None)])
def test_normalize_phone_errors(raw, cc):
    with pytest.raises(wa.omlib.OMError):
        wa.normalize_phone(raw, cc)


def test_doc_example_matches(capsys):
    assert wa.main(["--phone", "+91 98765 43210", "--text", "नमस्ते, मुझे NEET बैच की फ़ीस जाननी है",
                    "--code", "web"]) == 0
    rec = json.loads(capsys.readouterr().out)
    assert rec["link"] == DOC_LINK
    assert rec["message"].endswith(" (WEB)") and rec["code"] == "WEB"


def test_arabic_emoji_newline_and_no_duplicate_code():
    rec = wa.one("971501234567", "مرحبا 👋\nأريد حجز (GBP)", "gbp")
    assert rec["message"].count("(GBP)") == 1
    q = rec["link"].split("?text=", 1)[1]
    assert "%0A" in q and "%F0%9F%91%8B" in q
    assert urllib.parse.unquote(q) == rec["message"]
    assert wa.one("971501234567", "", "")["link"] == "https://wa.me/971501234567"
    assert "no source code" in wa.one("971501234567", "hi", "")["warnings"]


def test_bad_code():
    assert wa.normalize_code("qr shop") == "QR-SHOP"
    assert wa.normalize_code("flyer_oct") == "FLYER-OCT"


def test_batch_csv(tmp_path, capsys):
    src = tmp_path / "e.csv"
    src.write_text("source,message,code,phone\n"
                   "website,\"Hi, I want to book a cleaning\",,\n"
                   "gbp,Namaste\\nAppointment chahiye,,\n"
                   "qr counter,Olá! Quero saber o preço,,+55 11 98765-4321\n"
                   "bad,Hello,,0123\n", encoding="utf-8")
    out = tmp_path / "links.csv"
    assert wa.main(["--csv", str(src), "--phone", "+91 98765 43210", "--out", str(out),
                    "--qr-dir", str(tmp_path / "qr")]) == 0
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert [r["code"] for r in rows[:3]] == ["WEBSITE", "GBP", "QR-COUNTER"]
    assert rows[0]["link"].startswith("https://wa.me/919876543210?text=Hi%2C%20I%20want")
    assert "%0A" in rows[1]["link"]
    assert rows[2]["phone"] == "5511987654321" and "Ol%C3%A1" in rows[2]["link"]
    assert rows[3]["link"] == "" and "row 5" in rows[3]["warnings"]
    err = capsys.readouterr().err
    assert "segno" in err or "wrote" in err  # QR either made or explained, never fatal


def test_qr_without_segno(tmp_path, capsys, monkeypatch):
    monkeypatch.setitem(sys.modules, "segno", None)  # import fails
    assert wa.main(["--phone", "+919876543210", "--text", "hi", "--code", "IG", "--qr", str(tmp_path / "q.png")]) == 0
    io = capsys.readouterr()
    assert "pip install segno" in io.err and "https://wa.me/" in io.err
    assert json.loads(io.out)["qr_file"] == ""
    assert not (tmp_path / "q.png").exists()


def test_qr_with_fake_segno(tmp_path, monkeypatch, capsys):
    saved = {}

    class QR:
        def save(self, path, **kw):
            saved["path"] = path
            open(path, "w").write("<svg/>")

    monkeypatch.setitem(sys.modules, "segno", types.SimpleNamespace(make=lambda data, error: QR()))
    out = tmp_path / "q.svg"
    wa.main(["--phone", "+919876543210", "--code", "QR-SHOP", "--qr", str(out)])
    assert saved["path"] == str(out) and out.exists()
    assert json.loads(capsys.readouterr().out)["qr_file"] == str(out)


def test_needs_phone():
    with pytest.raises(wa.omlib.OMError):
        wa.main(["--text", "hi"])
    with pytest.raises(wa.omlib.OMError):
        wa.main(["--phone", "+919876543210", "--qr", "x.jpg"])
