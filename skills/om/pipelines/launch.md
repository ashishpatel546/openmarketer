---
name: launch
title: Launch
summary: Plan and prepare a launch of a product, feature, app, website, shop, clinic, branch or service, from offer and launch page to tracking, announcements and launch-day checks.
input: What is launching, the launch date (or "not set"), and the website or app link if it exists.
needs: [profile]
stages:
  - id: research
    skill: customer-research
    goal: Pull together what the target customers want, their words, objections and where they hang out, from existing reviews, chats and forums, so the launch message uses their language.
    outputs: [audience.md, "runs/{run}/audience-notes.md"]
    gate: optional
    when: audience.md is missing or older than 6 months.
  - id: rivals
    skill: competitors
    goal: Profile the 3–5 alternatives customers compare this launch with and find the gap the launch message can own.
    outputs: [competitors.md, "runs/{run}/rivals.md"]
    gate: optional
    when: competitors.md is missing or has no entries for what is launching.
  - id: offer
    skill: offers-lead-magnets
    goal: Design the launch offer (early-bird, founding-member, opening-week or waitlist reward) with honest urgency that fits the region's consumer rules.
    outputs: ["runs/{run}/offer.md"]
    gate: approve
  - id: plan
    skill: launch
    goal: Build the phased launch plan (before, launch day, first 30 days) with owned, rented and borrowed channels, dates, owners and a readiness check.
    outputs: ["runs/{run}/plan.md"]
    gate: approve
  - id: page
    skill: copywriting
    goal: Write the launch or landing page copy (headline, proof, offer, objections, call to action) in the brand voice and customers' language.
    outputs: ["runs/{run}/page.md"]
    gate: approve
  - id: tracking
    skill: analytics-tracking
    goal: Define the launch's key events (sign-up, purchase, call, WhatsApp, booking) and check they fire before launch day.
    outputs: ["runs/{run}/tracking.md"]
    gate: auto
  - id: links
    skill: utm-attribution
    goal: Build UTM-tagged links for every launch channel in the plan, following the existing taxonomy or creating one.
    outputs: ["runs/{run}/links.csv"]
    gate: auto
  - id: emails
    skill: email-marketing
    goal: Write the launch email or message sequence (teaser, launch day, reminder, last chance) for the existing list.
    outputs: ["runs/{run}/emails.md"]
    gate: optional
    when: The business has an email or WhatsApp list.
  - id: social
    skill: social-batch
    goal: Write the dated launch posts for each platform in the plan (teaser, launch day, proof and reminder posts) using the tagged links, as a calendar and scheduler CSV.
    outputs: ["runs/{run}/social.md", "runs/{run}/social.csv"]
    gate: approve
  - id: press
    skill: public-relations
    goal: Find the launch's news angle, build a short local or industry media list, and write the pitch and press release.
    outputs: ["runs/{run}/press.md"]
    gate: optional
    when: There is a real news angle (new location, first of its kind, local jobs, notable founder story or data).
  - id: baseline
    skill: seo-drift
    goal: Save an SEO baseline of the launch page and key existing pages before launch, so anything the launch breaks can be found later.
    outputs: ["runs/{run}/baseline.md"]
    gate: auto
    when: The launch changes a live website.
---

# Launch

**Use it when** something new is going public: a product or feature, an app, a new website, a shop or clinic opening, a new branch, a course or a service. Triggers: "we're launching", "grand opening", "going live next month", "announce this".

**The user gets:** a launch offer, a dated plan with owners, the launch page copy, tracking and tagged links, launch emails and posts, an optional press pitch, and a pre-launch SEO baseline. Everything is in `runs/<run-id>/`, and every task in the plan is in `actions.md`.

## Before stage 1

- Ask for the launch date. If it is less than 7 days away, say so plainly and run a **fast path**: skip `research`, `rivals` and `press` unless the user insists, and make the plan cover launch day and the 2 weeks after.
- If `profile.md` has a `regulated` entry, the offer, page, posts and press stages follow the advertising rules in `region.md` (no discounts, testimonials or superlatives where they're banned).
- Check the regional calendar in `region.md` (festivals, holidays, exam seasons, shopping events) for clashes or good moments near the date, and mention them in the plan stage.

## Stage notes

- **offer → plan → page:** the offer and its deadline flow into the plan and the page; store them in `notes.offer` and `notes.deadline`.
- **plan:** this is the master document. Later stages fill in its channels; don't add channels the plan didn't choose.
- **tracking:** if the site isn't built yet, write the event plan for the developer and add an action "Test tracking on staging" due 3 days before launch.
- **links:** where Python runs, write `links.csv` with the utm-attribution skill's `scripts/utm.py build --csv <plan>.csv --out runs/<run>/links.csv` (columns `channel, base_url, utm_source, utm_medium, utm_campaign, utm_content, utm_term, url, ga4_channel, warnings`); otherwise write the same columns by hand.
- **social and emails** use the links from `links.csv`, not bare URLs.
- Nothing is published, sent or posted by this pipeline. The user (or their tools) does that from the plan.

## Finish

1. Write `runs/<run-id>/summary.md`: launch date, offer, the countdown (what happens on which day, who owns it) and the launch-day checklist from the plan.
2. Add every dated task to `actions.md` with owner, effort and due date.
3. Suggest the next step: a `/om run monthly-loop` about 30 days after launch to compare results with the baseline and decide what to keep doing.
