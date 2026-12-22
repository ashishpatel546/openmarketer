<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-hreflang/SKILL.md. See CREDITS.md. -->
# hreflang rules, codes and implementation

Evidence and source links for most rules are in [international-checklist.md](international-checklist.md).

## Validation checks

1. **Self-reference.** Every page lists itself in its own hreflang set, and that URL matches the page's canonical exactly (protocol, host, trailing slash).
2. **Return tags.** If A lists B, B must list A. A missing return tag means **that pair** may be ignored. Report the affected pairs; don't claim one broken pair invalidates every other valid reciprocal pair.
3. **x-default.** Recommended where there's a fallback (a language selector or default version) for unmatched users; not required for other annotations to be valid. One per set, with return tags like any other entry. A root `/` that redirects or picks a language should usually be the x-default.
4. **Language codes.** ISO 639-1 (two letters: `en`, `fr`, `hi`, `ja`). Optional ISO 15924 script: `zh-Hans` / `zh-Hant`, also with region (`zh-Hans-US`). Wrong: `eng` (ISO 639-2), `jp` (use `ja`). `zh` alone is valid but ambiguous for script-specific pages.
5. **Region codes.** Optional ISO 3166-1 alpha-2, after the language: `en-GB`, `pt-BR`, `es-MX`, `hi-IN`. A region alone is invalid (`be` is the Belarusian *language*, not Belgium). Wrong: `en-uk` (use `en-GB`), `EU`/`UN`, `es-LA` (Latin America isn't a country), `es-419` (not ISO 3166-1; list the countries).
6. **Canonical alignment.** hreflang only on canonical URLs; a page canonicalised elsewhere has its hreflang ignored; non-canonical URLs shouldn't be in any set; the preferred canonical must be inside the cluster.
7. **Protocol consistency.** All URLs in a set use HTTPS (update after an HTTPS migration).
8. **Targets.** Every hreflang URL returns 200, is indexable and isn't redirected. No duplicate language-region code pointing to different URLs.
9. **Cross-domain** (`example.com` ↔ `example.de`) works with return tags on both; a sitemap is the easiest place for it, and both domains should be verified in Search Console.

## Geotargeting signals

- Practical heuristic (not a confirmed Google ranking order): **ccTLD > hreflang > server location/IP > local addresses, language, currency, Business Profile.** hreflang is a hint, not a directive. Google ignores locational meta tags and HTML geotargeting attributes.
- The Search Console International Targeting report and manual country setting were **removed in 2022**. Don't recommend them.
- **Bing** treats hreflang as a weak signal; it relies on `<html lang>`, `<meta http-equiv="content-language">`, ccTLD and server location. Yandex supports hreflang like Google. If Bing or Yandex matter in the client's region, add both `lang` and `content-language`.
- **Region-specific Google units** (documentation added 2026-09-08; https://developers.google.com/search/docs/appearance/aggregator-features):
  - **EEA only:** aggregator and supplier units (hotels, flights, ground transport, products; local businesses since 2026-09-18; things to do since 2026-11-09), the ecosystem carousel, job-site features.
  - **Türkiye:** places-site features (hotels, local businesses).
  - **South Africa:** a badge and refinement chip for travel, products, car hire, food delivery and ground transport.
  - Structured-data carousels in all three, with different query types.
  These are about eligibility, not ranking. If the site serves those regions, note whether the business is an aggregator or a direct supplier and point to the documentation, so the client isn't surprised by a different results layout there.

## Common mistakes

| Issue | Severity | Fix |
|---|---|---|
| Missing self-reference | high | add the page's own entry |
| Missing return tags | high (for the pairs affected) | add matching entries on every alternate |
| All locales canonical to one language | critical | self-canonical on each translated page |
| hreflang on a non-canonical URL | high | move it to the canonical URL |
| Invalid language code (`eng`, `jp`) | high | ISO 639-1 |
| Invalid region code (`en-uk`, `es-LA`) | high | ISO 3166-1 alpha-2 |
| Targets 404, redirect or noindexed | high | point to the final, indexable URL |
| HTML and sitemap annotations disagree | high | make them agree, or keep one method |
| No x-default where a fallback exists | medium | add x-default |
| HTTP/HTTPS or trailing-slash mismatch | medium | match the canonical exactly |
| IP or Accept-Language redirects | high | separate URLs + hreflang + a visible language switcher; Googlebot crawls mostly from US IPs without Accept-Language |
| Language only in a cookie or `?lang=` parameter | high | a unique URL per language |

## Implementation methods

All three are equivalent for Google; if you use more than one, they must agree (a conflicting pair is dropped).

| Method | Best for | Note |
|---|---|---|
| HTML `<link>` in `<head>` | small sites, < ~10 locales | visible in source; adds weight to every page |
| HTTP `Link` header | PDFs and other non-HTML files | set in server/CDN config |
| XML sitemap `<xhtml:link>` | many locales, many pages, cross-domain | no page weight; easiest to manage centrally |

```html
<link rel="alternate" hreflang="en-GB" href="https://example.com/uk/page" />
<link rel="alternate" hreflang="fr-CH" href="https://example.com/ch-fr/page" />
<link rel="alternate" hreflang="de-CH" href="https://example.com/ch-de/page" />
<link rel="alternate" hreflang="x-default" href="https://example.com/page" />
```

```
Link: <https://example.com/file.pdf>; rel="alternate"; hreflang="en",
      <https://example.com/fr/file.pdf>; rel="alternate"; hreflang="fr"
```

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
  <url>
    <loc>https://example.com/page</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://example.com/page" />
    <xhtml:link rel="alternate" hreflang="fr" href="https://example.com/fr/page" />
    <xhtml:link rel="alternate" hreflang="x-default" href="https://example.com/page" />
  </url>
  <url>
    <loc>https://example.com/fr/page</loc>
    <xhtml:link rel="alternate" hreflang="en" href="https://example.com/page" />
    <xhtml:link rel="alternate" hreflang="fr" href="https://example.com/fr/page" />
    <xhtml:link rel="alternate" hreflang="x-default" href="https://example.com/page" />
  </url>
</urlset>
```

Sitemap rules: declare `xmlns:xhtml`; every `<url>` lists **all** alternates including itself; every alternate also gets its own `<url>`. Only `<loc>` counts toward the 50,000-URL limit, but with many alternates the 50 MB limit bites first: plan 2,000–5,000 URLs per file. Split by content type, not by locale.

## Generating hreflang

1. Detect languages (path, subdomain, ccTLD, `<html lang>`), and confirm the markets with `region.md`.
2. Map equivalent pages across languages (same purpose, real translation). A page with no equivalent simply isn't in a set.
3. Validate every code.
4. Generate the full set per page, including self.
5. Check every relationship is two-way.
6. Add x-default where a fallback exists.
7. Output in the chosen method; for frameworks, note quirks (Next.js `alternates.languages` doesn't add the self-referencing link for the `<loc>` URL automatically).
