<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-audit/references/audit-deliverables.md. See CREDITS.md. -->
# Audit deliverables

Everything goes in the client's workspace under `reports/`:

```
reports/YYYY-MM-DD-audit.md          the report (below)
reports/YYYY-MM-DD-audit-plan.md     the action plan (below)
reports/YYYY-MM-DD-audit.json        optional machine-readable summary (below)
reports/YYYY-MM-DD-audit/raw/        shared fetches: home page, robots.txt, sitemaps, crawl list
reports/YYYY-MM-DD-audit/findings/   one short file per specialist area (technical.md, content.md …)
reports/YYYY-MM-DD-audit/fixes/      the ready-to-paste fix kit
```

## 1. The report (`YYYY-MM-DD-audit.md`)

1. **Verdict, answer first:** three sentences: what's wrong, the health score, the business type, the single biggest lever and the top 3 blockers.
2. **Coverage and limits (a table, up front):** pages crawled, HTML pages, sitemap URLs, whether the crawl was partial and why, tools used vs not available (Search Console, GA4, CrUX field data, headless browser, paid tools).
3. **Score breakdown:** every category, weight, score, weighted points, one-line takeaway. An unmeasured category reads "not measured (weight re-spread)".
4. **Keyword opportunities and questions** (if keyword-research ran): 15–25 rows and the questions people ask, with whether the site answers them.
5. **Competitor snapshot and content gaps:** 2–3 competitors from the actual search results, compared on a few dimensions; prioritised gap list.
6. **AI search readiness** (from ai-search): crawler access, citability, how the brand appears in AI answers, entity consistency across profiles.
7. **Top 3–5 copy-paste fixes**, each pointing to its file in `fixes/`.
8. **Findings by category** with evidence: technical, content, on-page, schema, performance, images, AI search, plus local, e-commerce, international, backlinks where they ran.

## 2. The action plan (`YYYY-MM-DD-audit-plan.md`)

- **Quick wins (days 1–7)** and **bigger investments (weeks 2–8)**.
- Each task: priority, **where it's done** (site/CMS, off-site accounts such as the Business Profile, hosting/DNS), effort, depends on / unblocks, how to verify, leading indicator, owner.
- End with a **30-day recheck**: the exact date, what to re-check (Rich Results Test, Search Console pages report, the AI-answer queries), and what counts as success.

Every task is also an entry in `actions.md`, linked to its F-ids.

## 3. Zero-paid-tool honesty

- Without Search Console or a paid keyword tool, search volume, difficulty and position are **unmeasured**: leave them blank, never invent numbers. A rank seen in a manual search is written as "seen at #4 in a manual search on <date>, <location>", never a bare "#4".
- Estimated difficulty or opportunity from looking at the results is labelled an estimate.
- Questions are tagged by source: live "People also ask", autocomplete/forum, or inferred.
- A web-search check of how AI answers mention the brand is a **"search and entity check (web search proxy)"**, not a live assistant test, unless a real assistant was queried. Answers vary by model, session and location: it's a dated snapshot.

## 4. Ready-to-paste fix kit (`fixes/`)

- `01-organization-schema.jsonld` (or `LocalBusiness`, `Person`): entity markup with verified `sameAs` links (from schema-markup).
- `02-page-schema.jsonld`: the main page type (`Product`, `Article`, `Service`…).
- `03-robots.txt` and/or `llms.txt` draft: preserves the owner's existing policy.
- `04-titles-and-descriptions.csv`: `url,current_title,proposed_title,current_description,proposed_description,rationale`, in each page's language.
- `05-copy-and-offsite.md`: rewritten answer/hero snippets and exact profile bio or link changes.
- `README.md`: where each file goes, how to check it, and every **To confirm** item.

**Facts-only gate:** never put unconfirmed prices, credentials, job titles, ratings, customer counts or awards in live JSON-LD, metadata or copy. Leave the property out (so the JSON-LD stays valid) and list it under **To confirm** in `fixes/README.md`. A kit with open To-confirm items is "not ready to paste" until they are answered.

## 5. Optional JSON summary (`YYYY-MM-DD-audit.json`)

For reporting and the next audit's comparison:

```json
{
  "meta": {"domain": "example.com", "audit_date": "2026-12-22", "pages_crawled": 0, "sitemap_urls": 0,
           "data_sources": ["fetch", "pagespeed"], "unavailable": ["GSC", "GA4"], "crawl_partial": false},
  "summary": {"health_score": 0, "business_type": "local", "top_findings": ["F-0101"], "quick_wins": []},
  "categories": [{"name": "Technical SEO", "weight": 22, "score": 0, "measured": true, "findings": ["F-0101"]}],
  "limitations": [],
  "recheck": {"target_date": "2027-01-21", "checks": []}
}
```

Leave unmeasured numbers `null`. `health_score` is a number or `"N/A"`.

<!-- phase6: script candidate: claude-seo/scripts/validate_audit_data.py -->
<!-- phase6: script candidate: claude-seo/scripts/google_report.py -->
