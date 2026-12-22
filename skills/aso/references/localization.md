<!-- OpenMarketer's own notes (no upstream source); store limits are from apple-specs.md and google-play-specs.md in this folder. -->
# Localising an app listing by market

## Principles

- **Localise, don't translate.** Research the words people in that market actually search for (in their language and script, and in the mixed forms they type: Hinglish, romanised Japanese, English loanwords). A literal translation of the English keywords often misses them.
- **Each storefront is separate.** Apple keyword fields, titles and subtitles are per localisation; Google Play custom store listings can target countries. A keyword used in one Apple localisation for a storefront can also be indexed there (Apple indexes certain extra localisations per storefront; for example the US storefront also indexes Spanish (Mexico)): check Apple's current storefront-localisation table before relying on it.
- **Screenshots carry the conversion.** Localise captions, show local content (local currency, local names, local payment methods inside the app), and put the strongest benefit for that market first.
- **Prices per storefront.** Set local prices rather than auto-converting; use familiar endings (see the **pricing** skill).
- **Reviews per country.** Ratings are shown per territory on Apple; reply to reviews in the reviewer's language.

## Market notes

| Market | Notes |
|---|---|
| India | Google Play dominates installs; many users search in English, Hindi or Hinglish, or in their regional language. Listings in Hindi and major regional languages (Tamil, Telugu, Marathi, Bengali and others) can help for mass-market apps. Show UPI payment if the app takes payments. Small app size matters on low-storage phones and slow networks. |
| Japan | CJK keyword fields get the full 100 characters on Apple (counted as characters, see apple-specs.md). No spaces needed between Japanese words, but commas still separate keywords. Detailed, information-dense screenshots are common. |
| China (mainland) | Google Play isn't available; Android apps are distributed through local stores (Huawei AppGallery, Xiaomi, OPPO, vivo, Tencent and others), each with its own rules and licences. |
| Brazil and LATAM | Portuguese for Brazil (pt-BR, not pt-PT) and Spanish variants (es-MX versus es-ES); show Pix or local payments where relevant. |
| Europe | Separate localisations for major languages; mention GDPR-friendly privacy where it's a selling point; data-safety and privacy labels are read closely. |
| Middle East | Right-to-left layouts for Arabic and Hebrew screenshots; Arabic keyword fields get the full 100 characters on Apple. |

## Free ways to find local keywords

- Store search suggestions (type the start of a phrase in the store app set to that country and language).
- Competitors' titles, subtitles and descriptions in that storefront.
- Customer reviews in that language (the words people use).
- Google Trends and search autocomplete for the same terms.

Search volumes need paid ASO tools; without them, label keyword choices as judgement based on these signals.
