<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/cro-auditor/SKILL.md and skills/landing-page-optimizer/SKILL.md. See CREDITS.md. -->
# Heuristics, benchmarks and prioritisation

## LIFT model (heuristic review)

Score each important element of the page on six factors:

| Factor | Question | Effect on conversion |
|---|---|---|
| Value proposition | Is the benefit clear and compelling? | Increases |
| Relevance | Does this match what brought the visitor here? | Increases |
| Clarity | Is the message and the action obvious? | Increases |
| Urgency | Is there an honest reason to act now? | Increases |
| Anxiety | Are there worries about taking the action? | Decreases |
| Distraction | Is anything competing for attention? | Decreases |

## Conversion benchmarks (rough, upstream figures)

These are broad ranges from the upstream skill, mostly from US SaaS and e-commerce. They vary a lot by industry, country, price and traffic source. Use them only to say "this looks low" and label them as estimates; the business's own trend is better evidence.

| Page type | Good | Average | Poor |
|---|---|---|---|
| Landing page (paid traffic) | >5% | 2-5% | <2% |
| Landing page (organic) | >3% | 1-3% | <1% |
| Sign-up form (started → completed) | >25% | 10-25% | <10% |
| E-commerce checkout | >3% | 1.5-3% | <1.5% |
| Free trial → paid | >25% | 10-25% | <10% |
| Email opt-in | >5% | 2-5% | <2% |
| Pricing page → sign-up | >10% | 5-10% | <5% |
| B2B lead gen page | >10% | 5-10% | <5% |
| Webinar registration page | >30% | 15-30% | <15% |

Local businesses rarely have comparable public benchmarks: compare month against month (calls, WhatsApp clicks, direction requests per 100 visits).

## Prioritisation

**ICE** (each 1-10): Impact (how much will it move the conversion?), Confidence (how sure, based on evidence?), Ease (how quick and cheap?). ICE = (I + C + E) / 3.

**PIE** (each 1-10): Potential (room for improvement on this page), Importance (value of the traffic here), Ease (of testing or changing). PIE = (P + I + E) / 3.

Use ICE for a list of fixes; PIE to choose which page to work on first.

## Common conversion killers

1. Slow page on phones
2. Unclear value proposition (visitor can't say what it is and why it matters in five seconds)
3. Too many form fields
4. Weak call to action ("Submit", "Click here")
5. No social proof
6. Hidden costs revealed late (delivery, fees, taxes)
7. Several equal-weight calls to action
8. Phone friction: tiny buttons, horizontal scroll, pop-ups hiding content
9. Trust gaps: no contact details, reviews or address
10. No way to capture a not-yet-ready visitor (no WhatsApp, no email capture, no remarketing)

Upstream also quoted precise effects ("every 100 ms costs 1%", "each field costs 5-10%"). Treat such numbers as directional; don't present them as facts for this business.

## Issue format (for the report)

```
**Issue:** what is wrong
**Location:** page and element
**Impact:** high / medium / low, and why
**Evidence:** data, heuristic or benchmark (say which)
**Fix:** the specific change
**Test:** hypothesis, if worth testing ("Because ..., changing X will increase Y for Z")
**ICE:** I / C / E = score
```
