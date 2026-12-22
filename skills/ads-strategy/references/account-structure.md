<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/account-structure-review/SKILL.md, REFERENCE.md and EXAMPLES.md. See CREDITS.md. -->
# Account Structure Review (Google and Meta)

Is the account split into more pieces than its conversion volume can feed? Most small and mid-size accounts are over-segmented: too many campaigns and ad sets, each starved of the conversions a smart bidder needs. This reference gives the thresholds, the overlap checks, a structure per budget tier, a consolidation and migration plan, and a 100-point structural health score.

Budget figures below are the upstream's USD examples. Convert to the client's currency from `profile.md`, but judge by **conversion volume**, which is what the bidder needs; a cheaper CPC market reaches the volume on less money.

> **Conflict notes (resolved for this pack).**
> - Upstream calls manual CPC "outdated". The google-ads skill's playbook uses a volume ladder instead: manual CPC or Maximize Conversions while a campaign has 0 to 15 conversions a month, Target CPA from about 30, Target ROAS from about 50. Upstream's own volume table below agrees, so follow the ladder.
> - Upstream's minimum daily budgets (for example $150/day for tCPA) are minimums for smart-bidding learning, not the minimum to advertise at all. A small budget runs one consolidated campaign and accepts slower learning (see "Small budgets" below).
> - Meta's "50 events in 7 days" is the learning-phase exit guide; read it per ad set, and treat small ad sets as a reason to consolidate, not to kill.

## Conversion volume thresholds

### Google Ads, campaign level, by bid strategy

| Bid strategy | Min monthly conversions | Ideal | Warning signs |
|---|---|---|---|
| Manual CPC | N/A | N/A | Fine while volume is under about 15/month; move to automated bidding once volume supports it |
| Maximize Clicks | 0 | N/A | If conversion tracking works and volume exists, use a conversion strategy instead |
| Maximize Conversions | 15/month | 30+/month | Under 15/month: erratic delivery |
| Target CPA | 30/month | 50+/month | Under 30/month: target missed unreliably |
| Target ROAS | 50/month | 100+/month | Under 50/month: revenue variance too high |

Learning: Google campaigns need roughly 50 conversions in 30 days to settle. Under 30 a month, every change (bids, creative, audience, budget) restarts learning. Upstream reports 20 to 40% higher CPAs while stuck in learning (practitioner figure).

### Meta, ad set level, by optimisation goal

| Optimisation goal | Min weekly conversions | Ideal | Warning signs |
|---|---|---|---|
| Landing page views / link clicks | N/A | N/A | Wasteful when a purchase or lead event is tracked; optimise for the event closest to revenue |
| Leads | 10/week | 20+/week | CPL swings widely |
| Add to cart | 15/week | 30+/week | Weak signal |
| Initiate checkout | 20/week | 40+/week | Consider ATC instead |
| Purchase | 50/week | 100+/week | Learning limited |
| Purchase (Advantage+) | 50/week per campaign | 150+/week | Underperforms standard below 50/week |

Learning: about 50 optimisation events in 7 days to exit. Significant edits (budget change over about 20%, audience, creative, optimisation event) reset it. Putting 3 to 4 ads in one ad set helps reach the threshold faster.

## Budget fragmentation (upstream minimums, USD)

| Campaign type | Min daily | Ideal | Why |
|---|---|---|---|
| Google Search (tCPA) | $150 | $300+ | Rule of thumb: daily budget at least 10× target CPA |
| Google PMax | $100 | $300+ | Spreads across many surfaces |
| Google Display | $50 | $100+ | Low conversion rates need volume |
| Meta CBO | $100 | $300+ | Must test 2 to 5 ad sets |
| Meta ABO | $20 per ad set | $50+ | Below this, learning rarely completes |
| Meta Advantage+ | $200 | $500+ | Covers prospecting and retargeting |

**Critical rule:** if a campaign cannot hold its budget for 30 days straight without being paused, cut or shared, the account is over-segmented. Consolidate or raise the total.

## Targeting overlap

### Meta audience overlap

| Overlap | Status | Action |
|---|---|---|
| 0 to 10% | Healthy | None |
| 11 to 25% | Moderate | Monitor; merge the weaker into the stronger if one lags |
| 26 to 50% | High | Consolidate or add mutual exclusions |
| 51%+ | Critical | Same audience; merge |

Check in Ads Manager's Audience Overlap tool. Common high-overlap pairs: lookalike 1% vs 2 to 3%; related interests; lookalike vs Advantage+ Audience.

### Google keyword and campaign overlap

