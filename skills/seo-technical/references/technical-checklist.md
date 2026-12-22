<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-technical/SKILL.md; coreyhaines31/marketingskills (MIT), skills/seo-audit/references/technical-seo.md; thatrebeccarae/claude-marketing (MIT), skills/technical-seo-audit/SKILL.md. See CREDITS.md. -->
# Technical SEO checklist (9 categories)

Severity words: **critical** blocks indexing or breaks the site for search; **high** clearly hurts rankings; **medium** an optimisation; **low** nice to have.

## 1. Crawlability

- **robots.txt** exists at the root, is valid, doesn't block important pages or the CSS/JS needed to render them, and references the sitemap. `Disallow: /` on production is critical. A **5xx robots.txt** is read by compliant crawlers as "disallow everything": critical.
- **XML sitemap**: see [sitemaps.md](sitemaps.md).
- **noindex**: intentional (thank-you, cart, internal search) or accidental (key pages)?
- **Crawl depth**: important pages within 3 clicks of the home page.
- **Crawl traps**: infinite pagination, calendar URLs, faceted navigation, session IDs in URLs.
- **Crawl budget** matters only for large sites (> 10k pages, or many daily changes).
- **Googlebot fetch limits**: Googlebot fetches the first **2 MB of HTML** and the first **64 MB of a PDF** (uncompressed; 15 MB is the broader crawler default). Long-standing, not a 2026 change. Inline base64 images, huge inline CSS/JS or bloated menus can push content and JSON-LD past the cap. Keep key content and structured data in the first 2 MB.
- **Crawl rate** adjusts itself (Google backs off on 5xx and slow responses). There is **no manual crawl-rate setting** (removed from Search Console in January 2024).
- Google's crawling documentation moved to **developers.google.com/crawling** (2025-11-20); IP-range files moved to `/crawling/ipranges/` and `googlebot.json` was renamed `common-crawlers.json`.
- **AMP** has no ranking advantage. Since 2026-07-01 Google Search sends users straight to publisher-hosted AMP URLs: don't recommend AMP Cache, AMP Viewer or signed-exchange work.

### AI crawlers in robots.txt

| Crawler | Company | Purpose |
|---|---|---|
| GPTBot | OpenAI | model training (not ChatGPT Search) |
| OAI-SearchBot | OpenAI | ChatGPT Search citations |
| ChatGPT-User | OpenAI | user-triggered browsing |
| ClaudeBot | Anthropic | model training (not Claude search) |
| Claude-SearchBot | Anthropic | Claude search citations |
| PerplexityBot | Perplexity | Perplexity search index |
| Bytespider | ByteDance | model training |
| Google-Extended | Google | Gemini training and grounding; no effect on Search inclusion, ranking or AI Overviews (those use Googlebot) |
| Applebot-Extended | Apple | Apple Intelligence training opt-out (not Siri/Spotlight/Safari, which follow Applebot) |
| CCBot | Common Crawl | open dataset |

- Blocking a *training* crawler doesn't remove the site from that company's *search* answers; blocking a *search* crawler does. Judge citability only from the search crawler's rule.
- Google's user-triggered fetchers (Google-Agent, Google-GeminiNotebook, Google Messages) generally ignore robots.txt; use server-side controls. Google-Extended and Google-CloudVertexBot obey it.
- Don't promise traffic from allowing an AI crawler. The ai-search skill owns the full AI-visibility review.

## 2. Indexability

- **Canonical**: present, absolute URL, self-referencing on unique pages, HTTP → HTTPS, consistent www/non-www and trailing slash, no chains (A → B → C), never pointing to a redirect or 404, never combined with `noindex`.
- After a canonical fix, Google may keep the page in a duplicate cluster for **up to two weeks**; an unchanged canonical right after a fix isn't proof it failed.
- **Duplicates**: parameter URLs, www vs non-www, HTTP vs HTTPS, print versions, near-duplicates.
- **Soft 404s** (a "not found" page returning 200), **redirect chains and loops**.
- **Pagination**: crawlable `<a href>` links to each page; each page self-canonical (never canonical page 2+ to page 1). Google stopped using `rel=next/prev` in 2019. Load-more and infinite scroll need real paginated URLs behind them.
- **Index status**: `site:domain` gives a rough count only; the Search Console Pages report (or URL Inspection via google-data) is the truth. Compare indexed with expected; look for **index bloat** (thin tag, filter or search pages indexed).
- **hreflang**: if the site has several languages or countries, run seo-international.

## 3. Security

