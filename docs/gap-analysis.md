# OpenMarketer: Phase 1 gap analysis

Date: 2026-12-22. Sources are shallow clones in `upstream/` (not committed):

| Repo | Commit | Licence | Skills | Agents | Scripts | Strength |
|---|---|---|---|---|---|---|
| AgriciDaniel/claude-seo | f599db7 | MIT (FLOW prompts CC BY 4.0) | 33 unique | 24 | ~310 Python | Deep technical SEO with real scripts, free Google APIs, tests |
| coreyhaines31/marketingskills | 52e78c7 | MIT | 53 | 0 | ~108 JS CLIs | Broadest marketing coverage, evals on every skill, shared context file |
| thatrebeccarae/claude-marketing | eda04b5 | MIT | 57 | 4 | 24 Py / 15 JS | Paid ads and email platforms, ports to 5 other agents |

The full list of skills with descriptions is in [upstream-inventory.md](upstream-inventory.md).

All three can be combined under MIT. We must keep each copyright notice (in `THIRD_PARTY_LICENSES`) and credit FLOW (CC BY 4.0). We must not use their names for our pack. OpenMontage (AGPL-3.0) supplies ideas only; we copy none of its code.

---

## 1. Overlap map: topic → who covers it → what we take

"Pick" means the version we start from. The others are mined for anything it lacks.

| Topic | claude-seo | marketingskills | claude-marketing | Pick |
|---|---|---|---|---|
| Site / technical SEO audit | seo, seo-audit, seo-technical, seo-page, seo-sitemap, seo-images, seo-unlighthouse | seo-audit, site-architecture | technical-seo-audit | **claude-seo** (scripts + subagents) |
| Schema markup | seo-schema | schema | schema-markup-generator | **claude-seo** (validates) |
| AI search (GEO/AEO, llms.txt) | seo-geo, seo-agentic | ai-seo | aeo-geo-optimizer, llms-txt | **claude-seo seo-geo** + mktg ai-seo |
| Programmatic SEO | seo-programmatic | programmatic-seo | programmatic-seo | **marketingskills** |
| Keywords, clusters, briefs | seo-cluster, seo-content-brief, seo-plan | content-strategy | seo-content-writer | **claude-seo** |
| Content quality / E-E-A-T | seo-content | copy-editing | content-creator | **claude-seo** |
| International / hreflang | seo-hreflang | n/a | n/a | claude-seo |
| Local SEO / maps / GBP | seo-local, seo-maps | n/a | n/a | claude-seo (needs extending) |
| E-commerce | seo-ecommerce, seo-shopify | n/a | shopify | claude-seo + cmkt shopify |
| Backlinks / directories | seo-backlinks | link-building, directory-submissions | n/a | **marketingskills** + claude-seo |
| Change tracking | seo-drift | n/a | n/a | claude-seo |
| Search Console / PageSpeed / CrUX | seo-google (free) | analytics integrations | google-analytics | **claude-seo seo-google** |
| Competitor research | seo-competitor-pages | competitors, competitor-profiling, reverse-engineer-marketing | competitor-ads-analyst | **marketingskills** |
| Copywriting | n/a | copywriting, copy-editing, marketing-psychology | copywriting-frameworks | **marketingskills** |
| CRO / landing pages | seo-sxo | cro, signup, onboarding, popups, paywalls | cro-auditor, landing-page-optimizer | **marketingskills** |
| A/B testing | n/a | ab-testing | ab-testing-framework | marketingskills |
| Analytics / tracking / UTM | n/a | analytics, conversion-tracking, attribution | google-analytics, google-tag-manager, utm-attribution-strategy, looker-studio | **marketingskills** + cmkt GA4/GTM |
| Paid ads (per platform) | n/a | ads, ad-creative | google-ads, facebook-ads, linkedin-ads, tiktok-ads, microsoft-ads, account-structure-review, wasted-spend-finder, cross-platform-audit | **claude-marketing** (per-platform depth) + mktg ad-creative |
| Email / lifecycle | n/a | emails, cold-email | email-composer, cold-email-outreach, klaviyo-*, braze | **marketingskills**; Klaviyo/Braze optional |
| SMS / WhatsApp | n/a | sms (with a WhatsApp reference) | n/a | marketingskills (to expand) |
| Social / influencer / community | n/a | social, influencer-marketing, community-marketing | social-media-strategy | **marketingskills** |
| Video / images | seo-image-gen | video, image | remotion-video, social-preview | marketingskills |
| Strategy / plans / ideas | seo-plan | marketing-plan, marketing-ideas, marketing-loops, marketing-council, launch, offers, lead-magnets, free-tools, referrals, co-marketing, events, public-relations | market-research | **marketingskills** |
| Brand / positioning / ICP | n/a | product-marketing, customer-research | brand-dna, brand-voice-guidelines, icp-research, customer-journey-mapping | mktg product-marketing + **cmkt brand-dna** |
| Pricing | n/a | pricing | pricing-strategy | marketingskills |
| Retention / churn | n/a | churn-prevention | retention-churn-prevention | marketingskills |
| Sales / RevOps | n/a | prospecting, sales-enablement, revops | n/a | marketingskills (optional pack) |
| App store (ASO) | n/a | aso | n/a | marketingskills |
| Reports / decks | Google PDF/Excel report | n/a | pro-report-builder, html-report-builder, data-viz-deck, pro-deck-builder | **claude-marketing** + claude-seo |

