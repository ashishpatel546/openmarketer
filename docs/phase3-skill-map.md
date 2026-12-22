# Phase 3: curated core skill map

Each row is one OpenMarketer skill, with the upstream files it is adapted from (paths relative to `upstream/<repo>/`). `cs` = claude-seo, `mk` = marketingskills, `cm` = claude-marketing. The first source listed is the primary one; the others are mined for anything it lacks.

The reference example is `skills/schema-markup/` (done). Gap skills (region-playbook, multilingual-content, social-batch, short-video-script, local-business additions, WhatsApp depth) are Phase 5. Data scripts are Phase 6: in Phase 3, skills use the agent's own fetch, browse and search tools.

## A. SEO: site and technical
| Skill | Sources | Notes |
|---|---|---|
| seo-audit | cs skills/seo, cs skills/seo-audit, mk skills/seo-audit, cm skills/technical-seo-audit | Whole-site audit that calls the other SEO skills' checklists; outputs a prioritised fix list. Subagents are optional (Claude Code), with a sequential fallback. |
| seo-technical | cs skills/seo-technical, cs skills/seo-sitemap, cs skills/seo-images | Crawlability, indexing, robots, sitemaps, canonicals, Core Web Vitals, images, mobile, security headers |
| seo-page | cs skills/seo-page, cs skills/seo-sxo | Deep check of one page: on-page, intent match, SXO |
| site-architecture | mk skills/site-architecture | Page hierarchy, navigation, URLs and internal links for new or restructured sites |
| seo-international | cs skills/seo-hreflang | hreflang and multi-language or multi-country site setup |
| seo-drift | cs skills/seo-drift | Baselines and change detection, stored in `snapshots/` |
| google-data | cs skills/seo-google | Search Console, PageSpeed, CrUX, GA4 via free Google APIs; set-up guide; records in `connectors.json` |

## B. SEO: content and search visibility
| Skill | Sources | Notes |
|---|---|---|
| keyword-research | cs skills/seo-cluster, cs skills/seo-plan, mk skills/content-strategy | Free-first keyword discovery (autocomplete, People Also Ask, GSC), intent, clusters; writes `keywords.csv`; any language |
| content-brief | cs skills/seo-content-brief | Brief for one piece: angle, outline, questions, entities, internal links |
| content-quality | cs skills/seo-content | E-E-A-T, helpfulness, thin and duplicate content, refreshes |
| ai-search | cs skills/seo-geo, cs skills/seo-agentic, mk skills/ai-seo, cm skills/aeo-geo-optimizer, cm skills/llms-txt | Visibility in ChatGPT, Perplexity, Gemini and AI Overviews; llms.txt; citation readiness |
| programmatic-seo | mk skills/programmatic-seo, cs skills/seo-programmatic, cm skills/programmatic-seo | Template pages at scale without thin content |
| local-seo | cs skills/seo-local, cs skills/seo-maps | GBP, map pack, citations, NAP, reviews, location pages; any country's directories |
| ecommerce-seo | cs skills/seo-ecommerce, cs skills/seo-shopify, cm skills/shopify | Category and product pages, faceted navigation, marketplaces, feeds |
| backlinks | mk skills/link-building, mk skills/directory-submissions, cs skills/seo-backlinks | Free-first link analysis and earning; directories by region |

## C. Content, email and social
| Skill | Sources | Notes |
|---|---|---|
| copywriting | mk skills/copywriting, mk skills/marketing-psychology, cm skills/copywriting-frameworks | Page and marketing copy: home, landing, about, product |
| copy-editing | mk skills/copy-editing | Edit and improve existing copy |
| article-writer | cm skills/seo-content-writer, cm skills/content-creator, cm skills/content-pipeline | Long-form articles from a brief, in the brand voice and customer language |
| email-marketing | mk skills/emails, cm skills/email-composer | Newsletters, sequences, lifecycle email (platform-neutral) |
| sms-whatsapp | mk skills/sms | SMS and WhatsApp messaging, opt-in and compliance by region |
| social-media | mk skills/social, cm skills/social-media-strategy | Strategy, platform choice and posts per platform |
| influencer-marketing | mk skills/influencer-marketing | Finding, briefing and measuring creators |
| community-marketing | mk skills/community-marketing | Groups, forums and community building |
| video-content | mk skills/video, cm skills/remotion-video | Video strategy and scripts (YouTube, Reels, Shorts); production notes |

