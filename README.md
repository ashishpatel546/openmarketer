# OpenMarketer

**An AI marketing and SEO team for any business, running inside the coding agent you already pay for.**

OpenMarketer is a set of skills and pipelines for Claude Code, Codex, Cursor, Gemini CLI and other agents that support the Agent Skills format. Your agent does the thinking on your existing subscription. OpenMarketer gives it the playbooks, the tools and a shared memory of your business.

> **Status: early development (v0.1).** The foundation is in place; the skills and pipelines are being built. See the [plan](docs/gap-analysis.md).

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

## Contributing

Read [AGENTS.md](AGENTS.md) and [docs/authoring.md](docs/authoring.md). Run `python3 scripts/build.py` before committing (requires `pip install pyyaml`).

## Licence

MIT. Third-party material keeps its own licence: see [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES) and [CREDITS.md](CREDITS.md).
