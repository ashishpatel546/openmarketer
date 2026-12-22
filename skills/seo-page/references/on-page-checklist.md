<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-page/SKILL.md; coreyhaines31/marketingskills (MIT), skills/seo-audit/references/on-page-and-content.md. See CREDITS.md. -->
# One-page checklist

Run every mechanical check and record the measured value (length, count, the exact tag). A check you could not run is **not checked**, never passed.

## Mechanical checks

| Area | Check | Default severity |
|---|---|---|
| Title | missing; may be truncated (> ~60 chars); too short (< 30); duplicated tag | missing: high; length: low–medium |
| Meta description | missing; may be truncated (> ~160); duplicated tag; opens by repeating the title | medium |
| Headings | no H1; several H1s; skipped levels (H1 → H3) in the **main content** (ignore nav, aside, footer) | missing H1: medium; others: low |
| Canonical | missing; points elsewhere; `og:url` differs from canonical | elsewhere (unintended): high |
| Robots | `noindex` (meta or `X-Robots-Tag` header); `nofollow`; meta refresh redirect | unintended noindex: critical |
| hreflang | present but no self-reference | medium (see seo-international) |
| Document | doctype, charset (and header/meta mismatch), `<html lang>`, viewport, frames, deprecated tags, placeholder text (`lorem`, `TODO`, `[Name]`) | lang/viewport missing: medium |
| Images | content images missing alt; control images unnamed; decorative images without `alt=""`; no dimensions; **first/hero image lazy-loaded** | hero lazy-loaded: high |
| Links | links without text; generic anchors ("click here", "read more"); links to `http://`; mixed content | low–medium |
| URL | > 100 chars; parameters; uppercase; underscores; double slashes | low |
| Size | HTML > 2 MB (Googlebot reads only the first 2 MB); very deep or wide DOM | HTML > 2 MB: high |
| Social | Open Graph (`og:title`, `og:description`, `og:image`, `og:url`), Twitter card | low |
| Schema | invalid JSON-LD | high (full review: schema-markup) |
| Content | title topic not reflected in the body; description not reflected; thin content | medium |

An `X-Robots-Tag` aimed at a crawler other than Googlebot isn't a Google finding; mention it only if the user cares about that crawler.

### Script: `scripts/page_check.py`

From this skill's folder, run `python3 scripts/page_check.py <url>` (add `--user-agent googlebot-smartphone` to see what Google's mobile crawler gets, `--out reports/…/page.json` to keep it). It fetches the raw HTML once and returns JSON: `fetch` (status, redirect chain, timing, `X-Robots-Tag`), `page` (measured values: title and description lengths, H1s, canonical, hreflang, image and link counts, schema types, word count, Open Graph) and `checks` (`id`, `severity`, `message`, `fix`) with `counts` per severity; severities are defaults based on the table above. It covers the table except DOM size, frames, deprecated tags and whether the title topic is reflected in the body; do those by eye. Then apply the judgement below: the script's severity is a default, not a verdict. It does not run JavaScript.

If Python or the network isn't available, do the checks by hand from `curl -s -D page.headers -o page.html -L <url>` and the table above.

## Judgement: does it matter here?

- A `noindex` on a thank-you page is intended; `thin-content` on a contact page is fine; several H1s rarely matter on their own.
- Length limits are **display heuristics**. Google publishes no title or description limit: say "may be cut off in results", never "too long for Google".
- Compare word count with the page-type minimum in [quality-gates.md](quality-gates.md), not one floor for all pages. Word counts don't work for Chinese, Japanese or Thai text: mark them not checked.
- Raise or lower the default severity when the page's purpose justifies it, and say why.

## On-page SEO

- **Title**: unique, primary query near the start, a reason to click, aligned with the H1, a pattern that fits the page type ([title-tags.md](title-tags.md)), in the page's language.
- **Meta description**: unique, written for this page (not a template CTA), includes the topic naturally, states the value. Google often writes its own; a good one still helps.
- **H1**: exactly one, matches the page's intent.
- **H2–H6**: logical, descriptive ("Prices for root canal treatment", not "Section 2"), not used just for styling.
- **URL**: short, descriptive, hyphenated, no parameters.
- **Internal links**: enough, relevant, descriptive anchors; the page gets links from related pages (an orphan page is a problem). Targets by page type are in [quality-gates.md](quality-gates.md).
- **External links**: to authoritative sources where they help the reader.
- **Keyword use**: natural use of the topic, entities and variations. There is no target density (Google publishes none); flag unnatural repetition as stuffing.
- **Cannibalisation**: another page on the same site targets the same query? Pick one owner.

## Content basics (the full E-E-A-T review is the content-quality skill)

- Answers the searcher's question early (first 100 words), then expands.
- Depth fits the page type; covers the follow-up questions.
- Author or business identity visible; credentials where the topic needs them; first-hand experience shown (own photos, examples, data).
- Dates: visible publish date on articles; an "updated" date only for substantive edits. Change `dateModified` only when the content really changed, keep the original `datePublished`, and keep visible and structured dates consistent. A year swap, typo fix or redeploy alone is not an update.
- Readability suited to the audience and language.

## Images (detail: seo-technical, images reference)

Alt text describes the image in the page's language; file size (warning > 200 KB, critical > 500 KB); format judged by what is served, not the extension; width/height set; native `loading="lazy"` only below the fold. Don't flag "not lazy-loaded" when a JavaScript lazy-loader (`data-src`, lazysizes, Perfmatters, EWWW) is in use.

## Schema (detail: schema-markup)

Detect types, check required properties, list missing opportunities. Never recommend HowTo (deprecated) or FAQPage for rich results (FAQ rich results were retired for all sites on 2026-05-07); an existing FAQPage need not be removed; use QAPage for genuine user Q&A.

## Core Web Vitals hints (not measurable from HTML alone)

Flag likely LCP issues (huge hero image, render-blocking CSS/JS), INP issues (heavy JavaScript, no `async`/`defer`), CLS issues (images without dimensions, injected banners). For measured values use PageSpeed Insights (seo-technical, google-data).
