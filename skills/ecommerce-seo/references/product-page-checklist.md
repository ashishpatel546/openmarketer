<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-ecommerce/SKILL.md (product checklist, scoring, Product schema, crawler-gated markup) and skills/seo-programmatic/SKILL.md (index bloat). See CREDITS.md. -->
# Product and category page checklist

## Product page

### Title tag
- [ ] Contains the primary product keyword (in the language shoppers use)
- [ ] Includes the brand name
- [ ] Under 60 characters (no truncation in results)
- [ ] Format: `[Product Name] - [Key Feature] | [Brand]`

### Meta description
- [ ] Product keyword + benefit
- [ ] Price or "from [price]" where it helps
- [ ] Call to action (Shop now, Free shipping, Cash on delivery where relevant)
- [ ] Under 155 characters

### Headings
- [ ] Single H1 matching the product name
- [ ] H2s for Features, Specifications, Reviews, Related products
- [ ] No duplicate H1s across product variants

### Images
- [ ] Alt text = product name + distinguishing feature
- [ ] Descriptive file names (not `IMG_001.jpg`)
- [ ] Modern format (WebP or AVIF) with fallback
- [ ] At least 3 images (hero, detail, in use)
- [ ] Google recommends at least 50K pixels (width × height) for merchant listings; larger (for example 800px+) is common practice, not a rule
- [ ] Lazy loading on below-the-fold images only (never the hero image, it's usually the LCP element)
- [ ] AI-generated product images labelled as Merchant Center requires

### Internal links
- [ ] Breadcrumbs: Home > Category > Subcategory > Product
- [ ] Related products (cross-sell, upsell)
- [ ] Link back to the category with a descriptive anchor

### Content
- [ ] Unique description, not the manufacturer's copy (marketplace sellers and resellers share it, so it's duplicate)
- [ ] 200+ words of description body
- [ ] Specs as a table, not only prose
- [ ] Reviews on the page
- [ ] Shipping, returns and payment options (including local ones such as cash on delivery, UPI, Pix, installments) visible

### Scoring

| Category | Weight | Criteria |
|---|---|---|
| Schema completeness | 25% | Required + recommended Product fields (see crawler-gated markup) |
| Title and meta | 15% | Keyword placement, length, format |
| Images | 20% | Alt text, format, size, count |
| Content | 20% | Unique description, specs, reviews |
| Internal links | 10% | Breadcrumbs, related products, categories |
| Technical | 10% | Speed, mobile rendering, canonical |

## Product structured data

Required for merchant listings: `name`, `image`, `offers`. Use `Offer`, not `AggregateOffer`, for merchant listings. `price` greater than zero, and `priceCurrency` whenever `price` is set.

Recommended: `sku`, `description`, `brand`, `offers.seller`, `gtin13`/`gtin14`/`mpn`, `aggregateRating`, `review`, `color`/`material`/`size`, `shippingDetails` (shipping and returns can also be set in Search Console without a Merchant Center account), `hasMerchantReturnPolicy`, `category`. `hasAdultConsideration` is required for adult-oriented products (added 2026-05-20); Google Search supports only the value `https://schema.org/SexualContentConsideration`.

### Validation rules
1. `price` is a number string, not "$29.99" (no currency symbol)
2. `availability` uses the full Schema.org URL
3. `image` is an array with at least one high-resolution image URL
4. `priceCurrency` is ISO 4217 (USD, EUR, GBP, INR, BRL…)
5. If `brand` is present, `brand.name` isn't empty or "N/A"
6. Sale periods use `validFrom` plus `validThrough` or `priceValidUntil`, ISO 8601, with time zone when known
7. If `aggregateRating` is present: `ratingValue` and `reviewCount` (review-snippet docs also accept `ratingCount`)
8. No fake reviews or undisclosed incentivised reviews, in visible content or markup

Generating the JSON-LD itself is `schema-markup`'s job.

### Schema scoring

| Completeness | Score |
|---|---|
| All required fields | 50/100 |
| + aggregateRating | 65/100 |
| + sku/gtin/mpn | 75/100 |
| + shippingDetails | 85/100 |
| + merchantReturnPolicy | 90/100 |
| + reviews (3+) | 100/100 |

### Crawler-gated markup
Some platforms serve Product/Offer markup only to verified search-engine crawlers. Only when there is evidence of gating (a vendor statement that markup is bot-only, or blocked or stripped responses such as HTTP 403/429 challenges, not a normal 200 page without schema), check with Search Console URL Inspection or the Rich Results Test before reporting markup as missing. Until verified, report "not visible to non-crawler fetches; unverified for crawlers", mark schema as unverified rather than 0, and renormalise the overall score over the verified categories. User-agent spoofing is not a substitute. Without gating evidence, score missing markup normally, even on hosted stores.

## Category pages and faceted navigation

- Category pages usually target the head terms ("running shoes for women"); give them a unique intro (above or below the grid), a descriptive H1, helpful buying notes and FAQs, and links to subcategories.
- Pagination: each page is indexable with a self-canonical; reserve noindex or canonical consolidation for true duplicates or low-value filtered views.
- Faceted navigation (filters for size, colour, price, sort): canonical to the base category or noindex for duplicate or low-value combinations. Let a filter combination be its own indexable page only when it has real search demand ("red running shoes"), unique products and its own title and intro.
- Out-of-stock products: keep the page (with availability) if it's coming back; if it's gone for good, redirect to the closest replacement or the category, or return 404/410 if nothing fits.
- Variants: one canonical product URL unless variants have their own demand (for example a colour people search for by name).
- Watch the indexed vs intended page count in Search Console monthly.

## Speed (common store issues)

Good thresholds: LCP under 2.5 s, INP under 200 ms, CLS under 0.1. Typical causes on hosted stores: too many apps or plugins adding scripts, unoptimised images, render-blocking scripts, heavy themes, third-party widgets (chat, social embeds), no lazy loading below the fold. Hand deep fixes to `seo-technical`.
