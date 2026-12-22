---
name: monthly-loop
title: Monthly loop
summary: Once a month, pull free data, catch what changed or broke, check content, ads and channels, write a plain report and set next month's top actions.
input: Nothing, or a month (YYYY-MM) to review; defaults to the last full month.
needs: [profile]
stages:
  - id: data
    skill: google-data
    goal: Pull last month's Search Console, GA4 and Core Web Vitals data (and the same month a year ago if available) and save dated snapshots.
    outputs: ["snapshots/google/", "runs/{run}/data.md"]
    gate: auto
    when: Search Console or GA4 is connected (see connectors.json); otherwise ask the user to paste or export the key numbers.
  - id: drift
    skill: seo-drift
    goal: Compare the site's key pages with the last baseline and list anything that changed or broke (titles, canonicals, noindex, status codes, schema, speed), then save a new baseline.
    outputs: ["snapshots/drift/", "runs/{run}/drift.md"]
    gate: auto
    when: The business has a website.
  - id: content
    skill: content-quality
    goal: Using the month's data, list the pages to refresh, merge or remove (falling clicks, page-2 rankings, outdated facts) and the 3 with the most upside.
    outputs: ["runs/{run}/content.md"]
    gate: optional
    when: The site has 10 or more content pages.
  - id: ads
    skill: ads-strategy
    goal: Run the monthly ads check across platforms (spend, cost per result, wasted spend, fatigue, payback) and say what to cut, keep or scale.
    outputs: ["runs/{run}/ads.md"]
    gate: optional
    when: The business ran paid ads last month.
  - id: channels
    skill: utm-attribution
    goal: Reconcile the channel numbers (GA4, ad platforms, CRM or sales sheet, "how did you hear about us") and say which channels really brought customers.
    outputs: ["runs/{run}/channels.md"]
    gate: auto
  - id: rivals
    skill: competitors
    goal: Check the known competitors for changes since the last entry (prices, offers, new pages, ads, reviews) and log them with dates.
    outputs: [competitors.md, "runs/{run}/rivals.md"]
    gate: optional
    when: competitors.md has entries.
  - id: report
    skill: reporting
    goal: Write the monthly report from this run's stage outputs, findings and actions, in plain language for the owner (or white-label for an agency client), as HTML and Markdown.
    outputs: ["reports/", "runs/{run}/report.md"]
    gate: approve
  - id: next
    skill: marketing-plan
    goal: Update the plan's next 30 days with the 3–5 highest-impact actions from this month's findings, sized to the team's real hours, and close actions that are done.
    outputs: [actions.md, "runs/{run}/next.md"]
    gate: approve
---

# Monthly loop

**Use it when** the user asks "how did we do this month", "monthly report", "what should we do next", or on a schedule. It is the habit that keeps everything else honest: compare, fix what broke, double down on what worked.

**The user gets:** a monthly report (HTML and Markdown) with numbers and their sources, a list of what changed or broke, refresh and ads decisions, and next month's 3–5 actions in `actions.md`.

## Before stage 1

- Find the previous monthly run in `runs/` (latest `*-monthly-loop` with `stage: done`). Its snapshots and `next.md` are the comparison point. On the first run, say there is no comparison yet and treat this month as the baseline.
- Read open findings and actions. Ask the user which actions from last month got done; mark them `done` before analysing, so the report credits the work.

## Stage notes

- **Numbers:** every number in the report says where it came from (Search Console, GA4, ad platform, owner's sales sheet, estimate). Compare with last month *and* the same month last year when available; seasonality (festivals, holidays, school terms in `region.md`) explains a lot.
- **drift:** critical breakages (site-wide noindex, lost pages, 5xx errors) are raised immediately, before the remaining stages, as `critical` findings.
- **report:** lead with three lines: what went up, what went down, the one thing to do. Keep it to one page for a small business owner.
- **next:** don't add more actions than the team can do in the hours stated in `profile.md`. Carry unfinished actions forward instead of piling on new ones.

## Scheduling

This pipeline is meant to repeat. If the user's agent supports scheduled tasks, offer to schedule `/om run monthly-loop` for the 3rd of each month (after data settles). Otherwise add an action "Run the monthly loop" due next month.

## Finish

1. Write `runs/<run-id>/summary.md` with the three-line headline and links to the report.
2. Append the month's key numbers to `snapshots/YYYY-MM-monthly.json` (`clicks`, `impressions`, `sessions`, `key_events`, `calls`, `ad_spend`, `cost_per_result`, `revenue` where known) so next month's run can compare.
3. Suggest the next step from the top action, for example `/om run content-engine` for a page refresh or `/om google-ads` for an ads fix.
