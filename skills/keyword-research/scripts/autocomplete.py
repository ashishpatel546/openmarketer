#!/usr/bin/env python3
"""Expand seed keywords with Google's public autocomplete suggestions, per language and country.

UNOFFICIAL ENDPOINT. This calls https://suggestqueries.google.com/complete/search?client=firefox,
the suggest URL browsers use. Google doesn't document it, may change or rate-limit it at any time,
and its terms don't cover bulk use: run it for a few seeds at a time (it stops at --max-requests,
default 120, and waits --delay seconds between requests, default 1). It returns suggestions only:
NO search volumes. Label every keyword it finds `autocomplete` and judge demand with an `est:` tier.

Usage:
    python3 autocomplete.py "dentist kothrud" "root canal" --hl en --gl in
    python3 autocomplete.py "dentist" --hl en --gl in --questions --expand a-z --out ac.csv
    python3 autocomplete.py "dant dard" --hl hi --gl in --questions          # romanised Hindi modifiers
    python3 autocomplete.py "दांत दर्द" --hl hi --gl in --questions --mod-lang hi-Deva
    python3 autocomplete.py --seeds-file seeds.txt --hl es --gl mx --youtube

Queries per seed: the seed itself; with --questions, the seed with each modifier for the
language (the MODIFIERS table below; edit it freely); with --expand a-z, the seed followed by
each letter (and digits with a-z0-9).

Output: one row per unique suggestion (deduplicated per language, case and spacing ignored) with
keyword, seed, modifier, query, rank, language, country, source. `keyword` and `language` match
keywords.csv; the agent adds intent, volume (an est: tier), difficulty and cluster itself.
JSON to stdout by default; --out FILE.csv (or --format csv) for CSV. Progress goes to stderr.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import pathlib
import urllib.parse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

ENDPOINT = "https://suggestqueries.google.com/complete/search"

# Question and buyer modifiers per language. "{seed}" marks where the seed goes.
# Keys are --hl values (or --mod-lang). Edit or extend this table; keep lists short.
MODIFIERS: dict[str, list[str]] = {
    "en": ["how {seed}", "what {seed}", "why {seed}", "which {seed}", "best {seed}",
           "{seed} near me", "{seed} cost", "{seed} price"],
    # Hindi as most people type it on phones: romanised (Hinglish word order).
    "hi": ["{seed} kaise", "{seed} kya hai", "{seed} kitna", "{seed} kahan", "sabse achha {seed}"],
    "hi-Deva": ["{seed} कैसे", "{seed} क्या है", "{seed} कितना", "{seed} कहाँ", "सबसे अच्छा {seed}"],
    "es": ["cómo {seed}", "qué {seed}", "cuánto cuesta {seed}", "dónde {seed}", "mejor {seed}"],
    "pt": ["como {seed}", "qual {seed}", "quanto custa {seed}", "onde {seed}", "melhor {seed}"],
}

EXPANSIONS = {"a-z": "abcdefghijklmnopqrstuvwxyz", "a-z0-9": "abcdefghijklmnopqrstuvwxyz0123456789"}


def norm_key(text: str) -> str:
    return " ".join(text.casefold().split())


def build_queries(seed: str, mod_lang: str | None, questions: bool, expand: str | None) -> list[tuple[str, str]]:
    """(query, modifier label) pairs for one seed, in request order, without repeats."""
    out: list[tuple[str, str]] = [(seed, "")]
    if questions:
        mods = MODIFIERS.get(mod_lang or "") or MODIFIERS.get((mod_lang or "").split("-")[0], [])
        for m in mods:
            out.append((m.replace("{seed}", seed), m.replace("{seed}", "").strip()))
    if expand:
        for ch in EXPANSIONS[expand]:
            out.append((f"{seed} {ch}", f"+{ch}"))
    seen, uniq = set(), []
    for q, label in out:
        if norm_key(q) not in seen:
            seen.add(norm_key(q))
            uniq.append((q, label))
    return uniq


def parse_response(resp: omlib.Response) -> list[str]:
    """Suggestions from a client=firefox answer: ["query", ["s1", "s2", ...], ...].

    The charset comes from the Content-Type header (Google has served ISO-8859-1 for some hl
    values in the past); Response.text() decodes with it and falls back to UTF-8.
    """
    text = resp.text().strip()
    if text.startswith(")]}'"):  # anti-JSON-hijacking prefix some Google clients get
        text = text.split("\n", 1)[-1]
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise omlib.OMError("autocomplete answered with something that isn't JSON; the unofficial "
                            "endpoint may have changed or blocked the request")
    if not isinstance(data, list) or len(data) < 2 or not isinstance(data[1], list):
        raise omlib.OMError("unexpected autocomplete response shape")
    return [s for s in data[1] if isinstance(s, str) and s.strip()]


def suggest(query: str, hl: str, gl: str | None, youtube: bool, timeout: float) -> list[str]:
    params = {"client": "firefox", "q": query, "hl": hl, "ie": "utf-8", "oe": "utf-8"}
    if gl:
        params["gl"] = gl
    if youtube:
        params["ds"] = "yt"
    resp = omlib.fetch(f"{ENDPOINT}?{urllib.parse.urlencode(params)}", timeout=timeout)
    if resp.error:
        raise omlib.OMError(resp.error)
    if resp.status == 429 or resp.status == 403:
        raise RateLimited(f"HTTP {resp.status}: Google is rate-limiting; stop and try later with a longer --delay")
    if not resp.ok:
        raise omlib.OMError(f"HTTP {resp.status} from the autocomplete endpoint")
    return parse_response(resp)


class RateLimited(omlib.OMError):
    pass


def collect(seeds: list[str], *, hl: str, gl: str | None, mod_lang: str | None, questions: bool,
            expand: str | None, youtube: bool, delay: float, max_requests: int,
            timeout: float = 15, sleep=time.sleep) -> tuple[list[dict], dict]:
    rows: list[dict] = []
    seen: set[str] = set()
    plan = [(seed, q, label) for seed in seeds for q, label in build_queries(seed, mod_lang, questions, expand)]
    stats = {"queries_planned": len(plan), "requests": 0, "failed": 0, "stopped": None}
    source = "autocomplete-youtube" if youtube else "autocomplete"
    for i, (seed, query, label) in enumerate(plan):
        if stats["requests"] >= max_requests:
            stats["stopped"] = f"reached --max-requests {max_requests}; {len(plan) - i} queries not run"
            break
        if stats["requests"]:
            sleep(delay)
        stats["requests"] += 1
        try:
            suggestions = suggest(query, hl, gl, youtube, timeout)
        except RateLimited as e:
            stats["stopped"] = str(e)
            print(f"stopped: {e}", file=sys.stderr)
            break
        except omlib.OMError as e:
            stats["failed"] += 1
            print(f"  {query!r}: {e}", file=sys.stderr)
            continue
        print(f"  {query!r}: {len(suggestions)} suggestions", file=sys.stderr)
        for rank, s in enumerate(suggestions, 1):
            key = norm_key(s)
            if key in seen:
                continue
            seen.add(key)
            rows.append({"keyword": re.sub(r"\s+", " ", s.strip()), "seed": seed, "modifier": label,
                         "query": query, "rank": rank, "language": hl, "country": gl or "",
                         "source": source})
    if stats["requests"] and stats["failed"] == stats["requests"]:
        raise omlib.OMError("every autocomplete request failed; check the network or try later")
    return rows, stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("seeds", nargs="*", help="seed keywords")
    ap.add_argument("--seeds-file", help="text file with one seed per line")
    ap.add_argument("--hl", default="en", help="language of the suggestions, e.g. en, hi, es, pt (default en)")
    ap.add_argument("--gl", help="country code, e.g. in, us, mx, br")
    ap.add_argument("--questions", action="store_true", help="also query the seed with this language's modifiers")
    ap.add_argument("--mod-lang", help="modifier list to use (default: --hl); e.g. hi-Deva for Devanagari")
    ap.add_argument("--expand", choices=sorted(EXPANSIONS), help="also query seed + each letter (a-z) or letter/digit")
    ap.add_argument("--youtube", action="store_true", help="YouTube suggestions instead of Google web search")
    ap.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1)")
    ap.add_argument("--max-requests", type=int, default=120, help="stop after this many requests (default 120)")
    ap.add_argument("--out", help="write to FILE (.json or .csv)")
    ap.add_argument("--format", choices=["json", "csv"], help="stdout format (default json)")
    args = ap.parse_args(argv)

    seeds = [s.strip() for s in args.seeds if s.strip()]
    if args.seeds_file:
        try:
            seeds += [ln.strip() for ln in pathlib.Path(args.seeds_file).read_text(encoding="utf-8").splitlines()
                      if ln.strip() and not ln.startswith("#")]
        except OSError as e:
            raise omlib.OMError(f"can't read {args.seeds_file}: {e}")
    if not seeds:
        raise omlib.OMError("give at least one seed keyword (or --seeds-file)")
    if args.delay < 0.5:
        raise omlib.OMError("--delay below 0.5 seconds isn't polite for an unofficial endpoint")
    mod_lang = args.mod_lang or args.hl
    if args.questions and not (MODIFIERS.get(mod_lang) or MODIFIERS.get(mod_lang.split("-")[0])):
        print(f"note: no modifiers for {mod_lang!r}; add them to MODIFIERS in this script", file=sys.stderr)

    rows, stats = collect(seeds, hl=args.hl, gl=args.gl, mod_lang=mod_lang, questions=args.questions,
                          expand=args.expand, youtube=args.youtube, delay=args.delay,
                          max_requests=args.max_requests)
    print(f"{len(rows)} unique suggestions from {stats['requests']} requests "
          f"({stats['failed']} failed){'; ' + stats['stopped'] if stats['stopped'] else ''}", file=sys.stderr)
    fmt = args.format or ("csv" if args.out and args.out.endswith(".csv") else "json")
    if fmt == "csv":
        omlib.emit(rows, args.out, "csv")
    else:
        omlib.emit({"endpoint": "google-autocomplete (unofficial)", "hl": args.hl, "gl": args.gl,
                    "date": omlib.today(), "note": "suggestions only; no search volumes",
                    **stats, "keywords": rows}, args.out, "json")
    return 0


if __name__ == "__main__":
    omlib.run(main)
