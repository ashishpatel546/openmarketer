# The competitors.md format

`competitors.md` is the client's single source of truth about competitors. This skill owns it; other skills read it (marketing-plan, copywriting, local-seo, ads-strategy, public-relations). Update entries in place, keep dates on every fact, and add a dated line to the change log instead of deleting old facts silently.

```markdown
---
updated: 2026-12-22
our_positioning: "Painless family dentistry in Kothrud, open Sundays"
competitors: [smile-care-kothrud, city-dental-chain, dr-mehta-clinic]
---

# Competitors

## Smile Care Kothrud
- **slug:** smile-care-kothrud
- **type:** direct            # direct | indirect | alternative (doing nothing, DIY, a marketplace)
- **website:** https://example.com
- **where:** Kothrud, Pune; 1 location
- **map listing:** 4.7★, 620 reviews, about 25 new a month, replies to most (observed 2026-12-20)
- **regional platforms:** Practo (4.6★, 210 reviews), JustDial (observed 2026-12-20)
- **positioning:** "Advanced dentistry at affordable prices" (home page headline, 2026-12-20)
- **audience:** families and seniors (inferred from site copy and photos)
- **offer and prices:** consultation 300 INR; aligners from 45,000 INR (pricing page, 2026-12-20)
- **channels seen:** Google listing posts weekly, Instagram reels 3/week, Meta ads running since 2026-10 (Meta Ad Library, observed)
- **strengths:** review volume; Sunday hours (observed)
- **weaknesses:** 14 of 31 low reviews since 2026-01 mention waiting time (theme, observed)
- **best for / not ideal for:** best for price-led patients; less suited to anxious patients (inference)
- **our angle against them:** shorter waits, booking on WhatsApp (hypothesis, needs proof)
- **sources:** reports/2026-12-22-competitors.md
- **last checked:** 2026-12-20

## Change log
| Date | Competitor | What changed | Source |
|---|---|---|---|
| 2026-12-20 | smile-care-kothrud | Started Meta ads (first seen 2026-10-04) | Meta Ad Library |
```

Rules:
- Facts carry a source and a date; inferences say "(inference)"; ideas say "(hypothesis)".
- "Not observed" is not "doesn't have": write "not listed on their site (as of date)".
- Never state motive ("because they're desperate"); record what changed.
- Keep raw notes and long tables in `reports/`, not here. This file stays short enough to read in two minutes.
- Use `unknown` for anything not checked.
