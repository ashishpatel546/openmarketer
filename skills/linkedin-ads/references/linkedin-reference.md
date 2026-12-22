<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/linkedin-ads/SKILL.md and EXAMPLES.md. See CREDITS.md. -->
# LinkedIn Ads Reference: Formats, Targeting, Audit

Companion to `linkedin-b2b-playbook.md` (bidding, sizing, benchmarks by funnel stage) and `abm-playbook.md`. Where the two upstreams differ, the playbook's numbers win; differences are noted.

## Formats

| Format | Objective | Best for |
|---|---|---|
| Sponsored Content (single image, carousel, video, document) | Awareness, engagement, conversions | Thought leadership, content promotion |
| Thought Leader Ads | Engagement, awareness | Boosting an employee's or founder's post |
| Document Ads | Lead gen with gated content | Reports, guides, checklists (native viewer, no landing page) |
| Message Ads / Conversation Ads | Direct outreach, multi-CTA | Event invites, demos, high-value offers. Not available to members in some regions (EU restrictions on sponsored messaging); check |
| Text Ads | Cheap clicks | Always-on brand visibility on desktop |
| Dynamic Ads | Follower, spotlight, jobs | Personalised CTAs |
| Lead Gen Forms | In-platform capture | Pre-filled from the profile; attach to Sponsored Content or messages |

## Targeting

LinkedIn-only professional dimensions: job title, job function, seniority, company name, company size, industry, skills, groups, years of experience, education. **Layer at most 2 to 3 dimensions;** more makes the audience too small and CPMs spike. Prefer job functions plus seniority over long title lists (see the playbook).

**Matched audiences:** contact lists (upstream notes a minimum of about 300 matched members), company lists for ABM, website retargeting (Insight Tag), lookalikes, engagement retargeting (ad and page engagers, video viewers, Lead Gen Form openers), event attendees.

**Exclusions:** current customers, open opportunities (unless running acceleration), competitors, own employees, job seekers if irrelevant.

**Audience size:** upstream suggests 50K+ for Sponsored Content and Lead Gen; the playbook allows down to about 15K per cold campaign and 50K to 300K as the target range, and 1K to 5K per retargeting segment. ABM company lists work best at several hundred to a few thousand companies.

## Creative

- Intro text: keep the hook in the first ~150 characters (it truncates).
- Images: 1200×627 (landscape) or 1200×1200 (square); square and vertical take more of the mobile feed.
- Video: 15 to 30 seconds for cold audiences, captions always (most feed video plays muted).
- CTA button matches the landing page intent.
- Refresh every 4 to 6 weeks; small B2B audiences fatigue fast. Watch frequency.

## Lead Gen Forms

- 3 to 4 fields; pre-filled fields complete far more often than typed ones. Every extra custom question costs completion.
- A thank-you screen with a next step (book a call, download).
- Sync leads to the CRM or a sheet the same day; speed to lead matters (a frequently cited study found contacting within 5 minutes far more effective than waiting an hour).
- Hidden fields for campaign and creative IDs, so leads can be traced.
- Judge on qualified leads, not form fills (see the playbook's cost-per-SQL bar).

## Audit workflow

1. **Structure:** campaign groups by objective or funnel stage; no overlapping audiences competing; budget matches priorities; naming like `objective-audience-format-yyyymm`.
2. **Targeting:** sizes in range; not over-layered; exclusions in place; matched audiences using CRM data; Audience Expansion off unless deliberately on.
3. **Creative:** format fits objective; multiple ads per campaign (upstream practice: at least 3 to 4); hook in the first lines; captions.
4. **Tracking:** Insight Tag firing; conversion events set (lead, signup, demo); Conversions API or offline import of CRM stages where possible; attribution window suited to long B2B cycles.
5. **Budget and bidding:** daily budget can actually spend on the audience size; automated for the first week, then manual about 20% below the observed average (the playbook's progression); cost caps based on target CAC.

## Benchmarks (upstream, directional; practitioner and vendor reported, mostly US)

| Metric | Good | Average | Poor |
|---|---|---|---|
| CTR, Sponsored Content | over 0.8% | 0.4 to 0.8% | under 0.4% |
| CTR, Message Ads (click rate) | over 3% | 1 to 3% | under 1% |
| CPC, Sponsored Content | under $5 | $5 to $10 | over $10 |
| CPM | under $30 | $30 to $60 | over $60 |
| Lead Gen Form completion | over 15% | 10 to 15% | under 10% |

These are lower than the playbook's B2B SaaS figures (CPC $8 to $22+, CPL $50 to $200); costs depend heavily on country, seniority and industry. In India and much of Asia CPMs and CPCs are usually lower than US figures; in the US, UK and Nordics they are often higher. Always compare with the account's own history first.

## Small budgets

LinkedIn is the most expensive major platform per click. Under roughly US$1,000 (or about ₹50,000 / €1,000) a month, run **one** campaign: either retargeting of site visitors and engagers, or a tight ABM list with a Document Ad or Thought Leader Ad, and judge it on qualified conversations, not CTR. If there is no B2B sales motion with meaningful deal value, LinkedIn is usually the wrong first platform; Google Search usually captures intent more cheaply.
