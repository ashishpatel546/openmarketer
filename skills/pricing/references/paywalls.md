<!-- Adapted from coreyhaines31/marketingskills (MIT), skills/paywalls/SKILL.md. See CREDITS.md. -->
# Paywalls and upgrade screens (SaaS and apps only)

In-product moments that ask free or trial users to pay, or paying users to move up. For consumer iOS and Android subscription apps, also read [mobile-subscription-paywalls.md](mobile-subscription-paywalls.md).

## First understand

- **Upgrade context:** freemium → paid, trial → paid, tier upgrade, feature upsell, usage limit.
- **Product model:** what's free, what's paid, what triggers prompts, current free → paid rate.
- **Journey:** when the prompt appears, what the user has already experienced, what they're trying to do.

## Principles

1. **Value before the ask:** after the "aha" moment, not before.
2. **Show, don't tell:** preview what they'd get.
3. **Friction-free path** when they're ready.
4. **Respect the no:** easy to continue free; no traps.

## Trigger points

- **Feature gate** (clicked a paid feature): explain why it's paid, show what it does, quick unlock, option to continue without.
- **Usage limit:** show the limit clearly and what upgrading gives; don't block abruptly; offer an alternative (delete an item).
- **Trial ending:** warnings at 7, 3 and 1 days; what happens at expiry; summary of value received.
- **Time-based:** gentle reminder after X days of free use, easy to dismiss.

## Screen components

Headline about the benefit ("Unlock [feature] to [benefit]") · value demonstration (preview, before/after) · feature comparison with the current plan marked · clear price with annual/monthly option, in local currency · social proof · specific call to action · a visible "Not now" or "Continue with Free".

### Templates

```
This feature is on Pro
[preview]
[Feature] helps you [benefit]:
• [capability]  • [capability]
[Upgrade to Pro – ₹X/month]   [Maybe later]
```

```
You've reached your free limit
[progress bar at 100%]
Free: 3 projects | Pro: unlimited
[Upgrade to Pro]   [Delete a project]
```

```
Your trial ends in 3 days
What you'll lose: [features used], [data created]
What you've done: created X projects
[Continue with Pro]   [Remind me later]   [Downgrade]
```

## Timing and frequency

Show after a value moment, when hitting a genuine limit. Not during onboarding, not mid-task, not repeatedly after dismissal. Limit per session; cool-down of days, not hours.

## Upgrade flow

Few steps, in context where possible, pre-filled details, local payment methods (UPI and cards in India, Pix in Brazil, SEPA in Europe), immediate access after paying, a confirmation and receipt, a pointer to the new features.

## Anti-patterns

Hidden close buttons, confusing plan selection, guilt-trip copy, fake countdowns or fake "limited" offers, asking before value, too-frequent prompts, blocking critical flows. Several of these are named dark patterns in consumer rules (for example India's 2023 dark-pattern guidelines, the EU Digital Services Act and consumer law).

## Measure and test

Paywall impressions, click-through to upgrade, completion, revenue per user, churn after upgrade. Test trigger timing, headline, price presentation, trial length, which features are emphasised, layout (with **ab-testing**).
