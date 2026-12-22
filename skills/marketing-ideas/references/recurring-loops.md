<!-- Adapted from coreyhaines31/marketingskills (MIT), skills/marketing-loops/SKILL.md and skills/marketing-loops/references/loop-catalog.md. See CREDITS.md. -->
# Recurring loops: turning an idea into a weekly habit

An idea is something to try once. A **loop** is something to keep doing on a cadence, with a check before acting and a clear point where it stops. Use this file when the user picks an idea worth repeating ("ask for reviews every week", "watch what competitors change").

## Anatomy: fill all nine parts

| Part | What it defines |
|---|---|
| **Check cadence** | How often the loop looks (daily, weekly, monthly, on a trigger). Match it to how fast the signal changes. |
| **Acts when** | What must be true to actually do something. Most runs of a good loop are "checked, nothing to do." |
| **Purpose** | The one outcome it moves. |
| **Skills used** | Which OpenMarketer skills each run calls. |
| **Loop body** | The ordered steps of each run. |
| **Self-check** | The check before acting, so it doesn't act on noise, a seasonal dip or a tracking bug. |
| **State** | What it remembers between runs (last run, items already handled, cooldowns), so it never repeats itself or re-messages the same person. |
| **Stop / bail-out** | When it skips, halts, hands to a human or switches off, and what it does on an error. |
| **Output** | Where the result goes: a staged draft, a report, an action. |

Blank template and a worked example: [loop-template.md](loop-template.md). Safety rules for anything that sends, spends, publishes or touches personal data: [loop-guardrails.md](loop-guardrails.md).

## Cadence rule

| Signal | Realistic cadence |
|---|---|
| Rankings, backlinks, map-pack position | Weekly |
| Ad fatigue, cost per lead drift | Every 2–3 days |
| Enquiries and bookings | Weekly |
| New reviews and mentions | Daily to weekly |
| Content decay | Monthly |
| Competitor changes | Weekly to monthly |

Checking too often is the most common failure: it creates busywork and trains people to ignore the output.

## When not to loop

- Strategy or creative direction is the real work.
- The action would publish, send or spend without review. Drafting is fine; publishing, sending and spending need the user's approval unless they have explicitly authorised it with caps.
- The signal is too small to mean anything (a weekly conversion rate on 40 visitors).
- Nobody will act on the output.

## Where the state lives

Save the loop's spec as `reports/YYYY-MM-DD-loop-<name>.md` in the workspace, and its state as `snapshots/loop-<name>.json` (last run, handled ids, cooldowns, attempt counts). Use internal ids, never raw phone numbers or emails, in the state. Each run appends to `history.jsonl` and adds anything it found to `findings.md` and `actions.md`.

## Scheduling a loop

- **Manual cadence** works everywhere: "run this every Monday" with a reminder. For a small business this is usually the right choice.
- If the user's agent has a scheduler (cron, a recurring-task feature, a scheduled cloud job), wrap the loop body as a scheduled prompt.
- Every scheduled loop needs a documented off switch.

## Starter loops for small businesses

### The review loop
- **Check cadence:** weekly (daily if volume is high)
- **Acts when:** new reviews exist on any platform, or last week's customers haven't been asked
- **Purpose:** a steady flow of fresh reviews, all answered
- **Skills used:** `local-seo`, `referrals`, `sms-whatsapp`
- **Loop body:** 1) list new reviews since the last run; 2) draft a reply to each in the reviewer's language; 3) list last week's customers not yet asked and draft the request message
- **Self-check:** is a negative review about something sensitive (health, a legal threat, staff conduct)? Hand it to the owner, don't draft a casual reply
- **State:** ids of reviews answered and customers asked
- **Stop:** nothing new, log "no action"; never post replies or send requests without approval
- **Output:** reply drafts and a request list for the owner

### The competitor-watch loop
- **Check cadence:** monthly (weekly in a fast-moving market)
- **Acts when:** a competitor substantively changes prices, offers, positioning or opens a new location
- **Skills used:** `competitors`
- **Loop body:** fetch the pages and listings recorded in `competitors.md`, diff against the last snapshot, summarise real changes, suggest responses
- **Self-check:** substantive or cosmetic? Don't report a wording tweak as a strategy shift
- **State:** per-competitor snapshots in `snapshots/`
- **Stop:** no meaningful change, log "no change"
- **Output:** a short change digest; dated entries in `competitors.md`

### The content-calendar refill loop
- **Check cadence:** weekly
- **Acts when:** fewer than 2 weeks of posts are planned
- **Skills used:** `keyword-research`, `social-media`, `marketing-ideas`
- **Loop body:** count planned posts; if below the buffer, propose topics from customer questions, `keywords.csv` and the season calendar in `region.md`
- **Self-check:** does each topic map to a real question or search, not filler?
- **State:** proposed and published topics, to avoid repeats
- **Stop:** buffer full, skip
- **Output:** new topics added to the plan

### The voice-of-customer loop
- **Check cadence:** weekly or monthly
- **Acts when:** new feedback has arrived (reviews, messages, front-desk notes, surveys)
- **Skills used:** `customer-research`, `copywriting`, `referrals`
- **Loop body:** collect new feedback, route unhappy customers to the owner and happy ones to a review or referral ask, pull exact customer words into `audience.md`
- **Self-check:** one loud voice or a pattern? Require a few mentions before acting
- **State:** processed feedback ids
- **Stop:** nothing new, skip; sensitive complaints go to a human
- **Output:** routed actions and new customer language

### The weekly marketing review
- **Check cadence:** weekly, always runs
- **Acts when:** always; it flags the week's biggest movers
- **Skills used:** `reporting`, `marketing-plan`, `marketing-ideas`
- **Loop body:** compare this week's few key numbers (enquiries, bookings, reviews, listing views) with last week and the plan; flag the biggest change per stage; suggest 1–2 ideas
- **Self-check:** trend or noise?
- **State:** each week's numbers in `snapshots/`
- **Stop:** manual off switch; on missing data, report "stale data", never invent movement
- **Output:** a one-page digest with next actions
