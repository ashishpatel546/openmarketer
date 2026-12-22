<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-sitemap/SKILL.md; coreyhaines31/marketingskills (MIT), skills/seo-audit/references/technical-seo.md. See CREDITS.md. -->
# XML sitemaps: analyse and generate

## Find every sitemap before calling one missing

1. Read every `Sitemap:` line in `/robots.txt` (any host; a cross-host sitemap is allowed but note it).
2. Also probe the common paths, even when robots.txt declares one (the declared one may be stale): `/sitemap.xml`, `/sitemap_index.xml`, `/sitemap-index.xml`, `/wp-sitemap.xml`.
3. A `Sitemap:` line alone is not proof the sitemap works. Fetch it. Report a declared sitemap that fails (404, HTML instead of XML, invalid XML) as its own finding, separate from any fallback that works.
4. `.xml.gz` files are gzip: inflate (`curl -s URL | gunzip`) and judge the content.
5. A **sitemap index** lists child sitemaps. Follow it one level down and count every entry. An index that lists another index is not allowed (and is not followed); report it.

Report "no sitemap" only when the declared and common candidates all failed.

```bash
curl -s https://example.com/robots.txt | grep -i '^sitemap:'
curl -s -o /dev/null -w '%{http_code} %{content_type}\n' https://example.com/sitemap.xml
curl -s https://example.com/sitemap.xml | grep -c '<loc>'          # URL count (rough)
```

**Script:** from the seo-technical folder, `python3 scripts/sitemap_check.py <site URL> --sample 20` does the discovery above and every check in the next table, inflates `.gz`, follows an index one level, and fetches a spread sample of listed URLs (status, redirects, noindex, canonical mismatch, robots.txt blocks). It prints JSON (`sitemaps`, `totals`, `lastmod`, `issues` with severity, `sample`); `--out urls.csv` also saves every listed URL. Pass a sitemap URL instead of the site to check one file. Report its `issues`, then do the judgement checks below. Without Python or network access, use the curl commands above.

## Checks per sitemap file

| Check | How |
|---|---|
| Valid XML, reachable (200) | fetch; parse; note the content type |
| **≤ 50,000 URLs and ≤ 50 MB uncompressed** per file | count `<loc>`; measure size after gunzip |
| Index structure | children reachable; no index inside an index |
| `<lastmod>` present and valid W3C Datetime | count `<lastmod>` against `<loc>` |
| `<lastmod>` suspiciously uniform | most URLs share one date → generated at build time, not real |
| URLs on another host than the sitemap | list examples |
| Duplicate or malformed URLs | repeats within a file and across files |
| Tokens or session IDs in listed URLs | report them; don't request them |
| Referenced in robots.txt | yes/no |

## Checks you make by judgement

- **Sample status codes.** Request a sample of listed URLs: at least one per page template (home, category, product, post, location…) and report how many you checked. Record each status, the final URL of redirects, and the failing URL for 4xx/5xx. A 200 home page with 404 sub-pages usually means a broken rewrite or permalink setting.
- **`<lastmod>` accuracy.** It must reflect the last *significant* change (main content, structured data, links), not a copyright or boilerplate edit. Google only honours `<lastmod>` when it is consistently and verifiably accurate, so warn when dates are newer than the page's real content.
- `<priority>` and `<changefreq>` are ignored by Google (info only).
- Compare crawled pages with sitemap URLs: important pages missing from the sitemap, and sitemap URLs no internal link reaches (orphans).
- Submitted in Search Console (ask, or check with the google-data skill).

### Quality signals
- A sitemap index once over 50k URLs; split by content type (pages, posts, products, images, videos), not by language.
- Only canonical, indexable, 200, HTTPS URLs: no noindexed, redirected or non-canonical URLs.

### Common issues

| Issue | Severity | Fix |
|---|---|---|
| > 50k URLs in one file | critical | split with a sitemap index |
| > 50 MB uncompressed in one file | critical | split with a sitemap index |
| Non-200 URLs listed | high | remove or fix them |
| Noindexed URLs listed | high | remove them |
| Redirected URLs listed | medium | list the final URLs |
| All `<lastmod>` identical | low | use real modification dates |
| `<priority>` / `<changefreq>` used | low (info) | can be removed; ignored by Google |

## Extension sitemaps (image, video, news)

- **Image** (`http://www.google.com/schemas/sitemap-image/1.1`): only `<image:image>` and `<image:loc>` remain valid (max 1,000 `<image:image>` per `<url>`). `<image:caption>`, `<image:geo_location>`, `<image:title>` and `<image:license>` were deprecated (2022): info-level, removable.
- **Video**: `<video:video>` needs `<video:thumbnail_loc>`, `<video:title>`, `<video:description>`, plus `<video:content_loc>` or `<video:player_loc>`; mRSS is also supported. Flag deprecated tags (`<video:category>`, `<video:gallery_loc>`, `<video:price>`, `<video:tvshow>`, player autoplay/allow_embed) as info-level; re-check Google's docs before quoting a removal date.
- **News**: max 1,000 `<news:news>` per file (the 50,000-URL and 50 MB limits still apply). Include only articles from the **last 2 days**; required `<news:publication>`, `<news:name>`, `<news:language>`, `<news:publication_date>`, `<news:title>`. `<news:language>` must be the article's real language (`hi`, `es`, `pt`…).

## Generating a new sitemap

1. Get the page list from the site plan (the site-architecture skill) or a crawl. Ask for the business type if unknown.
2. Apply the quality gates for location pages: **warning at 30+** location pages (require 60%+ unique content each), **hard stop at 50+** (require the user's justification: a real presence in each place). The programmatic-seo skill covers pages at scale.
3. Write valid XML; split at whichever comes first, 50,000 URLs or 50 MB, with an index.
4. Use real `<lastmod>` dates, or leave them out.
5. Reference it in robots.txt and submit it in Search Console (and Bing Webmaster Tools).

### Safe at scale
Integration pages with real set-up docs; template or tool pages with a real download or function; glossary pages (200+ word definitions); product pages with unique specs; user profile pages.

### Penalty risk at scale
Location pages with only the city name swapped; "best [tool] for [industry]" with no industry-specific value; "[competitor] alternative" without real comparison data; AI-generated pages with no human review or unique value.

### Formats

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.com/page</loc>
    <lastmod>2026-02-07</lastmod>
  </url>
</urlset>
```

```xml
<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap><loc>https://example.com/sitemap-pages.xml</loc><lastmod>2026-02-07</lastmod></sitemap>
  <sitemap><loc>https://example.com/sitemap-posts.xml</loc><lastmod>2026-02-07</lastmod></sitemap>
</sitemapindex>
```

For multi-language sitemaps with `<xhtml:link>` alternates, use the seo-international skill.
