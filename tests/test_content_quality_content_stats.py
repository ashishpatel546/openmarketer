"""Tests for skills/content-quality/scripts/content_stats.py (local files and the local test site)."""
import json
from pathlib import Path

from conftest import load_script

cs = load_script("content-quality", "content_stats")
C = Path(__file__).resolve().parent / "fixtures" / "site" / "content"


def run(tmp_path, *args):
    out = tmp_path / "o.json"
    assert cs.main([*map(str, args), "--out", str(out)]) == 0
    return json.loads(out.read_text(encoding="utf-8"))


def test_html_stats_keyword_hidden_and_tells(tmp_path):
    d = run(tmp_path, C / "page-a.html", "--keyword", "root canal")["documents"][0]
    assert d["language"] == "en" and d["language_source"] == "html lang"
    assert d["paragraphs"] == 4 and d["sentences"] == 8
    assert "cheap root canal pune" in d["hidden_text"][0]
    assert d["words"] < 110 and isinstance(d["flesch_reading_ease"], float)
    assert d["heading_issues"] == ["skipped from H1 to H3 at 'How much does it cost?'"]
    k = d["keywords"][0]
    assert k["in_title"] and k["in_h1"] and k["in_first_100_words"] and k["in_meta_description"]
    assert k["count"] == 3 and k["first_position"] == 1  # "canals" is another word
    tells = d["ai_tell_hints"]["by_category"]
    assert tells["opener"]["in today's fast-paced world"] == 1 and tells["vocabulary"]["delve"] == 1
    assert "hints" in d["ai_tell_hints"]["label"]


def test_near_duplicates_and_templated_metadata(tmp_path):
    r = run(tmp_path, C / "page-a.html", C / "page-b.html", C / "page-c.html", "--dup-threshold", "0.6")
    pairs = r["near_duplicates"]
    assert len(pairs) == 1 and {Path(pairs[0]["a"]).name, Path(pairs[0]["b"]).name} == {"page-a.html", "page-b.html"}
    assert pairs[0]["jaccard"] > 0.7
    shapes = r["templated_metadata"]["shared_shapes"]
    assert any(s["field"] == "meta_description" and s["where"] == "closing" and s["pages"] == 3 for s in shapes)
    assert any(s["field"] == "title" and s["where"] == "opening" for s in shapes)


def test_non_english_skips_readability(tmp_path):
    d = run(tmp_path, C / "hindi.md", "--lang", "hi")["documents"][0]
    assert d["flesch_reading_ease"] is None and "skipped" in d["readability_note"]
    assert d["title"] == "दांत दर्द का इलाज" and d["headings"][0]["level"] == 1
    assert d["sentences"] == 3 and d["words"] > 10


def test_text_invisible_chars_and_guess(tmp_path):
    d = run(tmp_path, C / "draft.txt")["documents"][0]
    assert d["invisible_characters"] == {"U+200B": 1}
    assert d["paragraphs"] == 2 and d["ai_tell_hints"]["em_dashes"] == 1
    assert d["ai_tell_hints"]["by_category"]["vocabulary"] == {"seamless": 1, "robust": 1}
    assert d["language"] is None and "pass --lang en" in d["readability_note"]


def test_url_and_csv(site, tmp_path):
    out = tmp_path / "s.csv"
    assert cs.main([site + "/", site + "/missing.html", "--allow-private", "--keyword", "dentist",
                    "--out", str(out)]) == 0
    lines = out.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("input,title,language,words") and len(lines) == 2
    assert "kw:dentist:count" in lines[0]


def test_syllables_and_flesch():
    assert cs.syllables("cat") == 1 and cs.syllables("water") == 2 and cs.syllables("table") == 2
    r = cs.readability(["The cat sat on the mat."], cs.words_of("The cat sat on the mat."))
    assert r["flesch_reading_ease"] > 100
