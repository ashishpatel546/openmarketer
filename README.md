# OpenMarketer

**An AI marketing and SEO team for any business, running inside the coding agent you already pay for.**

OpenMarketer is a set of skills and pipelines for Claude Code, Codex, Cursor, Gemini CLI and other agents that support the Agent Skills format. Your agent does the thinking on your existing subscription. OpenMarketer gives it the playbooks, the tools and a shared memory of your business.

> **Status: early development (v0.1).** 56 core skills (including an India region playbook, multilingual content, post batches, short-video scripts and WhatsApp Business), an optional 6-skill sales pack, 4 pipelines and 18 free data scripts are in place, with offline tests, a routing eval and headless skill evals ([testing](docs/testing.md)). Launch is next. See the [plan](docs/gap-analysis.md).

## Why another marketing pack?

Excellent open-source skill packs already exist, and OpenMarketer builds on them (see [CREDITS](CREDITS.md)). It adds what they don't have:

- **One shared memory.** Describe your business once. Every skill reads and updates the same workspace: profile, brand, keywords, findings, to-dos and history.
- **Pipelines, not just tips.** For example, launch → audit → fixes → content → social posts → monthly report, with your approval at each step. Runs can be resumed later.
- **Any region, any language.** Onboarding asks where your customers are and what languages they search in. India ships first, and playbooks for other regions are built on request.
- **For owners, not only marketers.** Plain language and "do these 5 things this week" for shops, clinics, coaching centres and local services, as well as SaaS and e-commerce.
- **Free first.** Everything works without paid tools. Paid data sources are optional add-ons.
- **Agency mode.** Many clients in one workspace, with reports you can share.

## Install

**Claude Code**
```
/plugin marketplace add ashishpatel546/openmarketer
/plugin install openmarketer@openmarketer
```
Optional sales pack: `/plugin install openmarketer-sales@openmarketer`

**Codex**
```
codex plugin marketplace add ashishpatel546/openmarketer
```

**Any agent (Cursor, Gemini CLI, Windsurf, …)** via [npx skills](https://github.com/vercel-labs/skills):
```
npx skills add ashishpatel546/openmarketer
```

## Use

```
/om start                 set up your business (asks a few questions)
/om                       status and the next best step
/om run <pipeline>        run a multi-step pipeline
/om resume                continue where you stopped
/om client new            add a client (agencies)
```
`/openmarketer` works as the full-name alias of `/om`.

### Pipelines

| Pipeline | What you get |
|---|---|
| `/om run content-engine <topic>` | Keyword research, brief, article, edit and quality check, schema, social posts, optional video script and newsletter text |
| `/om run launch` | Launch offer, dated plan, launch page copy, tracking and tagged links, emails, posts, optional press pitch |
| `/om run local-business` | Maps listing fixes, local keywords, contact-page fixes, LocalBusiness schema, review and reminder messages, call and WhatsApp tracking |
| `/om run monthly-loop` | Search Console and GA4 data, what changed or broke, content and ads checks, a plain monthly report, next month's actions |

Each pipeline stops for your approval at the key steps and saves its progress, so you can stop and `/om resume` later, even in a new session.

## Free data scripts

Some skills ship small Python scripts (standard library only, Python 3.9+, nothing to install) that your agent runs for real data: a site crawl, one-page SEO checks, sitemap and drift checks, PageSpeed and CrUX, Search Console and GA4, Google autocomplete, keyword clustering by search-result overlap, AI-crawler access, content stats, backlink checks, wasted ad spend, UTM links, WhatsApp links, social calendar files and PDF reports. Google APIs use your own free key or login; nothing secret is stored. Every skill still works by hand when a script can't run.

## Contributing

Read [AGENTS.md](AGENTS.md) and [docs/authoring.md](docs/authoring.md). Run `python3 scripts/build.py` and `python3 -m pytest -q tests` before committing (requires `pip install pyyaml pytest`). Script rules: [docs/scripts.md](docs/scripts.md). Routing and skill evals: [docs/testing.md](docs/testing.md).

## Licence

MIT. Third-party material keeps its own licence: see [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and [CREDITS.md](CREDITS.md).
