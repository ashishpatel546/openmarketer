<!-- Adapted in part from thatrebeccarae/claude-marketing (MIT), skills/google-tag-manager/REFERENCE.md (Consent Mode v2 section). Regional notes are OpenMarketer's own. See CREDITS.md. -->
# Consent and Privacy by Region

How consent affects tracking setup, by region. **This is implementation guidance, not legal advice.** Laws, enforcement and platform policies change; tell the user to confirm their obligations with their own legal or privacy adviser, and to keep the privacy policy in step with what is actually tracked.

## Google Consent Mode v2

### The four parameters

| Parameter | Controls |
|---|---|
| `analytics_storage` | Analytics cookies (GA4) |
| `ad_storage` | Advertising cookies (Google Ads click attribution) |
| `ad_user_data` | Sending user data to Google for advertising |
| `ad_personalization` | Remarketing and personalised ads |

Google requires Consent Mode v2 signals for users in the EEA, the UK and Switzerland if the advertiser wants to keep using personalised ads, remarketing and some measurement features for those users (Google's EU user consent policy).

### Basic vs advanced

| | Basic | Advanced |
|---|---|---|
| On deny | Google tags do not load | Tags send cookieless pings without identifiers |
| Conversion modelling | Limited (general model) | Advertiser-specific modelling |
| Data for deniers | Lost | Partly recovered by modelling |

Upstream recommends advanced mode for DTC. Advanced mode sends cookieless pings before and without consent; some privacy advisers and regulators view that as needing care. Present both and let the user decide with their adviser.

### Order matters

```
1. Consent Initialization trigger → consent default (before any measurement tag)
2. CMP (consent banner) loads, reads stored choice or asks
3. User chooses → CMP calls gtag('consent', 'update', {...})
4. Google tags act on the updated state
```

Default for the EEA, UK and Switzerland (denied), with a short wait for the banner:

```javascript
gtag('consent', 'default', {
  ad_storage: 'denied', ad_user_data: 'denied',
  ad_personalization: 'denied', analytics_storage: 'denied',
  wait_for_update: 500,
  region: ['AT','BE','BG','CY','CZ','DE','DK','EE','ES','FI','FR','GR','HR','HU',
           'IE','IS','IT','LI','LT','LU','LV','MT','NL','NO','PL','PT','RO','SE',
           'SI','SK','GB','CH']
});
// A second default without `region` sets the rest of the world.
// Whether that should be 'granted' depends on local law (see the table below).
```

Optional: `gtag('set', 'url_passthrough', true)` keeps ad click IDs in URLs when `ad_storage` is denied; `gtag('set', 'ads_data_redaction', true)` redacts ad data when denied.

**Use a certified CMP** (Google lists certified consent management platforms) via its GTM community template, not hand-written Custom HTML. For IAB TCF users, upstream notes TCF v2.3 replaced v2.2 as of 28 February 2026; check that the CMP is on the current version.

### Checking it works

In GTM Preview, the Consent tab shows the state at each event. In the network tab, the `gcs` parameter on GA4 requests shows it: `G100` both denied, `G110` ad granted / analytics denied, `G101` ad denied / analytics granted, `G111` both granted. Test deny, accept and customise.

Meta, LinkedIn, TikTok and Microsoft tags do not read Google consent automatically: fire them only after the matching consent (a consent check on their GTM triggers, or the CMP's blocking). Microsoft UET has its own consent mode (`ad_storage`).

## By region

| Region | Main rules | What it means for tracking |
|---|---|---|
| EU/EEA | GDPR plus the ePrivacy rules on cookies | Prior opt-in for non-essential cookies and tags; reject as easy as accept; Consent Mode v2 for Google; record consent; DPA with vendors; data transfer basis for US tools |
| UK | UK GDPR and PECR | Similar to the EU; check the ICO's current guidance (some low-risk analytics exemptions have been discussed; verify before relying on them) |
| Switzerland | revised FADP | Google treats it like the EEA for consent signals |
| India | Digital Personal Data Protection Act 2023 (DPDP); the DPDP Rules were notified in November 2025 with a phased start (about 18 months for most duties); check the current status | Clear notice and consent for personal data, in plain language (English or a scheduled Indian language on request); consent as easy to withdraw as to give; registered Consent Managers may be used; verifiable parental consent for children's data and limits on tracking and targeted ads at children. Plan a consent banner and a notice even before the deadlines |
| USA | State laws (for example California CCPA/CPRA, and several other states); sector laws (health: HIPAA for covered entities; FTC actions on health pixels) | Usually opt-out: "Do Not Sell or Share" link, honour Global Privacy Control (GPC) signals in states that require it; avoid pixels on health or sensitive pages |
| Brazil | LGPD | Legal basis and transparency; consent for non-essential cookies is the safer default per ANPD guidance |
| Canada | PIPEDA; Quebec Law 25 | Quebec requires opt-in for tracking technologies that identify or profile |
| Others | Many countries have GDPR-like laws (for example South Africa POPIA, Singapore PDPA, Japan APPI, Australia's Privacy Act) | Check local rules; default to notice plus a consent banner where in doubt |

## Always, everywhere

- No personal data (emails, phones, names) in URLs, UTMs, event names or GA4 parameters. GA4's terms forbid sending PII.
- Hash personal data only where a platform's enhanced matching asks for it, and only with consent where required.
- Sensitive categories (health, finance, children, religion, sexuality) need extra care: avoid audience building from those pages.
- Set GA4 data retention deliberately (Admin, Data retention) and document it.
- Keep a simple record of what tags run, what they collect and under which consent; the reporting skill can include it in an audit.
