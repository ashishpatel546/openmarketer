"""Tests for skills/ai-search/scripts/ai_crawlers.py (local test site; probes faked)."""
import json

from conftest import load_script

ac = load_script("ai-search", "ai_crawlers")
R = ac.omlib.Response


def robots(text, status=200):
    return R("https://x.com/robots.txt", "https://x.com/robots.txt", status,
             {"content-type": "text/plain"}, text.encode())


def test_table_is_complete():
    tokens = {c["token"] for c in ac.CRAWLERS}
    for t in ("GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot",
              "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "CCBot",
              "meta-externalagent", "Bytespider", "Amazonbot"):
        assert t in tokens
    for c in ac.CRAWLERS:
        assert c["group"] in {"training", "search", "user-triggered", "control", "other"}
        assert (c["ua"] is None) == (c["group"] == "control")
        assert c["doc"].startswith("https://") or c["token"] == "Bytespider"


def test_rfc9309_group_selection_and_longest_match():
    rt = ac.RobotsTxt("""
User-agent: *
Disallow: /private/
Allow: /private/ok$

User-agent: Applebot
Disallow: /

User-agent: gptbot
User-agent: ClaudeBot
Disallow: /
Allow: /blog/
Disallow: /blog/*.pdf$
""")
    a = lambda tok, path: rt.allowed(tok, "https://x.com" + path)[0]  # noqa: E731
    assert not a("Applebot", "/") and a("Applebot-Extended", "/")   # whole-token match, not substring
    assert not a("GPTBot", "/") and a("GPTBot", "/blog/post") and not a("ClaudeBot", "/blog/a.pdf")
    assert a("ClaudeBot", "/blog/a.pdf?x=1")                        # $ anchors the end
    assert a("PerplexityBot", "/") and not a("PerplexityBot", "/private/x") and a("PerplexityBot", "/private/ok")
    assert rt.allowed("GPTBot", "https://x.com/")[1] == "GPTBot"
    assert rt.allowed("CCBot", "https://x.com/")[1] == "*"
    assert a("GPTBot", "/robots.txt")


def test_robots_states_and_notes():
    rows, meta = ac.check_crawlers("https://x.com/", robots("", 404), [])
    assert meta["robots_state"] == "missing_allow_all" and all(r["homepage"] == "allowed" for r in rows)
    rows, meta = ac.check_crawlers("https://x.com/", robots("", 503), [])
    assert all(r["homepage"] == "blocked" for r in rows)
    rows, meta = ac.check_crawlers("https://x.com/", robots("", 429), [])
    assert all(r["homepage"] == "not_tested" for r in rows)
    text = "User-agent: *\nContent-Signal: ai-train=no\nAllow: /\n\nUser-agent: GPTBot/1.1\nUser-agent: anthropic-ai\nDisallow: /\n"
    rows, meta = ac.check_crawlers("https://x.com/", robots(text), ["/pricing"])
    by = {r["token"]: r for r in rows}
    assert by["GPTBot"]["summary"] == "blocked" and by["GPTBot"]["named_in_robots"]
    assert by["OAI-SearchBot"]["paths"] == {"/": "allowed", "/pricing": "allowed"}
    notes = " ".join(meta["notes"])
    assert "GPTBot/1.1" in notes and "anthropic-ai" in notes and "Content-Signal" in notes


def test_llms_txt(site):
    ok = ac.check_llms(site + "/ai-test/llms.txt", allow_private=True)
    assert ok["present"] and ok["first_heading"] == "Sharma Dental Care" and ok["links"] == 2
    html = ac.check_llms(site + "/about.html", allow_private=True)
    assert not html["present"] and "HTML" in html["problem"]
    missing = ac.check_llms(site + "/nope/llms.txt", allow_private=True)
    assert missing["status"] == 404 and not missing["present"]


def test_main_against_local_site(site, tmp_path, capsys):
    out = tmp_path / "ai.json"
    assert ac.main([site, "--allow-private", "--path", "/private/secret.html", "--out", str(out)]) == 0
    data = json.loads(out.read_text())
    by = {r["token"]: r for r in data["crawlers"]}
    assert data["robots_state"] == "found"
    assert by["GPTBot"]["homepage"] == "blocked"                         # fixture: GPTBot Disallow: /
    assert by["OAI-SearchBot"]["homepage"] == "allowed"                  # separate token, * group
    assert by["ClaudeBot"]["paths"]["/private/secret.html"] == "blocked"
    assert by["ClaudeBot"]["summary"] == "partly blocked"
    assert "training:" in capsys.readouterr().err
    csv_out = tmp_path / "ai.csv"
    assert ac.main([site, "--allow-private", "--out", str(csv_out)]) == 0
    assert csv_out.read_text().startswith("token,vendor,group")


def test_probe_detects_block(monkeypatch):
    def fake_fetch(url, user_agent="", **kw):
        if "GPTBot" in user_agent:
            return R(url, url, 403, {}, b"Forbidden")
        if "ClaudeBot" in user_agent:
            return R(url, url, 200, {}, b"<html>Just a moment... cf-chl</html>")
        return R(url, url, 200, {"content-type": "text/html"}, b"<html>" + b"x" * 5000 + b"</html>")
    monkeypatch.setattr(ac.omlib, "fetch", fake_fetch)
    p = ac.probe("https://x.com/", False, 0, sleep=lambda s: None)
    v = {b["token"]: b["verdict"] for b in p["bots"]}
    assert v["GPTBot"] == "blocked" and v["ClaudeBot"] == "challenge" and v["OAI-SearchBot"] == "ok"
    assert "Google-Extended" not in v
