<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/ab-testing-framework/SKILL.md and EXAMPLES.md, and coreyhaines31/marketingskills (MIT), skills/ab-testing/SKILL.md. Worked numbers recalculated by OpenMarketer. See CREDITS.md. -->
# Reading A/B test results

## Two-proportion z-test (fixed-horizon test)

```
p1 = x1 / n1          (control conversion rate)
p2 = x2 / n2          (variant conversion rate)
p_pooled = (x1 + x2) / (n1 + n2)
Z = (p2 - p1) / sqrt(p_pooled × (1 - p_pooled) × (1/n1 + 1/n2))
```

Two-sided p-value from Z (|Z| ≥ 1.96 ↔ p ≤ 0.05).

95% confidence interval for the absolute difference (unpooled):

```
SE = sqrt(p1(1-p1)/n1 + p2(1-p2)/n2)
CI = (p2 - p1) ± 1.96 × SE
```

Divide the interval ends by p1 to express it as a relative lift.

### Worked example

Control: 412 conversions from 15,200 visitors. Variant: 478 from 15,100.

- p1 = 2.71%, p2 = 3.17%; relative lift +16.8%
- Z ≈ 2.35, p ≈ 0.019 (two-sided): significant at α = 0.05
- 95% CI of the difference: +0.07 to +0.84 percentage points, i.e. roughly +3% to +31% relative

Report it as: "Variant raised sign-ups from 2.71% to 3.17% (+16.8%, 95% CI +3% to +31%, p = 0.019)." The wide interval means the true lift could be small; check that even the low end is worth shipping.

(The upstream example quoted Z = 2.41, p = 0.016 and "98.4% probability variant is better". The figures above are recalculated; a p-value is not the probability that the variant is better.)

## What p-values and intervals mean

- A p-value is how surprising the data would be **if there were no real difference**, under the test's assumptions. It is not the probability the result is random, nor the probability the variant wins.
- A 95% confidence interval comes from a method that covers the true effect 95% of the time over repeated samples. Report the interval and the effect size, not only "significant".
- Use the analysis you planned. Sequential and Bayesian tools have their own rules; don't translate a tool's "chance to beat" into a p-value.

## Frequentist or Bayesian

- **Frequentist fixed-horizon:** decide sample size first, look once at the end.
- **Bayesian:** gives "probability B is better than A" under a prior. Easier to explain and usable with smaller samples, but it doesn't make a small sample informative; it only states the uncertainty honestly. Say which prior the tool uses if known.

## Decision table

| Result | Action |
|---|---|
| Significant win, effect worth it, guardrails fine | Ship the variant |
| Significant loss | Keep control; write down what you learned |
| Not significant | Report the interval. If it still allows meaningful gains and losses, the test was inconclusive, not a "no effect" result. Don't extend a finished test until it turns significant. Plan a bolder test or keep control. |
| Mixed (primary up, guardrail down) | Check data quality; decide on business grounds; confirm in a new test |
| Unplanned segment "winner" | Exploratory only; confirm in a new test |

## Common pitfalls

1. **Peeking** and stopping when it looks good inflates false positives far above 5%.
2. **Stopping early**: significance before the planned sample size is not a result.
3. **Too many variants**: each needs its own full sample.
4. **Segment fishing**: an overall winner can lose for a key segment and vice versa (Simpson's paradox).
5. **Tiny effects**: detecting a 2% lift needs enormous samples.
6. **Seasonality**: run full weeks; avoid or note holidays, festivals, sales events and paydays.
7. **Undeclared primary metric**: decide it before launch; secondary metrics are directional.
8. **Survivorship bias**: count everyone assigned, not only those who finished.
9. **Novelty effect**: new designs get a temporary lift; re-check after 2-4 weeks.
10. **Mid-test changes**: changing the variant, traffic sources or ad settings during the test; log any you can't avoid, with dates.

## What usually matters most to test

- **High impact:** value proposition and headline, call-to-action text and placement, pricing and offer structure, form length, page layout, social proof.
- **Medium:** image or video versus static, testimonial format, navigation on landing pages, trust badges, honest urgency elements.
- **Low (rarely worth a test):** button colour (unless contrast is poor), fonts, minor copy tweaks, icons, footer content.
