# The brand.md format

`brand.md` is owned by `brand-voice`. Every writing skill (copywriting, article-writer, email-marketing, social-media, ad-creative, public-relations) reads it before writing, so it must be short, concrete and usable. The YAML block is for skills to read quickly; the sections are for people.

```markdown
---
brand_name: Sharma Dental Care
updated: 2026-12-22
source: site extraction + owner interview   # site | conversation | import | mixed
confidence: medium                          # high | medium | low
archetype: [Caregiver, Sage]
voice_axes: {formal_casual: 6, rational_emotional: 6, playful_serious: 7, bold_subtle: 6, traditional_innovative: 4, expert_accessible: 8}
descriptors: [reassuring, clear, warm]
languages:
  - code: mr
    register: polite "tumhi" form; everyday Marathi, not literary
  - code: hi
    register: "aap"; simple Hindi; English words for dental terms are fine (Hinglish)
  - code: en
    register: plain Indian English
colors: {primary: "#0E7C86", secondary: ["#F4B942"], background: "#FFFFFF", text: "#1A1A1A", avoid: []}
fonts: {heading: Poppins, body: "Noto Sans", notes: "Noto Sans Devanagari for Marathi and Hindi"}
---

# Sharma Dental Care: brand voice

## Who we are
One paragraph in plain words: what we do, for whom, and what makes us different.

## Voice attributes
| We are | We are not | Example |
|---|---|---|
| Reassuring | Patronising | "Most patients tell us it hurt less than they feared." |
| Clear | Clinical jargon | "Root canal: we clean the inside of the tooth so it stops hurting." |
| Warm | Over-familiar | "See you on Saturday, Mrs Kulkarni." |

## Tone by context
| Context | Formality | Humour | Empathy | Notes |
|---|---|---|---|---|
| Website | medium | light | high | |
| Social | low | medium | medium | |
| WhatsApp replies | low–medium | none | high | Reply within 15 minutes in clinic hours |
| Reviews replies | medium | none | very high | Never confirm someone is a patient in a public reply |
| Complaints and crises | high | none | very high | |

## Messaging
- **Promise:** one sentence.
- **Value propositions (3–5) with proof:** each with a real, checkable proof point.
- **Elevator pitch (30 seconds):**
- **Boilerplate (for press and about pages):**
- **Taglines (options):**

## Words
- **Use:** words customers use (from audience.md), in each language
- **Avoid:** jargon, claims we can't prove, words that are rude or loaded in a customer language
- **Spelling and style:** for example British or American English, numbers as numerals, sentence-case headings

## Per-language notes
For each customer language: register (formal or informal address), whether mixing with English is normal, script, number and date formats, and words that change meaning or feel between languages. Write content natively in each language; don't translate word for word.

## Glossary
Maintained by `multilingual-content`: terms never translated (brand and product names), preferred term per language, and fixed romanised spellings. Leave the heading here even when empty.

## Visual style
Colours, fonts, imagery style, photo subjects, mood, what to avoid.

## Before and after
Two or three rewrites that show the voice in action.

## Changes
- 2026-12-22: created by brand-voice.
```

Rules: use `unknown` for anything not known. Keep it under about two screens; long examples go in `reports/`. Keep the dated `## Changes` list when updating.
