# Transcreation workflow

Transcreation keeps what the source *does* (the promise, the offer, the feeling, the action) and rewrites what it *says* so a reader in the target market responds the same way. Translation is one input; it is never the output.

## The brief

Fill this before writing. Ask only for what the workspace doesn't answer.

```markdown
## Transcreation brief
- Source: <file, URL or pasted text>; source language: <tag>
- Goal and the one action: <book a visit / buy / reply on WhatsApp …>
- Target(s): <language tag + market>, e.g. mr-IN (Pune), hi-Latn+en (Pune, Instagram)
- Channel and placement: <web page / Google ad / Instagram caption / WhatsApp template / SMS / email / GBP post / print flyer>
- Limits: <character limits, sizes, template rules, layout>
- Fixed elements: <prices, dates, offer terms, legal lines, phone, address, brand names>
- Register (from brand.md): <aap / tumhi / usted / tú / vous …; how much English>
- Keywords (from keywords.csv, target language): <rows, or "none: hand off to keyword-research">
- Risk level: low (social, general) | high (price, legal, health, finance, guarantees)
- Native reviewer available? <name or "no">
```

Use BCP 47 tags, as `keywords.csv` does: `hi`, `hi-Latn` (Hindi in Roman letters), `hi-Latn+en` (Hinglish), `mr`, `es-MX`, `pt-BR`, `ar-AE`, `zh-Hant-TW`.

## Steps

1. **Read the source for intent.** For each unit (headline, line, CTA, section), write one line: what is it for (hook, proof, objection, offer, instruction)? This is what the adapted unit must do.
2. **Mark the fixed elements** in the source: numbers, prices, dates, conditions, names, legal text, URLs, phone numbers. These move across exactly (reformatted for the locale, never changed in value).
3. **Mark the culture-bound parts:** idioms, puns, humour, sports and pop-culture references, holidays and seasons, examples, testimonials' context, imagery cues, units, payment methods. Each gets a local equivalent or is dropped; note which.
4. **Draft natively.** Write each unit in the target language as a local writer would, from its intent, not from the English sentence. Keep sentence rhythm native (shorter or longer is fine). Apply the glossary.
5. **Fit the channel.** Count characters in the target script, check SMS encoding, line breaks, button labels, RTL layout and font support ([quality-checklist.md](quality-checklist.md)).
6. **Back-translate key lines** literally into the source language. Compare: same promise, same conditions, nothing added or lost? Fix any drift.
7. **Self-check** with [quality-checklist.md](quality-checklist.md), including AI tells in the target language.
8. **Flag for review.** Mark every line that needs a native reviewer with the reason. High-risk lines are never marked final without one.
9. **Save decisions:** glossary entries and register choices to `brand.md`, customer phrases to `audience.md`.

### When there are several targets
Do the main target first, settle the glossary, then the others. For variety pairs (es-MX and es-ES, pt-BR and pt-PT), write each from the source; don't convert one variety into the other by swapping words.

### When the source is weak
If the source copy is unclear or makes claims without proof, say so before adapting. Transcreation carries problems across faithfully; fix them with **copywriting** or **copy-editing** first, or adapt and list them as source issues.

## Side-by-side output

One table per piece in `reports/YYYY-MM-DD-transcreation-<slug>.md`. Keep each row to one unit.

```markdown
## Clinic service page → mr-IN (web, Devanagari, "tumhi" with respect, everyday Marathi)

| # | Source | Adapted | Back-translation (key lines) | Notes |
|---|---|---|---|---|
| 1 | Gentle root canal treatment in Kothrud | कोथरूडमध्ये वेदना कमी करणारे रूट कॅनाल उपचार | Root canal treatment that reduces pain, in Kothrud | "Gentle" → "reduces pain": closer to how patients search; avoids "painless" (a health claim) |
| 2 | Book now | अपॉइंटमेंट बुक करा | Book an appointment | "Appointment" kept in English: patients say it |
| 3 | ₹4,999 onwards | ₹4,999 पासून | From ₹4,999 | Western digits kept, not ४,९९९ (client's other material uses them). [REVIEW: price] |
```

Example lines show the format only; real output must come from the user's content.

Under the tables, add:
- **Glossary additions** (term, decision, reason).
- **Keyword notes:** which target-language keywords were used and where, or the hand-off.
- **Review list:** line numbers, reason (legal / price / medical / low confidence), suggested reviewer type.
- **Source issues** found while adapting.

Final copy files hold only the clean adapted text, structured for pasting (headings, title, meta, alt text, CTA, or message body), with `[REVIEW]` left on unreviewed lines.
