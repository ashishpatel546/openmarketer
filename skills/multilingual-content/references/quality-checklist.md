# Quality checklist

Run this on every adapted piece before handing it over. Record failures in the Notes column of the side-by-side sheet.

## Every piece

- [ ] **Meaning:** back-translation of headline, offer, CTA and every price, date, condition, legal and health line matches the source. Nothing added, softened or strengthened.
- [ ] **Fixed elements** carried exactly: prices, percentages, dates, phone, address, URLs, brand and product names (per glossary).
- [ ] **Variety, script and register** match the brief and `brand.md`; the same "you" form throughout.
- [ ] **Glossary** applied; romanised spellings consistent.
- [ ] **Local formats:** numbers (Indian lakh/crore grouping where relevant), currency symbol and position, dates with local month names, phone with country code, address order.
- [ ] **Culture:** idioms, jokes, sports, festival and season references replaced or removed; examples and names a local reader recognises; nothing offensive or loaded in the target culture (ask if unsure).
- [ ] **Legal lines** present that the market expects (price inclusive of tax where required, disclaimers, opt-out text), and flagged for review.
- [ ] **Reads aloud naturally** to the target reader: would a local business write this?
- [ ] **Accessibility:** alt text, button labels and form labels adapted too, not left in the source language.

## Machine-translation pitfalls

Check for these whether you drafted from scratch or a tool did:
- **Literal idioms** ("break a leg", "piece of cake") and English word order kept in the target language.
- **Wrong "you"** or switching between formal and informal mid-piece; wrong gender or number agreement.
- **False friends** and words with different meanings in another variety (Spain Spanish word that is vulgar in Mexico; Portugal word unknown in Brazil).
- **Over-formal vocabulary:** dictionary words customers never use (shuddh Hindi, literary Tamil in a social post).
- **Proper nouns translated** (brand names, place names, street names) or, the reverse, common words left in English that should be translated.
- **Lost conditions:** "up to", "from", "T&C apply", "for new customers" dropped.
- **Numbers reformatted wrongly:** decimal and thousands separators swapped, currency changed without converting, units not converted.
- **Script problems:** broken conjuncts or missing glyphs in Indic scripts, unjoined Arabic letters, Latin punctuation in the wrong direction in RTL text, mixed digit systems.
- **Machine-translated pages published without review** can be treated by search engines as low-value scaled content; the **seo-international** skill covers this risk for sites.

## AI tells in other languages

AI-written text has the same tells in every language: stock openers ("आज के इस डिजिटल युग में", "En el mundo actual"), "it's not X, it's Y" reveals, tidy moral closers, lists of three abstract nouns, every paragraph the same length, and English punctuation habits (em dashes, Title Case Headings) carried into languages that don't use them. Rewrite from the facts.

## Per channel

| Channel | Checks |
|---|---|
| Web page | Unique title (about 50–60 characters; non-Latin scripts may truncate earlier, so check a preview) and meta description per language; headings use target-language keywords; slug follows the site's pattern; `<html lang>` and `inLanguage`; font supports the script; RTL layout mirrored where needed. Hand hreflang to seo-international. |
| Article | As web page, plus internal links point to same-language pages; examples and sources are local where possible. |
| Search ads | Re-check every field limit in the target language; double-width characters (Chinese, Japanese, Korean) count as two in Google Ads. Keywords from keyword-research, not translated. Display URL path in the target language or neutral. |
| Social ads and posts | First line hooks in the target language; hashtags researched in that language (don't translate hashtags); text on images adapted and still legible; captions and subtitles for video. |
| WhatsApp | Each language version of a Business Platform template is usually submitted and approved on its own: check with the provider. Variables ({{1}}) stay in place and grammar still works with any value. Opt-out wording in the customer's language. Compliance via sms-whatsapp. |
| SMS | Non-Latin scripts (Devanagari, Arabic, Tamil …) switch to Unicode encoding: about 70 characters per segment instead of 160, fewer when split. Count, then shorten. In regulated markets (India's DLT, for example) a translated message is a new template that must be registered. |
| Email | Subject line and preview text adapted, not translated; sender name; footer, address and unsubscribe text in the target language; RTL email layout tested in common clients. |
| Google Business Profile post | Short, local, one CTA button; the post's language matches the profile's audience; no phone numbers in the text if the platform rejects them; offer terms intact. |
| Print and signage | Native script; size and line height for the script; check with the printer that fonts are embedded; proof the printed sample with a native reader. |

## Layout and length

- Text often grows when moving from English to German, French, Spanish, Portuguese, Arabic and many Indian languages, and shrinks into Chinese, Japanese and Korean. Don't trust an estimate: lay out the real copy and look for overflow in buttons, headings, banners and nav.
- Indic scripts need more line height than Latin; Malayalam and Tamil words are long and wrap poorly in narrow columns.
- **RTL (Arabic, Urdu, Persian, Hebrew):** mirror the layout (navigation, arrows, progress, icons with direction), set `dir="rtl"`; numbers, phone numbers, Latin brand names and URLs stay left-to-right inside RTL text, so check their order. Don't letter-space, italicise or hyphenate Arabic script. Use a font made for the script.
- **New or rare characters:** check they render on the audience's devices before relying on them (for example the UAE dirham sign, U+20C3, was only added to Unicode 18.0 in September 2026, so many devices won't show it yet; "AED" or "د.إ" is safer for now).

## When a native human reviewer is required

Always, before publishing, for:
- prices, offers and their conditions; anything that could be read as a binding promise;
- legal, regulatory and compliance lines (terms, disclaimers, consent and opt-out wording, tax statements);
- medical, health, financial, insurance and education-result claims;
- any language or variety you are not confident writing natively (say so);
- print runs, signage and paid campaigns with significant spend;
- dialect copy (Gulf Arabic, Cantonese, spoken Tamil) and humour.

Recommended, not required: organic social posts and internal templates, when the brand has a native speaker on staff to glance at them.

What to give the reviewer: the side-by-side sheet, the brief (market, channel, register), the glossary, and specific questions ("Does line 4 sound like a clinic or a government notice?"). Record their changes back into the glossary.

This checklist is practical guidance, not legal advice; regulated claims also need the client's own compliance check.
