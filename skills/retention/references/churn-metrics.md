<!-- Adapted from coreyhaines31/marketingskills (MIT), skills/churn-prevention/SKILL.md, and thatrebeccarae/claude-marketing (MIT), skills/retention-churn-prevention/SKILL.md and EXAMPLES.md. See CREDITS.md. -->
# Churn: types, metrics, health scores, early warnings and win-back

## Types

| Type | What it is | Main fix |
|---|---|---|
| Voluntary | Customer cancels | Better value, cancel flow, save offers |
| Involuntary | Payment fails | Dunning, retries, payment updates ([dunning-playbook.md](dunning-playbook.md)) |
| Silent | Stops using, hasn't cancelled (or a shop customer who just stops coming) | Early-warning signals and re-engagement |

Upstream estimates involuntary churn at 30-50% of subscription churn, and often the easiest to recover. Check the business's own split.

## Formulas

```
Monthly churn rate = customers lost in month / customers at start of month
Annual churn ≈ 1 − (1 − monthly churn)^12
Net revenue retention = (start MRR + expansion − contraction − churned MRR) / start MRR
Simple customer lifetime value = average revenue per customer per month / monthly churn rate
With margin: LTV = ARPU × gross margin % / monthly churn rate
Repeat rate (shops, services) = customers with 2+ purchases in the period / all customers in the period
```

Upstream benchmarks disagree (one says under 5% monthly churn for B2C and under 2% for B2B; another calls under 1% excellent and over 3% concerning for SaaS). Use them only as rough context and compare against the business's own history.

## Cohorts

Segment churn by acquisition channel, plan, tenure (when do cancellations cluster: 30, 60, 90 days?), cancel reason and save-offer type. Example: a March cohort retaining 52% at month 3 against January's 68% turned out to have twice the share of paid-ad customers; the fix was onboarding for that channel and tighter targeting.

## Health score (subscriptions)

Weighted score 0-100 from signals each mapped to the same 0-100 scale (higher = healthier). Illustrative weights: login frequency 30%, feature usage 25%, support sentiment 15%, billing health 15%, engagement 15% (another upstream version adds NPS/CSAT at 10%). Missing data is unavailable, not zero or perfect: compute over observed signals and report coverage, or say "insufficient data". Validate thresholds against real renewals before acting on them.

| Score | Status | Action |
|---|---|---|
| 80-100 | Healthy | Upsell or referral ask |
| 60-79 | Needs attention | Proactive check-in |
| 40-59 | At risk | Intervention campaign |
| 0-39 | Critical | Personal outreach |

## Early warning signals

| Signal | Risk | Intervention |
|---|---|---|
| Usage down 50%+ for 2 weeks | High | "Need help with [feature]?" message |
| Key feature stops being used | High | Tips, a call for high-value accounts |
| No login 14+ days | Medium-High | Re-engagement with what's new |
| Billing-page visits, data export, seats removed | Critical | Personal outreach |
| Detractor rating (0-6) | Medium | Personal follow-up within 24 h |
| Support ticket unresolved 48 h+ | High | Escalate and update proactively |
| Renewal in 30 days | — | Value recap before renewal |

Local-business equivalents: a regular who hasn't visited for twice their usual gap; a lapsed service reminder (no car service in 12 months); a complaint not followed up.

## Win-back

Response falls with time since churn (upstream estimates: 15-25% in the first week, 8-15% in 7-30 days, 3-8% in 30-90 days, under 3% after). Segment by exit reason: price → a downgrade or a limited offer; low use → what's new and help; switched to a competitor → comparison and feedback call.

Sequence: day 1 address the exit reason and offer help · day 7 what's new · day 14 a comeback offer (only if the business approves it) · day 30 final note. Only message people who agreed to hear from you.

## Retention levers

Fast first value; regular touchpoints (weekly reports, reminders, digests); adoption of more features; community; healthy switching costs (integrations, history, stored preferences); proactive support. Upstream claims such as "users adopting 3+ features churn 50% less" are directional, not facts for this business.