## D1. Strategy and research
| Skill | Sources | Notes |
|---|---|---|
| marketing-plan | mk skills/marketing-plan | State moves into `runs/` in the workspace (not `~/marketing-plans`); sized for small businesses too |
| marketing-ideas | mk skills/marketing-ideas, mk skills/marketing-loops | Idea library filtered by business type, budget and region |
| competitors | mk skills/competitors, mk skills/competitor-profiling, mk skills/reverse-engineer-marketing, cm skills/competitor-ads-analyst | Competitor teardown; writes `competitors.md` |
| brand-voice | cm skills/brand-dna, cm skills/brand-voice-guidelines | Voice, tone, visual identity from the site or a conversation; writes `brand.md` |
| customer-research | mk skills/customer-research, cm skills/icp-research, cm skills/customer-journey-mapping | Segments, pains, customers' own words, journey; writes `audience.md` |
| public-relations | mk skills/public-relations | Earned media, pitches, local press |
| launch | mk skills/launch | Product, service or business launch plan |

## D2. Conversion and revenue
| Skill | Sources | Notes |
|---|---|---|
| cro | mk skills/cro, mk skills/signup, mk skills/popups, cm skills/cro-auditor, cm skills/landing-page-optimizer | Conversion review of pages, forms and pop-ups |
| ab-testing | mk skills/ab-testing, cm skills/ab-testing-framework | Test design, sample size, reading results |
| offers-lead-magnets | mk skills/offers, mk skills/lead-magnets, mk skills/free-tools | Offers, lead magnets and free tools as acquisition |
| referrals | mk skills/referrals, mk skills/co-marketing | Referral and partner programmes |
| pricing | mk skills/pricing, mk skills/paywalls, cm skills/pricing-strategy | Pricing, packaging, plans, paywalls |
| retention | mk skills/churn-prevention, mk skills/onboarding, cm skills/retention-churn-prevention | Onboarding, repeat customers, churn |
| aso | mk skills/aso | App store optimisation |

## E. Ads and analytics
| Skill | Sources | Notes |
|---|---|---|
| ads-strategy | mk skills/ads, cm skills/account-structure-review, cm skills/cross-platform-audit, cm skills/wasted-spend-finder | Channel choice, budgets, structure, audits, wasted spend |
| ad-creative | mk skills/ad-creative | Ad copy and creative briefs for every platform |
| google-ads | cm skills/google-ads, cm skills/microsoft-ads | Search, Performance Max, Local; Microsoft Ads notes |
| meta-ads | cm skills/facebook-ads | Facebook, Instagram and click-to-WhatsApp ads |
| linkedin-ads | cm skills/linkedin-ads | B2B campaigns |
| tiktok-ads | cm skills/tiktok-ads | TikTok campaigns, with a note on markets where TikTok is unavailable (India) |
| analytics-tracking | mk skills/analytics, mk skills/conversion-tracking, cm skills/google-analytics, cm skills/google-tag-manager | GA4, GTM and conversion set-up; event plans |
| utm-attribution | mk skills/attribution, cm skills/utm-attribution-strategy | UTM conventions, attribution models |
| reporting | cm skills/pro-report-builder, cm skills/html-report-builder, cm skills/data-viz-deck | Client-ready HTML/Markdown reports from workspace data; white-label for agencies |

## F. Optional sales pack (`packs/sales/skills/`, category `sales`)
| Skill | Sources | Notes |
|---|---|---|
| prospecting | mk skills/prospecting | |
| sales-enablement | mk skills/sales-enablement | |
| revops | mk skills/revops | |
| cold-email | mk skills/cold-email, cm skills/cold-email-outreach | |
| klaviyo | cm skills/klaviyo-analyst, cm skills/klaviyo-developer | |
| braze | cm skills/braze | |

**Total:** 51 core (47 here, plus om, openmarketer, business-profile and schema-markup) plus 6 in the sales pack. Description budget: aim for ≤ 300 characters each.
