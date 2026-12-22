# Automation, bots and handover

Last checked: 2026-12-22. Sources at the end.

## Pick the lightest tool that works

| Need | Tool | Product |
|---|---|---|
| Same 5–10 questions every day | Quick replies + greeting with a numbered menu | App |
| Customers pick a topic before a person answers | Reply buttons (up to 3) or a list menu | Platform |
| Collect details: booking, admission enquiry, quote, address | **WhatsApp Flows** (in-chat form screens) | Platform |
| Answer open questions from the business's own facts, 24/7 | AI agent (Meta Business Agent, or the provider's AI) with handover | App (where available) or Platform |
| Order, booking or payment updates | Utility templates triggered by the store or booking system | Platform |

Rule: a menu is enough when 80% of chats fall into a handful of topics. Add an AI agent only when questions vary a lot, someone maintains its knowledge, and there's a person to take over.

## Menu design

- First message: one line of who you are, then 3–5 choices. Last choice always "Talk to a person".
- Buttons: titles up to 20 characters, in the customer's language; no jargon.
- Each branch ends in an action (link, catalog item, Flow, booking) or a handover; never a dead end.
- Keep the menu to two levels. Accept typed answers too ("1", "fees", "price").

## WhatsApp Flows

Multi-screen forms inside the chat: dropdowns, date pickers, text fields, checkboxes. Good for appointment booking, admission or course enquiries, lead qualification, quotes, surveys and sign-ups with opt-in. Send a Flow inside the service window, or attached to a template. Keep it under about 5 screens; ask only what you will use; store answers in the CRM or a sheet. Personal data rules still apply.

## AI agents and Meta's policy

- **General-purpose AI assistants are barred.** Meta's WhatsApp Business Platform terms (section on AI Providers) prohibit providers of AI technology (large language models, generative AI platforms, general-purpose assistants) from using the Platform where that AI is the main thing offered. Reported effective dates: 15 October 2025 for new users, 15 January 2026 for existing ones. Where law requires access, AI providers may operate. Separate AI-provider rates apply in Brazil (from 11 March 2026) and the UK (from 15 December 2026); Italy and the other EU countries were charged until 12 May 2026 and have not been since 13 May 2026; Türkiye (from 15 October 2026) has no charge. Check Meta's AI-provider pricing page.
- **Business use is allowed.** A business may use AI to answer questions about its own products and services, sales and support, including through an AI company acting as its Solution Provider.
- **Data:** Platform data can't be used to train or improve AI models in general; fine-tuning only for the business's exclusive use.
- **Meta Business Agent:** Meta's own AI agent for businesses, announced on 3 June 2026 as expanding globally, starting with a select group of businesses on the WhatsApp Business app (and Instagram, Messenger and Business Suite); larger businesses use the separate Meta Business Agent Platform. Platform use is charged per token (USD 2 per million tokens at last check, about 4-5 US cents a message). Getting started in the app is free; paid subscriptions were announced without prices. Check availability in the app.

### Rules for any AI agent

1. Answer only from approved facts: prices, timings, fees, policies, catalog. If unsure, say so and hand over.
2. Never promise discounts, refunds, delivery dates, results (exam ranks, medical outcomes) it can't guarantee.
3. Tell customers they are talking to an automated assistant, and how to reach a person.
4. No collection of sensitive data it doesn't need (ID numbers, health details, card numbers).
5. Review 20 random conversations a week; fix wrong answers at the source.
6. Watch costs: per-token agent billing and service messages beyond the free tier both add up.

## Human handover

- Triggers: customer types "agent", "human", "person" (in their language too), taps "Talk to a person", the bot fails to understand twice, complaints and refunds, high-value orders, angry tone.
- Pass context: the customer's choices, order or enquiry number, language. Customers should not repeat themselves.
- Tell them the wait: "Someone from our team will reply within 15 minutes (9 am–8 pm)". Outside hours, say when.
- If the reply comes after 24 hours, the window has closed: on the Platform a utility template is needed to restart.

## Response-time norms

Customers expect chat-speed answers. Targets to set (common practice, not a Meta rule): first reply within 5–15 minutes during business hours, an away message outside hours, and every enquiry closed or followed up within 24 hours. Measure: median first-reply time per agent (Platform inbox reports, or a weekly sample count on the app). Late replies are the most common cause of lost WhatsApp sales.

## Team inbox options (categories, not brands)

- **App with linked devices:** a few staff on one number; no assignment or reports.
- **Shared inbox from a BSP:** assignment, tags, notes, reports, chatbot builder.
- **CRM or helpdesk with a WhatsApp channel:** when sales or support already live there.
- **Store or booking platform plug-in:** order and booking updates from the system of record.
- **Own build on the Cloud API:** for companies with developers.

## Sources (Last checked: 2026-12-22)

- Meta Terms for WhatsApp Business Platform (AI Providers section, last updated 23 September 2026): https://www.facebook.com/legal/Meta-Terms-for-WhatsApp-Business-Platform
- AI provider pricing by country: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing/ai-providers
- Reporting on the October 2025 terms change and 15 January 2026 date: https://techcrunch.com/2025/10/18/whatssapp-changes-its-terms-to-bar-general-purpose-chatbots-from-its-platform/
- Meta Business Agent: https://about.fb.com/news/2026/06/meta-business-agent/ and pricing at https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Reply buttons: https://developers.facebook.com/documentation/business-messaging/whatsapp/messages/interactive-reply-buttons-messages
- Flows: https://developers.facebook.com/documentation/business-messaging/whatsapp/flows (not re-read on this date: unverified — check current limits)
