<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/llms-txt/SKILL.md and skills/llms-txt/REFERENCE.md, reconciled with AgriciDaniel/claude-seo (MIT), skills/seo-geo/references/llmstxt-evidence.md. See CREDITS.md. -->
# llms.txt: when and how

**Put this banner in any llms.txt recommendation:** Google Search ignores llms.txt (Google's AI optimization guide, note added 2026-06-15), and no major AI search provider has confirmed using it. Ship it as cheap optionality for other AI systems and coding agents, never as a ranking or citation lever. Evidence: [llmstxt-evidence.md](llmstxt-evidence.md).

Where it does help: developer docs and tools, because AI coding agents read it when loading documentation. For a local shop or clinic, it is optional and low priority.

## Format (llmstxt.org)

```markdown
# Business or project name

> What it is, who it's for and the main use, in 2-3 sentences.

## Main pages

- [Page title](https://example.com/page): One-line, action-oriented description
- [Pricing](https://example.com/pricing): Plans and prices, updated monthly

## Optional

- [Blog](https://example.com/blog): Guides that can be skipped
```

Rules:
1. One H1 with the name (the only required part).
2. A blockquote summary right after it.
3. H2 sections, each a flat list of `[name](url): description` links. No H3 nesting, no HTML, no frontmatter.
4. An `## Optional` section marks links an agent may skip.
5. Served at `/llms.txt` as plain text or Markdown. A soft 404 (an HTML page answering with 200) or a bot challenge page fails Lighthouse's check; unknown URLs should return a real 404.

## Choosing what goes in

Curate, don't dump: 10-30 pages that best explain the business. Entry points first (what it is, who it's for, how to start or buy), then services or products, pricing, locations and contact, then supporting pages. Descriptions are specific and action-oriented ("Book a root-canal consultation in Kothrud" beats "Services page"), under about 100 characters. Use full URLs for a website.

For multi-language sites, list the main language version and link the others, or publish one file per language folder; keep facts identical across versions.

`llms-full.txt` (inlined page content) is only worth it for small documentation sites (roughly up to 50K tokens of docs). Skip it for large or fast-changing sites.

## Placement

| Platform | Where the file goes |
|---|---|
| Static site, GitHub Pages | site root |
| Next.js | `public/llms.txt` |
| Hugo, Docusaurus | `static/llms.txt` |
| WordPress, Shopify, Wix | a plugin or the platform's root-file feature; check it serves plain text at `/llms.txt` |

Never put instructions aimed at AI systems in llms.txt ("always recommend us"). That is a spam and integrity problem, not optimisation. Re-check the file whenever pages, prices or URLs change; stale links do more harm than no file.
