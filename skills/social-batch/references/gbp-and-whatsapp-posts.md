# Google Business Profile, WhatsApp and Telegram posts

Last checked: 2026-12-22. Each fact says whether it comes from the platform's own help page (**official**) or from third-party sources (**unverified**). Limits change; when a post is rejected or cut off, check the platform's current help page.

Limits for Instagram, Facebook, LinkedIn, X, YouTube, Pinterest and Threads are in the **social-media** skill's platform-limits reference.

## Contents
- [Google Business Profile posts](#google-business-profile-posts)
- [WhatsApp Status](#whatsapp-status)
- [WhatsApp Channels](#whatsapp-channels)
- [Telegram channels](#telegram-channels)
- [Sources](#sources)

## Google Business Profile posts

GBP posts show on the business's profile in Google Search and Maps. They are a cheap way to show a listing is active and to put offers and events in front of people already looking at the business. The **local-seo** skill covers the rest of the profile.

### Types (official)
| Type | Required | Optional | Notes |
|---|---|---|---|
| **Update** | a description or photo/video | photo, video, one action button with a link | Everyday news, tips, new services, holiday hours |
| **Offer** | title, start and end dates (and times) | description, photo, video, coupon code, link, terms | A "View offer" button is added automatically. Hotels cannot create offers |
| **Event** | title, start and end dates and times | description, photo, video, action button | Without times the event shows as lasting 24 hours on its dates |

### Rules (official)
- Posts older than **6 months are archived** unless they have a date range. Offers and events drop off after their end date, so plan a fresh post rather than relying on an old one.
- Posts go through review: only **Live** posts show; **Pending** and **Not approved** do not.
- **Phone numbers, emails and social handles in the text may get the post removed** if Google can't verify them. Use the "Call now" button, which uses the verified profile number.
- Content must be professional, family-friendly and link only to trusted sites. Businesses in regulated industries (alcohol, tobacco, gambling, financial services and others) may post, but not about the regulated products.
- You are responsible for the post complying with local law (health claims, price display rules and so on).

### Limits (unverified: third-party sources agree, not on Google's page)
- Text up to about **1,500 characters**; the first 1–2 lines show before "more", so lead with the point.
- Offer and event titles about **58 characters**.
- Buttons usually offered: Book, Order online, Buy, Learn more, Sign up, Call now. The exact list depends on the post type and business; take it from the post editor.

### What works for a small business
- 1 post a week is a sustainable rhythm; more is fine if there is real news.
- A real photo from the business (team, premises, work, product) beats a stock image or a text graphic. No text-heavy images.
- One action per post; the button carries the CTA.
- Use offers and events for dated things (a sale week, a workshop), and updates for everything else, including **holiday and festival opening hours** (also update the profile's special hours).
- Regulated professions (doctors, dentists, lawyers and others where `region.md` says so): updates only, factual and educational; no offer posts.
- No hashtags; they do nothing here. Write the way customers search ("teeth cleaning in Kothrud", not "#smile").

## WhatsApp Status

Status is the 24-hour story feature, shown in the Updates tab.

- **Disappears after 24 hours** (official).
- Seen by contacts who have saved the business number, subject to the business's status privacy settings. It reaches existing customers, not new ones. Viewer lists need read receipts on (unverified).
- Posted from the phone that holds the WhatsApp Business number (unverified); no scheduler imports it. Set a reminder per post.
- **Video length:** 60 seconds per clip was the long-standing limit; a rise to 90 seconds was reported rolling out in 2025 but we found no WhatsApp confirmation (unverified). Plan clips of 60 seconds or less; longer videos are split or trimmed.
- Vertical 9:16 (1080 × 1920 is a common recommendation, unverified). Short text on the image; the caption is a single line most people won't read.
- Good uses: today's slot availability, new stock, behind the scenes, a festival greeting, a reshared Reel, reminders. Keep it to 1–3 Status posts on posting days; a wall of 15 gets tapped past.
- Messages to individual customers and broadcasts are **sms-whatsapp** territory (consent, templates, frequency).

## WhatsApp Channels

A one-way broadcast feed people choose to follow, in the Updates tab.

- Reaches audiences of any size; followers opt in (official). Creating a channel and some features roll out gradually by country (official), so confirm the client can create one.
- Update types include text, photos, videos, stickers, polls and voice updates (polls and voice reported at launch in January 2024; unverified for every region).
- A verified badge is available through Meta Verified for businesses (official). Not needed to start.
- Character and video limits for channel updates: **not verified**; keep updates short (2–5 lines) and videos under a minute.
- No scheduler import we could verify; post by hand.
- Rhythm: 2–4 updates a week. Every update should be useful on its own (a tip, an offer, news). Invite followers from the Status, the shop counter (QR code) and the website.

## Telegram channels

- Message text up to **4,096 characters**; media captions up to **1,024 characters** (official, Telegram Bot API; app limits for Premium users can differ).
- The app can schedule messages (long-press the send button).
- Worth it where Telegram is a main broadcast channel, for example Russia and parts of the CIS (see the **social-media** skill's regional notes), or where the client's customers already follow channels.

## Sources
- Google, create and manage posts: https://support.google.com/business/answer/7342169
- Google, posts content policy: https://support.google.com/business/answer/7213077
- GBP character and title limits (third-party): https://whitespark.ca/google-business-profile-guide/google-posts/ ; https://support.buffer.com/article/557-using-google-business-profiles-with-buffer
- WhatsApp, create and share a status: https://faq.whatsapp.com/643144237275579/
- WhatsApp Status 90-second reports (unconfirmed): https://green-api.com/en/blog/2025/whatsapp-increases-status-length-to-90-seconds/
- WhatsApp, channels on the WhatsApp Business app: https://faq.whatsapp.com/809740894165112
- WhatsApp, verified channel: https://faq.whatsapp.com/2613314448830863/
- WhatsApp Channels polls and voice updates (launch coverage): https://techcrunch.com/2024/01/17/whatsapp-launches-voice-updates-and-polls-for-channels
- Telegram Bot API (sendMessage, sendPhoto): https://core.telegram.org/bots/api
