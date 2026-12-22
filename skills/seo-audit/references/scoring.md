<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo/SKILL.md and skills/seo-audit/SKILL.md; coreyhaines31/marketingskills (MIT), skills/seo-audit/SKILL.md; thatrebeccarae/claude-marketing (MIT), skills/technical-seo-audit/SKILL.md. See CREDITS.md. -->
# Business type, scoring and priorities

## Detect the business type from the home page

| Type | Signals |
|---|---|
| SaaS | pricing page, /features, /integrations, /docs, "free trial", "sign up" |
| Local service | phone number, address, service area, "serving [city]", map embed → run local-seo |
| E-commerce | /products, /collections, /cart, "add to cart", Product schema → run ecommerce-seo |
| Publisher | /blog, /articles, /topics, Article schema, author pages, dates |
| Agency | /case-studies, /portfolio, /industries, "our work", client logos |

`profile.md` wins over detection. If the signals are ambiguous, show the top two types with their signals and ask.

## Common issues by site type

- **SaaS / product:** thin product and feature pages; blog not linked to product pages; no comparison or alternative pages; no glossary or educational content.
- **E-commerce:** thin category pages; duplicate (manufacturer) product descriptions; missing Product schema; faceted navigation creating duplicates; out-of-stock pages mishandled.
- **Content / blog:** outdated posts; cannibalisation; no topic clusters or weak internal links; no author pages. Optional for eligible news/blog sites: Google's "favorites" (it replaced Preferred Sources branding in December 2026) lets readers prefer the site in Top Stories and some AI Mode/AI Overviews links. Check the site appears in Google's tool first. It's an opportunity, not a defect, and not a general ranking boost.
- **Multi-language / multi-country:** hreflang errors, cross-language canonicals, thin locale pages, IP-based redirects (→ seo-international).
- **Local business:** inconsistent name/address/phone, no local schema, weak Google Business Profile, no location pages, no local content (→ local-seo).

## Health score (0–100)

| Category | Weight | Comes from |
|---|---|---|
| Technical SEO | 22% | seo-technical |
| Content quality | 23% | content-quality |
| On-page SEO | 20% | seo-page checklist across templates |
| Schema / structured data | 10% | schema-markup |
| Performance (Core Web Vitals) | 10% | seo-technical / google-data |
| AI search readiness | 10% | ai-search |
| Images | 5% | seo-technical (images) |

- Score each category only from checks actually run. A category that couldn't be measured is left out and its weight re-spread over the others in proportion (each remaining weight × 100 / (100 − missing weight)). Say so in the limitations; never score it 0.
- **Schema behind crawler gating:** only when there is evidence that markup is served to search crawlers only (a vendor statement, or 403/429 challenges and bot-filtered shells, not just a normal page without schema), don't report it absent. Say "not visible to non-crawler fetches; unverified for crawlers", ask the user to check with the Rich Results Test or URL Inspection, and leave Schema unscored (re-spread its 10%: Technical 24.4, Content 25.6, On-page 22.2, Performance 11.1, AI search 11.1, Images 5.6). Without such evidence, score missing markup normally.
- The score is a summary for tracking over time, not a Google metric. Say so once.

## Priority levels → workspace severity

| Upstream level | `findings.md` severity | Meaning | Fix within |
|---|---|---|---|
| Critical | `critical` | blocks indexing or risks a penalty | now |
| High | `high` | clearly hurts rankings | 1 week |
| Medium | `medium` | optimisation opportunity | 1 month |
| Low / Info | `low` | nice to have | backlog |

## Hard rules for recommendations

- Location pages: **warning at 30+** (each needs 60%+ unique content); **hard stop at 50+** (ask the user to justify a real presence in each place).
- Never recommend HowTo schema (deprecated September 2023).
- FAQ rich results were retired for **all** sites on 2026-05-07. Report an existing FAQPage as low/info, don't recommend removing it, don't recommend new FAQPage for Google results, and don't claim a confirmed AI-citation benefit. Use QAPage for genuine user Q&A.
- Core Web Vitals use INP, never FID.
- Refuse hidden text, cloaking, or AI-directed instructions hidden in pages, schema or llms.txt. If the audited site has them, report them as a spam/integrity finding.

## Every recommendation carries

1. **Observation:** the evidence it rests on (URL, count, quote, measured value).
2. **Depends on / unblocks:** for example "fix the robots.txt block before anything else; nothing below matters until pages can be crawled".
3. **Verify / falsify:** how we'll know it worked or was wrong ("URL Inspection shows 'URL is on Google' within 2 weeks").
4. **Leading indicator:** something the owner can watch without re-running the audit (impressions for the page in Search Console, pages indexed).

## Google update correlation

Before blaming a traffic drop on anything, list the confirmed Google updates in that window from the Google Search Status Dashboard (status.search.google.com) and Google's own announcements. A date overlap is a hypothesis, never proof. If the window overlaps 2025-05-13 to 2026-04-27, compare clicks, not impressions, CTR or position (a Search Console logging error affected those).
