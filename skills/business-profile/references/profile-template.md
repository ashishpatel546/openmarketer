# Profile template

Write `profile.md` in this shape. The YAML block is for skills to read quickly; the sections below it are for people.

```markdown
---
name: Sharma Dental Care
slug: sharma-dental
website: https://sharmadental.in
business_type: local-service
industry: dental clinic
regulated: [IN: Dentists (Code of Ethics) Regulations 2014]   # professional advertising rules, or [] if none
regions:
  - country: IN
    areas: [Pune - Kothrud, Pune - Karve Nagar]
    radius_km: 8
customer_languages: [mr, hi, en]      # most important first; ISO 639-1 codes, plus notes below for mixes
ui_language: en
goal_90d: 30 more new-patient appointments a month
budget_monthly: 5000 INR ads, 0 tools
team: owner + receptionist, 3 h/week
channels_now: [word-of-mouth, google-business-profile, whatsapp]
regional_platforms: [Practo, JustDial]
access: {search_console: no, analytics: not-sure, business_profile: yes, meta: no}
updated: 2026-12-22
---

# Sharma Dental Care

## What they sell
Family dentistry, braces, implants. Known for painless root canals.

## Customers
Families and working professionals within 8 km. Many search in Marathi or Hinglish ("dentist near me kothrud", "दात दुखी उपाय").

## Goal
30 more new-patient appointments a month within 90 days.

## Constraints
No testimonials, before/after photos, discount offers or "best" claims (dental advertising rules in India; see region.md). Site changes go through a freelance developer.

## Notes
Anything else useful that doesn't fit above.

## Changes
- 2026-12-22: profile created via /om start.
```

Rules: use `unknown` for anything not known, never a guess. Store currency with the amount. Keep `customer_languages` ordered by importance.
