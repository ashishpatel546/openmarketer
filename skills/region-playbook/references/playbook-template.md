# region.md template

Write the client's `region.md` in this shape. Keep it short and specific to the client: their places, languages and business type, not a country encyclopedia. One `## Market:` section per country.

## Rules for every entry

- **Source and date.** Each fact ends with its source (URL, or "user, 2026-12-22" for something the owner told you) and `Last checked: YYYY-MM-DD`. A whole table may share one source line if every row comes from it.
- **Unverified items** say `unverified — check` in the text and are listed again under `## To confirm`.
- **Calendar rows** carry the actual date for a named year, never "usually in October" alone. Add the usual window only as a note.
- **Rules** are pointers: what it means for this business in one or two lines, plus the official source. Mark the section "General guidance, not legal advice."
- Talk to the user in their language, but keep `region.md` in English unless the user asks otherwise, with local terms in the local script where they help (`दिवाली`, `ಉಗಾದಿ`).

## Template

```markdown
---
client: sharma-dental
markets: [IN]
languages: [mr, hi, en]
last_full_review: 2026-12-22
next_review_due: 2027-12-22
---

# Region playbook: Sharma Dental Care

Built by region-playbook from: India playbook (shipped), filtered to Pune, Maharashtra; Marathi, Hindi, English; clinic (dentist).

## Market: India (IN)

### 1. Market snapshot
Where the client sells (state, cities, areas, radius), currency, time zone, main search engine, and 3–5 facts that most change the marketing here.

### 2. Languages, scripts and how people search
Each customer language with its script, how people type it (native script, romanised, a mix), voice search use, and example queries from the client's field. Note which language each channel should use.

### 3. Platforms and apps people actually use
Search, video, social, messaging and local apps, ordered by importance for this business. Include platforms that are banned or shut down here, so no skill plans around them.

### 4. Maps, directories and review sites
The listings that matter for this business type, with a one-line note each. Detail and submission steps belong to the local-seo skill.

### 5. Marketplaces
Only if the client sells products or bookable services.

### 6. Payments and trust signals
How customers pay (cards, wallets, bank transfer, instant-payment rails, cash on delivery, instalments) and what makes a small business look trustworthy (tax number on invoices, address, phone, return policy, reviews).

### 7. Seasonal and festival calendar
| Date | Moment | Where / who | Lead time and prep start | Source | Last checked |
|---|---|---|---|---|---|

Next 12 months, sorted by date. Then the recurring seasons (weather, school terms, exams, weddings, tax year end, pay days) as notes with their usual windows and the source.

### 8. Shopping events
Big sale events with this year's dates when announced; otherwise "usually <window>; dates announced about <lead> before".

### 9. Rules marketers must know (pointers)
General guidance, not legal advice.
- Privacy and consent: …
- Calls, SMS, email and messaging: … (detail: sms-whatsapp skill)
- Advertising standards and influencer disclosure: …
- Consumer protection, pricing and online selling: …
- Sector rules for this business: …

### 10. Pricing, numbers and formats
Currency symbol and placement, digit grouping, common price endings, tax-inclusive display, date and phone formats, units.

### 11. Cultural do's and don'ts
Greetings, colours, imagery, religion, food, humour and sensitive topics, as specific to the client's audience as possible.

### 12. Local-business norms
How customers find, contact and choose a local business here (messaging apps, phone calls, walk-ins, word of mouth, who decides), and what they expect after the sale.

### Sources
Numbered list of every URL used, with the date checked.

## To confirm
- [ ] Each `unverified — check` item, with who could confirm it (the owner, a local staff member, the regulator's site).

## Changes
- 2026-12-22: built from the shipped India playbook.
```

## Multi-country clients

Put the shared header first (client, all markets, languages per market, last full review). Then one complete `## Market:` section per country, each with its own sources and `Last checked` dates. When two markets share a language (Spain and Mexico, India and Nepal), still keep separate sections: platforms, payments, holidays and rules differ.

## Keeping it short

For a single-location business, aim for 80–150 lines. Leave out sections that don't apply (marketplaces for a dentist) with one line saying so, so a later skill knows it was considered, not forgotten.
