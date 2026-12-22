# Small-business plans: the compact shape

The 13-section plan in [plan-template.md](plan-template.md) is written for funded startups and fractional CMOs. A clinic, restaurant, coaching centre, salon, shop, tradesperson or solo creator needs the same thinking in a shape they can act on with a few hours a week. This file says when to switch to the compact shape and how to size it.

## When to use the compact shape

Use it when **any two** of these are true (read them from `profile.md`):

- `business_type` is `local-service`, `local-retail` or `creator`, or a small `b2b-services` firm
- `team` is the owner alone or the owner plus one or two staff, with under about 10 hours a week for marketing
- `budget_monthly` is zero or small (roughly what a few days of the business's revenue would be)
- there is no funding round, board or investor audience for the plan

Otherwise use the full 13 sections. Say which shape you picked and why in one line; the user can override it. Record it in `state.json` as `notes.size`.

## Resource tiers (instead of funding stages)

Funding-stage tiers ([funding-stage-unlocks.md](funding-stage-unlocks.md)) don't fit a business that will never raise money. Use these tiers instead. Amounts stay in the client's own currency, as written in `profile.md`; don't convert to dollars unless asked.

| Tier | Money for ads and tools | Time | What the plan can include |
|---|---|---|---|
| **0: Owner only** | none | up to 2 h/week | Map listing, reviews, messaging replies, one simple content habit, asking for referrals |
| **A: Small** | a small monthly amount | 2–5 h/week | Tier 0 plus a little paid boost or local ads test, a basic website fix list, a monthly offer |
| **B: Helper** | a regular monthly budget | a staff member or freelancer, 5–15 h/week | Tier A plus steady content, an email or WhatsApp list, local partnerships, a small always-on ad campaign |
| **C: Team or agency** | enough for one channel at scale | part-time marketer or agency | Close to the full plan; use the 13 sections |

**The hours rule:** add up the weekly hours of every recurring move in the 90-day plan. The total must fit the hours in `profile.md` (`team`). If it doesn't, cut moves, starting with the ones that have the weakest evidence. Show the sum in the plan.

## The compact plan (7 sections)

Write it to `reports/YYYY-MM-DD-marketing-plan.md`. Aim for 1,500–3,000 words, in the user's language, with tables over prose.

1. **One-page summary.** The 90-day goal (from `goal_90d`), the 3 bets that get there, what success looks like in numbers, and **this week's 3–5 actions**.
2. **Who we serve and why they pick us.** From `audience.md` and `brand.md`: the main customer groups, what they search or ask for in their own words and languages, and the 2–3 reasons they choose this business over others. If `audience.md` is thin, say so and suggest `customer-research`.
3. **Where we are now.** Score the short rubric below (0–5 each), list what is already working (acknowledge it), and the 3 biggest leaks.
4. **Get found (Acquisition).** Map and search listings, reviews, regional platforms, social, word of mouth, local partners, events, and paid boosts if the tier allows.
5. **Turn interest into customers (Activation).** How fast enquiries get an answer (calls, WhatsApp, forms, DMs), booking and walk-in experience, the first visit or first order.
6. **Bring them back and bring friends (Retention, Referral, Revenue).** Reminders, repeat offers, packages or memberships, review requests, referral asks, average bill.
7. **90-day calendar, this week, and how we'll measure.** Week-by-week table with an owner and hours for each move, the seasonal hooks in the window, and 3–5 numbers to track weekly.

### Short rubric for section 3 (score 0–5)

| # | Area | 0 looks like | 5 looks like |
|---|---|---|---|
| 1 | Map and search listing (Google Business Profile or the local equivalent) | Missing or unclaimed | Complete, accurate, photos, posts, correct hours |
| 2 | Reviews | Few, old, unanswered | Steady new reviews, all answered |
| 3 | Regional platforms (from `regional_platforms`) | Absent or wrong details | Listed, consistent, active |
| 4 | Website or landing page | None, or broken on mobile | Fast, clear offer, one-tap call or message |
| 5 | Enquiry handling | Missed calls, slow replies | Answered within minutes, tracked |
| 6 | Social and content | Dormant | Regular, useful, in the customers' language |
| 7 | Repeat customers | No contact after the first visit | Reminders, offers, a list they opted into |
| 8 | Referrals and partnerships | Left to chance | A habit of asking, plus 1–2 local partners |

Total out of 40. Read the shape the same way as the full rubric ([current-state-rubric.md](current-state-rubric.md)): where strengths and gaps cluster decides which section gets the most moves.

## AARRR in plain words

| Stage | For a local or small business it means | Typical numbers to watch |
|---|---|---|
| Acquisition | People find you: map listing, search, social, word of mouth, signboard, marketplaces | Listing views, calls and direction requests, enquiries |
| Activation | They contact you and come in, book or order the first time | Enquiry-to-booking rate, reply time |
| Retention | They come back | Repeat visits, returning customers per month |
| Referral | They bring others and review you | New reviews per month, "who told you about us?" answers |
| Revenue | They spend more or stay longer | Average bill, packages or memberships sold |

## Emphasis by business type

| Type | Usually the biggest lever | Watch out for |
|---|---|---|
| Clinic, dentist, therapist | Map listing, reviews, fast replies, trust content | Many countries restrict medical advertising and patient testimonials; flag for the owner's own check (not legal advice) |
| Restaurant, café, bakery | Photos, food-platform listings, reviews, repeat offers, local events | Platform commissions; peak-hour capacity |
| Coaching centre, tutor, school | Results proof, parent word of mouth, exam-season timing, trial classes | Claims about results must be true and provable |
| Salon, gym, studio | Before/after content (with consent), memberships, referral rewards | Seasonal dips; churn after the first month |
| Local shop | Map listing, stock and offer updates, festival timing, WhatsApp catalogue | Competing with marketplaces on price alone |
| Trades and home services | Speed to answer, reviews, service-area pages, repeat maintenance | Missed calls are lost jobs |
| Solo creator or consultant | One home channel, an email list, collaborations | Spreading across too many platforms |
| Small B2B firm | Case studies, referrals from clients, LinkedIn, trade bodies and fairs | Long sales cycles; one big client dependence |

## Simple unit economics

Ask for rough numbers, and label every derived figure as an estimate:

- **Average bill** (per visit or order)
- **Visits or orders per customer per year**
- **Rough customer value** = average bill × visits per year × years a typical customer stays
- **Cost per new customer** = marketing spend (including paid help) ÷ new customers in the same month. If unknown, say so and make "count where new customers come from" a first-week action.

If cost per new customer is more than about a third of the rough customer value, paid channels are hard to justify; lean on free and referral moves.

## Seasons and local moments

Read `region.md` for festivals, holidays, school and exam calendars, weather seasons and local events in the client's areas. If it has none, ask the user which 3–5 moments matter most to their customers, and offer to build a region playbook with `region-playbook` when that skill is installed. Examples of the kind of moment that matters (confirm dates locally, never assume them): Diwali or Eid sales, wedding season, Christmas and New Year, Lunar New Year, Ramadan evenings, monsoon or winter, back-to-school, exam results, summer holidays, Black Friday where it is a real shopping event. Put each moment in the 90-day calendar with a lead time (most need 3–6 weeks of preparation).

## This week (always)

Every plan, compact or full, ends with 3–5 actions the owner can do **this week** in the hours they have, each taking under two hours, each written as a verb plus an object ("Reply to the 12 unanswered Google reviews"). Add them to `actions.md` with owner, effort and status.
