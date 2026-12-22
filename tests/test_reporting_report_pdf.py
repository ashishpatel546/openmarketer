"""Offline tests for skills/reporting/scripts/report_pdf.py (browser detection and subprocess mocked)."""
from __future__ import annotations

import json
import subprocess
from types import SimpleNamespace

import pytest

from conftest import load_script

rp = load_script("reporting", "report_pdf")
HTML = "<!doctype html><html><head><style>@page{size:A4;margin:0}</style></head><body><p>Hi</p></body></html>"


@pytest.fixture
def report(tmp_path):
    p = tmp_path / "2027-01-31-monthly-report.html"
    p.write_text(HTML, encoding="utf-8")
    return p


def fake_run(calls, fail_new_flag=False, seen_html=None):
    def run(cmd, **kw):
        assert isinstance(cmd, list) and "shell" not in kw
        calls.append(cmd)
        if seen_html is not None:
            src = cmd[-1].replace("file://", "")
            seen_html.append(open(src, encoding="utf-8").read())
        if fail_new_flag and rp.NO_HEADER in cmd:
            return SimpleNamespace(returncode=1, stdout="", stderr="unknown flag")
        out = next(c.split("=", 1)[1] for c in cmd if c.startswith("--print-to-pdf="))
        open(out, "wb").write(b"%PDF-1.4\n1 0 obj<</Type /Pages>>\n2 0 obj<</Type /Page>>\n3 0 obj<</Type /Page>>\n")
        return SimpleNamespace(returncode=0, stdout="", stderr="")
    return run


def test_converts_with_current_flags(report, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: "/fake/chrome")
    monkeypatch.setattr(rp.subprocess, "run", fake_run(calls))
    assert rp.main([str(report)]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["pdf"] == str(report.with_suffix(".pdf")) and out["pages"] == 2
    cmd = calls[0]
    assert cmd[0] == "/fake/chrome" and "--headless" in cmd and "--no-pdf-header-footer" in cmd
    assert any(c.startswith("--user-data-dir=") for c in cmd)
    assert cmd[-1] == report.resolve().as_uri()
    assert out["header_footer_flag"] == "--no-pdf-header-footer"


def test_falls_back_to_old_flag(report, monkeypatch, capsys):
    calls = []
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: "/fake/chrome")
    monkeypatch.setattr(rp.subprocess, "run", fake_run(calls, fail_new_flag=True))
    rp.main([str(report), "--out", str(report.parent / "out" / "r.pdf")])
    assert len(calls) == 2 and "--print-to-pdf-no-header" in calls[1]
    assert json.loads(capsys.readouterr().out)["header_footer_flag"] == "--print-to-pdf-no-header"


def test_paper_override_uses_temp_copy(report, monkeypatch, capsys):
    calls, seen = [], []
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: "/fake/chrome")
    monkeypatch.setattr(rp.subprocess, "run", fake_run(calls, seen_html=seen))
    rp.main([str(report), "--paper", "letter"])
    assert "@page { size: letter; }</style></body>" in seen[0]
    assert report.read_text(encoding="utf-8") == HTML  # original untouched
    assert not list(report.parent.glob(".*.om-print.html"))  # temp copy removed
    assert rp.with_paper("<p>x</p>", "a4").endswith("size: A4; }</style>")


def test_no_browser_gives_manual_route(report, monkeypatch):
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: None)
    with pytest.raises(rp.omlib.OMError, match="Save as PDF.*margins to None.*background graphics"):
        rp.main([str(report)])


def test_no_browser_exit_code(report, monkeypatch, capsys):
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: None)
    monkeypatch.setattr(rp.sys, "argv", ["report_pdf.py", str(report)])
    with pytest.raises(SystemExit) as e:
        rp.omlib.run(rp.main)
    assert e.value.code == 2 and "Save as PDF" in capsys.readouterr().err


def test_timeout(report, monkeypatch):
    def boom(cmd, **kw):
        raise subprocess.TimeoutExpired(cmd, kw.get("timeout"))
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: "/fake/chrome")
    monkeypatch.setattr(rp.subprocess, "run", boom)
    with pytest.raises(rp.omlib.OMError, match="longer than 5s"):
        rp.main([str(report), "--timeout", "5"])


def test_no_pdf_made(report, monkeypatch):
    monkeypatch.setattr(rp, "find_browser", lambda explicit=None: "/fake/chrome")
    monkeypatch.setattr(rp.subprocess, "run", lambda cmd, **kw: SimpleNamespace(returncode=1, stdout="",
                                                                               stderr="crash"))
    with pytest.raises(rp.omlib.OMError, match="no PDF.*crash"):
        rp.main([str(report)])


def test_missing_html(tmp_path):
    with pytest.raises(rp.omlib.OMError, match="no such file"):
        rp.main([str(tmp_path / "nope.html")])


def test_find_browser_path_and_install_dirs(monkeypatch, tmp_path):
    monkeypatch.delenv("OM_CHROME", raising=False)
    monkeypatch.setattr(rp.shutil, "which", lambda n: "/usr/bin/chromium" if n == "chromium" else None)
    assert rp.find_browser() == "/usr/bin/chromium"
    # nothing on PATH: falls back to install folders
    exe = tmp_path / "chrome"
    exe.write_text("")
    monkeypatch.setattr(rp.shutil, "which", lambda n: None)
    monkeypatch.setattr(rp, "candidates", lambda: [str(tmp_path / "missing"), str(exe)])
    assert rp.find_browser() == str(exe)
    monkeypatch.setattr(rp, "candidates", lambda: [])
    assert rp.find_browser() is None
    monkeypatch.setenv("OM_CHROME", str(exe))
    assert rp.find_browser() == str(exe)
    with pytest.raises(rp.omlib.OMError):
        rp.find_browser(str(tmp_path / "nope"))


def test_candidates_per_os():
    mac = rp.candidates("Darwin")
    assert "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" in mac
    assert any("Microsoft Edge.app" in c for c in mac)
    win = rp.candidates("Windows", {"PROGRAMFILES": r"C:\Program Files", "LOCALAPPDATA": r"C:\Users\a\AppData\Local"})
    assert r"C:\Program Files\Google\Chrome\Application\chrome.exe" in win
    assert r"C:\Program Files\Microsoft\Edge\Application\msedge.exe" in win
    assert "/usr/bin/google-chrome" in rp.candidates("Linux")
