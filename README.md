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

**Requirements:** just the agent. Python 3.9 or newer (standard library only) lets skills pull real data with their scripts; without it every skill still works, with the agent doing the checks by hand or from files you export.

**Update or remove**

| | Update | Remove |
|---|---|---|
| Claude Code | `/plugin marketplace update openmarketer`, then `/plugin update openmarketer@openmarketer` | `/plugin uninstall openmarketer@openmarketer` |
| Codex | `/plugins`, then update or uninstall OpenMarketer | same screen |
| npx skills | `npx skills update` | `npx skills remove` |

Removing the plugin leaves your `.openmarketer/` workspace in place; delete that folder yourself if you no longer want it.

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

**Google data (optional).** Search Console, GA4, PageSpeed and CrUX are free. Ask "set up Google data" and the agent walks you through it one level at a time: from exported files with no set-up at all, to an API key, to a Google sign-in ([setup guide](skills/google-data/references/setup.md)). You keep the keys; the agent only records where they are.

Your workspace is a `.openmarketer/` folder in your project (or `~/.openmarketer/`): plain Markdown, CSV and JSON files you can read, edit and keep in git. Secrets are never stored there; scripts read API keys from environment variables.

## What SEO does for your business

SEO (search engine optimisation) is how people find you without paying for each click: on Google, on Google Maps, and more and more in AI answers from ChatGPT, Gemini, Perplexity and Google's AI Overviews. Ads stop the day you stop paying; a page that ranks keeps bringing customers for months or years.

Most small businesses skip it because an agency costs a monthly retainer and the work is hard to judge. OpenMarketer puts the whole job inside your agent, explained in plain language:

| Job | What the agent does | What you get |
|---|---|---|
| Find what's broken | Crawls your site and checks pages Google can't find or index, slow pages, broken links, missing titles, mobile problems (`seo-audit`, `seo-technical`, `seo-page`) | A short list of fixes, biggest impact first |
| Pick what to rank for | Finds what customers actually type, in their languages, groups it by intent and picks the searches you can win (`keyword-research`) | A keyword plan tied to pages, not a spreadsheet of 5,000 words |
| Get found on Maps | Checks your Google Business Profile, reviews, name/address/phone across the web and local pages (`local-seo`) | More calls, directions and walk-ins from "near me" searches |
| Write pages that rank | Briefs, articles and page copy that answer the search better than what ranks today, then edits old posts that are losing traffic (`content-brief`, `article-writer`, `content-quality`) | Pages that bring visitors who are ready to buy |
| Show up in AI answers | Structured data, AI-crawler access, and content shaped so assistants quote and link you (`ai-search`, `schema-markup`) | Being the business AI tools recommend |
| Earn trust signals | Links and mentions from local directories, partners and press (`backlinks`, `public-relations`) | Higher rankings for competitive searches |
| Keep it working | Reads your Search Console and GA4 each month, spots drops and breaks early, and reports in plain words (`google-data`, `seo-drift`, `/om run monthly-loop`) | No surprises; a clear next step every month |

Be realistic: SEO usually takes 3 to 6 months to show results, and no one can promise a #1 ranking. What OpenMarketer does is make sure the basics are right, the effort goes where it pays, and progress is measured with your own data.

### OpenMarketer or an SEO agency?

| | OpenMarketer | A typical SEO agency |
|---|---|---|
| Cost | Your existing agent subscription; free data sources | A monthly retainer, often with a minimum term |
| Audits, technical fixes, keyword plans | Yes, from a live crawl and your own Search Console | Yes |
| Content: briefs, articles, refreshing old posts | Yes, in your languages and brand voice | Yes, often an extra fee per article |
| Google Business Profile and local SEO | Yes | Yes |
| Visibility in AI answers | Yes | Some agencies |
| Monthly report | Yes, from your Search Console and GA4, in plain words | Yes |
| Paid tool data (backlink indexes, search volumes, daily rank tracking) | No: free sources and estimates; plug in your own tool exports if you have them | Yes, usually Ahrefs or Semrush |
| Link-building outreach | Finds targets and writes the emails; a person sends them and follows up | Done for you |
| Making the changes on your site | Writes the code and copy; you or your developer put it live (or the agent does, if it works in your site's code) | Often done for you |
| Who is accountable | You approve and act each week | The agency |
| Your data and know-how | Stays in your workspace and keeps building | Often leaves with the agency |

In short: for a small or mid-size business it covers what a basic monthly SEO package delivers, if someone spends a few hours a week acting on it. Freelancers and agencies can use it to do the research, planning and writing for more clients in less time.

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

## Contributing

Issues and pull requests are welcome: out-of-date rules or prices, a playbook for your country, a better checklist. Read [AGENTS.md](AGENTS.md) and [docs/authoring.md](docs/authoring.md). Before committing, run `python3 scripts/build.py` and `python3 -m pytest -q tests` (needs `pip install pyyaml pytest`). Script rules are in [docs/scripts.md](docs/scripts.md); routing and skill evals in [docs/testing.md](docs/testing.md). Security issues: see [SECURITY.md](SECURITY.md).

## Licence and credits

MIT. Some SEO and marketing checklists started from the MIT-licensed packs [claude-seo](https://github.com/AgriciDaniel/claude-seo), [marketingskills](https://github.com/coreyhaines31/marketingskills) and [claude-marketing](https://github.com/thatrebeccarae/claude-marketing), rewritten for OpenMarketer; their licences and the file-by-file sources are in [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and [CREDITS.md](CREDITS.md). OpenMarketer gives general marketing guidance, not legal, tax or financial advice.
