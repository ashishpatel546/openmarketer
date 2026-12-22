# Templates, pricing, windows, quality and limits (Platform)

Last checked: 2026-12-22. Sources at the end. This applies to the WhatsApp Business **Platform** (Cloud API), not the free app. Meta changes these rules several times a year: re-open the pricing page before giving any number to a client, and write the date of the rate card next to every estimate.

## Message categories

Every message the business sends is charged (or not) by its category and the recipient's country code. User messages to the business are always free.

| Category | Template? | What qualifies | Examples |
|---|---|---|---|
| **Marketing** | Yes | Anything promotional, awareness, retargeting, or unclear | Offers, launches, back in stock, cart reminders, win-back, "Congratulations!" with nothing else |
| **Utility** | Yes | Non-promotional, tied to the user's own request or account, or critical to them | Order confirmation, shipping, appointment or class reminder, payment receipt, fee due |
| **Authentication** | Yes | One-time passcodes only, from the template library, with an OTP button | Login or verification code. No URLs, media or emojis; parameters up to 15 characters |
| **Service** | No (free-form) | Any reply inside the 24-hour customer service window | Answers, photos, quotes, catalog messages, buttons and lists |
| **Meta Business Agent** | No | Replies written by Meta's own AI agent | Charged per token (see pricing) |

**Categorisation rules that catch people:**
- Utility + any promotion = **marketing** (an order update with a coupon; a feedback survey with a discount).
- Since 9 April 2025, a template submitted as utility that Meta judges marketing is approved **as marketing**. Meta also re-reviews approved templates, usually with 1 day's notice (none for businesses already warned for misuse). Repeated misclassification brings rate limits (7+ days), forced recategorisation (7 or 30 days) and portfolio-level restrictions (30 days).
- Marketing or utility templates that are really OTPs are **rejected** and can't be appealed.
- Appeal a category within **60 days** of creation or of the change, in Business Support Home.

## Approval tips

- Brand name in the first line; customers often haven't saved the number.
- Realistic sample values for every variable (`{{1}}` = "Priya", not "name"). Vague samples are a top rejection reason.
- Don't start or end the body with a variable, don't put two variables side by side, and keep plenty of fixed text around variables (long-standing Meta guidance; check the current template guidelines).
- One clear purpose per template. No misleading urgency, no prohibited goods (Meta Commerce Policy), no requests for full card numbers or passwords.
- Separate templates per language; submit each language under the same name.
- Marketing templates: include an opt-out button ("Stop offers") or footer. An easy opt-out costs less than blocks.
- New or low-quality marketing and utility templates are **paced**: Meta holds part of a send to collect feedback first. Bad feedback pauses the template.

## Pricing model (as of 2026-12-22)

