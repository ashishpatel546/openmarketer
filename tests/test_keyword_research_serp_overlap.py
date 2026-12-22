"""Tests for skills/keyword-research/scripts/serp_overlap.py (pure computation, no network)."""
import json

import pytest

from conftest import load_script

so = load_script("keyword-research", "serp_overlap")


def urls(prefix, n, start=0):
    return [f"https://{prefix}{i}.com/page" for i in range(start, start + n)]


def test_normalise_url():
    n = so.normalise_url
    assert n("HTTPS://Example.COM:443/A%7eb?utm_source=x&id=1&gclid=2#top") == "https://example.com/A~b?id=1"
    assert n("http://example.com") == "http://example.com/"
    assert n("https://bücher.de/x") == "https://xn--bcher-kva.de/x"
    assert n("https://example.com/a/") != n("https://example.com/a")  # trailing slash kept
    for bad in ("ftp://x.com/", "https://u:p@x.com/", "https://x.com/a b", "https://x.com/%zz"):
        with pytest.raises(ValueError):
            n(bad)


def test_scores_bands_and_review():
    shared = urls("s", 7)
    serps = [
        {"keyword": "a", "urls": shared + urls("a", 3), "volume": "", "error": None},
        {"keyword": "b", "urls": shared + urls("b", 3), "volume": "", "error": None},
        {"keyword": "c", "urls": shared[:3] + urls("c", 7), "volume": "", "error": None},
        {"keyword": "short", "urls": urls("s", 4), "volume": "", "error": None},
        {"keyword": "err", "urls": urls("s", 10), "volume": "", "error": "provider down"},
    ]
    r = so.analyse(serps)
    pair = {tuple(p["keywords"]): p for p in r["pairs"]}
    assert pair[("a", "b")]["score"] == 7 and pair[("a", "b")]["relationship"] == "same_post"
    assert pair[("a", "c")]["score"] == 3 and pair[("a", "c")]["relationship"] == "interlink"
    assert pair[("a", "c")]["needs_review"]
    assert pair[("a", "short")]["score"] is None and pair[("a", "short")]["relationship"] == "inconclusive"
    assert r["serp_matrix"]["scores"][3][3] is None and r["serp_matrix"]["scores"][0][0] == 10
    cov = {c["keyword"]: c for c in r["coverage"]}
    assert not cov["short"]["usable"] and not cov["err"]["usable"] and cov["a"]["complete"]


def test_scaled_depth():
    nine = urls("n", 9)
    r = so.analyse([{"keyword": "x", "urls": nine, "error": None}, {"keyword": "y", "urls": nine, "error": None}])
    p = r["pairs"][0]
    assert p["score"] == 10 and p["compared_depth"] == 9 and p["scaled"]
    six = urls("n", 6) + urls("x", 3)
    r = so.analyse([{"keyword": "x", "urls": nine, "error": None}, {"keyword": "y", "urls": six, "error": None}])
    assert r["pairs"][0]["score"] == 6.7 and r["pairs"][0]["relationship"] == "same_cluster"


def test_csv_input_cluster_and_primary(tmp_path, capsys):
    shared = urls("s", 5)
    lines = ["keyword,rank,url,volume"]
    data = {"dentist pune": (shared + urls("p", 5), "est:low"),
            "best dentist pune": (shared + urls("q", 5), "320"),
            "dentist kothrud": (shared[:4] + urls("k", 6), "est:high"),
            "braces cost": (urls("b", 10), "")}
    for kw, (us, vol) in data.items():
        for i, u in enumerate(us, 1):
            lines.append(f"{kw},{i},{u}?utm_source=x,{vol if i == 1 else ''}")
    lines.append("dentist pune,11,https://late.com/,")  # rank 11 never counts
    f = tmp_path / "serps.csv"
    f.write_text("\n".join(lines), encoding="utf-8")
    out, csv_out = tmp_path / "plan.json", tmp_path / "clusters.csv"
    assert so.main([str(f), "--out", str(out), "--csv", str(csv_out)]) == 0
    plan = json.loads(out.read_text())
    clusters = {c["primary"]: c for c in plan["clusters"]}
    # 5 shared with each other (same_cluster), 4 with kothrud (>= 4), braces alone
    top = clusters["best dentist pune"]
    assert set(top["keywords"]) == {"dentist pune", "best dentist pune", "dentist kothrud"}
    assert top["primary_by"] == "volume"
    assert clusters["braces cost"]["keywords"] == ["braces cost"]
    assert plan["coverage"][0]["provided_results"] == 10
    rows = csv_out.read_text().splitlines()
    assert rows[0].startswith("keyword,cluster_id,primary,is_primary")
    # stricter threshold splits the cluster (complete linkage)
    assert so.main([str(f), "--min-score", "5", "--out", str(out)]) == 0
    plan = json.loads(out.read_text())
    assert not any(len(c["keywords"]) == 3 for c in plan["clusters"])


def test_json_input_and_errors(tmp_path):
    f = tmp_path / "s.json"
    f.write_text(json.dumps({"serps": [{"keyword": "a", "urls": urls("a", 10)},
                                       {"keyword": "b", "urls": [], "error": "Search provider unavailable"}]}))
    serps = so.load(str(f))
    r = so.analyse(serps)
    cl = so.cluster(r, ["", ""], 4)
    assert [c["inconclusive"] for c in cl] == [False, True] and cl[0]["primary_by"] == "first in input"
    with pytest.raises(so.omlib.OMError):
        so.analyse([{"keyword": "a", "urls": []}, {"keyword": " A ", "urls": []}])
    bad = tmp_path / "bad.csv"
    bad.write_text("kw,url\nx,https://a.com/\n")
    with pytest.raises(so.omlib.OMError):
        so.load(str(bad))
