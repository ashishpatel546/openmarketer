"""Shared pytest fixtures: a local test website and import helpers for skill scripts.

Tests never touch the internet. `site` serves tests/fixtures/site/ on 127.0.0.1 with a few
special routes (redirects, a loop, a 500) and replaces {BASE} in .xml/.txt files with its URL.
Scripts that fetch must be called with allow_private=True (or --allow-private) against it.
"""
from __future__ import annotations

import importlib.util
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(__file__).resolve().parent / "fixtures" / "site"

REDIRECTS = {"/old-page": "/about.html", "/hop1": "/hop2", "/hop2": "/about.html",
             "/loop1": "/loop2", "/loop2": "/loop1"}


class _Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep test output quiet
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in REDIRECTS:
            self.send_response(301)
            self.send_header("Location", REDIRECTS[path])
            self.end_headers()
            return
        if path == "/error500":
            self.send_error(500)
            return
        if path.endswith((".xml", ".txt")):
            f = SITE / path.lstrip("/")
            if f.is_file():
                body = f.read_text().replace("{BASE}", self.server.base).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/xml" if path.endswith(".xml") else "text/plain")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
        super().do_GET()


@pytest.fixture(scope="session")
def site():
    """Base URL (no trailing slash) of the local test site."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_Handler, directory=str(SITE)))
    server.base = f"http://127.0.0.1:{server.server_address[1]}"
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    yield server.base
    server.shutdown()


def load_script(skill: str, name: str, pack: str = "skills"):
    """Import skills/<skill>/scripts/<name>.py as a module (its folder goes on sys.path for omlib)."""
    folder = ROOT / pack / skill / "scripts"
    sys.path.insert(0, str(folder))
    try:
        spec = importlib.util.spec_from_file_location(f"{skill.replace('-', '_')}_{name}", folder / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.remove(str(folder))


@pytest.fixture
def omlib():
    sys.path.insert(0, str(ROOT / "scripts" / "lib"))
    try:
        import omlib as mod
        yield mod
    finally:
        sys.path.remove(str(ROOT / "scripts" / "lib"))


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    """A minimal .openmarketer workspace with one active client; cwd is set to its parent."""
    ws = tmp_path / ".openmarketer"
    client = ws / "clients" / "test-clinic"
    client.mkdir(parents=True)
    (ws / "config.json").write_text('{"version":1,"active_client":"test-clinic","clients":["test-clinic"]}')
    (client / "profile.md").write_text("---\nname: Test Clinic\n---\n")
    monkeypatch.chdir(tmp_path)
    return client
