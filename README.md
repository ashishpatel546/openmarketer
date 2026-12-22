<p align="center"><img src=".claude-plugin/icon.png" width="120" alt="OpenMarketer"></p>

# OpenMarketer

**An AI marketing and SEO team for any business, running inside the coding agent you already pay for.**

OpenMarketer is a set of 56 skills and 4 pipelines for Claude Code, Codex, Cursor, Gemini CLI and any other agent that supports the [Agent Skills](https://agentskills.io) format. Your agent does the work on your existing subscription; OpenMarketer gives it the playbooks, free data scripts and a shared memory of your business. No account, no server and no extra API bill.

> **Status: v0.1, early release.** Tested offline in CI, with a routing eval and headless skill runs ([testing](docs/testing.md)). Rules, prices and platform limits change often: check anything legal or financial before you act on it, and please [open an issue](https://github.com/ashishpatel546/openmarketer/issues) when something is out of date.

## What it does

```
You:   /om start
       (a few questions: your business, website, where customers are,
        which languages they search in, your goal)

You:   Meri dental clinic Kothrud mein hai. Google Maps pe dikhte hi nahi.
Agent: loads local-seo, reads your profile and the India playbook, checks the
       maps listing, reviews and local pages, leaves out claims that dental
       advertising rules forbid, saves findings and a to-do list, and offers
       the local-business pipeline for the rest.

You:   /om run content-engine next
Agent: Stage 1 of 10: research ... then stops for your approval and saves
       progress, so you can /om resume tomorrow in a new session.
```

- **One shared memory.** Describe your business once. Every skill reads and updates the same workspace: profile, brand, keywords, findings, to-dos and history. Agencies keep many clients side by side.
- **Pipelines with approval gates.** Launch, content engine, local business and a monthly loop: a chain of skills that stops for your OK at key steps and can be resumed later.
- **Any region, any language.** Onboarding asks where your customers are and which languages they search in. India ships with a full playbook (languages, platforms, festivals, advertising rules); other countries get one researched on request.
- **For owners as well as marketers.** Plain language and "do these 5 things this week" for shops, clinics, coaching centres and local services, as well as SaaS and e-commerce.
- **Free first.** Everything works without paid tools. 18 small Python scripts pull real data from free sources: your own Search Console and GA4, PageSpeed and CrUX, a site crawl, autocomplete and more.
- **Careful with regulated businesses.** Doctors, dentists, lawyers, financial advisers and others get advice that respects their advertising rules (no testimonials, before/after images or "best" claims where those are banned).

## Install

**Claude Code**
```
/plugin marketplace add ashishpatel546/openmarketer
/plugin install openmarketer@openmarketer
```
Optional sales pack (prospecting, cold email, sales enablement, RevOps, Klaviyo, Braze): `/plugin install openmarketer-sales@openmarketer`

**Codex**
```
codex plugin marketplace add ashishpatel546/openmarketer
```
Then run `/plugins` inside Codex and install OpenMarketer.

**Any agent (Cursor, Gemini CLI, Windsurf, GitHub Copilot, …)** with [skills](https://github.com/vercel-labs/skills):
```
npx skills add ashishpatel546/openmarketer
```
It lists all 62 skills and lets you choose. Leave out `braze`, `cold-email`, `klaviyo`, `prospecting`, `revops` and `sales-enablement` if you don't need the sales pack.

**Context cost:** about 4,400 tokens of skill descriptions in every session, and roughly 1,000 to 3,500 more each time a skill is used.

## Use

```
/om start                 set up your business (a few questions)
/om                       status and the next best step
/om run <pipeline>        run a multi-step pipeline
/om resume                continue where you stopped
/om client new            add a client (agencies)
/om client switch <slug>  work on another client
```
`/openmarketer` is the full-name alias of `/om`. Single tasks need no command: ask in your own words ("write a brief for 'emergency plumber leeds'", "why are my Meta ads so expensive?") and the agent loads the right skill.

Your workspace is a `.openmarketer/` folder in your project (or `~/.openmarketer/`): plain Markdown, CSV and JSON files you can read, edit and keep in git. Secrets are never stored there; scripts read API keys from environment variables.

### Pipelines

| Pipeline | What you get |
|---|---|
| `/om run content-engine <topic>` | Keyword research, brief, article, edit and quality check, schema, social posts, optional translations, video script and newsletter text |
| `/om run launch` | Launch offer, dated plan, launch page copy, tracking and tagged links, emails, a batch of launch posts, optional press pitch |
| `/om run local-business` | Maps listing fixes, local keywords, contact-page fixes, LocalBusiness schema, WhatsApp set-up, review and reminder messages, posts, call and WhatsApp tracking |
| `/om run monthly-loop` | Search Console and GA4 data, what changed or broke, content and ads checks, a plain monthly report, next month's actions |

### Skills

| Area | Skills |
|---|---|
| Start | `om`, `business-profile`, `region-playbook` |
| SEO | `seo-audit`, `seo-page`, `seo-technical`, `seo-drift`, `seo-international`, `site-architecture`, `keyword-research`, `content-brief`, `content-quality`, `schema-markup`, `local-seo`, `ecommerce-seo`, `programmatic-seo`, `backlinks`, `ai-search`, `google-data` |
| Content | `article-writer`, `copywriting`, `copy-editing`, `multilingual-content`, `email-marketing`, `sms-whatsapp` |
| Social and video | `social-media`, `social-batch`, `short-video-script`, `video-content`, `community-marketing`, `influencer-marketing` |
| Growth | `marketing-plan`, `marketing-ideas`, `launch`, `competitors`, `customer-research`, `brand-voice`, `offers-lead-magnets`, `pricing`, `cro`, `ab-testing`, `retention`, `referrals`, `public-relations`, `aso`, `whatsapp-business` |
| Ads | `ads-strategy`, `ad-creative`, `google-ads`, `meta-ads`, `linkedin-ads`, `tiktok-ads` |
| Analytics | `analytics-tracking`, `utm-attribution`, `reporting` |
| Sales pack (optional) | `prospecting`, `cold-email`, `sales-enablement`, `revops`, `klaviyo`, `braze` |

## Free data scripts

Some skills ship small Python scripts (Python 3.9+, standard library only, nothing to install) that your agent runs for real data: a polite site crawl, one-page SEO checks, sitemap and before/after drift checks, PageSpeed and CrUX, Search Console and GA4, Google autocomplete, keyword clustering by search-result overlap, AI-crawler access, content stats, backlink checks, wasted ad spend, UTM links, WhatsApp links, social calendar files and PDF reports. Google APIs use your own free key or login. Every skill still works by hand when a script can't run.

## Built on

OpenMarketer curates and rewrites skills from three excellent MIT-licensed packs, [claude-seo](https://github.com/AgriciDaniel/claude-seo), [marketingskills](https://github.com/coreyhaines31/marketingskills) and [claude-marketing](https://github.com/thatrebeccarae/claude-marketing), and adds the shared workspace, pipelines, regional playbooks, multilingual and regulated-business handling, scripts and tests. Every adapted file names its source ([CREDITS.md](CREDITS.md)), and a sync check flags when an upstream source changes. The idea of the agent as orchestrator with approval gates comes from [OpenMontage](https://github.com/calesthio/OpenMontage) (ideas only, no code).

## Contributing

Issues and pull requests are welcome: out-of-date rules or prices, a playbook for your country, a better checklist. Read [AGENTS.md](AGENTS.md) and [docs/authoring.md](docs/authoring.md). Before committing, run `python3 scripts/build.py` and `python3 -m pytest -q tests` (needs `pip install pyyaml pytest`). Script rules are in [docs/scripts.md](docs/scripts.md); routing and skill evals in [docs/testing.md](docs/testing.md). Security issues: see [SECURITY.md](SECURITY.md).

## Licence

MIT. Third-party material keeps its own licence: see [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and [CREDITS.md](CREDITS.md). OpenMarketer gives general marketing guidance, not legal, tax or financial advice.
