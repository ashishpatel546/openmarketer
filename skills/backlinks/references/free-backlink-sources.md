<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo/references/free-backlink-sources.md. See CREDITS.md. -->
# Free Backlink Data Sources

Reference for the backlinks skill. Loaded on demand when analyzing backlinks
with free sources. Search Console's Links report (free, for the user's own
verified site) is the first source to use when it is connected.

## Source Comparison

| Source | Auth | Any Domain? | Data Quality | Coverage vs Commercial | Rate Limit |
|--------|------|-------------|-------------|----------------------|------------|
| **Bing Webmaster** | API key (free) | Verified sites only | ★★★☆☆ | ~15% (Bing index) | Generous |
| **Common Crawl** | None (public) | Yes | ★★★☆☆ | ~25-40% domains | N/A |
| **Verification Crawler** | None | Yes | ★★★★★ (binary) | N/A (checks known links) | 1 req/s per domain |
| **DataForSEO** (paid) | API key | Yes | ★★★★★ | ~90%+ | Per plan |

## Confidence Weighting

When merging data from multiple sources, apply confidence weights to each metric:

| Source | Weight | Rationale |
|--------|--------|-----------|
| DataForSEO | 1.00 | Commercial-grade, real-time, comprehensive |
| Verification Crawler | 0.95 | Direct observation (binary: link exists or not) |
| Bing Webmaster | 0.70 | Smaller index (~15% of web), but authoritative for Bing-indexed pages |
| Common Crawl | 0.50 | Domain-level only, each release covers three crawl months, no anchor text |

**Composite formula:**
```
weighted_score = Σ(source_score × confidence × factor_weight) / Σ(confidence × factor_weight)
```

**When only Common Crawl is available, do not produce a health score at all.**
Not a capped one, not an "approximate" one. Common Crawl supplies domain-level
rank and presence signals only -- it carries none of the referring-domain quality,
anchor, or toxicity data a health score claims to summarise, so any number derived
from it reads as "this profile is weak" when the truth is "we have no data."

Report `Not Assessed` in place of the score, surface the rank/presence data that
Common Crawl *does* support as low-confidence findings, and note "limited to
domain-level metrics" in the report. The same applies to any finding written with
`source: not-assessed`.

This is a hard rule, not advice: check the report before showing it, and remove any
number that no measured source supports. See the `backlinks` skill's rule on not
scoring what was not measured.

## Source Details

### Bing Webmaster Tools (Tier 1)
- **Endpoint:** `https://ssl.bing.com/webmaster/api.svc/json/`
- **Free tier:** Unlimited for verified sites
- **Signup:** https://www.bing.com/webmasters (Microsoft account)
- **Comparison:** Backlink-domain gaps between two registered properties that
  are accessible to the same API account
- **Data:** Inbound-link source URL, target URL, anchor text, sampled link
  counts, and referring-domain comparison totals
- **How:** the Bing Webmaster Tools website (Backlinks report), or its API with a
  free key the user keeps outside the workspace. Comparison requires both
  properties to be registered to the same account.
- **Blind spots:** Only Bing-indexed pages (~15% of web), verified sites only,
  no authority metrics, no spam scoring

### Common Crawl Web Graph (Always Available)
- **Data source:** `s3://commoncrawl/projects/hyperlinkgraph/`
- **Releases:** Each id names the three crawl months it covers (e.g., cc-main-2026-jul-aug-sep). Use the newest release listed in Common Crawl's `graphinfo.json`
- **No auth needed:** Public data, free to download
- **Data:** Domain-level in-degree, PageRank, harmonic centrality, referring domains
- **How:** large downloads; not scripted here, so treat it as optional: look up the domain in the newest release's ranks file only if the user can handle the download
- **Blind spots:** No anchor text, no page-level data, freshness limited to the release's crawl months,
  domain-level only (e.g., "nytimes.com links to example.com" but not which page)

### Verification Crawler (Always Available)
- **No auth needed:** fetch each known linking page and look for the anchor
- **Data:** Binary verification (link exists/lost/moved), anchor text, rel attributes
- **Input:** a list of known linking page URLs (from Search Console, Bing, or the user)
- **Polite crawling:** 1-second delay between requests to same domain
- **Best for:** Checking if known backlinks still exist, monitoring link health
- **Script:** `python3 scripts/verify_backlinks.py links.csv --delay 1 --max-per-host 25 --out links-verified.csv` (from the `backlinks` skill folder). Without Python, open each page and inspect the link's `href` and `rel`.

## When to Recommend DataForSEO Upgrade

Suggest the paid DataForSEO extension when:
- User needs **toxic link detection** with spam scoring (free sources have none)
- User needs **competitor gap analysis** at scale or against an unregistered
  domain (Bing comparison is limited to properties accessible to the account)
- User needs **link velocity trends** (new/lost links over time)
- User needs **real-time data** (free sources update monthly at best)
- User manages **multiple client sites** (free tier limits are per-account)
- User needs **disavow file generation** with confidence scoring

## Data Quality Reality Check

- Commercial tools index **35-45 trillion links** across 500M+ referring domains
- Free sources combined capture **20-40% of raw backlink data**
- But **60-70% of actionable intelligence** since highest-authority links appear in free samples
- For sites with <500 backlinks, free sources can capture **50%+ of the meaningful profile**
- **Referring domain count matters more than raw backlink count** for SEO
- Top 50-100 referring domains capture the majority of link authority

## Five Systematic Biases in Free Data

1. **Popularity bias:** Free tools crawl popular sites more, underrepresenting niche sites
2. **Truncation bias:** All free tools cap at 100-1,000 links, hiding the long tail
3. **Own-site restriction:** GSC and Bing Webmaster Tools only work for verified properties
4. **Missing quality metrics:** Raw CC data lacks authority/toxicity scores
5. **Freshness lag:** Free sources update monthly at best vs. minutes for commercial