**Out of scope, dropped:** 11 claude-marketing developer skills: dep-audit, repo-health, repo-scaffold, safe-push, sync-repos, github-readme, release-notes, tech-diagram, frontend-design, vendor-contract-review, research-digest.

**Duplication:** about 25 topics are covered two or three times. Installing all three packs gives the agent ~143 skills, many with near-identical triggers, so it often picks the wrong one. The curated core should come to **~45–55 skills**.

---

## 2. Gaps

Each gap is marked **Confirmed** (checked in the source) or **Likely** (strong signal, to be checked in Phase 3).

### G1. No shared memory across the three packs (Confirmed)
Each pack keeps context its own way. marketingskills uses `.agents/product-marketing.md` (86 references), claude-marketing uses `brand-profile.json` (23), and claude-seo has no shared context file at all. marketing-plan alone keeps per-client state, in `~/marketing-plans/{client}`. If all three are installed, the user describes their business three times, and SEO findings never reach the content or ads skills.
**We add:** one `.openmarketer/` workspace per business: profile, brand, audience, competitors, keyword set, findings log and run history. Every skill reads it and writes to it.

### G2. No end-to-end pipeline across topics (Confirmed)
Orchestration stays inside each topic: `/seo audit` (SEO only), `content-pipeline` (research → edit → social), and `marketing-plan` (which produces a document and stops). Nothing chains audit → fixes → content → distribution → measurement → report, and nothing loops month to month. seo-drift is the only tracking over time, and it covers SEO only.
**We add:** pipelines with approval gates and resume (the OpenMontage idea):
1. `launch`: new site or business, from audit to a 30-day plan.
2. `content-engine`: topic → brief → draft → on-page → schema → social posts.
3. `monthly-loop`: pull data → what changed → next actions → report.
4. `local-business`: GBP, citations, reviews, WhatsApp and local posts.

### G3. India and other non-Western markets (Confirmed)
The only hits are one line in `sms` ("WhatsApp often beats SMS… India") and one DPDP Act mention. Nothing covers JustDial, IndiaMART or Sulekha listings, regional-language content (Hindi, Tamil and others, including Hinglish), festival and seasonal calendars, UPI and COD trust signals, or Indian e-commerce marketplaces. The same is true for LATAM, MENA and SEA.
**We add:** a `regions/` layer: market playbooks (India first) plus a multilingual content skill. hreflang handles the technical side, but nothing writes the content in other languages.

### G4. Written for SaaS marketers, not small business owners (Confirmed)
The default persona is a fractional CMO, a SaaS founder or a growth team: AARRR, Klaviyo, Braze, paywalls, RevOps. Local SEO exists only in claude-seo. A shop, clinic, coaching centre or restaurant owner has no plain-language entry point.
**We add:** an `/om start` onboarding flow that asks a few simple questions, detects the business type, and sends the user to the right pipeline. Owner-friendly output ("do these 5 things this week").

### G5. Social: strategy but little ready-to-post output (Likely)
Social skills cover strategy and copy, but a ready-to-post batch (a week of Instagram, Reels and Shorts scripts, WhatsApp status or broadcast, GBP posts, each with captions and hashtags) has almost no coverage. "Content calendar" appears in only 1–7 files per repo.
**We add:** `social-batch` and `short-video-script` skills, which output a calendar CSV that scheduling tools can import.

