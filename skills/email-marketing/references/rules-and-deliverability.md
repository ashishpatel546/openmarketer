# Email rules and deliverability by region

A plain summary of what to check before sending marketing email. It is not legal advice: laws change, and each business should confirm its set-up with someone qualified in its markets.

## Deliverability basics (every market)

- **Authenticate the sending domain:** SPF, DKIM and DMARC. Since 2024, Gmail and Yahoo require all three (DMARC at least `p=none`) for bulk senders, plus a **one-click unsubscribe** header and a visible unsubscribe link, and they expect the spam-complaint rate to stay well under 0.3% (aim under 0.1%).
- **Send from your own domain,** not a free mailbox address. Warm up a new domain or IP gradually.
- **Send to people who asked.** Bought or scraped lists damage the domain's reputation for every future send.
- **Clean the list:** remove hard bounces at once, and stop mailing people who haven't opened or clicked in 6–12 months after a re-engagement attempt.
- **Open rates are inflated** by Apple Mail Privacy Protection (since 2021). Judge by clicks, replies, conversions and unsubscribes.
- **Plain, light emails** (little HTML, few images, one link domain) land in the inbox more often than heavy templates.

## Consent and content rules by region

| Region | Main rules | What it means in practice |
|---|---|---|
| **United States** | CAN-SPAM Act | Opt-out model: you may email without prior consent, but every marketing email needs a truthful sender and subject, a postal address, and a working unsubscribe honoured within 10 business days |
| **European Union** | GDPR + ePrivacy rules (national laws) | Prior opt-in consent for marketing email to individuals, with narrow "soft opt-in" exceptions for existing customers in many countries. Unticked boxes, records of consent, easy withdrawal |
| **United Kingdom** | UK GDPR + PECR | Consent, or the soft opt-in for existing customers buying similar products who were given an opt-out at collection and in every email |
| **Canada** | CASL | Express or (time-limited) implied consent, sender identification, postal address, unsubscribe in every message, processed within 10 business days |
| **Australia** | Spam Act 2003 | Consent, sender identification, functional unsubscribe |
| **India** | DPDP Act 2023 (rules phasing in from November 2025) and the IT Act | Consent that is free, specific, informed and unambiguous, with a notice in clear language and easy withdrawal. Keep consent records; check which DPDP obligations are in force when you launch |
| **Brazil** | LGPD | A legal basis (usually consent) for marketing; easy withdrawal; sender identified |

**Across several markets,** apply the strictest rule to everyone, or record each subscriber's country and consent type.

## Language and local details

- Send in the subscriber's language. Store the language at sign-up; don't guess from the country.
- Localise dates, currency, phone formats, holidays and sending times (the recipient's time zone).
- Non-Latin scripts: test rendering in Gmail, Outlook and the phone mail apps your customers use; set the right `lang` attribute in the HTML.
