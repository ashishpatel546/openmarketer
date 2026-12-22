<!-- Adapted from coreyhaines31/marketingskills (MIT), skills/ab-testing/references/sample-size-guide.md ("When Sample Size Requirements Are Too High"), and thatrebeccarae/claude-marketing (MIT), skills/ab-testing-framework/EXAMPLES.md (low-traffic example). Extended by OpenMarketer. See CREDITS.md. -->
# Low traffic: a few hundred visits a month

Most small and local businesses can't run a classic A/B test. Say so plainly, then give them something better than guessing.

## Check feasibility first

Example: 600 visits a month, 3% convert (18 conversions a month).

- To detect a 50% relative lift (3% → 4.5%) needs about 2,500 visitors per variant, 5,000 in total: about **8 months**.
- To detect a doubling (3% → 6%) needs about 750 per variant, 1,500 in total: about **2.5 months**, and only a very big change could double conversions.
- A small result such as 21/700 versus 30/690 (3.0% versus 4.3%) looks like a 45% lift but gives p ≈ 0.18: not evidence of anything.

Rule of thumb from the duration check: more than ~60 days, don't run it as a test; 30-60 days only for a high-impact change; under 14 days is comfortably feasible.

## What to do instead

1. **Fix the obvious without testing.** Clear problems (no phone number on the first screen, a broken form, hidden delivery fees, an 11-field form) don't need a test. Ship the fix and watch the trend.
2. **Make big swings, not tweaks.** If testing at all, test a whole new page or offer against the old one, where a large effect is plausible. Never test button colours at this traffic.
3. **Measure closer to the top of the funnel.** Clicks on "Call", "WhatsApp" or "Book" happen more often than completed sales; a test on those reaches a decision sooner. Say that it's a proxy.
4. **Pool traffic.** Test one change across all similar pages (every service page, every product page) rather than one page.
5. **Accept more uncertainty, and write it down.** 90% instead of 95% confidence, or a Bayesian read ("about 80% likely better"), is fine for low-risk, reversible changes. Never present it as proof.
6. **Before/after with care.** Change one thing, keep the date, compare equal periods (same weeks of the month, no festival or sale in only one of them), and look at several months. It's evidence, not proof: seasonality and ad changes can explain differences.
7. **Qualitative research instead:** five-second tests with 5-10 people from the target audience, watching 5 people use the site on their phones, asking every caller "what nearly stopped you from calling?", reading session recordings (free tiers of Microsoft Clarity or similar), short on-site polls.
8. **Spend on traffic first** if the business is ready: more visits make later tests possible. See **ads-strategy** or **local-seo**.

## How to report it

"With about 600 visits a month, an A/B test on this page would take 8+ months to detect even a large improvement, so we'll make the clear fixes now, track WhatsApp and call clicks weekly, and compare the next three months with the last three. That comparison can't rule out seasonal effects."
