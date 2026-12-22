#!/usr/bin/env python3
"""Find wasted ad spend in a search-terms, keyword, placement or ad-set CSV export.

Reads an export from Google Ads, Microsoft Advertising or Meta Ads Manager, finds the
columns itself (English, Spanish, Portuguese and some other header names; override with
--map field=Header), and applies the rules in references/wasted-spend.md:

  * zero conversions, spend at or above the threshold (average CPA x multiplier, or
    --min-spend) and at least the minimum clicks for the campaign type -> 'zero-conv'
  * converting, but CPA more than 3x the CPA used -> 'high-cpa' (a review flag, not a
    pause rule: check sample size and conversion lag first)
  * converting below the conversion-rate floor for the campaign type -> 'low-conv-rate'
  * zero conversions and an irrelevant-intent pattern (free, jobs, salary, how to, DIY,
    used, near-me for online-only businesses ...; English, Hindi/Hinglish, Spanish,
    Portuguese; edit with --patterns) -> 'intent:<theme>'
  * 1-3 word n-grams across all terms with spend and zero conversions -> draft negatives

Every flag is a review item, not an automatic exclusion. Nothing is changed in any account.

Usage:
  wasted_spend.py search-terms.csv --target-cpa 800 --out reports/flagged.csv \\
      --negatives reports/negative-keywords.csv
  wasted_spend.py export.csv --campaign-type meta-feed --decimal-comma
  wasted_spend.py export.csv --map term="Search term" --map cost="Cost (INR)"
  wasted_spend.py --print-patterns > patterns.json   # edit, then --patterns patterns.json

Campaign types (multiplier x CPA, min clicks, conv-rate floor): search-brand (2x, 50, 8%),
search (non-brand, 3x, 25, 1.5%), display (3x, 15, 0.3%), youtube (3x, 20, 0.2%),
meta-feed (2.5x, 20, 0.5%), meta-stories (2.5x, 15, 0.3%), meta-audience-network (2.5x, 10).
Default: search, or meta-feed when the export looks like Meta.

CPA used: --target-cpa if given, else the export's own average (spend / conversions).
No conversions in the export and no --target-cpa or --min-spend: stops with exit 2
(fix conversion tracking first).

Output: summary JSON on stdout (total spend, flagged spend and share, thresholds, counts,
top negatives); --out writes the flagged rows (CSV or JSON by extension); --negatives
writes the draft negative list as Keyword,Match Type,Campaign,Ad Group,Spend Wasted,
Clicks,Theme.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import pathlib
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import omlib  # noqa: E402

# multiplier, min clicks, conversion-rate floor (references/wasted-spend.md)
CAMPAIGN_TYPES = {
    "search-brand": (2.0, 50, 0.08),
    "search": (3.0, 25, 0.015),
    "display": (3.0, 15, 0.003),
    "youtube": (3.0, 20, 0.002),
    "meta-feed": (2.5, 20, 0.005),
    "meta-stories": (2.5, 15, 0.003),
    "meta-audience-network": (2.5, 10, None),
}
HIGH_CPA_MULTIPLE = 3.0

# Header aliases, in priority order. Compared after normalising (lowercase, no "(...)",
# no trailing dots, single spaces).
ALIASES = {
    "term": ["search term", "search terms", "search query", "query", "término de búsqueda",
             "termino de busqueda", "términos de búsqueda", "consulta de búsqueda", "termo de pesquisa",
             "termos de pesquisa", "consulta de pesquisa", "suchbegriff", "terme de recherche",
             "keyword", "keyword text", "palabra clave", "palavra-chave", "palavra chave", "keywords",
             "placement", "ubicación", "posicionamento", "audience", "audiencia", "público",
             "ad set name", "nombre del conjunto de anuncios", "nome do conjunto de anúncios",
             "ad name", "nombre del anuncio", "nome do anúncio", "campaign name"],
    "cost": ["cost", "spend", "amount spent", "costo", "coste", "custo", "importe gastado",
             "valor usado", "valor gasto", "kosten", "dépenses", "montant dépensé", "cost (converted currency)"],
    "conversions": ["conversions", "conv", "results", "conversiones", "conversões", "conversoes",
                    "resultados", "conversionen", "purchases", "leads", "all conv"],
    "clicks": ["clicks", "link clicks", "clicks (all)", "clics", "cliques", "clics en el enlace",
               "cliques no link", "klicks"],
    "impressions": ["impressions", "impr", "impresiones", "impressões", "impressoes", "impressionen"],
    "currency": ["currency", "currency code", "moneda", "moeda", "código de moneda"],
    "campaign": ["campaign", "campaign name", "campaña", "nombre de la campaña", "campanha", "nome da campanha"],
    "ad_group": ["ad group", "ad set name", "grupo de anuncios", "grupo de anúncios", "conjunto de anuncios"],
    "match_type": ["match type", "keyword match type", "search term match type", "tipo de concordancia",
                   "tipo de correspondência"],
}
# search terms and keywords get n-gram analysis; placements, audiences and ads do not
SEARCH_TERM_ALIASES = {a for a in ALIASES["term"] if a not in {
    "placement", "ubicación", "posicionamento", "audience", "audiencia", "público", "ad set name",
    "nombre del conjunto de anuncios", "nome do conjunto de anúncios", "ad name", "nombre del anuncio",
    "nome do anúncio", "campaign name"}}
META_HINTS = {"amount spent", "results", "ad set name", "importe gastado", "valor usado", "resultados"}
CURRENCY_CODE = re.compile(r"\(([A-Z]{3})\)")

# Irrelevant-intent patterns by theme (themes as in references/wasted-spend.md).
DEFAULT_PATTERNS = {
    "Free or cheap intent": [
        "free", "cheap", "cheapest", "discount", "coupon", "deal", "deals",
        "free mein", "free me", "muft", "मुफ्त", "मुफ़्त", "फ्री", "sasta", "sasti", "सस्ता", "सस्ती",
        "gratis", "barato", "barata", "cupón", "cupon", "descuento",
        "grátis", "gratuito", "gratuita", "cupom", "desconto"],
    "Job or career searches": [
        "job", "jobs", "salary", "hiring", "career", "careers", "resume", "vacancy", "vacancies", "internship",
        "naukri", "नौकरी", "bharti", "भर्ती", "vetan", "वेतन", "tankhwah",
        "empleo", "empleos", "trabajo", "sueldo", "salario", "vacante", "vacantes",
        "emprego", "empregos", "vaga", "vagas", "salário", "trabalhe conosco"],
    "Informational intent": [
        "how to", "how to make", "what is", "tutorial", "guide", "definition", "meaning",
        "kaise", "kaise kare", "kaise banaye", "kya hai", "kya hota hai", "कैसे", "क्या है", "मतलब",
        "cómo", "como hacer", "qué es", "que es", "significado",
        "como fazer", "o que é", "o que e"],
    "Irrelevant modifiers": [
        "diy", "homemade", "kids", "old", "used", "second hand", "second-hand", "secondhand",
        "ghar par", "ghar pe", "घर पर", "purana", "purani", "पुराना",
        "casero", "casera", "usado", "usada", "segunda mano",
        "caseiro", "caseira", "seminovo", "segunda mão"],
}
NEAR_ME = ["near me", "nearby", "near by", "mere paas", "mere pass", "paas mein", "मेरे पास", "नज़दीक",
           "cerca de mi", "cerca de mí", "perto de mim"]
STOPWORDS = set("""a an and the of in on for to with at by from or near me my is are best top
de la el los las y en del para con por o e da do das dos no na nos nas um uma com
ka ki ke ko me mein se aur hai""".split())
SPLIT = re.compile(r"[\s,.;:!?()\[\]{}\"'/|+&_]+")
NUM_CLEAN = re.compile(r"[^\d,.\-]")


def norm_header(h: str) -> str:
    h = re.sub(r"\(.*?\)", "", h or "").strip().lower().rstrip(".").strip()
    return re.sub(r"\s+", " ", h)


def parse_number(value, decimal_comma: bool = False) -> float:
    """Parse '₹1,23,456.78', '$1,234', 'R$ 1.234,56' (with decimal_comma), '--', '' -> float."""
    s = str(value or "").strip().replace("\u00a0", "").replace("\u202f", "")
    if not s or s in {"-", "--", "—", " --"}:
        return 0.0
    neg = s.startswith("(") and s.endswith(")")
    s = NUM_CLEAN.sub("", s)
    if decimal_comma:
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    if s.count(".") > 1:  # stray grouping dots
        head, _, tail = s.rpartition(".")
        s = head.replace(".", "") + "." + tail
    try:
        n = float(s) if s not in {"", "-", "."} else 0.0
    except ValueError:
        return 0.0
    return -abs(n) if neg else n


def read_table(path: str) -> list[list[str]]:
    raw = pathlib.Path(path).read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252")
    sample = "\n".join(text.splitlines()[:15])
    delim = max([",", "\t", ";"], key=sample.count)
    return [r for r in csv.reader(io.StringIO(text), delimiter=delim)]


def find_header(rows: list[list[str]], mapping: dict[str, str]) -> int:
    """Index of the header row: export tools often add title and date-range lines on top."""
    wanted = {a for k in ("term", "cost") for a in ALIASES[k]} | {norm_header(v) for v in mapping.values()}
    for i, row in enumerate(rows[:15]):
        names = {norm_header(c) for c in row}
        if len(names & wanted) >= 1 and len([c for c in row if c.strip()]) >= 2:
            return i
    raise omlib.OMError("could not find a header row with a term and cost column; use --map term=... --map cost=...")


def detect_columns(header: list[str], mapping: dict[str, str]) -> tuple[dict[str, int], dict[str, str]]:
    normed = [norm_header(h) for h in header]
    cols: dict[str, int] = {}
    matched: dict[str, str] = {}
    for field, name in mapping.items():
        if field not in ALIASES:
            raise omlib.OMError(f"--map: unknown field '{field}' (use {', '.join(ALIASES)})")
        if name in header:
            cols[field] = header.index(name)
        elif norm_header(name) in normed:
            cols[field] = normed.index(norm_header(name))
        else:
            raise omlib.OMError(f"--map {field}={name}: no such column (have: {', '.join(header)})")
        matched[field] = norm_header(name)
    for field, aliases in ALIASES.items():
        if field in cols:
            continue
        for a in aliases:
            if a in normed and normed.index(a) not in cols.values():
                cols[field] = normed.index(a)
                matched[field] = a
                break
    for need in ("term", "cost"):
        if need not in cols:
            raise omlib.OMError(f"no {need} column found in {header}; set it with --map {need}=\"Header\"")
    return cols, matched


def compile_patterns(themes: dict[str, list[str]]) -> list[tuple[str, str, re.Pattern]]:
    out = []
    for theme, pats in themes.items():
        for p in pats:
            p = p.strip().lower()
            if p:
                rx = re.compile(r"(?:^|[\s,.;:!?()/\-])" + re.escape(p) + r"(?=$|[\s,.;:!?()/\-])")
                out.append((theme, p, rx))
    return out


def match_theme(term: str, compiled) -> tuple[str, str] | None:
    t = term.lower()
    for theme, p, rx in compiled:
        if rx.search(t):
            return theme, p
    return None


def tokens(term: str) -> list[str]:
    return [w for w in SPLIT.split(term.lower()) if w]


def ngrams(words: list[str], n_max: int = 3) -> set[str]:
    out = set()
    for n in range(1, n_max + 1):
        for i in range(len(words) - n + 1):
            gram = words[i:i + n]
            if all(w in STOPWORDS or w.isdigit() for w in gram):
                continue
            if gram[0] in STOPWORDS or gram[-1] in STOPWORDS:
                continue
            out.add(" ".join(gram))
    return out


def analyse(rows: list[dict], *, cpa: float | None, multiplier: float, min_clicks: int,
            floor: float | None, min_spend: float | None, compiled, protect: list[str],
            do_ngrams: bool, has_clicks: bool) -> tuple[list[dict], list[dict], float]:
    threshold = min_spend if min_spend is not None else (cpa or 0) * multiplier
    flagged = []
    for r in rows:
        cost, conv, clicks = r["cost"], r["conversions"], r["clicks"]
        flags, notes = [], []
        confidence = ""
        theme = match_theme(r["term"], compiled)
        protected = any(p in r["term"].lower() for p in protect)
        clicks_ok = (clicks >= min_clicks) if has_clicks else True
        if conv == 0 and cost > 0 and cost >= threshold and clicks_ok:
            flags.append("zero-conv")
            if cpa and cost >= 3 * cpa and clicks >= 50:
                confidence = "HIGH"
            elif cpa and cost >= 2 * cpa and clicks >= 25:
                confidence = "MEDIUM"
            else:
                confidence = "LOW"
            notes.append(f"spend {cost:,.2f} with 0 conversions (threshold {threshold:,.2f})")
            if not has_clicks:
                notes.append("no clicks column: minimum-clicks rule not checked")
        if conv > 0 and cpa and cost / conv > HIGH_CPA_MULTIPLE * cpa:
            flags.append("high-cpa")
            confidence = confidence or "LOW"
            notes.append(f"CPA {cost / conv:,.2f} is over {HIGH_CPA_MULTIPLE:g}x {cpa:,.2f}: review flag, not a "
                         f"pause rule; check sample size ({conv:g} conversions) and conversion lag first")
        if conv > 0 and floor and has_clicks and clicks >= min_clicks and conv / clicks < floor:
            flags.append("low-conv-rate")
            confidence = confidence or "LOW"
            notes.append(f"conversion rate {conv / clicks:.2%} below the {floor:.1%} floor; compare with the "
                         f"account's own average first")
        if theme and conv == 0 and cost > 0:
            flags.append("intent:" + theme[0])
            confidence = confidence or "LOW"
            notes.append(f"matches '{theme[1]}' ({theme[0]})")
        if not flags:
            continue
        if protected:
            notes.append("contains a protected word: the business sells this, do not exclude")
        flagged.append({
            "term": r["term"], "campaign": r["campaign"], "ad_group": r["ad_group"], "match_type": r["match_type"],
            "cost": round(cost, 2), "clicks": clicks, "impressions": r["impressions"], "conversions": conv,
            "cpa": round(cost / conv, 2) if conv else "", "flags": ";".join(flags),
            "theme": theme[0] if theme and conv == 0 else "", "confidence": confidence,
            "action": "review", "note": "; ".join(notes)})
    flagged.sort(key=lambda x: -x["cost"])

    negatives: list[dict] = []
    if do_ngrams:
        agg: dict[str, dict] = defaultdict(lambda: {"cost": 0.0, "clicks": 0.0, "conv": 0.0, "terms": set(),
                                                    "campaigns": set(), "groups": set()})
        for r in rows:
            for g in ngrams(tokens(r["term"])):
                a = agg[g]
                a["cost"] += r["cost"]
                a["clicks"] += r["clicks"]
                a["conv"] += r["conversions"]
                a["terms"].add(r["term"])
                a["campaigns"].add(r["campaign"])
                a["groups"].add(r["ad_group"])
        cands = {g: a for g, a in agg.items()
                 if a["conv"] == 0 and a["cost"] > 0 and a["cost"] >= threshold and len(a["terms"]) >= 2
                 and not any(p in g for p in protect)}
        # prefer the shortest n-gram that covers the same terms
        keep = {}
        for g in sorted(cands, key=lambda x: (len(x.split()), -cands[x]["cost"])):
            if any(f" {k} " in f" {g} " and cands[k]["terms"] >= cands[g]["terms"] for k in keep):
                continue
            keep[g] = cands[g]
        for g, a in keep.items():
            th = match_theme(g, compiled)
            negatives.append({
                "Keyword": g, "Match Type": "Phrase",
                "Campaign": next(iter(a["campaigns"])) if len(a["campaigns"]) == 1 else "",
                "Ad Group": next(iter(a["groups"])) if len(a["groups"]) == 1 else "",
                "Spend Wasted": round(a["cost"], 2), "Clicks": int(a["clicks"]),
                "Theme": th[0] if th else "Review"})
        terms_in_ngrams = {t for a in keep.values() for t in a["terms"]}
        for f in flagged:
            if "zero-conv" in f["flags"] and f["term"] not in terms_in_ngrams and not any(
                    p in f["term"].lower() for p in protect):
                negatives.append({"Keyword": f["term"], "Match Type": "Exact", "Campaign": f["campaign"],
                                  "Ad Group": f["ad_group"], "Spend Wasted": f["cost"], "Clicks": int(f["clicks"]),
                                  "Theme": f["theme"] or "Review"})
        negatives.sort(key=lambda x: -x["Spend Wasted"])
    return flagged, negatives, threshold


def load_rows(path: str, mapping: dict[str, str], decimal_comma: bool):
    table = read_table(path)
    if not table:
        raise omlib.OMError(f"{path} is empty")
    hi = find_header(table, mapping)
    header = table[hi]
    cols, matched = detect_columns(header, mapping)
    currency = ""
    for h in header:
        m = CURRENCY_CODE.search(h)
        if m:
            currency = m.group(1)
            break
    rows = []
    for raw in table[hi + 1:]:
        if not any(c.strip() for c in raw):
            continue

        def get(field):
            i = cols.get(field)
            return raw[i].strip() if i is not None and i < len(raw) else ""
        term = get("term")
        if not term or term.lower().startswith("total") or term in {"--", "(other)"}:
            continue
        currency = currency or get("currency")
        rows.append({"term": term, "campaign": get("campaign"), "ad_group": get("ad_group"),
                     "match_type": get("match_type"),
                     "cost": parse_number(get("cost"), decimal_comma),
                     "conversions": parse_number(get("conversions"), decimal_comma),
                     "clicks": parse_number(get("clicks"), decimal_comma),
                     "impressions": parse_number(get("impressions"), decimal_comma)})
    return rows, cols, matched, header, currency


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", nargs="?", help="exported report (CSV or tab-separated, UTF-8 or UTF-16)")
    ap.add_argument("--target-cpa", type=float, help="target or average CPA in the account's currency")
    ap.add_argument("--min-spend", type=float, help="fixed zero-conversion spend threshold (overrides CPA x multiplier)")
    ap.add_argument("--campaign-type", choices=sorted(CAMPAIGN_TYPES), help="sets multiplier, min clicks and floor")
    ap.add_argument("--multiplier", type=float, help="override the CPA multiplier")
    ap.add_argument("--min-clicks", type=int, help="override the minimum clicks")
    ap.add_argument("--map", action="append", default=[], metavar="FIELD=Header",
                    help=f"set a column by hand; fields: {', '.join(ALIASES)}")
    ap.add_argument("--decimal-comma", action="store_true", help="numbers use comma decimals (1.234,56)")
    ap.add_argument("--patterns", help="JSON file {theme: [patterns]} merged over the defaults (empty list removes a theme)")
    ap.add_argument("--print-patterns", action="store_true", help="print the default patterns as JSON and exit")
    ap.add_argument("--online-only", action="store_true", help="business serves no local area: flag near-me searches")
    ap.add_argument("--wrong-places", default="", help="comma-separated places the business does not serve")
    ap.add_argument("--protect", default="", help="comma-separated words the business sells; never suggested as negatives")
    ap.add_argument("--days", type=float, help="days in the export period, for a monthly savings estimate")
    ap.add_argument("--no-ngrams", action="store_true", help="skip the n-gram negative keyword analysis")
    ap.add_argument("--out", help="write flagged rows (.csv or .json)")
    ap.add_argument("--negatives", help="write draft negative keywords CSV")
    a = ap.parse_args(argv)

    themes = {k: list(v) for k, v in DEFAULT_PATTERNS.items()}
    if a.print_patterns:
        omlib.emit({**themes, "Near-me (with --online-only)": NEAR_ME})
        return 0
    if not a.csv:
        ap.error("the csv argument is required")
    if a.patterns:
        try:
            extra = json.loads(pathlib.Path(a.patterns).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise omlib.OMError(f"--patterns: {e}")
        for k, v in extra.items():
            if v:
                themes[k] = [str(x) for x in v]
            else:
                themes.pop(k, None)
    themes.pop("Near-me (with --online-only)", None)
    if a.online_only:
        themes["Geographic irrelevance"] = list(NEAR_ME)
    places = [p.strip() for p in a.wrong_places.split(",") if p.strip()]
    if places:
        themes.setdefault("Geographic irrelevance", []).extend(places)
    compiled = compile_patterns(themes)
    protect = [p.strip().lower() for p in a.protect.split(",") if p.strip()]

    mapping = {}
    for m in a.map:
        if "=" not in m:
            raise omlib.OMError(f"--map expects field=Header, got {m!r}")
        k, v = m.split("=", 1)
        mapping[k.strip()] = v.strip()

    if not pathlib.Path(a.csv).is_file():
        raise omlib.OMError(f"no such file: {a.csv}")
    rows, cols, matched, header, currency = load_rows(a.csv, mapping, a.decimal_comma)
    if not rows:
        raise omlib.OMError("no data rows found after the header")
    is_meta = bool(set(matched.values()) & META_HINTS)
    ctype = a.campaign_type or ("meta-feed" if is_meta else "search")
    multiplier, min_clicks, floor = CAMPAIGN_TYPES[ctype]
    multiplier = a.multiplier or multiplier
    min_clicks = a.min_clicks if a.min_clicks is not None else min_clicks

    total_cost = sum(r["cost"] for r in rows)
    total_conv = sum(r["conversions"] for r in rows)
    if a.target_cpa:
        cpa, cpa_source = a.target_cpa, "--target-cpa"
    elif total_conv > 0:
        cpa, cpa_source = total_cost / total_conv, "export average (spend / conversions)"
    else:
        cpa, cpa_source = None, "none"
    if cpa is None and a.min_spend is None:
        if "conversions" not in cols:
            raise omlib.OMError("no conversions column found; set it with --map conversions=\"Header\", "
                                "or pass --target-cpa")
        raise omlib.OMError("no conversions in this export, so there is no CPA: fix conversion tracking first "
                            "(analytics-tracking skill). If conversions are tracked elsewhere, pass --target-cpa "
                            "or --min-spend")

    do_ngrams = not a.no_ngrams and matched.get("term") in SEARCH_TERM_ALIASES
    flagged, negatives, threshold = analyse(
        rows, cpa=cpa, multiplier=multiplier, min_clicks=min_clicks, floor=floor, min_spend=a.min_spend,
        compiled=compiled, protect=protect, do_ngrams=do_ngrams, has_clicks="clicks" in cols)

    flagged_spend = sum(f["cost"] for f in flagged)
    zero_spend = sum(f["cost"] for f in flagged if "zero-conv" in f["flags"] or "intent:" in f["flags"])
    counts: dict[str, int] = defaultdict(int)
    for f in flagged:
        for fl in f["flags"].split(";"):
            counts[fl] += 1
    summary = {
        "file": a.csv, "rows": len(rows), "currency": currency or "unknown (use the account's currency)",
        "campaign_type": ctype, "columns": {k: header[i] for k, i in cols.items()},
        "cpa_used": round(cpa, 2) if cpa else None, "cpa_source": cpa_source,
        "multiplier": multiplier, "min_clicks": min_clicks if "clicks" in cols else "not checked (no clicks column)",
        "conv_rate_floor": floor, "zero_conv_threshold": round(threshold, 2),
        "total_spend": round(total_cost, 2), "total_conversions": round(total_conv, 2),
        "flagged_rows": len(flagged), "flagged_spend": round(flagged_spend, 2),
        "flagged_share": round(flagged_spend / total_cost, 4) if total_cost else 0,
        "zero_conversion_spend": round(zero_spend, 2), "flag_counts": dict(counts),
        "confidence_counts": {c: sum(1 for f in flagged if f["confidence"] == c) for c in ("HIGH", "MEDIUM", "LOW")},
        "negatives_suggested": len(negatives), "top_negatives": negatives[:10],
        "ngrams": "done" if do_ngrams else "skipped (not a search-terms or keyword export, or --no-ngrams)",
        "note": ("Every flag is a review item, not an automatic exclusion. Check sample size, conversion lag, "
                 "assisted conversions and calls/WhatsApp tracking before excluding; savings are estimates."),
    }
    if a.days:
        summary["est_monthly_savings"] = round(zero_spend / (a.days / 30.4), 2)
        summary["est_monthly_savings_label"] = "estimate: excluded spend partly moves to other terms"
    if a.out:
        omlib.emit(flagged, a.out)
    if a.negatives:
        if negatives:
            omlib.emit(negatives, a.negatives, "csv")
        else:
            print("no negative keyword candidates", file=sys.stderr)
    omlib.emit(summary)
    return 0


if __name__ == "__main__":
    omlib.run(main)