- **Per-message pricing since 1 July 2025** (replaced conversation-based pricing). Charged only when delivered. One charge per message at most.
- **Rate = category × recipient's country code.** Each market has its own rate; marketing is the most expensive category everywhere. Rates are published in USD (and some local currencies) on Meta's pricing page as downloadable rate cards. Rates change on set dates (40 rates changed on 1 October 2026; changes on **1 January 2027** include USD decreases for India and Indonesia and increases for Colombia's utility, authentication and service rates).
- **Volume tiers:** only utility and authentication, per market, across the whole business portfolio, reset monthly. Marketing has no tiers; the Marketing Messages API offers a maximum price per delivery.
- **Service messages:** the first **1,000 per business phone number per month are free** (no rollover). From **1 October 2026** service messages beyond that are charged. Accounts without a payment method may have service messages stop delivering.
- **Utility inside an open customer service window:** free from 1 July 2025, **charged from 1 October 2026**.
- **Meta Business Agent:** USD 2.00 per million tokens (input and output), roughly 4–5 US cents per typical message by Meta's own estimate; no free tier or volume tiers.
- **AI providers** (general-purpose assistants allowed only where law requires it): separate service-message rates in some countries (see automation-and-bots.md).
- Government and non-profit exemption for service messages beyond the free tier through 31 December 2027 (eligible organisations only).
- Business-initiated calls are priced separately (Calling API).

### Windows

- **Customer service window:** 24 hours from the user's latest message or call; each new message resets it. Free-form (non-template) messages only inside it. Outside it, only templates.
- **Free entry point window:** when a user messages from a **click-to-WhatsApp ad** on the Android or iOS app (not desktop or web) and the business replies inside the 24-hour window, a window of **up to 7 days** opens. Marketing, utility, authentication and service messages are free during it; Meta Business Agent messages are still charged. Shared across all accounts on that number. Check actual expiry in delivery data.

### Monthly cost formula

```
monthly cost ≈ Σ per recipient country:
    marketing deliveries × marketing rate
  + utility deliveries (in or out of window) × utility rate (after volume tier)
  + authentication deliveries × authentication rate (after volume tier)
  + max(0, service messages − 1,000 × business numbers) × service rate
  + Meta Business Agent tokens ÷ 1,000,000 × USD 2.00
  − anything sent inside free entry point windows
  + provider (BSP) fees: subscription, seats, markup
```

Worked shape (fill the rates yourself from the rate card, dated): "20,000 messages a month" → split it first, for example 8,000 marketing + 9,000 utility + 3,000 service replies, then apply the rates. Always show the split; the category mix matters more than the total. Model the cost per order or lead recovered, not only the bill. Convert to local currency at the rate card's currency.

## Quality rating and messaging limits

- **Phone number quality rating** (green/high, yellow/medium, red/low) reflects recent user feedback: blocks, reports and their reasons. A low rating flags the number; if it doesn't recover within about 7 days, the messaging limit can drop a level. Template quality is rated separately.
- **Messaging limit:** the number of **unique users** a business portfolio can reach with templates **outside** a customer service window in a moving 24 hours. Shared by all numbers in the portfolio.
  - 250 for new portfolios.
  - 2,000 after a scaling path: business verification (yourself or through the partner), or 2,000 delivered high-quality templates to unique users outside windows within 30 days; Meta then reviews quality and approves or denies.
  - 10,000 → 100,000 → unlimited by automatic scaling, based on quality and how much of the current limit is used.
  - Check it in WhatsApp Manager → Account tools → Messaging limits.
- **Per-user marketing limits:** Meta caps how many marketing templates one person receives from all businesses; blocked sends fail with an error and should not be retried for 24 hours. Meta has not been delivering marketing templates to US (+1) numbers (recorded 2026-10; unverified on this date — check the per-user limits page).

## Opt-in (Meta's minimum)

Before messaging someone: their number, and their confirmation that they want messages from **this business**. The opt-in must name the business, say clearly that they are opting in, and follow local law. It can be collected by website form, SMS, IVR, in person, on paper or in a WhatsApp chat. Keep a record. Regional consent law and wording: **sms-whatsapp**.

## Interactive and commerce messages

- **Reply buttons:** up to 3, titles up to 20 characters, body up to 1,024 characters.
- **List messages:** up to 10 rows in sections (row titles short); check the current limits page.
- **Catalog messages:** single-product, multi-product and full-catalog messages from a Meta commerce catalog.
- **WhatsApp Flows:** in-chat forms and screens (bookings, lead forms, surveys, sign-ups); see automation-and-bots.md.
- **Payments in chat:**
  - **India:** Payments API with `order_details` invoice messages: UPI (any UPI app) in all modes; cards, NetBanking and wallets through gateway deep integration (named gateways only) or Enhanced Payment Links; payment links in one mode are limited-access. Usually set up through a partner.
  - **Brazil:** Payments API with dynamic Pix codes, payment links, boleto and one-click offsite card payments, plus order details and payment-request templates. A "Pix with redirect" experience is rolling out gradually.
  - **Elsewhere:** send a payment link from your gateway inside the chat. Check Meta's payments docs for new markets.

## Sources (Last checked: 2026-12-22)

- Pricing, windows, 2026 and 2027 changes, Meta Business Agent rate: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Service and utility changes (Oct 2026): https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/non-template-messages
- Template categorisation and enforcement: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization
- Template pacing: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-pacing
- Messaging limits: https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits
- Per-user marketing limits: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/marketing-templates/per-user-limits/
- Quality rating: https://www.facebook.com/business/help/896873687365001
- Opt-in: https://developers.facebook.com/documentation/business-messaging/whatsapp/getting-opt-in
- Reply buttons: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-reply-buttons-messages
- Payments India: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-in/overview
- Payments Brazil: https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/overview and https://developers.facebook.com/documentation/business-messaging/whatsapp/payments/payments-br/offsite-pix/
- Unverified — check: quality-rating details (help page body not readable on this date), list-message limits, US marketing restriction, variable-placement rules.
