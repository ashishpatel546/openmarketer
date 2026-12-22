# Account safety: bans, restrictions and quality

Last checked: 2026-12-22. Sources at the end. Only WhatsApp (Meta) can ban or unban an account; no third-party service can remove a ban, whatever it claims.

## Why numbers get blocked or banned

| Cause | What it looks like |
|---|---|
| Messaging people who didn't ask | Bought or scraped lists, "everyone in my phone", group members messaged one by one |
| Many users blocking or reporting | Promotions too often, no opt-out, no sender name |
| Unofficial tools | "WhatsApp API" tools that automate the normal app, modified WhatsApp apps, browser bulk senders, auto-adders to groups |
| Bulk or automated sending from the app | The same message pasted to hundreds of chats; many new chats from a new number |
| Adding people to groups without consent | Members leave and report |
| Prohibited goods or services | Meta Commerce Policy and Business Policy: weapons, drugs, adult content, some financial and health claims, gambling where restricted |
| Impersonation or misleading profile | Another brand's name or logo, fake "official" claims |
| Platform policy breaches | Wrong template category on purpose, sending without opt-in, general-purpose AI bot (see automation-and-bots.md) |

## How to avoid it

1. Message only people who contacted you or opted in; keep the opt-in record.
2. Name the business in the first line; offer an easy opt-out on every promotion.
3. Cap promotions (sms-whatsapp suggests 1–2 marketing messages a month per segment on WhatsApp).
4. New number: start with replies and a few known customers; increase sends gradually.
5. Official products only: the Business app, or the Platform directly or through a Meta partner.
6. Keep the profile truthful and complete; don't change the display name often.
7. Platform: watch the quality rating and template status in WhatsApp Manager after every send; pause a template that turns yellow.
8. App broadcasts: reports and blocks first trigger a warning, then a 3-day broadcast suspension that can't be appealed and lifts automatically; repeated suspensions last longer. Treat a warning as a stop signal.

## If it happened

### WhatsApp Business app
- Open the app. If there's a **Request a review** option, use it and explain briefly (what the business does, how customers contact you, that messages go to people who asked). Only one number per appeal. Track the status in the app.
- No review option → the ban is final. Don't try to evade it with new numbers and the same behaviour; fix the cause first.
- Broadcast-only suspension: wait for the time shown in the app; you can still chat.

### Platform
- **Quality yellow/red or "Flagged":** stop marketing sends, find the template and audience with blocks, fix (consent, frequency, relevance, opt-out). If quality doesn't recover in about 7 days, the messaging limit can drop a level.
- **Template paused or recategorised:** edit or appeal (60 days for category reviews).
- **Account or number restricted/disabled:** Meta Business Suite / Business Support Home → Account quality → the restricted asset → Request review. Your provider can escalate but can't decide.
- **Business verification rejected:** resubmit with documents whose legal name and address match the portfolio exactly.

Record the incident in `findings.md` as `critical` with the cause and the fix.

## Sources (Last checked: 2026-12-22)

- About account bans on the WhatsApp Business app: https://faq.whatsapp.com/723378546580115 (page body not readable on this date; the review-request flow is from the search snippet: unverified — check)
- About account bans (general; only WhatsApp can ban or unban): https://faq.whatsapp.com/465883178708358
- Business broadcasts suspension rules: https://faq.whatsapp.com/1655751878365653
- Quality rating and messaging limits: https://www.facebook.com/business/help/896873687365001 and https://developers.facebook.com/documentation/business-messaging/whatsapp/messaging-limits
- Template categorisation enforcement: https://developers.facebook.com/documentation/business-messaging/whatsapp/templates/template-categorization
- WhatsApp Business Policy and Commerce Policy: https://business.whatsapp.com/policy (not re-read on this date: unverified — check)
