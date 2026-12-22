<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/microsoft-ads/SKILL.md, REFERENCE.md and CHECKS.md. See CREDITS.md. -->
# Microsoft Advertising (Bing) Add-On

Most search advertisers run Microsoft Advertising as an extension of Google Ads: import the Google account, then fix what the import gets wrong. Worth testing when the audience skews desktop, older, higher income or B2B. The API reference and Clarity setup details from upstream are not included.

## What it reaches

- **Search:** Bing, Yahoo, DuckDuckGo and partner sites.
- **Shopping:** from Microsoft Merchant Center (a separate feed from Google's).
- **Audience ads:** native placements on the Microsoft Audience Network (MSN, Outlook, Edge).
- **Performance Max**, **Dynamic Search Ads**, **App install**.

| | Microsoft | Google |
|---|---|---|
| Search volume | A fraction of Google's (upstream estimate about 10 to 15%; varies by country) | Dominant |
| CPC | Upstream reports typically 30 to 40% lower (practitioner/vendor claim; check in the planner) | Higher |
| Audience | Older, higher income, desktop-heavy | Broader |
| Unique targeting | LinkedIn profile targeting | None |

Share varies a lot by market: meaningful in the US, UK, Canada and parts of Europe; small in India and much of Asia. Check Microsoft's keyword planner for the client's country before recommending a budget.

## Hard rules

1. **UET tag verified and firing** before any optimisation advice.
2. **Auto-tagging (MSCLKID) on**, or conversion tracking and analytics break.
3. **Exclude syndication (search partners) from brand campaigns:** partner traffic on brand terms tends to be low quality.
4. **Review Google imports; never leave them raw.** An unadjusted import wastes the CPC advantage.
5. **Review Microsoft search terms on their own:** query patterns differ; Google-imported negatives are not enough.
6. **Test LinkedIn profile targeting on every B2B account:** company (larger companies), industry and job function, as bid adjustments layered on keywords.

## Google import: what carries over

| Imports | Does not import or needs adjusting |
|---|---|
| Campaign structure, settings, budgets | Performance Max (limited) |
| Ad groups, keywords, negatives | Display, Demand Gen and App campaigns |
| RSAs, DSAs | Some automated bid strategies reset learning |
| Sitelinks, callouts, structured snippets | Merchant Center feed (set up separately) |
| Audiences and bid adjustments | UET conversion goals (separate from the Google tag) |

**After import:** review bid strategies; check assets came across; add LinkedIn profile targeting; review search partner settings; lower budgets (Microsoft usually needs less for similar impression share); confirm negative lists; set up UET goals.

## Audit order

1. Settings: UET, conversion goals, attribution, auto-tagging, time zone.
2. Structure: naming, budget split, brand vs non-brand.
3. Keywords: match types, quality score, search term relevance, negatives.
4. Ads: RSA assets and extensions.
5. Bidding: manual vs automated, targets, portfolios.
6. Audiences: remarketing, in-market, LinkedIn targeting.
7. Shopping feed: errors, pricing.
8. Budget: pacing, impression share lost to budget vs rank.
9. Google sync freshness and divergence.
10. Recommendations ranked by expected impact.

## Directional benchmarks (upstream, practitioner-reported)

| Metric | Good | Warning |
|---|---|---|
| Search CTR | 3 to 5% | under 2% |
| Conversion rate | 3 to 5% | under 2% |
| Quality score | 7 to 8 | under 6 |
| Impression share | 60 to 70% | under 40% |
| Relevant search terms | 80%+ | under 60% |

Benchmarks vary by industry and country; compare with the account's own history first.

## Scoring

The same weighted method as `scoring.md` applies; upstream's Microsoft check list uses prefixes MS-TE (technical), MS-SB (syndication/bidding), MS-SA (structure/audience), MS-CE (creative/extensions), MS-SP (settings/performance). Mark checks Unknown when the export does not show them.
