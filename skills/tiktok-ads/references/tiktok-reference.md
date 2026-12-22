<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/tiktok-ads/SKILL.md and EXAMPLES.md. See CREDITS.md. -->
# TikTok Ads Reference

**Availability first.** TikTok has been banned in India since June 2020, and is unavailable or restricted in some other countries; in the US its legal status has been in flux. Check the current position for the client's country before planning. Where TikTok is not available, use the regional alternatives in the SKILL.md (Instagram Reels, YouTube Shorts, and in India Moj, ShareChat or Josh).

## Objectives

| Objective | Optimises for | Best for |
|---|---|---|
| Reach | Impressions | Awareness, launches |
| Traffic | Link clicks | Landing page visits |
| Video views | 2s or 6s views | Building retargeting pools |
| Community interaction | Follows, profile visits | Account growth |
| Lead generation | Instant form submits | B2C leads |
| App promotion | Installs, in-app events | Apps |
| Website conversions | Purchase, signup, add to cart | Ecommerce, SaaS |
| Product sales | TikTok Shop purchases | Social commerce (where Shop operates) |

## Formats

| Format | Notes | Best for |
|---|---|---|
| In-Feed | 9:16, 5 to 60 s | Standard performance |
| Spark Ads | Boost your own or a creator's organic post (needs the creator's authorisation code) | Authenticity, social proof |
| TopView | Full screen on app open | Big launches (expensive) |
| Branded Hashtag Challenge, Branded Effects | Custom hashtag or AR effect | UGC and awareness (large budgets) |
| Collection Ads, catalog (dynamic) ads | Product cards, auto-built from a catalog | Ecommerce, retargeting |
| Shop Ads (video and live shopping) | In-app checkout | Social commerce |

## Creative

```
Hook (0 to 3 s) → value or story (3 to 15 s) → CTA (last 3 s)
```

1. Hook in the first 3 seconds: text overlay, unexpected visual, or direct address.
2. Look native: phone-shot, real people, creator-led beats studio polish.
3. Design for sound **and** silence. Upstream cites TikTok's claim that most viewing is sound-on, so use voiceover and music; but always add captions and on-screen text so the ad works muted too.
4. Vertical 9:16 only; keep text inside safe zones (see the ad-creative skill's `platform-specs.md`).
5. Fast pacing: a cut every 2 to 3 seconds.
6. Use trending sounds only from the commercial music library (business accounts cannot use most popular tracks).

**Fatigue:** upstream practice is to refresh every 7 to 14 days (TikTok fatigues faster than Meta), keep 3 to 5 active creatives per ad group, test new hooks on proven bodies and CTAs, and watch weekly frequency above about 3.

## Targeting

- Interests and behaviours (video, creator and hashtag interactions) for prospecting.
- Custom audiences: pixel site traffic, app activity, customer files, engagement, Shop shoppers.
- Lookalikes from a custom audience (upstream: source of at least 1,000 users); narrow, balanced or broad.
- Automatic targeting works when the conversion campaign has enough data (upstream: about 50 conversions a week per ad group to exit learning).

## Measurement

- Pixel on all pages; standard events (ViewContent, AddToCart, InitiateCheckout, CompletePayment; SubmitForm or Lead for leads).
- Advanced matching (hashed email and phone).
- Events API alongside the pixel, deduplicated with `event_id`; TikTok strongly recommends it for conversion campaigns. Server work needs a developer; it is optional for small accounts.
- Setup steps: the analytics-tracking skill's `other-platforms-conversions.md`.
- Default attribution in many accounts is 7-day click / 1-day view; align it with the other platforms when comparing.

## Audit checklist

- [ ] Availability confirmed for every targeted country
- [ ] 3 to 5 ad groups per campaign at most; no overlapping audiences between them
- [ ] 3 to 5 active creatives per ad group; newest under 14 days old
- [ ] Pixel firing on each conversion event once; Events API with dedup where used
- [ ] Budget lets each ad group approach about 50 conversions a week, or the account is consolidated
- [ ] Exclusions (purchasers, existing customers)
- [ ] Attribution window set and noted
- [ ] Catalog connected (ecommerce)
- [ ] Sensitive categories checked against TikTok's current ad policy for the country

## Benchmarks (upstream, directional; mostly US, practitioner and vendor reported)

| Metric | Good | Average | Poor |
|---|---|---|---|
| CTR (In-Feed) | over 1.5% | 0.8 to 1.5% | under 0.8% |
| CPC | under $0.80 | $0.80 to $1.50 | over $1.50 |
| CPM | under $8 | $8 to $15 | over $15 |
| 6-second view rate | over 15% | 8 to 15% | under 8% |
| CVR (ecommerce) | over 2% | 1 to 2% | under 1% |
| ROAS (ecommerce) | over 3× | 1.5 to 3× | under 1.5× |
| Cost per lead | under $15 | $15 to $40 | over $40 |

Costs differ by country; compare with the account's own trend first.

## Typical cases (from upstream examples)

- **DTC launch with UGC:** prospecting plus pixel retargeting; Spark Ads with existing customer videos; catalog ads for retargeting; ViewContent, AddToCart and CompletePayment events; a creative brief with hooks and 3 concepts.
- **CTR falling over 3 weeks:** usually fatigue (same 2 creatives for 21 days); new hooks on proven bodies; test 3 to 5 days, pause losers, scale winners.
- **Low ROAS audit:** overlapping ad groups, missing Events API, only polished studio ads, budget spread too thin for learning; prioritised fix list.
