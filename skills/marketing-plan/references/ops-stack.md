<!-- Based on the idea in coreyhaines31/marketingskills (MIT), skills/marketing-plan/references/ops-stack-mapping.md, rewritten for OpenMarketer's skills and free-first connectors. See CREDITS.md. -->
# Operations stack: OpenMarketer skills by AARRR stage

Section 11 of the full plan, and the "who does it" column of the compact plan, name the skill that executes each move. Use OpenMarketer skill names. If a skill isn't installed yet, name the job in plain words instead.

## Skills by stage

| Stage | Primary skills | Supporting skills |
|---|---|---|
| Acquisition | `seo-audit`, `local-seo`, `keyword-research`, `content-brief`, `article-writer`, `social-media`, `ads-strategy` | `seo-technical`, `seo-page`, `ai-search`, `programmatic-seo`, `backlinks`, `public-relations`, `influencer-marketing`, `community-marketing`, `video-content`, `google-ads`, `meta-ads`, `linkedin-ads`, `tiktok-ads`, `ad-creative`, `competitors`, `launch`, `ecommerce-seo`, `seo-international`, `aso` |
| Activation | `cro`, `copywriting` | `copy-editing`, `site-architecture`, `offers-lead-magnets`, `ab-testing`, `schema-markup` |
| Retention | `retention`, `email-marketing`, `sms-whatsapp` | `community-marketing`, `customer-research` |
| Referral | `referrals` | `local-seo` (reviews), `influencer-marketing`, `community-marketing` |
| Revenue | `pricing`, `offers-lead-magnets` | `ab-testing`, `cro` |
| Cross-cutting | `business-profile`, `brand-voice`, `customer-research`, `competitors`, `marketing-ideas` | `analytics-tracking`, `utm-attribution`, `google-data`, `seo-drift`, `reporting` |

The optional sales pack adds `prospecting`, `sales-enablement`, `revops` and `cold-email` for B2B clients who have it installed.

## Upstream names → OpenMarketer names

The reference files copied from upstream use the upstream pack's skill names. Translate them:

| Upstream name | OpenMarketer skill |
|---|---|
| `emails` | `email-marketing` |
| `sms` | `sms-whatsapp` |
| `social` | `social-media` |
| `ai-seo` | `ai-search` |
| `ads` | `ads-strategy` |
| `schema` | `schema-markup` |
| `onboarding`, `churn-prevention` | `retention` |
| `signup`, `popups` | `cro` |
| `paywalls` | `pricing` |
| `offers`, `lead-magnets`, `free-tools` | `offers-lead-magnets` |
| `co-marketing` | `referrals` |
| `content-strategy` | `keyword-research` (topics and clusters) plus `content-brief` |
| `link-building`, `directory-submissions` | `backlinks` |
| `conversion-tracking`, `analytics` | `analytics-tracking` |
| `attribution` | `utm-attribution` |
| `product-marketing` | `business-profile` plus `brand-voice` (positioning lives in `profile.md` and `brand.md`) |
| `competitor-profiling`, `reverse-engineer-marketing` | `competitors` |
| `marketing-website-design` | `site-architecture` plus `copywriting` |
| `marketing-loops` | `marketing-ideas` (its recurring-loops reference) |

## Data connections by stage (free first)

| Stage | Free sources | Optional paid connectors |
|---|---|---|
| Acquisition | Google Search Console, Google Business Profile insights, Bing Webmaster Tools, platform insights (Instagram, Facebook, YouTube) | SEO suites (Ahrefs, Semrush, DataForSEO), social schedulers |
| Activation | GA4, form and booking tool exports, call logs | Session recording, call tracking |
| Retention | Email or WhatsApp tool reports, POS or booking repeat-visit reports | Lifecycle platforms |
| Referral | Review counts on each platform, referral codes | Referral software |
| Revenue | Billing or POS exports, spreadsheets | Stripe and similar dashboards |

Record which ones are set up in `connectors.json` (never the secrets). A move that depends on a source that isn't connected is marked "future / not yet wired" in the plan.

## Capability by resource tier

| Tier (see [small-business.md](small-business.md) or [funding-stage-unlocks.md](funding-stage-unlocks.md)) | Skills that can run every week |
|---|---|
| 0 / Tier 1 | `local-seo`, `social-media`, `sms-whatsapp`, `referrals`, `copywriting` |
| A | plus `keyword-research`, `content-brief`, `email-marketing`, a small `ads-strategy` test |
| B / Tier 2–3 | plus `article-writer`, `cro`, `public-relations`, always-on paid |
| C / Tier 4+ | the full stack, with `reporting` for monthly reviews |

## The concrete-example test

Every plan's operations section names at least one real moment that shows the stack working for this client ("the `local-seo` run found 14 unanswered reviews; replying took 40 minutes"). An abstract claim that skills replace a team is not enough.
