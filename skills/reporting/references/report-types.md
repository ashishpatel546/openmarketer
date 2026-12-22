<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/pro-report-builder/SKILL.md and EXAMPLES.md, skills/cross-platform-audit/EXAMPLES.md, with the weekly readout verdicts from coreyhaines31/marketingskills (MIT), skills/ads/SKILL.md. See CREDITS.md. -->
# Report Types

Every report follows: **cover → executive summary → analysis sections (3 to 6) → prioritised recommendations → quick wins → data gaps → appendix.** The types below change which sections appear.

## 1. Monthly performance report (default)

For a client or a boss, once a month.

1. **Executive summary:** 3 to 4 KPIs that match the client's goal in `profile.md` (for example leads, cost per lead, revenue, ROAS; or calls and WhatsApp chats for a local business), each with change vs last month and vs the same month last year when available. One headline sentence.
2. **What happened:** channel table (sessions or clicks, conversions, cost, cost per result) from GA4 and ad exports; a trend chart.
3. **Why:** 2 to 4 drivers with evidence (a campaign change, seasonality such as Diwali, Black Friday or Ramadan, a tracking change, a site issue). Mark unknown causes as unknown.
4. **Work done:** actions closed this month from `actions.md`, and new findings from `findings.md`.
5. **Next month:** the top 3 to 5 actions with owners.
6. **Data gaps** and definitions.

## 2. Audit report

For a one-off review (SEO, ads, tracking, cross-platform).

1. Executive summary: health score with grade or "provisional" and **evidence coverage**; top 3 findings; estimated impact labelled as estimates.
2. One section per area audited, each with a table of checks (pass, warning, fail, unknown) and one callout.
3. Recommendations by priority (critical, high, medium, low), each a card with issue, evidence, action, owner, effort.
4. Quick wins (under 15 minutes each).
5. Not assessed: each unknown with the export that would decide it.

Severity maps to the workspace: critical, high, medium, low, the same words as in `findings.md`.

## 3. Weekly ads readout

Short, for people running campaigns. One page.

| Campaign / ad set | Spend | Results | Cost per result | Target | Verdict | Why |
|---|---|---|---|---|---|---|

Verdicts:
- **HOLD:** on target or still learning; do nothing.
- **FIX:** something is broken (tracking, disapproval, budget cap, landing page).
- **TEST:** working but a clear next experiment exists (new creative, audience, offer).
- **INVESTIGATE:** off target with enough data to matter but no clear cause.

Never "kill" on a single week; follow the sample-size and lag rules in the ads skills.

## 4. Executive one-pager

For founders and leadership: 3 KPIs, one chart, three bullets (what worked, what did not, what we do next), one ask (budget, decision, resource).

## 5. Agency white-label pack

Same content, wearing the chosen brand (see `design-system.md`, "White label"). Add:
- Cover: client logo and agency logo (or just one), period, "Prepared by".
- A scope line: which channels the agency manages, so the client does not read unmanaged channels as the agency's results.
- Optional: an appendix of definitions in plain words (CTR, CPL, ROAS, key event).

## Inputs and their source labels

Label each number with where it came from:

| Source | How the user provides it |
|---|---|
| GA4 | Exported report (CSV) or screenshot; the google-data skill when a connector exists |
| Search Console | Exported performance report or the google-data skill |
| Google Ads, Meta, LinkedIn, TikTok, Microsoft | Exported CSV from each manager, or screenshots |
| CRM / sales | A CSV or pasted counts of qualified leads, deals, revenue |
| Workspace | `findings.md`, `actions.md`, `history.jsonl`, `snapshots/` |

Platform-reported conversions overlap: say so when summing across platforms, and prefer GA4 or CRM totals for the headline.

## Region and language

- Write the report in the language the client reads (`profile.md`, `region.md`); keep metric names in English if the client prefers, with a glossary.
- Currency, number grouping and date format follow the client's locale.
- Note local seasonality and holidays when explaining changes.
