# Script backlog

Upstream scripts considered in Phase 6 but not built yet. Each needs a standard-library rewrite that follows [scripts.md](scripts.md), offline tests, and a note in the skill. Why they wait: most need a headless browser, a paid API, a vendor account, or a large asset set.

## analytics-tracking
- claude-marketing/skills/google-tag-manager (container JSON export parser for the audit)
- marketingskills/skills/conversion-tracking/assets/snippets/, assets/gtm-recipes/ and scripts/build_recipe.py
- marketingskills/skills/conversion-tracking/references/server-side.md (vendor comparison, needs a neutral rewrite)
- marketingskills/skills/conversion-tracking/scripts/build_recipe.py (GTM import file builder), assets/snippets/* and assets/gtm-recipes/*
- marketingskills/skills/conversion-tracking/scripts/build_recipe.py, assets/snippets/*, assets/gtm-recipes/*

## backlinks
- claude-seo/scripts/validate_backlink_report.py

## competitors
- marketingskills/skills/reverse-engineer-marketing/scripts/teardown.mjs

## cro
- marketingskills/skills/cro/scripts/screen-counts.mjs

## ecommerce-seo
- claude-seo/scripts/dataforseo_merchant.py
- claude-seo/scripts/product_matrix.py
- claude-seo/scripts/ucp_check.py

## klaviyo
- claude-marketing/skills/klaviyo-analyst/scripts/analyze.py
- claude-marketing/skills/klaviyo-analyst/scripts/klaviyo_client.py
- claude-marketing/skills/klaviyo-developer/scripts/dev_tools.py
- claude-marketing/skills/klaviyo-developer/scripts/klaviyo_client.py

## local-seo
- claude-seo/scripts/dataforseo_costs.py and the seo-maps geo-grid workflow

## prospecting
- marketingskills/tools/clis/github-prospects.js

## seo-audit
- claude-seo/scripts/google_report.py
- claude-seo/scripts/validate_audit_data.py

## seo-technical
- claude-seo/scripts/parse_html.py (--probe-images)

## video-content
- claude-marketing/skills/remotion-video/REFERENCE.md (Remotion composition templates)
- marketingskills/skills/video/references/product-demo-recording.md (Playwright demo recorder, scripts at an upstream commit)

## Also deferred
- JavaScript rendering checks (claude-seo render_page.py, agent_ux_check.py, lighthouse_agentic.py): need a headless browser; skills say "not measured" instead.
- Common Crawl link graph and Bing Webmaster API (claude-seo commoncrawl_graph.py, bing_webmaster.py): large downloads or an account; backlinks keeps the manual steps.
- Marketplace autocomplete (Mercado Libre, Amazon, Flipkart) in keyword-research's autocomplete.py: the skill tells the agent to check the marketplace customers shop on, but the script covers only Google, YouTube and Bing, so headless runs skipped it (Phase 7 eval keyword-research#3). The endpoints are unofficial; add them with the same "may break" note as Google's.