- HTTPS enforced with one 301 hop from HTTP; valid certificate, not near expiry; covers both `www` and the bare domain; no mixed content.
- Security headers: `Content-Security-Policy`, `Strict-Transport-Security`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`. These are security and trust matters, **not** confirmed ranking signals; HTTPS itself is a lightweight one. Don't over-weight them.
- **Back-button hijacking** (Google spam policy, malicious practices): pages that trap visitors with `history.pushState`/`replaceState`, including scripts from ad or third-party platforms. Added to Google's spam policies 2026-04-13; **enforcement live since 2026-06-15** (manual actions and automated demotions): **critical**. Test: from a referring page, open key landing pages (with typical campaign parameters), press Back at once and after normal use; it must return to the previous page with no forced history entries, redirects or interstitials. Test desktop and mobile with third-party tags active. Never generate paid ad clicks for this. Normal in-app route history is not hijacking.
- **Server stack CVE exposure**: read-only detection. See [stack-cve-exposure.md](stack-cve-exposure.md).

```bash
curl -sIL http://example.com | grep -iE '^(HTTP/|location:)'                       # redirect chain
curl -sI https://example.com | grep -iE 'strict-transport|content-security|x-frame|x-content-type|referrer-policy'
echo | openssl s_client -servername example.com -connect example.com:443 2>/dev/null | openssl x509 -noout -dates -subject -ext subjectAltName
```

Not scripted yet: run the commands above.

## 4. URL structure

- Readable, lowercase, hyphenated; no content behind query parameters; logical folders.
- Redirects: 301 for permanent moves; max 1 hop.
- Flag URLs over 100 characters; consistent trailing slash.
- Non-Latin URLs (Devanagari, Arabic, Cyrillic…) are valid; check they are percent-encoded consistently in links, canonicals and sitemaps.

## 5. Mobile and page experience

- Viewport meta tag; responsive layout; no horizontal scroll.
- Touch targets: WCAG 2.2 AA needs at least 24×24 CSS px; 48×48 px with spacing is the comfortable guideline (not a Google rule). A 16 px base font is common practice, not a Google rule.
- **Mobile-first indexing**: Googlebot Smartphone is the main crawler (rollout completed 2024). A mobile version isn't strictly required, but the real risk is **content parity loss**: same main content, robots meta, titles and descriptions, structured data and crawlable resources on mobile as on desktop. Don't hide main content behind interactions on mobile.
- **Intrusive interstitials and ad density**: flag full-page interstitials, consent-redirect pages, persistent blocking dialogs, heavy ad density. Small banners and standard legal/consent dialogs are fine.
- Keep key content visible on load (not only in tabs or accordions); don't hijack scrolling; preserve `#` fragments.
- **Page experience is guidance, not one ranking system.** Only Core Web Vitals feed ranking directly, and relevance can still win. The standalone Page Experience report was removed from Search Console.

## 6. Core Web Vitals

LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1, at the 75th percentile of real users. INP replaced FID on 2024-03-12; never mention FID. Thresholds, LCP sub-parts, causes and tools: [cwv-thresholds.md](cwv-thresholds.md).

| Extra benchmark | Good | Needs work | Poor |
|---|---|---|---|
| TTFB | < 800 ms | 800 ms–1.8 s | > 1.8 s |
| Page weight | < 1.5 MB | 1.5–3 MB | > 3 MB |
| Requests | < 50 | 50–100 | > 100 |
| Crawl depth | ≤ 3 clicks | 4–5 | > 5 |

Performance checklist: images WebP/AVIF with `srcset` and lazy loading below the fold; critical CSS inlined, the rest deferred; JavaScript deferred or async, split; fonts preloaded with `font-display`; HTTP/2 or HTTP/3, Brotli or gzip, a CDN; sensible `cache-control`.

## 7. Structured data

Detect JSON-LD (preferred), Microdata and RDFa; validate against Google's supported types. The schema-markup skill does the full review and generation.

## 8. JavaScript rendering

- Compare the **raw HTML** (`curl -s URL`) with the **rendered DOM** (a headless browser, if available). Report any difference in title, canonical, meta robots, H1, main text or JSON-LD.
- Single-page apps (React, Vue, Angular) that render content only in the browser risk indexing problems. Recommended: **SSR** for public SEO pages, **SSG** for static content and blogs, **CSR** only behind login.
- **Dynamic rendering** (a separate version for bots) is technical debt: Google calls it "a workaround and not a recommended solution".
- Google's JavaScript SEO documentation (December 2025):
  1. If the canonical in the raw HTML differs from the one JavaScript injects, Google may use **either**. Make them identical.
  2. A `noindex` in the raw HTML may be honoured even if JavaScript removes it. Serve correct robots directives in the first response.
  3. Google doesn't render JavaScript on pages that return non-200 status codes.
  4. Structured data injected by JavaScript may be processed later; put time-sensitive markup (Product, Offer) in the server HTML.
- Primary content missing from the raw HTML is also invisible to AI agents that don't run JavaScript (see ai-search).

Not scripted: comparing raw and rendered HTML needs a headless browser. Without one, report the JavaScript check as not measured.

## 9. IndexNow

Supported by Bing, Yandex, Naver and others, **not Google**. Recommend it for faster indexing on those engines, especially where Bing, Yandex or Naver matter in the client's region (region.md).

## Anti-bot blocks

If pages suddenly return 403/503 or a challenge page after earlier 200s: stop all parallel requests to the host, wait a few minutes, make one slow re-request. Never bypass a block (no user-agent switching, proxies or cookie replay). Report a site defect only if it reproduces; otherwise say "crawler was blocked by site protection; results partial". Discard any on-page measurement taken from a non-200 or challenge response.
