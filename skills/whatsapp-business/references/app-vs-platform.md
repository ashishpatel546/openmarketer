# WhatsApp Business app or Platform?

Last checked: 2026-12-22. Sources at the end. Meta changes features and prices often: re-check before quoting.

## The three options

| | **WhatsApp Business app** | **Platform, direct (Cloud API from Meta)** | **Platform through a Business Solution Provider (BSP)** |
|---|---|---|---|
| Cost | App free. Optional paid extras where offered: business broadcast credits, Meta Verified | Meta's per-message rates only; you build or host everything | Meta's rates plus the provider's subscription or markup |
| Who answers | Owner phone plus a few linked devices | Your own software or inbox | The provider's shared team inbox |
| Sending to many | Broadcast lists to people who saved your number; paid business broadcasts in some markets, with a rolling 30-day sending limit | Approved templates to opted-in contacts, within the messaging limit | Same as direct, with a campaign screen |
| Automation | Greeting, away, quick replies, labels; Meta Business Agent where available | Anything via API: bots, Flows, webhooks, CRM sync | No-code flow builders, CRM and store plug-ins |
| Set-up effort | 15 minutes | Developer needed | Hours to days; no developer for most |
| Best for | Solo owners and small teams, up to a few dozen chats a day | Companies with developers and their own CRM | Most growing businesses moving off the app |

## When to move up from the app

Move to the Platform when at least one is true, and say which one:
1. More people need to answer the same number than linked devices handle comfortably, or chats get lost between staff.
2. Messages must go out automatically from another system: order confirmations, shipping updates, booking reminders, payment links, OTPs.
3. Regular sends to opted-in customers exceed what app broadcasts allow, or need per-customer variables.
4. A bot, Flows (in-chat forms) or a CRM/store integration is needed.
5. The business needs reports by agent, response time and outcome.

Stay on the app when chats are mostly one-to-one, volumes are small, and the main problem is discipline (late replies, no follow-up): fix that first with quick replies, labels and a daily routine.

Volume rule of thumb (an estimate, not a Meta rule): fewer than about 50 business-initiated messages a day and one or two people answering → app. Thousands of messages a month with order updates → Platform.

## Choosing a BSP (criteria, not brands)

Meta lists official partners in its partner directory. Compare providers on:

| Criterion | Ask |
|---|---|
| Official status | Is it a Meta Business Partner/Tech Provider? Does it use the official Cloud API? (Unofficial "APIs" that automate the normal app get numbers banned.) |
| Pricing | Is Meta's fee passed through at cost or marked up? Monthly fee per seat or per number? Charges for inbound or service messages? Minimum commitment? |
| Data and exit | Can you export contacts, opt-in records, chat history and templates? Can you move the number to another provider? |
| Inbox | Shared inbox, assignment, labels/tags, internal notes, response-time reports, mobile app for staff |
| Automation | Menu and flow builder, Flows support, AI agent options with human handover |
| Integrations | Your store, booking tool, CRM, payment gateway (UPI in India, Pix in Brazil) |
| Local support | Support hours in your time zone and language; invoices in your currency with local tax |
| Compliance | Opt-in capture and storage, opt-out handling, data location (GDPR, LGPD, DPDP) |

Get two quotes and model a month with the cost formula in templates-and-pricing.md before signing.

## Migration notes (app → Platform)

- **Same number, two ways:** (a) move the number fully to the Platform (it leaves the app); or (b) **coexistence**, offered by many providers through Meta's embedded sign-up: a number already on the Business app is connected to the Cloud API and keeps working in the app. Provider docs say app messages stay free, API messages are charged, and the app must stay in use (one provider says opened at least every 13 days). A number already on the API cannot be switched into coexistence. Country and feature availability varies: check with Meta's docs or the provider (provider docs only; Meta's own page not checked). App business broadcasts are not supported on Platform-connected numbers.
- **Before moving:** export or back up chats you need; write down quick replies, labels and catalog items; tell regular customers nothing changes for them.
- **Meta Business portfolio:** create or reuse one, add a payment method (service messages beyond the free tier stop delivering without one), and start business verification early: it unlocks the higher messaging limit.
- **Display name:** reviewed again on the Platform; keep it consistent with the brand on the website and signboard.
- **Opt-in:** a contact list from the app is not automatically opted in to templates. Collect or confirm opt-in before the first marketing send (see sms-whatsapp for consent wording by region).
- **Start slow:** first templates go to recent, high-intent customers; scale over 1–2 weeks while the quality rating stays green.
- **New number instead:** possible, but customers must save it again and old links, QR codes and Business Profile entries need updating.

## Sources (Last checked: 2026-12-22)

- Pricing and windows: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Messaging limits: https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits
- Business broadcasts in the app, credits: https://faq.whatsapp.com/1929088107774985
- Business broadcasts can't be sent (limits, Platform numbers not supported): https://faq.whatsapp.com/1655751878365653
- Meta Business Agent launch (June 2026): https://about.fb.com/news/2026/06/meta-business-agent/
- Coexistence (provider documentation, as an example of how it is described; confirm with Meta): https://docs.360dialog.com/docs/hub/embedded-signup/whatsapp-coexistence
