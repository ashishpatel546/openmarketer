#!/usr/bin/env python3
"""Text statistics for pages or drafts: words, sentences, readability, headings, keywords, near-duplicates.

Inputs: URLs and/or local files (.html/.htm, .md/.markdown, .txt), any mix. For each one:
  - visible-text words, sentences, paragraphs, average sentence and paragraph length, reading time
    (--wpm, default 230); headings count as words but not as sentences or paragraphs. Text hidden with the `hidden` attribute or inline display:none /
    visibility:hidden is left out and listed under hidden_text (a spam signal to review by hand;
    CSS classes can hide text too, so an empty list isn't proof).
  - Flesch Reading Ease and Flesch-Kincaid grade, for English only. The language comes from --lang,
    else <html lang>, else a stopword guess; other languages get a note, not a score.
  - heading outline (H1-H6, or Markdown #) with problems: no H1, several H1s, skipped levels.
  - --keyword (repeatable): count, per 1,000 words, first word position, and whether it is in the
    title, H1, other headings, meta description and the first 100 words.
  - invisible characters (zero-width, bidi marks, Unicode tags) that drafts pasted from AI tools carry.
  - AI-tell hints: counts of stock phrases from the AI_TELLS list below (from the copywriting skill's
    references/ai-tells.md) and em dashes. These are HINTS, NOT PROOF of AI authorship: Google
    judges quality, not authorship, and people write these phrases too.
Across all inputs:
  - near-duplicates: Jaccard similarity of word 5-gram shingles; pairs at or above --dup-threshold
    (default 0.8) are listed. Useful for programmatic and location pages.
  - templated metadata: titles or descriptions repeated exactly, or sharing one opening or closing
    (first or last 3 words) across 3+ pages and at least half of them.

Usage:
    python3 content_stats.py https://example.com/page --keyword "root canal"
    python3 content_stats.py draft.md --lang en --keyword "teeth whitening"
    python3 content_stats.py pages/*.html --dup-threshold 0.7 --out stats.json
    python3 content_stats.py urls.txt --urls-file --out stats.csv     # one row per input

Output: JSON (documents, duplicates, templated_metadata) to stdout or --out; --out FILE.csv writes
one summary row per input. Readability scores are writing aids; Google doesn't use them to rank.
"""
from __future__ import annotations

import argparse
import itertools
import re
import sys
import pathlib
import unicodedata
from collections import Counter
from html.parser import HTMLParser

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

# Stock phrasing from skills/copywriting/references/ai-tells.md (openers, closers, marketing
# phrases, banned vocabulary). Lowercase; matched on word boundaries. Edit freely.
AI_TELLS: dict[str, list[str]] = {
    "opener": ["in today's fast-paced world", "in today's digital age", "in today's world", "when it comes to",
               "whether you're a", "imagine a world", "here's the thing", "the truth is", "let me be clear",
               "here's what nobody tells you", "in this guide, we'll", "in this article, we'll", "let's dive in",
               "let's dive into", "let's break this down"],
    "closer": ["in conclusion", "at the end of the day", "and that changes everything", "the future of"],
    "filler": ["it's worth noting", "it is worth noting", "it's important to note", "it is important to note",
               "moreover", "additionally", "importantly", "furthermore"],
    "marketing": ["say goodbye to", "say hello to", "unlock the power of", "unleash the power of",
                  "take it to the next level", "to the next level", "transform the way you", "the you deserve",
                  "everything you need to", "all-in-one", "effortless", "in just a few clicks",
                  "join thousands of", "game-changer", "game changer", "this changes everything",
                  "built for teams who"],
    "vocabulary": ["delve", "delves", "delving", "tapestry", "testament to", "realm", "embark", "beacon",
                   "multifaceted", "paradigm", "synergy", "myriad", "plethora", "meticulous", "meticulously",
                   "intricate", "utilize", "utilise", "supercharge", "turbocharge", "ever-evolving landscape",
                   "plays a crucial role", "navigate the complexities", "seamless", "seamlessly", "robust",
                   "streamline", "empower", "elevate", "harness", "foster", "cutting-edge", "holistic",
                   "pivotal", "best-in-class", "world-class"],
    "weasel": ["experts agree", "studies show", "trusted by industry leaders", "research shows"],
}
STOPWORDS_EN = set("the a an and or of to in is are was were for on with that this it as be by from at you your "
                   "we our not have has can will they their if but which what when how".split())
