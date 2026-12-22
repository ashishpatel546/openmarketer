<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-programmatic/SKILL.md and skills/seo/references/quality-gates.md. See CREDITS.md. -->
# Thin-content gates for pages built from templates

## Quality gates

| Metric | Threshold | Action |
|---|---|---|
| Pages without content review | 100+ | ⚠️ WARNING: require a content review before publishing |
| Pages without justification | 500+ | 🛑 HARD STOP: require the user's explicit approval and a thin-content review |
| Unique content per page | <40% | ❌ Flag as thin (penalty risk) |
| Unique content per page | <30% | 🛑 HARD STOP |
| Body words per page | <300 | ⚠️ Review: may lack enough value |
| Location pages | 30+ | ⚠️ WARNING: 60%+ unique content each, real local information |
| Location pages | 50+ | 🛑 HARD STOP: the user must show a real presence or service in each place |

## Uniqueness

Unique content % = (words unique to this page) ÷ (total words on the page) × 100, measured against all other pages in the set. Shared header, footer and navigation are excluded; template boilerplate text is included.

**Metadata is scored separately.** A set can pass on body text and still use one generated title and description shape on every URL. Compare titles and descriptions across the set and treat one shared shape as a failure on its own.
To measure both, run the `content-quality` skill's `scripts/content_stats.py` on a sample of the set (`--dup-threshold 0.8`): `near_duplicates` lists page pairs by 5-gram Jaccard similarity and `templated_metadata` shows titles and descriptions sharing one shape. Without it, compare pages side by side.

## Scaled content abuse (context)

Google's scaled content abuse policy (introduced March 2024) explicitly covers using generative AI tools to make many pages without adding value, including automated translation or synonym swapping. Google reported a 45% reduction in low-quality, unoriginal content in results after the March 2024 enforcement. Reports of mass manual actions in mid-2025 came from third parties, not Google.

Site reputation abuse (third-party content hosted on a strong site to borrow its signals) is a policy risk everywhere. Since 2026-08-30 enforcement differs by searcher region: manual actions outside the EEA; for EEA users the section may be treated separately from the main domain.

## Safeguards

- **Differentiation:** at least 30-40% genuinely unique content between any two pages, not just a swapped city or product name.
- **Human review:** read 5-10% of generated pages before publishing.
- **Progressive rollout:** publish in batches of 50-100, watch indexing and rankings for 2-4 weeks, then expand. Never publish 500+ at once without review.
- **Standalone test:** would this page be worth publishing if no similar page existed?
- **Swap test (locations):** if you can swap the city name and the text still reads true, it's a doorway page.

## Safe at scale vs risky

| Safe | Risky |
|---|---|
| Integration pages with real setup steps | Location pages with only the city swapped |
| Template or tool pages with a usable download or function | "Best [tool] for [industry]" with nothing industry-specific |
| Glossary pages with 200+ word definitions and examples | "[Competitor] alternative" without real comparison data |
| Product pages with unique specs, photos, reviews | AI-written pages with no review or added value |
| Data pages with unique numbers per record | Pages where over 60% is shared boilerplate |

## Canonicals, sitemaps, index bloat

- Every page has a self-referencing canonical. Parameter variations (sort, filter) canonical to the base URL when they duplicate it. If a template page overlaps a hand-written page, the hand-written page is canonical.
- Sitemaps: split at 50,000 URLs or 50 MB uncompressed, use a sitemap index, `<lastmod>` = real data update time, leave noindexed pages out, list the sitemap in robots.txt.
- Noindex pages that fail the gates until they're improved; merge records with too little data into combined pages.
- Over 10,000 pages: watch crawl stats in Search Console; compare indexed vs intended page counts monthly.

## URL rules

Lowercase hyphenated slugs from the data, a logical hierarchy, unique slugs enforced at generation, under 100 characters, no query parameters for main content, consistent trailing slashes. For non-Latin languages, decide between native-script slugs (shown percent-encoded in some places) and transliterated slugs, and keep the choice consistent.
