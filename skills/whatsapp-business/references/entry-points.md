# Entry points: every way a customer starts a chat

Last checked: 2026-12-22. Sources at the end.

## wa.me links

Format:

```
https://wa.me/<number>?text=<URL-encoded message>
```

- `<number>`: full international number, **digits only**: country code + number, no `+`, spaces, brackets, dashes or leading zero. India `919876543210`, Brazil `5511987654321`, Indonesia `6281234567890` (drop the leading 0 of `0812…`), Mexico `5215512345678` or `525512345678` (test both on a phone).
- `text`: optional prefilled message, URL-encoded (UTF-8 percent-encoding). Spaces → `%20`, line break → `%0A`, `?` → `%3F`, `&` → `%26`, `#` → `%23`. Non-Latin scripts (Devanagari, Arabic, Thai) and accents (ã, ç) must be percent-encoded; most link builders do it. Encode with a standard function (`encodeURIComponent` in JavaScript, `urllib.parse.quote` in Python), never by hand.
- The app's own short link (Business tools → Short link) gives a `wa.me/message/…` code with a set message; fine for print, but one per business, so it can't separate sources.
- `wa.me/<number>` without text works too; a catalog link is `wa.me/c/<number>`.
- Test every link on Android and iPhone before printing.

Example (Hindi, coaching institute, source code `WEB`):
```
Text:  नमस्ते, मुझे NEET बैच की फ़ीस जाननी है (WEB)
Link:  https://wa.me/919876543210?text=%E0%A4%A8%E0%A4%AE%E0%A4%B8%E0%A5%8D%E0%A4%A4%E0%A5%87%2C%20%E0%A4%AE%E0%A5%81%E0%A4%9D%E0%A5%87%20NEET%20%E0%A4%AC%E0%A5%88%E0%A4%9A%20%E0%A4%95%E0%A5%80%20%E0%A4%AB%E0%A4%BC%E0%A5%80%E0%A4%B8%20%E0%A4%9C%E0%A4%BE%E0%A4%A8%E0%A4%A8%E0%A5%80%20%E0%A4%B9%E0%A5%88%20%28WEB%29
```
(The number is a dummy; use the business's real one.)

**Script:** `python3 scripts/wa_link.py` (in the whatsapp-business folder) cleans the number (`--country-code 91` for national numbers with a leading 0), percent-encodes the text in any script, appends the source code as ` (CODE)`, and in batch mode (`--csv` with `source, message`) writes one link per entry point, with QR PNG or SVG files when `segno` is installed (otherwise it prints the link for any QR generator). Test the links on a phone as above.

## Source codes in prefilled text

WhatsApp passes no referrer or UTM into the chat. To count where chats come from, give each entry point its own prefilled text with a short code the customer won't mind sending: `(WEB)`, `(GBP)`, `(IG)`, `(QR-SHOP)`, `(FLYER-OCT)`. Staff apply the matching label, or a Platform inbox reads it automatically. Customers can delete it, so treat counts as a minimum.

## Entry-point plan

| Entry point | How | Notes |
|---|---|---|
| Website | Floating button and contact page link to `wa.me` with `(WEB)`; track the click as `whatsapp_clicked` | Placement and wording: **cro**; event set-up: **analytics-tracking** |
| Google Business Profile | Edit profile → Contact → Chat → WhatsApp → paste the `wa.me` link with `(GBP)` | Needs a verified profile; availability varies by country; Google's old chat ended in 2024; Google shows no chat-click metrics. See **local-seo** |
| Instagram | WhatsApp button on the professional profile (linked number) and a `wa.me` link in bio with `(IG)` | Reels and stories with "DM on WhatsApp" calls to action |
| Facebook Page | WhatsApp button on the Page | Same linked number |
| Click-to-WhatsApp ads | Facebook/Instagram ads that open a chat with a prefilled message | Messages from these ads on the mobile app open a free entry point window on the Platform (templates-and-pricing.md). Plan and budget: **meta-ads** |
| QR codes | Counter, receipts, packaging, delivery boxes, visiting cards, posters, vehicle | Encode a `wa.me` link with a source code; print large (2 cm+), with a line of text ("Scan to WhatsApp us") |
| Email signature, invoices, SMS | `wa.me` link | |
| Marketplaces and directories | Only where the platform allows contact links | Many marketplaces forbid moving buyers off-platform |
| Phone calls | "Send us a WhatsApp at the same number" in the IVR or on hold | |

## Measuring results

1. **Clicks:** UTM-tag the *page* the button is on (from ads, emails, social) so analytics shows which campaigns brought visitors who clicked WhatsApp. Count `whatsapp_clicked` as intent, not as a chat (see **analytics-tracking**, **utm-attribution**).
2. **Chats by source:** weekly count of labels per source code.
3. **Pipeline:** chats → quoted → won → paid, from labels or the inbox's tags. Conversion rate per source.
4. **Revenue:** note the order value when moving a chat to `Won`; a simple sheet with date, source, value is enough.
5. **Speed:** median first-reply time; chats unanswered after 24 hours.
6. **Ads:** for click-to-WhatsApp, cost per conversation and cost per won chat, not only cost per click.

## Sources (Last checked: 2026-12-22)

- Click-to-chat help: https://faq.whatsapp.com/5913398998672934 (page body not readable on this date; the `wa.me/<number>?text=` format is long-standing and documented there)
- Google Business Profile chat with WhatsApp or SMS: https://support.google.com/business/answer/15013580 and changes to chat: https://support.google.com/business/answer/14919056
- Adding WhatsApp to Google Business Profile (WhatsApp help): https://faq.whatsapp.com/712818078160617
- Free entry point window: https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing
- Click-to-WhatsApp ads: https://developers.facebook.com/documentation/ads-commerce/marketing-api/ad-creative/messaging-ads/click-to-whatsapp
