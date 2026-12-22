<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/utm-attribution-strategy/SKILL.md and EXAMPLES.md, with UTM notes from coreyhaines31/marketingskills (MIT), skills/analytics/SKILL.md. See CREDITS.md. -->
# UTM Taxonomy

A shared, written list of allowed UTM values, so every link lands in the right GA4 channel and reports can be compared month to month. Store the client's agreed taxonomy as a dated file in `reports/` (for example `YYYY-MM-DD-utm-taxonomy.md`) and a link builder sheet the team uses.

## The five parameters

| Parameter | Purpose | Required | Example |
|---|---|---|---|
| `utm_source` | Where the click came from | Yes | google, facebook, newsletter |
| `utm_medium` | Channel type | Yes | cpc, paid-social, email |
| `utm_campaign` | Campaign | Yes | diwali-sale-2026 |
| `utm_term` | Paid keyword | No | keyword or `{keyword}` |
| `utm_content` | Ad or link variant | No | video-testimonial-feed |

GA4 also reads `utm_id`, `utm_source_platform`, `utm_creative_format` and `utm_marketing_tactic`; use them only if the team will keep them consistent.

## Rules

- **Lowercase everything.** GA4 is case-sensitive: `Facebook`, `facebook` and `fb` are three sources.
- **Hyphens between words**; no spaces, no underscores mixed with hyphens.
- **Pick one name per thing** and write it down. The taxonomy file is the source of truth.
- **No personal data** (names, emails, phone numbers, customer IDs) in any UTM value.
- **Never tag internal links** (site banners, navigation, internal emails pointing to the site in the same session); it restarts the session and steals credit.
- **Do not tag organic search**; GA4 classifies it.
- **Google Ads with auto-tagging:** keep auto-tagging (gclid) on; manual UTMs are optional and must not conflict. Microsoft Ads: auto-tagging (msclkid) on as well.
- Use platform macros where available (Meta `{{campaign.name}}`, `{{ad.name}}`; Google ValueTrack `{keyword}`, `{campaignid}`; TikTok `__CAMPAIGN_NAME__`; check the platform's current macro list).

## Recommended values

### utm_source

| Value | Use |
|---|---|
| `google` | Google Ads |
| `bing` | Microsoft Advertising |
| `facebook`, `instagram` | Meta (or `meta` with placement in content; pick one convention) |
| `linkedin`, `tiktok`, `youtube`, `x`, `pinterest`, `snapchat`, `reddit` | Each platform |
| `whatsapp` | Links shared in WhatsApp broadcasts, channels or status |
| `newsletter` | Your own newsletter |
| `email` | Lifecycle or one-off emails (or the ESP name) |
| `partner-<name>`, `creator-<name>`, `podcast-<name>`, `affiliate-<name>`, `community-<name>` | Partners, creators, podcasts, affiliates, communities |
| `qr-<location>` | Printed QR codes (flyer, shop counter, packaging) |

### utm_medium (matches GA4's default channel rules)

| Value | GA4 channel it lands in |
|---|---|
| `cpc` | Paid Search (with a search source) |
| `paid-social` | Paid Social (with a social source) |
| `social` | Organic Social |
| `email` | Email |
| `referral` | Referral |
| `display` | Display |
| `paid-video` | Paid Video (with a video source such as youtube; any medium matching GA4's paid pattern `cp*`, `ppc`, `retargeting`, `paid*` works) |
| `video` | Organic Video (with a video source); `video` alone is not a paid medium in GA4 |
| `affiliate` | Affiliates |
| `sms` | SMS |
| `audio` | Audio |
| `influencer` | Not a default value; lands in Unassigned unless a custom channel group maps it. Prefer `paid-social` or `social` with `creator-<name>` as the source, or add a custom channel |
| `qr` / `print` / `offline` | Not default; map in a custom channel group |

The utm-attribution skill's `scripts/utm.py check` applies these rules to a list of links. Check GA4's current default channel group definitions (Admin, Data display, Channel groups) when in doubt; unmapped mediums fall into "Unassigned".

### utm_campaign

Pattern: `<initiative>-<audience or offer>-<period>`, for example `spring-sale-2026`, `webinar-seo-mar2026`, `retarget-cart-abandoners-mar`. Keep it identical to the campaign name in the ad platform where possible so exports join.

### utm_content

Pattern: `<format>-<variant>-<placement>`, for example `video-testimonial-feed`, `carousel-product-stories`, `cta-start-trial-hero`.

## Templates

| Channel | String |
|---|---|
| Google Search | auto-tagging on; optional `?utm_source=google&utm_medium=cpc&utm_campaign={campaignid}&utm_term={keyword}` |
| Meta | `?utm_source=facebook&utm_medium=paid-social&utm_campaign={{campaign.name}}&utm_content={{ad.name}}` |
| LinkedIn | `?utm_source=linkedin&utm_medium=paid-social&utm_campaign=<campaign>&utm_content=<creative>` |
| Newsletter | `?utm_source=newsletter&utm_medium=email&utm_campaign=<name>-<date>&utm_content=<link-position>` |
| Organic LinkedIn post | `?utm_source=linkedin&utm_medium=social&utm_campaign=<topic>` |
| Creator | `?utm_source=creator-<name>&utm_medium=paid-social&utm_campaign=<campaign>` (paid) or `utm_medium=social` (gifted/organic) |
| WhatsApp broadcast | `?utm_source=whatsapp&utm_medium=social&utm_campaign=<broadcast>-<date>` (or a custom "Messaging" channel) |
| Podcast | `?utm_source=podcast-<show>&utm_medium=audio&utm_campaign=<episode-or-flight>`, plus a vanity URL or code because listeners type, not click |

## Custom channel group ideas (GA4)

- **AI assistants:** source matches a regex such as `chatgpt\.com|chat\.openai\.com|perplexity\.ai|gemini\.google\.com|copilot\.microsoft\.com|claude\.ai` (update as assistants change). Place it above Referral so it is not swallowed.
- **Messaging:** source `whatsapp|telegram|line|kakao`.
- **Creators / partners:** source starts with `creator-` or `partner-`.
- **Offline / QR:** medium `qr|print|offline`.

Custom channel groups apply to past data too, so they can be added later.

## Audit checklist

- [ ] Every paid campaign tagged (or auto-tagged)
- [ ] Taxonomy written and shared
- [ ] No mixed case, no spaces
- [ ] Mediums map to GA4 channels; "Unassigned" share checked (high Unassigned means unknown mediums)
- [ ] No UTMs on internal links
- [ ] UTMs survive redirects, link shorteners and consent banners (test the final landing URL)
- [ ] No personal data in UTMs
- [ ] Source and medium report reviewed for duplicates (`fb`, `facebook`, `Facebook`)

## Common mistakes

1. UTMs on internal links.
2. Inconsistent naming creating duplicate sources.
3. Missing `utm_medium` or a non-standard one: traffic lands in Unassigned.
4. Tagging organic search.
5. Personal data in URLs.
6. Forgetting that UTMs record the click, not what happens after: pair with conversion tracking (analytics-tracking skill).
