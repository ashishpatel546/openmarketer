---
name: local-business
title: Local business visibility
summary: Get a shop, clinic, school or service business found on maps and search, turn visits into calls and WhatsApp messages, and win reviews and repeat customers.
input: The business website (if any) and its Google Business Profile or maps listing link (if any).
needs: [profile]
stages:
  - id: listing
    skill: local-seo
    goal: Audit the Google Business Profile and other maps listings, name/address/phone consistency, reviews, regional directories and the top local competitors, and rank the fixes.
    outputs: ["runs/{run}/local-seo.md"]
    gate: approve
  - id: keywords
    skill: keyword-research
    goal: Find the local searches customers use, in each of their languages and scripts, including "near me", area and landmark variants, and map them to pages.
    outputs: [keywords.csv, "runs/{run}/keywords.md"]
    gate: auto
  - id: contact
    skill: cro
    goal: Review the home page and contact or booking page for local conversions (tap-to-call, WhatsApp, directions, hours, booking, prices, trust) and list fixes with ready copy.
    outputs: ["runs/{run}/contact-page.md"]
    gate: approve
    when: The business has a website.
  - id: schema
    skill: schema-markup
    goal: Write LocalBusiness (or the most specific subtype) JSON-LD matching the listing exactly, with hours, geo, area served and sameAs links.
    outputs: ["runs/{run}/schema.jsonld"]
    gate: auto
    when: The business has a website.
  - id: pages
    skill: content-brief
    goal: Brief the missing service and area pages the keyword map shows, with unique local detail for each so none is a doorway page.
    outputs: ["runs/{run}/page-briefs.md"]
    gate: optional
    when: The keyword map shows services or areas with no page.
  - id: whatsapp
    skill: whatsapp-business
    goal: Set up or tidy WhatsApp as the booking channel (profile, greeting and away messages, quick replies, labels, wa.me links and QR codes with source codes).
    outputs: ["runs/{run}/whatsapp.md"]
    gate: optional
    when: Customers contact the business on WhatsApp, or the region playbook says they expect to.
  - id: messages
    skill: sms-whatsapp
    goal: Write the review-request, appointment-reminder and come-back messages for the business's channels, with opt-in wording and the region's sending rules.
    outputs: ["runs/{run}/messages.md"]
    gate: approve
  - id: posts
    skill: social-batch
    goal: Plan 30 days of Google Business Profile posts, WhatsApp Status and the business's social channels, sized to the owner's hours, with local festival moments from region.md.
    outputs: ["runs/{run}/posts.md", "runs/{run}/posts.csv"]
    gate: optional
    when: The owner can spend at least 1 hour a week on posting.
  - id: repeat
    skill: retention
    goal: Design a simple repeat-visit system for a local business (visit gap, reminder timing, loyalty card or offer) that fits the budget.
    outputs: ["runs/{run}/repeat.md"]
    gate: optional
    when: Customers can buy more than once (most clinics, salons, restaurants, shops, tutors).
  - id: tracking
    skill: analytics-tracking
    goal: Set up free tracking of calls, WhatsApp clicks, direction requests and bookings from the website and the Business Profile, and how to count walk-ins ("how did you hear about us").
    outputs: ["runs/{run}/tracking.md"]
    gate: approve
  - id: ideas
    skill: marketing-ideas
    goal: Suggest 5 low-cost local ideas filtered to this business type, budget and region, each with a first step for this week.
    outputs: ["runs/{run}/ideas.md"]
    gate: auto
---

# Local business visibility

**Use it when** the business serves customers in a place: a clinic, salon, restaurant, shop, coaching centre, repair or home service, or a branch of a chain. Triggers: "show up on Google Maps", "more calls", "more walk-ins", "get reviews", "near me".

**The user gets:** a ranked fix list for the maps listing, a local keyword map, contact-page fixes with ready copy, schema code, review and reminder messages, WhatsApp set-up, a month of posts, a tracking plan for calls and WhatsApp, and five ideas to try this week. The whole run fits a business with no website: stages marked "when the business has a website" are skipped, and the listing becomes the main "website".

## Before stage 1

- **Regulated professions:** clinics, doctors, dentists, lawyers and similar often may not use testimonials, before/after photos, discounts or "best" claims, and some limit how they ask for reviews. If `profile.md` has a `regulated` entry, read the rules in `region.md` first (run `region-playbook` if they're missing) and keep every stage within them.
- Confirm from `profile.md`: exact business name as shown on signage, address, phone, service area or radius, opening hours, categories, and the customers' languages. Ask only for what's missing; these must match everywhere, so get them right once.
- If there are several branches, ask whether to run for one branch or all. One run handles one location; for more, run once per branch, then compare.

## Stage notes

- **listing:** the user usually has to make these edits themselves in their Business Profile. Give click-by-click steps, not just the fix. Never suggest fake reviews, keyword-stuffed business names or virtual-office addresses; they risk suspension.
- **keywords → contact / pages:** pass the keyword-to-page map in `notes.local_map`.
- **whatsapp → messages:** set up the channel before writing messages for it.
- **messages:** review requests go to real customers only, never in exchange for a reward where the platform forbids it (Google does). Check the opt-in and sending rules in the region notes of `sms-whatsapp`.
- **tracking:** the free baseline is the Business Profile performance report (calls, directions, website clicks) plus GA4 events for tap-to-call and WhatsApp clicks. Save the starting numbers to `snapshots/YYYY-MM-DD-local-baseline.json` so the next `monthly-loop` can compare.

## Finish

1. Write `runs/<run-id>/summary.md`: the top 5 fixes in order, what the owner does vs what a developer does, and the messages to start sending.
2. Add each fix to `actions.md` with owner and effort (most listing fixes are `15m`, owner `owner`).
3. Suggest the next step: `/om run monthly-loop` in 30 days to see whether calls and direction requests went up, and `/om run content-engine` for the first missing service page.
