# The audience.md format

`audience.md` is owned by `customer-research`. Writing, ads, SEO and planning skills read it for who the customers are and the exact words they use, so keep evidence next to every claim.

```markdown
---
updated: 2026-12-22
segments: [working-parents, seniors, students]
evidence_base: "38 Google reviews, 12 Practo reviews, 6 owner-reported front-desk questions, 3 customer chats"
confidence: medium            # high | medium | low (see the confidence rules)
languages_seen: {mr: 45%, en: 35%, hi: 20%}   # from reviews and messages; label as an estimate
---

# Audience

## Segment: Working parents (primary)
- **Who:** parents aged roughly 30–45 within 5 km, booking for themselves and children (inferred from reviews mentioning kids; medium)
- **Job to be done:** functional: get a child's toothache fixed quickly / emotional: feel the child is safe and not scared / social: be seen as a careful parent
- **Triggers:** sudden pain, school dental check letter, a bad experience elsewhere
- **Top pains (scored frequency × intensity):**
  1. Waiting time at clinics (8 × 7 = 56) — "we waited 1.5 hours with a crying kid" (Google review, 2026-09)
  2. Fear of pain (7 × 8 = 56)
- **Desired outcomes:** in their words: "no drama", "doctor explained everything"
- **Objections:** price of treatment plans; "is it really necessary?"
- **Alternatives:** the chain clinic in the mall, home remedies, waiting it out
- **Where they are:** school parents' WhatsApp groups, Google Maps, Instagram (owner-reported)
- **Words they use:** "painless", "kids-friendly", "on time", "दात दुखणे" (Marathi), "daant dard" (Hinglish)
- **Money quotes:**
  > "Doctor was so patient with my son." — Google review, 2026-11
- **Confidence:** medium (11 sources, one segment)

## Segment: …

## Journey (short)
Notices us → checks reviews and photos → WhatsApp to ask the price → first visit → comes back for follow-up → recommends us. Biggest drop: price question on WhatsApp goes unanswered after hours.

## Open questions
- What makes seniors choose us over the closer clinic? (no evidence yet; interview 5)

## Changes
- 2026-12-22: created by customer-research from reviews and owner notes.
```

Rules:
- Every claim says where it came from; inferences say so.
- Quote customers exactly, in their language; add a short translation in brackets if the user needs it. Remove names and anything that identifies a private person.
- Don't create a segment from fewer than 5 independent data points; list it under open questions instead.
- Keep the file short; full quote banks and analysis go in `reports/`.