### G6. No agency or multi-client mode (Confirmed)
Only marketing-plan has a client slug. Nothing offers a workspace holding many clients, switching between them, or white-label reports.
**We add:** `.openmarketer/clients/<slug>/`, a client switcher, and branded HTML/PDF reports (built on cmkt pro-report-builder and claude-seo's report code).

### G7. Paid tools by default (Confirmed)
marketingskills lists 70+ integrations, mostly paid (Ahrefs, Semrush, Apollo…), and claude-seo leans on DataForSEO for keyword and backlink data. A free path exists (claude-seo seo-google: PageSpeed, CrUX, GSC, YouTube, all free), but it isn't the default everywhere.
**We add:** a free-first rule. Every skill must work with no paid key (crawl, Google free APIs, autocomplete, public SERP checks), and paid connectors are optional add-ons.

### G8. Uneven support across agents (Confirmed)
claude-seo depends on Claude Code (`${CLAUDE_PLUGIN_ROOT}`, plugin launcher). claude-marketing ships separate ports for Cursor, Copilot, Gemini, Windsurf and Aider. marketingskills follows the Agent Skills spec.
**We add:** one Agent Skills source plus a build script that generates the Claude Code plugin, Codex/Gemini `AGENTS.md`, and Cursor rules, so the pack works on whatever subscription the user already has.

### G9. Uneven quality checks (Confirmed)
marketingskills has trigger and behaviour evals for all 53 skills, and claude-seo has pytest suites. claude-marketing has neither.
**We add:** an eval file for every skill (following the marketingskills format), trigger tests across the whole pack to catch overlap after merging, and pytest for scripts.

### G10. Keeping up with upstream (Confirmed)
All three repos change weekly. marketingskills was pushed today.
**We add:** `scripts/upstream-sync`, which records the source commit of each borrowed skill in `CREDITS.md` and reports when upstream has changed, for manual review.

---

## 3. Proposed v1 structure

> Updated in Phase 2: skills are flat folders (`skills/<name>/`). The groups below are `metadata.category` values, not directories. Pipelines live in `skills/om/pipelines/`, and the sales pack in `packs/sales/`.

```
openmarketer/
  AGENTS.md, CLAUDE.md          orchestrator rules, approval gates, workspace contract
  skills/
    core/        om-start, workspace, business-profile, brand-dna
    seo/         audit, technical, page, schema, sitemap, images, ai-search, keywords-clusters,
                 content-brief, content-quality, programmatic, hreflang, local, ecommerce,
                 backlinks, drift, google-data
    content/     copywriting, copy-editing, multilingual-content, blog-writer, social-batch,
                 short-video-script, email, whatsapp-sms
    growth/      cro, landing-page, ab-testing, offers-lead-magnets, launch, referrals, pricing,
                 marketing-ideas, marketing-plan, competitors
    ads/         ads-strategy, ad-creative, google-ads, meta-ads, linkedin-ads, tiktok-ads, wasted-spend
    analytics/   tracking-ga4-gtm, utm-attribution, reporting
    regions/     india (first), with more later
  pipelines/     launch, content-engine, monthly-loop, local-business
  scripts/       Python helpers (from claude-seo, trimmed), free-first
  connectors/    optional paid integrations
  evals/         per-skill trigger and behaviour tests
  build/         generates the Claude Code plugin, AGENTS.md for Codex/Gemini, Cursor rules
  CREDITS.md, THIRD_PARTY_LICENSES, LICENSE (MIT)
```

About 50 skills (around 38 curated and adapted, around 12 new) plus 4 pipelines.

## 4. Decisions (2026-12-22)
1. **Sales/RevOps** (prospecting, sales-enablement, revops) plus Klaviyo/Braze ship as an **optional pack** (`packs/sales/`, its own plugin), not in the core.
2. **Regions:** not India only. Onboarding **asks** where the customers are and which languages they use. India gets a full playbook first. For any other region, a `region-playbook` skill builds one from the user's answers plus research and saves it to the workspace.
3. **Commands:** `/om` is the short form and `/openmarketer` the full alias. Both go to the same router.

### Lessons from upstream that shape Phase 2
- Claude Code shows only about 30k characters of skill descriptions in total. Past that, skills appear name-only and trigger badly (marketingskills measured this). Our budget: **≤ 400 characters per description and ≤ 18,000 in total**, enforced by `scripts/build.py`.
- claude-seo's scripts break outside Claude Code because they depend on `CLAUDE_PLUGIN_ROOT`. Ours resolve paths relative to the skill's own folder.
- `npx skills` copies only skill folders. Anything a skill needs (pipelines, shared references) must live inside a skill folder, not at the repo root.
- Skills are flat (`skills/<name>/SKILL.md`, with name equal to the folder), as the Agent Skills spec expects. The group goes in `metadata.category`.
