#!/usr/bin/env python3
"""Turn a self-contained HTML report into a PDF with an installed Chrome, Chromium or Edge.

Runs the browser headless with --print-to-pdf and --no-pdf-header-footer (falls back to the
older --print-to-pdf-no-header on old browsers), in a throwaway profile so an open browser
window does not get in the way. Paper size comes from the report's own @page rule (the
template uses A4); --paper a4 or --paper letter overrides it for this PDF only. The HTML
file itself is never changed.

  report_pdf.py reports/2027-01-31-monthly-report.html
  report_pdf.py report.html --out reports/report.pdf --paper letter --timeout 90
  report_pdf.py report.html --browser "/path/to/chrome"   # or set OM_CHROME

Browser search order: --browser, $OM_CHROME, PATH names (google-chrome, google-chrome-stable,
chromium, chromium-browser, msedge, microsoft-edge, chrome), then the usual install folders
on macOS (/Applications/Google Chrome.app ...), Windows (Program Files, LocalAppData) and Linux.

No browser found: exits 2 with the manual route (open the HTML in a browser, Print, Save as
PDF, margins None, background graphics on).

Output: JSON with the PDF path, size, page count and browser used; the PDF next to the HTML
unless --out is given.
"""
from __future__ import annotations

import argparse
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

PATH_NAMES = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge",
              "microsoft-edge", "microsoft-edge-stable", "chrome"]
MAC_APPS = ["Google Chrome.app/Contents/MacOS/Google Chrome", "Chromium.app/Contents/MacOS/Chromium",
            "Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary"]
WIN_PATHS = [r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe",
             r"Chromium\Application\chrome.exe"]
LINUX_PATHS = ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
               "/usr/bin/microsoft-edge", "/snap/bin/chromium", "/opt/google/chrome/chrome"]
MANUAL = ("open the HTML file in Chrome, Edge or Safari, Print, choose 'Save as PDF', set margins to None "
          "and turn on background graphics")
# Flags checked against https://developer.chrome.com/docs/automation-and-testing/headless-cli
# (last checked 2026-12-22): --headless, --print-to-pdf=<path>, --no-pdf-header-footer
# (older builds: --print-to-pdf-no-header).
NO_HEADER = "--no-pdf-header-footer"
OLD_NO_HEADER = "--print-to-pdf-no-header"


def candidates(system: str | None = None, env: dict | None = None) -> list[str]:
    """Install locations to try for this OS, most likely first."""
    system = system or platform.system()
    env = os.environ if env is None else env
    out = []
    if system == "Darwin":
        for root in ("/Applications", str(pathlib.Path.home() / "Applications")):
            out += [f"{root}/{a}" for a in MAC_APPS]
    elif system == "Windows":
        for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
            if env.get(var):
                out += [str(pathlib.PureWindowsPath(env[var]) / p) for p in WIN_PATHS]
    else:
        out += LINUX_PATHS
    return out


def find_browser(explicit: str | None = None) -> str | None:
    if explicit:
        p = shutil.which(explicit) or (explicit if pathlib.Path(explicit).is_file() else None)
        if not p:
            raise omlib.OMError(f"browser not found at {explicit}")
        return p
    env = os.environ.get("OM_CHROME")
    if env and (shutil.which(env) or pathlib.Path(env).is_file()):
        return shutil.which(env) or env
    for name in PATH_NAMES:
        p = shutil.which(name)
        if p:
            return p
    for c in candidates():
        if pathlib.Path(c).is_file():
            return c
    return None


def paper_css(paper: str) -> str:
    size = {"a4": "A4", "letter": "letter"}[paper]
    return f"<style>@page {{ size: {size}; }}</style>"


def with_paper(html: str, paper: str) -> str:
    """Add an @page size rule after everything else so it wins over the report's own."""
    css = paper_css(paper)
    m = re.search(r"</body\s*>", html, re.I)
    return html[:m.start()] + css + html[m.start():] if m else html + css


def build_cmd(browser: str, src: pathlib.Path, pdf: pathlib.Path, profile: str, old_flag: bool = False) -> list[str]:
    return [browser, "--headless", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
            "--disable-extensions", f"--user-data-dir={profile}", OLD_NO_HEADER if old_flag else NO_HEADER,
            f"--print-to-pdf={pdf}", src.resolve().as_uri()]


def count_pages(pdf: pathlib.Path) -> int | None:
    try:
        data = pdf.read_bytes()
    except OSError:
        return None
    n = len(re.findall(rb"/Type\s*/Page(?![s\w])", data))
    return n or None


def render(browser: str, src: pathlib.Path, pdf: pathlib.Path, timeout: float) -> str:
    """Run the browser; return the header flag that worked."""
    pdf.parent.mkdir(parents=True, exist_ok=True)
    last = ""
    for old in (False, True):
        if pdf.exists():
            pdf.unlink()
        with tempfile.TemporaryDirectory(prefix="om-chrome-") as profile:
            cmd = build_cmd(browser, src, pdf, profile, old_flag=old)
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                raise omlib.OMError(f"the browser took longer than {timeout:g}s (raise --timeout, or {MANUAL})")
            except OSError as e:
                raise omlib.OMError(f"could not start {browser}: {e}")
        if pdf.exists() and pdf.stat().st_size > 0:
            return OLD_NO_HEADER if old else NO_HEADER
        last = (res.stderr or res.stdout or "").strip().splitlines()[-1:] or [f"exit code {res.returncode}"]
        last = last[0]
    raise omlib.OMError(f"the browser made no PDF ({last}); {MANUAL}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", help="self-contained HTML report")
    ap.add_argument("--out", help="PDF path (default: next to the HTML, same name)")
    ap.add_argument("--paper", choices=["auto", "a4", "letter"], default="auto",
                    help="auto keeps the report's @page size (A4 in the template); letter for the US and Canada")
    ap.add_argument("--timeout", type=float, default=60, help="seconds to wait for the browser (default 60)")
    ap.add_argument("--browser", help="path or command name of Chrome, Chromium or Edge")
    a = ap.parse_args(argv)

    src = pathlib.Path(a.html)
    if not src.is_file():
        raise omlib.OMError(f"no such file: {a.html}")
    pdf = pathlib.Path(a.out) if a.out else src.with_suffix(".pdf")
    browser = find_browser(a.browser)
    if not browser:
        raise omlib.OMError(f"no Chrome, Chromium or Edge found (install one, or pass --browser PATH). "
                            f"Manual PDF: {MANUAL}")
    tmp = None
    try:
        target = src
        if a.paper != "auto":
            html = src.read_text(encoding="utf-8", errors="replace")
            # same folder, so relative images still resolve
            tmp = src.with_name(f".{src.stem}.om-print.html")
            tmp.write_text(with_paper(html, a.paper), encoding="utf-8")
            target = tmp
        flag = render(browser, target, pdf, a.timeout)
    finally:
        if tmp and tmp.exists():
            tmp.unlink()
    print(f"wrote {pdf}", file=sys.stderr)
    omlib.emit({"pdf": str(pdf), "bytes": pdf.stat().st_size, "pages": count_pages(pdf), "browser": browser,
                "paper": a.paper, "header_footer_flag": flag,
                "check": "open the PDF and look at every page for overflow before sending it"})
    return 0


if __name__ == "__main__":
    omlib.run(main)
