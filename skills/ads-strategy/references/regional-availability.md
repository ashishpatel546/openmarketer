# Platforms by Region, Local Paths and Sensitive Categories

OpenMarketer's own notes. Platform availability and ad policies change often: **check the current state before recommending**, and say so in the plan. The region-playbook skill (when installed) goes deeper per country.

## Availability and regional alternatives

| Region | Notes | Alternatives worth considering |
|---|---|---|
| India | TikTok has been banned since June 2020, so TikTok Ads are not an option for Indian audiences. Strong mobile and WhatsApp usage; UPI-led checkout. | Instagram Reels and Facebook (Meta), YouTube Shorts and Google (Search, Demand Gen, PMax), Moj, ShareChat and Josh for regional-language short video (check their current ad products), Amazon Ads and Flipkart Ads for marketplace sellers. |
| Mainland China | Google, Meta and TikTok are not accessible. | Baidu (search), Douyin (the Chinese counterpart of TikTok), WeChat, Weibo, Xiaohongshu; usually needs a local entity or agency. |
| Russia | Google and Meta ad sales are suspended or restricted; check current sanctions and platform status. | Yandex Direct, VK Ads. |
| South Korea | Google is used but Naver leads search. | Naver Search Ads, Kakao (KakaoTalk) ads. |
| Japan | Google leads, but local portals and messaging matter. | Yahoo! JAPAN ads, LINE ads. |
| Czechia | Local search engine with real share. | Seznam (Sklik). |
| Latin America | WhatsApp is the default channel for conversations with businesses; Meta click-to-WhatsApp works well. | Mercado Libre Ads for marketplace sellers; Google and Meta otherwise. |
| Europe (EU/EEA, UK) | All major platforms available. Consent rules (GDPR, ePrivacy, Consent Mode v2) affect measurement; political and social-issue ads face stricter rules (check each platform's current EU policy). | Microsoft Advertising has a meaningful share on desktop; local marketplaces (for example Allegro in Poland, bol in the Netherlands). |
| Middle East | Snapchat has a large audience in Gulf countries. | Snapchat Ads alongside Meta and Google. |

Microsoft Advertising, LinkedIn and X are available in most markets but reach differs widely; check audience size in the platform's planner before budgeting.

## Local business paths

For a shop, clinic, salon, restaurant, tutor or service area business, the goal is calls, chats, visits and bookings, not website sessions.

**Google**
- Search campaign with a tight radius or listed localities, plus **call assets** and **location assets** (location assets need a linked Google Business Profile; business-profile skill).
- Google stopped letting advertisers create new Call-only (Call) campaigns in February 2026; existing ones were set to keep serving until February 2027. Use Search with call assets instead. Verify current status.
- Track calls (call assets' calls from ads, website call conversions where available) and directions; see the analytics-tracking skill's `google-ads-conversions.md`.
- Performance Max for store goals exists but needs a linked profile and volume; not a first campaign for a small budget.
- Local Services Ads (pay per lead) exist only in some countries and categories; check whether the client's country and category are covered.

**Meta (Facebook and Instagram)**
- **Click-to-WhatsApp ads** (Engagement or Leads objective, messaging destination WhatsApp). The strongest default in India, LATAM, Indonesia and much of Africa and the Middle East, where customers already message businesses. Needs a WhatsApp Business number linked to the Page.
- **Call ads** (a "Call now" button). Make sure someone answers during ad hours; schedule ads to business hours.
- Local radius targeting around the location; Instant Forms for appointment requests.
- Track WhatsApp conversations started and calls; measure qualified chats (booked, bought) in a simple sheet the user fills weekly.

## Small-budget path

For budgets like ₹5,000 to ₹25,000, €200 to €500 or US$200 to $500 a month:
- One platform, one campaign. Do not split across platforms.
- Pick by intent: people actively search for the service → one Google Search campaign with a few exact and phrase keywords and a tight location; demand must be created or the business is visual or local → one Meta campaign, often click-to-WhatsApp or call.
- Expect few conversions and slow learning. Smart bidding thresholds will not be met; use manual or click-based bidding with caps on Google, and broad targeting with 3 to 4 ads on Meta.
- Judge over 4 to 8 weeks. Track every call and chat by hand if needed.
- Spend first on fixing the basics that make the money work: Google Business Profile, a fast landing page or WhatsApp catalogue, reviews.

## Policy-sensitive categories (caution)

Ads in these areas face restrictions, certifications, or special ad category rules, and they vary by country. Add a caution note to any plan touching them and ask the user to check the platform's current policy for their country:

- **Health and medicine:** prescription drugs, clinics, supplements, weight loss, before/after claims, cosmetic procedures. Some countries need certification (for example online pharmacies); professional bodies may limit claims (for example medical councils on testimonials).
- **Finance:** loans, credit, insurance, crypto, investments. Many platforms require financial services verification or local registration (for example regulator registration in the UK, India and the EU).
- **Housing, employment and credit:** Meta and Google restrict targeting (age, gender, postcode) for these in the US and some other regions; Meta's special ad categories apply.
- **Others:** gambling, alcohol, dating, political and social-issue ads, legal services, education claims (guaranteed results), real estate.

This is planning guidance, not legal advice.
