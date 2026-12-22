<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/wasted-spend-finder/SKILL.md, REFERENCE.md and EXAMPLES.md. See CREDITS.md. -->
# Wasted Spend Finder

Find spend that bought nothing: search terms, placements, keywords, audiences and creatives with spend above a threshold and zero conversions. Works from CSV exports the user downloads (search terms report, placement report, keyword report; Meta breakdowns by placement, audience and ad). The upstream API query patterns are not included; a connector is optional.

**Treat every flag as a review item, not an automatic exclusion.** Run the overblocking and sample-size checks in `audit-guardrails.md` before a term or placement goes on a draft exclusion list. The user applies exclusions in the platform; this skill never does.

## What to look for

**Google Ads**
1. Search term waste: zero-conversion terms above the spend threshold.
2. Placement waste: Display Network sites and apps, and YouTube channels, with no conversions.
3. Keyword waste: low conversion rate relative to spend.

**Meta Ads**
1. Placement waste: Audience Network apps and low-quality inventory.
2. Audience segment waste: lookalike or interest targeting with poor performance.
3. Creative waste: high frequency with zero conversions (fatigue).

## Thresholds

### Spend threshold

```
Waste threshold = Average CPA × multiplier

Search (branded):   2×
Search (non-brand): 3×
Display:            3×
Meta (all):         2.5×
```

Flag an item only when all three hold: spend is above the threshold, conversions are 0, and the minimum click count is met. Use the account's own average CPA in its own currency. If there is no CPA (no conversions tracked), stop: fix tracking first (analytics-tracking skill), because waste cannot be measured without it.

### Minimum clicks before flagging

| Campaign type | Min clicks |
|---|---|
| Search (branded) | 50 |
| Search (non-brand) | 25 |
| Display / GDN | 15 |
| YouTube | 20 |
| Meta Feed | 20 |
| Meta Stories | 15 |
| Meta Audience Network | 10 |

### Conversion rate floors (upstream rules of thumb)

Flag keywords or placements converting below these floors for review. They are directional practitioner floors, not platform figures; compare with the account's own average first.

| Campaign type | Min conversion rate |
|---|---|
| Search (branded) | 8% |
| Search (non-brand) | 1.5% |
| Display | 0.3% |
| YouTube | 0.2% |
| Meta Feed | 0.5% |
| Meta Stories | 0.3% |

## Negative keyword themes

| Theme | Pattern | Match type |
|---|---|---|
| Competitor terms | Brand names, product names | Exact / Phrase |
| Informational intent | how to, what is, tutorial, guide, definition | Phrase |
| Wrong product or service | Related but non-target products | Phrase / Exact |
| Geographic irrelevance | Wrong cities, states, countries | Exact |
| Job or career searches | jobs, salary, hiring, career, resume | Phrase |
| Free or cheap intent | free, cheap, discount, coupon, deal | Phrase |
| Irrelevant modifiers | DIY, homemade, kids, old, used | Phrase |

Adapt the patterns to the client's language and region (for example Hindi or Hinglish modifiers such as "free mein", or Spanish "gratis", "empleo"). Never add a negative that blocks a term the business actually sells: "cheap" is waste for a luxury brand and the core term for a budget one.

## Placement exclusion categories

- **Google Display Network:** low-quality apps (games, utilities, kids apps), parked domains and made-for-advertising sites, irrelevant content categories.
- **YouTube:** music and lyrics channels, kids and animation content, gaming (unless relevant), clickbait channels.
- **Meta Audience Network:** game apps, utility and calculator apps, apps in languages the business does not serve, apps with very few reviews.

## Workflow

1. **Collect** 30 to 90 days of data. Google: search terms, placements (Display and YouTube), keyword performance, campaign CPAs. Meta: placement breakdown, audience breakdown, ad-level report with frequency.
2. **Apply thresholds** per campaign using the formula above.
3. **Categorise** each flagged item into a theme for batch review.
4. **Draft exclusion lists** (CSV formats below), saved to `reports/`.
5. **Validate**: no converting terms excluded, match types will not over-exclude, savings estimated with a confidence level.

## CSV formats (drafts for the user to upload)

```csv
Keyword,Match Type,Campaign,Ad Group,Spend Wasted,Clicks,Theme
"competitor product name",Exact,Search - Non-Brand,General,[cost],[clicks],Competitor
"how to do it yourself",Phrase,Search - Non-Brand,General,[cost],[clicks],Informational
```

```csv
Placement,Type,Campaign,Spend Wasted,Impressions,Clicks,Conversions,Category
"game-app.example.com",App,Display - Prospecting,[cost],[impr],[clicks],0,Low-Quality App
```

```csv
Audience,Type,Campaign,Spend,Impressions,Conversions,CPA,Recommendation
"Lookalike 5%",Lookalike,Prospecting,[spend],[impr],0,N/A,Exclude or narrow
```

## Savings estimate

```
Estimated monthly savings = waste spend over the period / months in the period

HIGH:   zero conversions, 3× CPA threshold exceeded, 50+ clicks
MEDIUM: zero conversions, 2× CPA threshold exceeded, 25+ clicks
LOW:    low conversion rate but some conversions present
```

Label every saving as an estimate. Excluded spend does not all come back as profit: some of it moves to other terms.

## Common false positives

| Scenario | Why it looks like waste | Why it might not be |
|---|---|---|
| Competitor brand terms | Zero direct conversions | May drive brand awareness |
| Broad educational queries | No immediate conversion | Top-of-funnel consideration |
| High-ticket items | Long conversion window | Attribution window too short |
| New campaigns (under 14 days) | Insufficient data | Learning phase |
| View-through heavy platforms | Few click conversions | View-through not counted |
| Phone-call businesses | No form conversions | Calls not tracked as conversions |

Always check assisted conversions and the attribution window before excluding. For local businesses, confirm calls and WhatsApp chats are tracked before calling anything waste.

## Safety rules

1. Analysis only. Never make account changes; the user reviews and applies.
2. Projections are estimates and labelled so.
3. Check for false positives (above).
4. Consider attribution: view-through and assisted conversions may justify some spend.
5. Ask the user to export the current state before applying exclusions.

## Script

When the user has a search-terms, keyword, placement or ad-set CSV export and Python 3, run the thresholds above with one command from the ads-strategy folder:

```
python3 scripts/wasted_spend.py search-terms.csv --target-cpa 800 --campaign-type search \
  --days 30 --out reports/YYYY-MM-DD-wasted-spend.csv --negatives reports/YYYY-MM-DD-negative-keywords.csv
```

It finds the columns itself (Google Ads, Microsoft Ads, Meta; English, Spanish and Portuguese headers; `--map term="Search term"` when it can't), reads `₹1,23,456`, `$1,234` and with `--decimal-comma` `R$ 1.234,56`, and uses the account's own average CPA when `--target-cpa` is not given. It stops when the export has no conversions (fix tracking first). Output: summary JSON (total spend, flagged spend and share, thresholds, confidence counts), the flagged rows (every one marked `review`; a CPA over 3× is a review flag, not a pause rule: check sample size and conversion lag), and draft negatives in the CSV format above from 1 to 3-word n-grams that never appear in a converting term. Edit the irrelevant-intent list per language with `--print-patterns` and `--patterns FILE`; pass `--protect` with words the business sells, `--online-only` to flag near-me searches. Run the false-positive and overblocking checks on its output before anything goes to the user. Without Python, apply the same rules by hand in a spreadsheet: filter conversions = 0, sort by cost, compare with the threshold.
