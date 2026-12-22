<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/pro-report-builder/SKILL.md and REFERENCE.md, skills/html-report-builder/SKILL.md and REFERENCE.md, and skills/data-viz-deck/SKILL.md and REFERENCE.md. See CREDITS.md. -->
# Report Design System

A professional default for client-ready HTML reports. Every colour, font and spacing value is a CSS custom property in `:root`, so a brand (or an agency's white label) changes a handful of values and nothing else. Reports must be **self-contained**: no external CDNs, web fonts, scripts or images by URL. Logos are inlined as SVG or a base64 data URI.

## Brand tokens

Defaults (override from `brand.md`, see "White label" below):

```css
:root {
  /* Accent: the brand colour */
  --accent: #3D7A5C;
  --accent-dim: rgba(61, 122, 92, 0.08);
  --accent-dark: #2E6B4A;
  --accent-light: #6AB88A;

  /* Severity: performance meaning only */
  --good: #2e8b57;
  --warn: #D97706;
  --bad: #c0392b;

  /* Content pages: warm cream, not white */
  --bg-page: #FAF7F2;
  --bg-surface: #F2EDE6;
  --bg-elevated: #EBE5DD;
  --text-primary: #0f0e0e;
  --text-body: #57606a;
  --text-muted: #8b949e;
  --border: rgba(15, 14, 14, 0.1);

  /* Callout tints */
  --tint-blue: #eaf2ed;
  --tint-green: #eaf5ef;
  --tint-red: #fef2f2;
  --tint-amber: #fffbeb;

  /* Cover only */
  --dark-bg: #141414;
  --dark-text: #f0f3f6;
  --dark-muted: #9ca3af;

  /* System font stacks: no downloads */
  --font-body: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", "Helvetica Neue", Arial, sans-serif;
  --font-mono: ui-monospace, "SF Mono", "Cascadia Mono", "Roboto Mono", Menlo, Consolas, monospace;
}
```

Upstream uses Switzer (from a font CDN) and a commercial monospace face; this pack uses system stacks so the file works offline and carries no licence question. For Indian-language reports add `"Noto Sans Devanagari"` (or the relevant script) to `--font-body`; most systems ship it.

**Colour rules**
- Cream on content pages; dark only on the cover.
- Accent for section rules, table headers, bullet markers, priority banners and recommendation stripes. Deliberate, never decoration.
- Green, amber and red only mean performance: good, watch, bad. Never decorative. Pair colour with a word or symbol (▲ ▼, "Good", "At risk") so it works for colour-blind readers and in black-and-white print.
- Text on the accent must pass contrast (4.5:1 for body text). If a brand colour fails, darken it for text use and keep the original for rules and stripes.

## Typography

| Role | Font | Weight | Size |
|---|---|---|---|
| Cover title | body | Light 300 | 36pt |
| Cover subtitle | body | 400 | 16pt, muted |
| Cover tag | mono | 400 | 8pt, caps, +0.15em, accent |
| Section title (h2) | body | 400 | 18pt, -0.02em, followed by a 40px accent rule |
| Subsection (h3) | body | 600 | 12.5pt |
| Body | body | 400 | 9.5pt, line-height 1.6 |
| Table header | mono | 600 | 7.5pt caps, white on accent |
| Table body | body | 400 | 8.5pt, striped rows |
| KPI value | mono | 600 | 16pt, `font-variant-numeric: tabular-nums` |
| KPI label | mono | 400 | 6.5pt caps |
| Footer | body | 400 | 7pt, muted, centred |

Rules: light cover titles, not bold; monospace for numbers; body sized for reading, not slides.

## Components

| Component | Class | Use |
|---|---|---|
| Page | `.page` | One printed page (A4 or Letter) |
| Cover | `.cover-page` | Dark, bottom-aligned title, client, period, prepared by |
| Section title | `.section-title` + `hr.accent-rule` | Every section |
| KPI row | `.kpi-row` / `.kpi-card` (`--risk` variant) | 3 to 4 headline numbers with change and benchmark |
| Table | `table` + `.good` / `.warn` / `.bad` cells | Data with severity cells |
| Callout | `.callout .callout-{green,red,amber,blue}` | One insight, max 3 sentences, after the evidence |
| Priority banner | `.priority-banner.{critical,high,medium,low}` | Groups recommendations |
| Recommendation card | `.rec-card.{level}` | Title, ISSUE, EVIDENCE, ACTION, OWNER, EFFORT, EXPECTED IMPACT |
| Quick wins table | table with `.qw-num` | Numbered actions under 15 minutes each |
| Chart | inline `<svg>` | See `html-template.md` |

## Narrative rules

1. **Lead with the number.** KPI cards and tables before prose; the headline sentence states the result ("Leads up 18% at a 9% lower cost per lead").
2. **Callout after evidence.** Every table is followed by one callout with the takeaway.
3. **Benchmark with provenance.** Compare with the client's own history first (last period, same period last year), then an external benchmark only with its source and date, labelled "directional".
4. **Never estimate when actuals exist.** Compute totals precisely; label any estimate or model ("modelled", "platform-reported").
5. **Colour equals meaning** (above).
6. **One insight per section.** One section per page where possible; "(continued)" when it spills.
7. **Every recommendation** has at least a title, ISSUE and ACTION, plus an owner (client, agency, developer).
8. **Say what you could not see.** A short "Not assessed / data gaps" box beats a confident guess.
9. **Currency and locale from `profile.md`:** ₹ with lakh/crore grouping for Indian clients if they prefer it (₹1,25,000), € with the client's decimal convention, and dates in the client's format.

## Page budget (print)

Usable content height is about 9.3in on Letter (about 10in on A4) after padding and footer.

| Component | Max per page | Dense option |
|---|---|---|
| Full recommendation cards | 3 | Drop optional fields for 4+ |
| Minimal recommendation cards | 4 to 5 | Tighter margins |
| Table rows | 10 to 12 | 7.5pt font and tighter padding for 13+ |
| Callouts | 3 to 4 | Tighter padding |
| Bullets | 6 to 8 | Shorter lines |

Put a priority banner and its first card on the same page (`.keep-together`). Each `.page` div is one printed page.

## Print CSS

```css
@page { size: A4; margin: 0; }            /* use "size: letter" for US and Canada */
@media print {
  * { print-color-adjust: exact; -webkit-print-color-adjust: exact; }
  body { background: #fff; margin: 0; }
  .page { margin: 0; box-shadow: none; break-after: page; break-inside: avoid; }
  .page:last-child { break-after: auto; }
  .no-print { display: none; }
}
```

PDF: `python3 scripts/report_pdf.py <report>.html` (from the reporting skill folder) prints it with headless Chrome, Chromium or Edge, without browser headers and footers; `--paper letter` overrides the @page size for one PDF. Without a browser or Python, the user opens the HTML in a browser, prints, chooses "Save as PDF", margins None, background graphics on.

## Anti-patterns

- White content pages; dark content pages.
- Bold section titles; decorative bars beyond the accent rule.
- Emoji (unless the client asks).
- Walls of text (max 3 sentences per callout; break into bullets).
- Unformatted numbers; mixed currencies without labels.
- Inline styles when a class exists.
- External fonts, scripts, images or trackers in the file.
- Charts without a stated takeaway; 3D, pie charts with many slices, dual axes that mislead.

## White label

For an agency, the report wears the agency's or the client's brand, chosen per report:

1. Read `brand.md` of the client entry whose brand the report should wear (the agency's own entry for agency-branded reports, or the end client's for client-branded reports). Use its primary colour as `--accent`, its secondary as `--accent-light`, its fonts only if they are system fonts or the user supplies them as files to embed.
2. Logo: inline SVG or a data URI the user provides; never hot-link.
3. Footer: "Prepared by <agency> for <client>"; remove any OpenMarketer mention if the user asks.
4. If `brand.md` has no colours, ask once or keep the defaults.

## QA checklist

- [ ] Numbers consistent across KPI cards, tables and recommendations; percentages add up
- [ ] Every number has its period and source (GA4, Google Ads export, CRM, user-supplied)
- [ ] No page overflows when printed (check every page in print preview)
- [ ] Cover has no footer; every content page has one with the page number
- [ ] Every section title followed by the accent rule; "(continued)" where needed
- [ ] Callout colours match severity; severity also stated in words
- [ ] File opens offline with no network requests
- [ ] No personal data of the client's customers in the report

Slide decks are not scripted: when a client wants slides, build them from the same numbers by hand or with the user's slide tool, one chart and one takeaway per slide.
