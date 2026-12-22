<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/cross-platform-audit/SKILL.md, REFERENCE.md, SCORING.md and EXAMPLES.md. See CREDITS.md. -->
# Cross-Platform Paid Media Audit

One view across every platform the client advertises on. Run the per-platform checks (google-ads skill: `checks.md`; meta-ads skill: `checks.md`; linkedin-ads and tiktok-ads audit lists), then add the analysis no single-platform audit can give: budget mix, tracking consistency, attribution overlap, creative alignment, waste, and scaling room.

## Intake (one combined question, only for what `profile.md` lacks)

1. Business type: ecommerce/DTC, SaaS/B2B, local service, lead gen, agency, other.
2. Monthly spend, total and per platform, with currency.
3. Primary goal: revenue/ROAS, leads/CPA, app installs, awareness.
4. Active platforms.
5. Data available: exports, screenshots, pasted metrics, an optional connector.

Use it to pick which platform checks to run, weight the score by budget share, and calibrate severity (a ₹30,000 account gets different advice from a $100K one).

## Combined score

```
Aggregate = Σ (platform score × platform budget share)
```

Each platform score uses the weighted method in the google-ads skill's `scoring.md`: PASS 1.0, WARNING 0.5, FAIL 0; UNKNOWN and N/A excluded. Always report **evidence coverage** beside a score. Below 60% coverage, give no grade: report the score as provisional and lead with the exports that would raise coverage. A platform with no decided checks is "Not assessed", never 0.

Grades: A 90 to 100, B 75 to 89, C 60 to 74, D 40 to 59, F under 40 (wider bands on purpose: 75+ is a genuinely well-run account).

## Cross-platform analysis

**Budget allocation**
- Is spend where performance is? Budget-capped winners vs over-funded losers.
- Does the mix fit the business? (B2B without LinkedIn or search; ecommerce without Shopping.)

Typical mix by business type (upstream practitioner ranges, directional only):

| Business type | Google | Meta | Microsoft | Note |
|---|---|---|---|---|
| Ecommerce/DTC | 40 to 50% | 35 to 45% | 5 to 10% | Shopping/PMax plus Meta creative prospecting |
| SaaS/B2B | 35 to 45% | 15 to 25% | 10 to 15% | Search intent; LinkedIn separately |
| Local service | 50 to 70% | 20 to 30% | 5 to 15% | Search and Maps |
| Lead gen | 30 to 40% | 40 to 50% | 5 to 10% | Meta lead forms plus high-intent search |

Upstream's "minimum viable spend" (about $3,000/month each for Google Search, PMax and Meta; $1,500 for Microsoft) is the level at which smart bidding gets enough conversions to learn, not a floor for advertising. Below it, **consolidate to fewer platforms** rather than spreading thin; with a small budget, one platform and one campaign.

**Tracking consistency**
- Same conversion definitions across platforms? Value tracked everywhere or only some?
- Attribution windows aligned? (Meta 7-day click vs Google 30-day click makes totals incomparable.)
- One source of truth (GA4 or the CRM), or each platform grading its own homework?

Typical setup: Google Ads 30-day click, data-driven; Meta 7-day click / 1-day view; Microsoft 30-day click; GA4 as the cross-platform referee.

**Attribution overlap**

| Platform-reported total vs GA4/CRM | Status | Likely cause |
|---|---|---|
| Within 10% | Healthy | Normal differences |
| 10 to 20% over | Moderate | View-through, cross-device |
| 20 to 40% over | High | Platforms claiming the same conversions |
| 40%+ over | Critical | No dedup, broken or duplicated events |

Flag anything over 20%. Consistent UTMs on every platform (utm-attribution skill) let GA4 arbitrate.

**Creative alignment**
- Consistent message, or contradicting offers across platforms?
- Right formats per platform (vertical video for Reels/TikTok/Shorts, text for search)?
- One platform's creative stale while others refresh?

**Waste list (flags, not automatic kills)**

| Signal | Flag |
|---|---|
| CPA over 3× target | Review: check sample size, conversion lag, learning phase, view-through before acting |
| CPA over 2× target for 30+ days | Watch: targeting, creative, landing page |
| Zero conversions with spend well above target CPA | Review: tracking first, then pause candidate |
| CTR under half the platform norm | Creative or targeting issue |
| Frequency over 5 (social) | Fatigue: refresh creative or widen audience |

```
Waste % = flagged monthly spend / total ad spend × 100
under 5% healthy · 5 to 15% moderate · 15 to 30% high · over 30% critical (often a tracking problem)
```

> Conflict note: upstream calls the 3× CPA rule a universal "kill rule". This pack follows the other upstream (marketingskills audit guardrails): 3× is a review flag, judged against sample size, lag and learning phase. See `audit-guardrails.md`.

**Scaling room**
- Campaigns below target CPA and budget-limited, on any platform.
- Estimated extra results from moving waste to winners (label as estimate).

## Reallocation rules

| Signal | Action |
|---|---|
| CPA below target, budget-capped | Increase |
| CPA over 2× target, not improving for 30 days | Reduce |
| CPA at target but below viable volume | Fund to viable level or consolidate out |
| Untested platform that fits the business | 10 to 15% of budget for a 60-day test |

1. Never move more than 25% of a platform's budget in one week (learning resets).
2. Take from the waste list first.
3. Respect platform minimums unless exiting fully.
4. Wait 14 days before the next change.
5. Keep 10 to 15% for experiments (when the budget allows).

## Hard rules

1. No change recommendations for anything in active learning.
2. Tracking first: if conversion tracking is broken, fixing it is the only recommendation until done.
3. Reallocation respects minimums.
4. Flag attribution overlap above 20%.
5. Special ad categories (housing, employment, credit/finance, and in some regions health and politics) apply on every platform where the client runs those ads.
6. Plan and draft only; the user makes every change in the platforms.

## Report shape

Executive summary (aggregate score, grade or "provisional", coverage, top 3 findings) → per-platform score cards → cross-platform analysis → quick wins (fixable in under 15 minutes) → prioritised action plan → budget reallocation table → unknowns with the export that would decide each. The reporting skill can turn it into a client-ready HTML report.