INVISIBLE_RE = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u200e\u200f\u202a-\u202e\u2066-\u2069\u00ad"
                          "\U000e0000-\U000e007f]")
SENTENCE_END = re.compile(r"(?<=[.!?\u0964\u0965\u3002\uff01\uff1f])[\"'\u201d\u2019)\]]*\s+|\n{2,}")
BLOCK_TAGS = {"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "tr", "table",
              "blockquote", "pre", "section", "article", "header", "footer", "main", "aside", "nav", "dd",
              "dt", "figcaption", "br", "hr", "form", "label", "button", "option"}
SKIP_TAGS = {"script", "style", "noscript", "template", "svg", "head", "title"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HIDDEN_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*0(?![.\d])|"
                          r"text-indent\s*:\s*-\d{3,}", re.I)


# --------------------------------------------------------------------------- text extraction

class _Blocks(HTMLParser):
    """Visible text split into blocks (paragraphs), plus inline-hidden text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, bool, bool]] = []  # tag, hidden, skip
        self.blocks: list[str] = []
        self.hidden: list[str] = []
        self.buf: list[str] = []
        self.hbuf: list[str] = []

    def _flush(self) -> None:
        t = re.sub(r"\s+", " ", "".join(self.buf)).strip()
        if t:
            self.blocks.append(t)
        self.buf = []

    def _flush_hidden(self) -> None:
        t = re.sub(r"\s+", " ", "".join(self.hbuf)).strip()
        if t:
            self.hidden.append(t)
        self.hbuf = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in BLOCK_TAGS:
            self._flush()
        if tag in VOID:
            return
        parent_hidden = self.stack[-1][1] if self.stack else False
        parent_skip = self.stack[-1][2] if self.stack else False
        own_hidden = "hidden" in a or bool(HIDDEN_STYLE.search(a.get("style", "")))
        if own_hidden and not parent_hidden:
            self._flush_hidden()
        self.stack.append((tag, parent_hidden or own_hidden, parent_skip or tag in SKIP_TAGS))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if any(t == tag for t, _, _ in self.stack):
            while self.stack:
                t, hid, _ = self.stack.pop()
                if hid and not (self.stack and self.stack[-1][1]):
                    self._flush_hidden()
                if t == tag:
                    break
        if tag in BLOCK_TAGS:
            self._flush()

    def handle_data(self, data):
        hidden = self.stack[-1][1] if self.stack else False
        skip = self.stack[-1][2] if self.stack else False
        if skip:
            return
        (self.hbuf if hidden else self.buf).append(data)

    def close(self):
        super().close()
        self._flush()
        self._flush_hidden()


def from_html(html: str, base_url: str = "") -> dict:
    d = omlib.parse_html(html, base_url)
    p = _Blocks()
    try:
        p.feed(html)
        p.close()
    except Exception:  # html.parser is lenient; keep what was parsed
        pass
    return {"title": d["title"], "meta_description": d["meta_description"], "lang": d["lang"],
            "headings": d["headings"], "blocks": p.blocks, "hidden_text": p.hidden}


def from_markdown(md: str) -> dict:
    md = re.sub(r"^---\n.*?\n---\n", "", md, flags=re.S)       # front matter
    md = re.sub(r"```.*?```", "", md, flags=re.S)               # code fences
    headings, blocks, para = [], [], []
    for line in md.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
        if m:
            if para:
                blocks.append(" ".join(para))
                para = []
            headings.append({"level": len(m.group(1)), "text": _md_inline(m.group(2))})
            blocks.append(_md_inline(m.group(2)))
        elif not line.strip():
            if para:
                blocks.append(" ".join(para))
                para = []
        else:
            para.append(_md_inline(re.sub(r"^\s*(?:[-*+]|\d+[.)]|>)\s+", "", line)))
    if para:
        blocks.append(" ".join(para))
    h1 = next((h["text"] for h in headings if h["level"] == 1), None)
    return {"title": h1, "meta_description": None, "lang": None, "headings": headings,
            "blocks": [b for b in blocks if b.strip()], "hidden_text": []}


def _md_inline(s: str) -> str:
    s = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"[*_`]{1,3}", "", s).strip()


def from_text(txt: str) -> dict:
    blocks = [re.sub(r"\s+", " ", b).strip() for b in re.split(r"\n\s*\n", txt)]
    return {"title": None, "meta_description": None, "lang": None, "headings": [],
            "blocks": [b for b in blocks if b], "hidden_text": []}


def load_input(src: str, allow_private: bool) -> dict:
    if re.match(r"https?://", src, re.I):
        r = omlib.fetch(src, allow_private=allow_private)
        if r.error or not r.ok:
            raise omlib.OMError(f"{src}: {r.error or 'HTTP ' + str(r.status)}")
        text = r.text()
        doc = from_html(text, r.final_url) if r.is_html or "<html" in text[:2000].lower() else from_text(text)
        doc.update(input=src, final_url=r.final_url, kind="url", x_robots_tag=r.headers.get("x-robots-tag"))
        return doc
    path = pathlib.Path(src)
    try:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError as e:
        raise omlib.OMError(f"can't read {src}: {e}")
    ext = path.suffix.lower()
    doc = from_html(text) if ext in (".html", ".htm", ".xhtml") else \
        from_markdown(text) if ext in (".md", ".markdown", ".mdx") else from_text(text)
    doc.update(input=src, kind="file")
    return doc


# --------------------------------------------------------------------------- statistics

def words_of(text: str) -> list[str]:
    """Whitespace tokens with at least one letter or digit (works for Devanagari, Latin, Cyrillic...)."""
    return [t for t in text.split() if any(c.isalnum() for c in t)]


def norm_tokens(text: str) -> list[str]:
    out = []
    for t in words_of(text):
        t = "".join(c for c in t.casefold() if c.isalnum() or unicodedata.category(c).startswith("M") or c in "'’-")
        t = t.strip("'’-")
        if t:
            out.append(t)
    return out


def sentences_of(blocks: list[str]) -> list[str]:
    out = []
    for b in blocks:
        out += [s.strip() for s in SENTENCE_END.split(b) if s and words_of(s)]
    return out


def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def guess_lang(tokens: list[str]) -> str | None:
    if len(tokens) < 20:
        return None
    ascii_share = sum(t.isascii() for t in tokens) / len(tokens)
    stop_share = sum(t in STOPWORDS_EN for t in tokens) / len(tokens)
    return "en" if ascii_share > 0.9 and stop_share > 0.15 else None


def readability(sentences: list[str], words: list[str]) -> dict:
    if not sentences or not words:
        return {"flesch_reading_ease": None, "flesch_kincaid_grade": None}
    syl = sum(syllables(w) for w in words)
    wps, spw = len(words) / len(sentences), syl / len(words)
    return {"flesch_reading_ease": round(206.835 - 1.015 * wps - 84.6 * spw, 1),
            "flesch_kincaid_grade": round(0.39 * wps + 11.8 * spw - 15.59, 1)}


def outline_issues(headings: list[dict]) -> list[str]:
    issues = []
    h1 = sum(h["level"] == 1 for h in headings)
    if headings and h1 == 0:
        issues.append("no H1")
    if h1 > 1:
        issues.append(f"{h1} H1s")
    prev = 0
    for h in headings:
        if prev and h["level"] > prev + 1:
            issues.append(f"skipped from H{prev} to H{h['level']} at {h['text'][:50]!r}")
        prev = h["level"]
    return issues


def find_phrase(tokens: list[str], phrase: list[str]) -> list[int]:
    n = len(phrase)
    return [i for i in range(len(tokens) - n + 1) if tokens[i:i + n] == phrase] if n else []


def keyword_stats(kw: str, doc: dict, tokens: list[str]) -> dict:
    ph = norm_tokens(kw)
    has = lambda s: bool(s) and bool(find_phrase(norm_tokens(s), ph))  # noqa: E731
    pos = find_phrase(tokens, ph)
    h1s = [h["text"] for h in doc["headings"] if h["level"] == 1]
    return {"keyword": kw, "count": len(pos),
            "per_1000_words": round(1000 * len(pos) / len(tokens), 1) if tokens else 0,
            "first_position": pos[0] + 1 if pos else None, "positions": [p + 1 for p in pos[:20]],
            "in_title": has(doc.get("title") or ""), "in_h1": any(has(h) for h in h1s),
            "in_other_headings": sum(has(h["text"]) for h in doc["headings"] if h["level"] > 1),
            "in_meta_description": has(doc.get("meta_description") or ""),
            "in_first_100_words": bool(find_phrase(tokens[:100 + len(ph) - 1], ph))}


def ai_tells(text: str) -> dict:
    low = text.casefold().replace("’", "'")
    hits: dict[str, dict[str, int]] = {}
    for cat, phrases in AI_TELLS.items():
        for ph in phrases:
            n = len(re.findall(r"(?<![\w-])" + re.escape(ph) + r"(?![\w-])", low))
            if n:
                hits.setdefault(cat, {})[ph] = n
    return {"total": sum(sum(v.values()) for v in hits.values()), "by_category": hits,
            "em_dashes": text.count("—"),
            "label": "hints, not proof: people use these phrases too; judge the page on accuracy and specifics"}


def analyse_doc(doc: dict, keywords: list[str], lang_flag: str | None, wpm: int) -> dict:
    text = " ".join(doc["blocks"])
    words = words_of(text)
    tokens = norm_tokens(text)
    heads = {h["text"] for h in doc["headings"]}
    body = [b for b in doc["blocks"] if b not in heads]  # headings count as words, not sentences/paragraphs
    sents = sentences_of(body)
    paras = [b for b in body if words_of(b)]
    lang, lang_source = (lang_flag, "--lang") if lang_flag else (doc.get("lang"), "html lang") \
        if doc.get("lang") else (guess_lang(tokens), "guess")
    if not lang:
        lang_source = "unknown"
    out = {"input": doc["input"], "final_url": doc.get("final_url"), "title": doc.get("title"),
           "meta_description": doc.get("meta_description"), "language": lang, "language_source": lang_source,
           "words": len(words), "sentences": len(sents), "paragraphs": len(paras),
           "avg_sentence_words": round(len(words) / len(sents), 1) if sents else None,
           "long_sentences_over_25_words": sum(len(words_of(s)) > 25 for s in sents),
           "avg_paragraph_sentences": round(len(sents) / len(paras), 1) if paras else None,
           "reading_minutes": round(len(words) / wpm, 1) if wpm else None}
    if lang and lang.lower().split("-")[0] == "en":
        out.update(readability(sents, words))
        out["readability_note"] = "English formulas; a writing aid only (target about 60-70 for a general audience)"
    else:
        out.update(flesch_reading_ease=None, flesch_kincaid_grade=None,
                   readability_note=f"skipped: Flesch formulas are for English; language is {lang or 'unknown'}"
                                    + ("" if lang else " (pass --lang en if it is English)"))
    out["headings"] = doc["headings"]
    out["heading_issues"] = outline_issues(doc["headings"])
    if keywords:
        out["keywords"] = [keyword_stats(k, doc, tokens) for k in keywords]
    inv = INVISIBLE_RE.findall("".join(doc["blocks"]) + (doc.get("title") or ""))
    out["invisible_characters"] = {f"U+{ord(c):04X}": n for c, n in Counter(inv).items()}
    out["hidden_text"] = [h[:200] for h in doc["hidden_text"] if len(words_of(h)) >= 3][:20]
    out["ai_tell_hints"] = ai_tells(text)
    if doc.get("x_robots_tag"):
        out["x_robots_tag"] = doc["x_robots_tag"]
    out["_tokens"] = tokens
    if len(words) < 100 and doc.get("kind") == "url":
        out["warning"] = "under 100 words: the page may be rendered by JavaScript or gated; check it in a browser"
    return out


def shingles(tokens: list[str], n: int = 5) -> set[tuple[str, ...]]:
    if len(tokens) < n:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def near_duplicates(docs: list[dict], threshold: float) -> tuple[list[dict], dict[str, float]]:
    sh = [shingles(d["_tokens"]) for d in docs]
    pairs, best = [], {d["input"]: 0.0 for d in docs}
    for i, j in itertools.combinations(range(len(docs)), 2):
        if not sh[i] or not sh[j]:
            continue
        sim = len(sh[i] & sh[j]) / len(sh[i] | sh[j])
        for k in (i, j):
            best[docs[k]["input"]] = max(best[docs[k]["input"]], round(sim, 3))
        if sim >= threshold:
            pairs.append({"a": docs[i]["input"], "b": docs[j]["input"], "jaccard": round(sim, 3)})
    pairs.sort(key=lambda p: -p["jaccard"])
    return pairs, best


def templated_metadata(docs: list[dict]) -> dict:
    out: dict[str, list] = {"duplicate_titles": [], "duplicate_descriptions": [], "shared_shapes": []}
    n = len(docs)
    for field, key in (("title", "duplicate_titles"), ("meta_description", "duplicate_descriptions")):
        vals = [(d["input"], " ".join((d.get(field) or "").split())) for d in docs if d.get(field)]
        groups: dict[str, list[str]] = {}
        for inp, v in vals:
            groups.setdefault(v.casefold(), []).append(inp)
        out[key] = [{"text": k, "inputs": v} for k, v in groups.items() if len(v) > 1]
        if n >= 3:
            for where, cut in (("opening", lambda w: w[:3]), ("closing", lambda w: w[-3:])):
                c = Counter(" ".join(cut(v.casefold().split())) for _, v in vals if len(v.split()) >= 4)
                for shape, cnt in c.items():
                    if cnt >= 3 and cnt >= n / 2:
                        out["shared_shapes"].append({"field": field, "where": where, "words": shape, "pages": cnt})
    out["note"] = ("one generated shape across many pages (same opening, stock closing CTA) is a templated-metadata "
                   "warning even when every string is unique")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help="URLs or files (.html, .md, .txt)")
    ap.add_argument("--urls-file", action="store_true", help="treat each input as a text file listing URLs/paths")
    ap.add_argument("--keyword", action="append", default=[], help="keyword or phrase to count (repeatable)")
    ap.add_argument("--lang", help="language code (overrides <html lang>), e.g. en, hi")
    ap.add_argument("--dup-threshold", type=float, default=0.8, help="Jaccard similarity to report (default 0.8)")
    ap.add_argument("--wpm", type=int, default=230, help="reading speed, words per minute (default 230)")
    ap.add_argument("--allow-private", action="store_true", help="allow local or private addresses (testing)")
    ap.add_argument("--out", help="write JSON, or one row per input if FILE ends in .csv")
    args = ap.parse_args(argv)
    if not 0 < args.dup_threshold <= 1:
        raise omlib.OMError("--dup-threshold must be between 0 and 1")
    inputs = args.inputs
    if args.urls_file:
        inputs = []
        for f in args.inputs:
            try:
                inputs += [ln.strip() for ln in pathlib.Path(f).read_text(encoding="utf-8").splitlines()
                           if ln.strip() and not ln.startswith("#")]
            except OSError as e:
                raise omlib.OMError(f"can't read {f}: {e}")
    docs, failed = [], []
    for src in inputs:
        try:
            docs.append(analyse_doc(load_input(src, args.allow_private), args.keyword, args.lang, args.wpm))
        except omlib.OMError as e:
            failed.append({"input": src, "error": str(e)})
            print(f"skipped {e}", file=sys.stderr)
    if not docs:
        raise omlib.OMError("no input could be read")
    dups, best = near_duplicates(docs, args.dup_threshold)
    for d in docs:
        d["max_similarity"] = best[d["input"]]
        d.pop("_tokens")
    meta = templated_metadata(docs)
    print(f"{len(docs)} inputs analysed, {len(failed)} failed, {len(dups)} near-duplicate pairs "
          f">= {args.dup_threshold}", file=sys.stderr)
    if args.out and args.out.endswith(".csv"):
        rows = []
        for d in docs:
            row = {k: d.get(k) for k in ("input", "title", "language", "words", "sentences", "paragraphs",
                                          "avg_sentence_words", "reading_minutes", "flesch_reading_ease",
                                          "flesch_kincaid_grade", "max_similarity")}
            row["h1_count"] = sum(h["level"] == 1 for h in d["headings"])
            row["heading_issues"] = "; ".join(d["heading_issues"])
            row["ai_tell_hints"] = d["ai_tell_hints"]["total"]
            row["em_dashes"] = d["ai_tell_hints"]["em_dashes"]
            row["invisible_characters"] = sum(d["invisible_characters"].values())
            row["hidden_text_blocks"] = len(d["hidden_text"])
            for k in d.get("keywords", []):
                row[f"kw:{k['keyword']}:count"] = k["count"]
                row[f"kw:{k['keyword']}:in_title"] = k["in_title"]
                row[f"kw:{k['keyword']}:in_h1"] = k["in_h1"]
                row[f"kw:{k['keyword']}:in_first_100"] = k["in_first_100_words"]
            rows.append(row)
        omlib.emit(rows, args.out, "csv")
    else:
        omlib.emit({"documents": docs, "failed": failed, "dup_threshold": args.dup_threshold,
                    "near_duplicates": dups, "templated_metadata": meta}, args.out, "json")
    return 0


if __name__ == "__main__":
    omlib.run(main)
