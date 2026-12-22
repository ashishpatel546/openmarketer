<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/pro-report-builder/REFERENCE.md and skills/html-report-builder/REFERENCE.md (component patterns). Inline SVG charts are OpenMarketer's own. See CREDITS.md. -->
# Self-Contained HTML Report Template

Copy this skeleton, fill it, and save it as `reports/YYYY-MM-DD-<topic>.html`. One file, no external requests: CSS inline in `<style>`, charts as inline SVG, logo as inline SVG or a data URI. It reads well on screen and prints to A4 or Letter.

## Skeleton

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{Report title} · {Client} · {Period}</title>
<style>
:root{
  --accent:#3D7A5C;--accent-dim:rgba(61,122,92,.08);--accent-dark:#2E6B4A;--accent-light:#6AB88A;
  --good:#2e8b57;--warn:#D97706;--bad:#c0392b;
  --bg-page:#FAF7F2;--bg-surface:#F2EDE6;--bg-elevated:#EBE5DD;
  --text-primary:#0f0e0e;--text-body:#57606a;--text-muted:#8b949e;--border:rgba(15,14,14,.1);
  --tint-blue:#eaf2ed;--tint-green:#eaf5ef;--tint-red:#fef2f2;--tint-amber:#fffbeb;
  --dark-bg:#141414;--dark-text:#f0f3f6;--dark-muted:#9ca3af;
  --font-body:system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans","Helvetica Neue",Arial,sans-serif;
  --font-mono:ui-monospace,"SF Mono","Cascadia Mono","Roboto Mono",Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
body{margin:0;background:#e9e5df;font-family:var(--font-body);color:var(--text-body);font-size:9.5pt;line-height:1.6}
.page{position:relative;width:210mm;min-height:297mm;margin:24px auto;background:var(--bg-page);box-shadow:0 2px 12px rgba(0,0,0,.12)}
.content{padding:.6in .75in .9in}
.cover-page{background:var(--dark-bg);color:var(--dark-text);display:flex;flex-direction:column;justify-content:flex-end;padding:0 1in 1in}
.cover-tag{font-family:var(--font-mono);font-size:8pt;letter-spacing:.15em;text-transform:uppercase;color:var(--accent-light)}
.cover-title{font-weight:300;font-size:36pt;letter-spacing:-.03em;line-height:1.15;margin:.2em 0}
.cover-sub{font-size:16pt;color:var(--dark-muted)}
.cover-meta{margin-top:2em;font-family:var(--font-mono);font-size:8pt;color:var(--dark-muted)}
.logo{max-height:40px;margin-bottom:2em}
h2.section-title{font-weight:400;font-size:18pt;letter-spacing:-.02em;color:var(--text-primary);margin:0 0 4px}
hr.accent-rule{width:40px;height:3px;border:0;background:var(--accent);margin:0 0 20px}
h3{font-weight:600;font-size:12.5pt;color:var(--text-primary);margin:20px 0 8px}
.section-continued{font-family:var(--font-mono);font-size:7pt;color:var(--text-muted);text-transform:uppercase}
.kpi-row{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:0 0 16px}
.kpi-card{background:var(--bg-surface);border-radius:6px;padding:12px}
.kpi-card--risk{background:var(--tint-red)}
.kpi-value{font-family:var(--font-mono);font-weight:600;font-size:16pt;letter-spacing:-.02em;color:var(--text-primary);font-variant-numeric:tabular-nums}
.kpi-label{font-family:var(--font-mono);font-size:6.5pt;letter-spacing:.06em;text-transform:uppercase;color:var(--text-muted)}
.kpi-delta{font-family:var(--font-mono);font-size:8pt}
.good{color:var(--good)}.warn{color:var(--warn)}.bad{color:var(--bad)}
table{width:100%;border-collapse:collapse;font-size:8.5pt;margin:0 0 12px;font-variant-numeric:tabular-nums}
th{background:var(--accent);color:#fff;font-family:var(--font-mono);font-weight:600;font-size:7.5pt;letter-spacing:.05em;text-transform:uppercase;text-align:left;padding:6px 8px}
td{padding:5px 8px;border-bottom:1px solid var(--border)}
tr:nth-child(even) td{background:var(--bg-surface)}
td.num,th.num{text-align:right}
.callout{border-left:3px solid;padding:12px 16px;margin:0 0 12px;border-radius:0 6px 6px 0}
.callout-blue{border-color:var(--accent);background:var(--tint-blue)}
.callout-green{border-color:var(--good);background:var(--tint-green)}
.callout-red{border-color:var(--bad);background:var(--tint-red)}
.callout-amber{border-color:var(--warn);background:var(--tint-amber)}
.priority-banner{font-family:var(--font-mono);font-weight:600;font-size:9pt;letter-spacing:.08em;text-transform:uppercase;padding:6px 10px;border-left:4px solid;margin:16px 0 8px;background:var(--bg-surface)}
.priority-banner.critical,.rec-card.critical{border-color:var(--bad)}
.priority-banner.high,.rec-card.high{border-color:var(--warn)}
.priority-banner.medium,.rec-card.medium{border-color:var(--accent)}
.priority-banner.low,.rec-card.low{border-color:var(--text-muted)}
.rec-card{border-left:4px solid;background:#fff;padding:10px 14px;margin:0 0 12px;break-inside:avoid}
.rec-card .rec-title{font-weight:600;color:var(--text-primary)}
.rec-label{font-family:var(--font-mono);font-weight:600;font-size:7.5pt;letter-spacing:.04em;text-transform:uppercase;color:var(--text-muted);margin-right:6px}
.keep-together{break-inside:avoid}
.chart{width:100%;height:auto;margin:4px 0 12px}
.page-footer{position:absolute;bottom:0;left:0;right:0;text-align:center;font-size:7pt;letter-spacing:.03em;color:var(--text-muted);padding:10px .75in 14px}
@page{size:A4;margin:0}
@media print{
  *{print-color-adjust:exact;-webkit-print-color-adjust:exact}
  body{background:#fff}
  .page{margin:0;box-shadow:none;break-after:page;break-inside:avoid}
  .page:last-child{break-after:auto}
  .no-print{display:none}
}
@media screen and (max-width:820px){.page{width:auto;min-height:0;margin:0}.kpi-row{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>

<section class="page cover-page">
  <!-- optional inline logo: <img class="logo" alt="{Brand}" src="data:image/svg+xml;base64,..."> -->
  <div class="cover-tag">{Report type}</div>
  <h1 class="cover-title">{Client}: {Headline result}</h1>
  <div class="cover-sub">{Period, e.g. 1 to 30 November 2026}</div>
  <div class="cover-meta">Prepared by {agency or name} · {date} · Sources: {GA4, Google Ads export, ...}</div>
</section>

<section class="page"><div class="content">
  <h2 class="section-title">Executive summary</h2><hr class="accent-rule">
  <div class="kpi-row">
    <div class="kpi-card"><div class="kpi-value">{value}</div><div class="kpi-label">{metric}</div><div class="kpi-delta good">▲ {x}% vs {prior}</div></div>
    <!-- 3 to 4 cards; use kpi-card--risk and "bad" for a worsening metric -->
  </div>
  <div class="callout callout-blue"><strong>{One-sentence headline.}</strong> {Up to two sentences of context.}</div>
  <!-- key findings as a short bullet list -->
</div><div class="page-footer">{Report title} · {Client} · 2</div></section>

<!-- Analysis pages: table or chart first, then one callout. Recommendations: priority-banner + rec-cards. Quick wins table. Data gaps. Appendix (definitions, sources, method). -->

</body>
</html>
```

## Recommendation card

```html
<div class="priority-banner high">High priority</div>
<div class="rec-card high">
  <div class="rec-title">{Action-led title}</div>
  <div><span class="rec-label">Issue</span>{what is wrong}</div>
  <div><span class="rec-label">Evidence</span>{numbers, period, source}</div>
  <div><span class="rec-label">Action</span>{what to do, in the platform}</div>
  <div><span class="rec-label">Owner</span>{client / agency / developer} <span class="rec-label">Effort</span>{low / medium / high}</div>
</div>
```

## Inline SVG charts (no libraries)

Compute coordinates yourself. Keep a 0 baseline for bars, label values directly, and give every chart a `<title>` and a one-line takeaway above it.

**Bar chart** (viewBox 600×220; plot area x 40 to 590, y 20 to 180; bar height = value / max × 160):

```html
<svg class="chart" viewBox="0 0 600 220" role="img" aria-labelledby="c1t">
  <title id="c1t">Leads by channel, November 2026</title>
  <line x1="40" y1="180" x2="590" y2="180" stroke="#ccc"/>
  <!-- one group per bar: x step = 550 / n; width = step × 0.6 -->
  <rect x="60" y="{180-h}" width="80" height="{h}" fill="var(--accent)"/>
  <text x="100" y="{175-h}" text-anchor="middle" font-size="11" fill="#0f0e0e">{value}</text>
  <text x="100" y="198" text-anchor="middle" font-size="10" fill="#57606a">{label}</text>
</svg>
```

**Line chart** (same frame; x = 40 + i × 550/(n-1); y = 180 − (v − min)/(max − min) × 160):

```html
<svg class="chart" viewBox="0 0 600 220" role="img" aria-labelledby="c2t">
  <title id="c2t">Cost per lead by week</title>
  <line x1="40" y1="180" x2="590" y2="180" stroke="#ccc"/>
  <polyline fill="none" stroke="var(--accent)" stroke-width="2.5" points="40,120 177,110 315,95 452,100 590,80"/>
  <!-- optional comparison series in var(--text-muted), dashed: stroke-dasharray="4 4" -->
  <circle cx="590" cy="80" r="4" fill="var(--accent)"/>
  <text x="586" y="70" text-anchor="end" font-size="11" fill="#0f0e0e">{last value}</text>
</svg>
```

**Sparkline** inside a KPI card (viewBox 100×24, no axes):

```html
<svg viewBox="0 0 100 24" width="100" height="24" aria-hidden="true">
  <polyline fill="none" stroke="var(--accent)" stroke-width="1.5" points="0,18 20,15 40,16 60,10 80,8 100,5"/>
</svg>
```

Chart choice: bars to compare categories, lines for trends over time, a table when exact values matter more than shape. Avoid pies beyond 3 slices, 3D and dual axes. Colour one highlighted series with the accent and the rest in muted grey.

## Markdown twin

Always save a Markdown version with the same name and `.md`: the same headings, KPI table, findings, recommendations and data gaps, without styling. It is easy to paste into email, docs or chat.
