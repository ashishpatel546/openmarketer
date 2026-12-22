<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-geo/SKILL.md (AI Crawler Detection), and coreyhaines31/marketingskills (MIT), skills/ai-seo/SKILL.md (AI Bot Access Check). See CREDITS.md. -->
# AI crawlers: which bot governs which claim

Check `robots.txt` (and the CDN or firewall) for each token separately. Training, search and user-triggered fetching are different controls. More on groups, Content-Signal and firewalls: [access-policy.md](access-policy.md).

| Crawler | Owner | Purpose | Obeys robots.txt? |
|---|---|---|---|
| GPTBot | OpenAI | Model training only (not ChatGPT Search) | yes |
| OAI-SearchBot | OpenAI | ChatGPT Search citability | yes |
| ChatGPT-User | OpenAI | Browsing for a user | "may not apply" per OpenAI |
| ClaudeBot | Anthropic | Model training only | yes |
| Claude-SearchBot | Anthropic | Claude search-result citability | yes |
| Claude-User | Anthropic | Fetches for a user | yes |
| PerplexityBot | Perplexity | Perplexity search index | yes |
| Perplexity-User | Perplexity | Fetches for a user | generally ignores |
| meta-webindexer | Meta | Meta AI search and citations | yes |
| meta-externalagent | Meta | Model training | yes |
| meta-externalfetcher | Meta | Fetches for a user | may bypass |
| CCBot | Common Crawl | Training data | yes |
| Bytespider | ByteDance | TikTok/Douyin AI | unverified (no official doc; third parties report non-compliance) |
| Amazonbot | Amazon | Crawling that may be used for training | yes |
| Amzn-SearchBot | Amazon | Search (Alexa, Rufus), not training | yes |
| Amzn-User | Amazon | Fetches for a user | may bypass |
| DuckAssistBot | DuckDuckGo | DuckAssist answers, not training | yes |
| MistralAI-User | Mistral | Fetches for a user (Le Chat) | see Mistral's docs |
| Google-Extended | Google | Training of future Google foundation models and grounding in Google products other than Search. **Not** Search inclusion, ranking, AI Overviews or AI Mode (those follow the Search Console "Search generative AI" control) | yes (a control token, not a crawler) |
| Google-CloudVertexBot | Google | Builds Vertex AI agents at the site owner's request; no effect on Search | yes |
| Google-Agent, Google-GeminiNotebook, GoogleMessages | Google | User-triggered fetches (Google-NotebookLM is the retired name) | generally no |
| Applebot | Apple | Siri, Spotlight and Safari search; its data may also be used for training | yes |
| Applebot-Extended | Apple | Apple Intelligence training opt-out only; not Siri, Spotlight or Safari search | yes (a control token, not a crawler) |

Google says it will support a shared `User-agent: __usage_ai-training` signal from early 2027; check its status before recommending it. Last checked against vendor docs: 2026-12-22 (the ai-search skill's `scripts/ai_crawlers.py` keeps the same table with each doc URL).

Anthropic's crawler article documents only ClaudeBot, Claude-User and Claude-SearchBot. Don't recommend rules for `anthropic-ai`; some older guides still list it.

## Check the right bot for the claim

| Claim | Bot to check | Does NOT support the claim |
|---|---|---|
| Citable in ChatGPT Search | OAI-SearchBot | GPTBot |
| Available for OpenAI training | GPTBot | OAI-SearchBot |
| Eligible for Google Search and AI Overviews / AI Mode | Googlebot (plus the Search Console "Search generative AI" setting) | Google-Extended |
| Used for Google model training and grounding outside Search | Google-Extended | Googlebot |
| Citable in Claude's search | Claude-SearchBot | ClaudeBot |
| Available for Anthropic training | ClaudeBot | Claude-SearchBot |
| Discoverable in Siri, Spotlight, Safari | Applebot | Applebot-Extended |

Never write "AI crawlers are blocked" as one line. Report each token and the capability it governs.

## Default recommendation

Allow search-discovery bots (OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot, Googlebot, meta-webindexer) if the goal is AI visibility. Allowing or blocking training bots (GPTBot, ClaudeBot, CCBot, Google-Extended, Applebot-Extended, meta-externalagent) is a licensing decision for the owner; it is not a search-visibility lever. Ask before recommending either way.

Prefer one `User-agent: *` group that allows agents, and add named groups only for deliberate exceptions: a named group replaces the `*` rules for that bot (RFC 9309), so an allowlist of named bots silently shuts out ones you didn't list.

```text
User-agent: *
Allow: /

# Example exception: owner chose to opt out of model training
User-agent: GPTBot
User-agent: ClaudeBot
User-agent: Google-Extended
Disallow: /

Sitemap: https://example.com/sitemap.xml
```

User-triggered fetchers may ignore robots.txt; protect private paths (checkout, account) with authentication. Leave `facebookexternalhit` allowed, or shared links lose their preview. A robots.txt 4xx means allow-all; a 5xx means disallow-all; a 429 means "not tested".

Vendor docs to re-check before quoting: OpenAI (developers.openai.com/api/docs/bots), Anthropic (support article on Anthropic's crawlers), Perplexity (docs.perplexity.ai), Meta (developers.facebook.com/docs/sharing/webmasters/web-crawlers), Google (developers.google.com/crawling, and developers.google.com/crawling/docs/google-extended), Amazon (developer.amazon.com/amazonbot), Apple (support.apple.com/en-us/119829), DuckDuckGo (DuckAssistBot help page), Mistral (docs.mistral.ai/robots).
