# Keywords in the customers' languages

People search the way they speak, not the way the business writes its website. A clinic in Pune may have an English site while patients search in Marathi, Hindi, English and Hinglish. Research every language in `profile.md` → `customer_languages`, most important first.

## Language tags for keywords.csv

Use BCP 47 tags in the `language` column, so scripts are not confused:

| Tag | Meaning | Example |
|---|---|---|
| `hi` | Hindi in Devanagari | दांत दर्द का इलाज |
| `hi-Latn` | Hindi typed in Latin letters (transliterated) | daant dard ka ilaj |
| `hi-Latn+en` | Hinglish: Hindi and English mixed, Latin letters | best dentist kothrud mein |
| `mr` | Marathi in Devanagari | दंतवैद्य कोथरूड |
| `es` / `es-MX` / `es-ES` | Spanish, with the country when it matters | dentista cerca de mí |
| `es+en` | Spanglish | best tacos near me abierto ahora |
| `pt-BR` | Brazilian Portuguese | dentista perto de mim |
| `ar` / `ar-Latn` | Arabic script / Arabizi | — |
| `ta`, `te`, `bn`, `gu`, `kn`, `ml`, `pa` | Other Indian languages in their own scripts | — |

Join mixed languages with `+`, main language first. Add `-Latn` (or another script subtag) when the language is typed in a script that is not its usual one.

## Rules

1. **Separate rows, shared page.** The same need in two scripts is two keywords. They can share one target page, or each language can have its own page; decide by what ranks (step 7 of SKILL.md).
2. **Don't translate seed lists word for word.** Find how locals actually phrase it: autocomplete in that language, local forums, reviews, the user's customers. Category names, units and decision words differ ("PG" vs "hostel", "coaching" vs "tuition", "consultorio" vs "clínica").
3. **Test the main spellings.** Transliterated queries have many spellings (ilaj / ilaaj / elaj). Check autocomplete for each and keep the ones that appear; note variants in the report, not as separate rows, unless their results differ.
4. **Set the search language and country** when you search, and say what you used. Results for `hi` from India and `hi` from the UAE differ.
5. **Local search engines.** Most markets use Google, but check `region.md`: Naver (South Korea), Yandex (Russia and some neighbours), Baidu (China) and Seznam (Czechia) have their own suggestions and results.
6. **Voice and chat phrasing.** Spoken queries are longer and more often in the local language or a mix. Add a few full-question forms for local and how-to topics.
7. **Volume in smaller languages is often invisible** to paid tools. Low or no tool volume does not mean no demand: check autocomplete, forums and Search Console impressions before dropping a keyword.

## Writing content for these keywords

This skill reads the language tag from `keywords.csv`. A Hinglish keyword usually needs a page written in natural Hinglish or Hindi, not an English page with the phrase pasted in. A Devanagari keyword needs Devanagari text on the page. Use `multilingual-content` (when installed) for the writing itself and `seo-international` for hreflang when there are several language versions.