| Scenario | Status | Action |
|---|---|---|
| Same keyword, different match types, same ad group | Healthy | Valid |
| Same keyword and match type in different campaigns | High risk | Separate by geo, device or schedule, or consolidate |
| Broad in A matching an exact keyword in B | Critical | Add the exact term as a negative in A |
| PMax plus Brand Search, no brand exclusions in PMax | Critical | Add brand exclusions to PMax, or accept the shift |
| PMax plus Standard Shopping | High risk | Run one, or check current prioritisation (Google changed how the two compete in 2024; verify the current rule) |
| DSA plus Search on the same pages | Moderate | Add top exact keywords as negatives in DSA |

## Consolidation workflow

1. **Volume audit:** list every campaign or ad set with its bid strategy or optimisation goal and last-30-day conversions; mark those below threshold.
2. **Budget audit:** mark those below the minimum daily budget or exhausting budget early.
3. **Overlap audit:** Meta overlap pairs; Google keyword duplication, PMax brand exclusions.
4. **Objective mismatch:** Google Maximize Clicks with working conversions and volume; tROAS under 50 conversions a month. Meta traffic or engagement objective while purchases are tracked; lead objective on an ecommerce account without a lead-gen reason.
5. **Consolidation plan:** merge below-threshold units sharing a goal and audience; keep a split only where the audience, offer, margin or geography genuinely differs.
6. **Migration plan** (below).

## Migration

- **Never delete; pause.** Deleting loses history. Export campaign data first. Keep paused campaigns 90 days. Write down "old X merged into new Y on date".
- **Learning:** Google 7 to 14 days (tCPA may spike 30 to 50% in week one); Meta 3 to 7 days per ad set. No edits during learning. Results usually settle by day 14 to 21; if still worse at day 30, revert or iterate.
- **Success criteria first:** for example "new campaigns within 15% of old CPA by day 21".
- **Rollback plan:** reactivate paused campaigns at original budgets.
- Suggested rhythm: weeks 1 to 2 immediate fixes, weeks 3 to 4 validate, weeks 5 to 6 full migration.

## Structure by budget tier (upstream examples)

- **About $5K/month:** Google 2 to 4 campaigns (brand search, category search with 10 to 15 keywords, display retargeting, Shopping or PMax but not both; skip display prospecting). Meta 2 campaigns (prospecting CBO with 2 ad sets, retargeting with 2 ad sets). Advantage+ only with an established pixel and 50+ purchases a week.
- **About $20K/month:** Google 5 to 8 (adds competitor search, PMax with 3 to 5 asset groups, display prospecting), or consolidated PMax + brand + retargeting. Meta 3 to 4 (prospecting, retargeting, creative testing).
- **About $100K/month:** Google 10 to 15 incl. YouTube and Demand Gen. Meta 6 to 10 with dedicated testing budget (about 15%).
- **About $500K/month:** split by geo, product line or margin tier; device split only with a proven 30%+ CPA gap.

**Key principle:** complexity scales with budget and conversion volume. A $500K account with 50 campaigns can be fine; a $5K account with 50 campaigns is a disaster.

### Small budgets (below tier 1)

For budgets like ₹5,000 to ₹50,000 or €200 to €1,000 a month: **one campaign on one platform**, chosen by where intent is. Search-led businesses (people search for the service) start with one Google Search campaign on a handful of exact and phrase keywords, tight location targeting, and manual CPC or Maximize Clicks with a CPC cap until conversions accumulate. Local, visual or impulse businesses start with one Meta campaign (one ad set, broad or local radius, 3 to 4 ads), often click-to-WhatsApp or call. Expect slow learning and lumpy results; judge over 4 to 8 weeks, not days.

## Structural health score (100 points)

- **Conversion volume (30):** share of campaigns meeting their threshold, weighted by spend, × 30.
- **Budget allocation (25):** above-minimum budgets (10), no early exhaustion (5), budget follows ROI (5), no interfering shared budgets (5). Deduct 2 per under-minimum campaign, 3 per shared budget portfolio, 1 per early-exhausting campaign.
- **Targeting efficiency (25):** no Meta pair over 25% overlap (10), no keyword cannibalisation (8), prospecting excludes converters (4), PMax brand exclusions (3).
- **Objective alignment (20):** conversion objectives when tracking works (8), bid strategy fits volume (5), no mixed lead-gen and ecommerce (4), tracking complete (3).

| Score | Rating | Meaning |
|---|---|---|
| 85 to 100 | Excellent | Focus on creative and bidding |
| 70 to 84 | Good | 1 to 3 issues; consolidate within 30 days |
| 50 to 69 | Needs work | Restructure within 2 weeks |
| 30 to 49 | Poor | Structure is wasting budget |
| 0 to 29 | Critical | Rebuild |

Score from exports only where the data exists; mark a dimension "unknown" rather than guessing (see `audit-guardrails.md`).
