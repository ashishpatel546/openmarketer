<!-- OpenMarketer's own notes (no upstream source). General information, not legal advice. -->
# Repeat customers for local businesses, and regional rules

## Repeat customers (shops, clinics, salons, restaurants, trades)

Retention here means people coming back. Measure it first:

- **Repeat rate:** customers with 2+ visits in 6 or 12 months / all customers in that period.
- **Usual gap:** typical days between visits (haircut ~4-6 weeks, dental check-up ~6 months, car service ~6-12 months). A regular is "at risk" at about twice their usual gap.
- **Data you need:** a customer list with phone or email, last visit, what they bought, and consent to contact. A billing tool, booking app or a simple sheet is enough.

### Playbook

| Lever | How |
|---|---|
| Reminders at the natural interval | "Your AC service is due", "Time for your 6-month check-up", by the channel customers read (WhatsApp, SMS, email), with consent |
| Loyalty card | Stamp card or digital points; a head start (2 stamps on a 10-stamp card) raises completion (endowed progress effect); reward something they value, not a tiny discount |
| Prepaid packs and memberships | 10-class pack, annual maintenance contract, family plan; prepaid customers come back to use what they paid for |
| Follow-up after the visit | A thank-you and "how was it?" message the next day; fix problems privately before they become lost customers or bad reviews |
| Remember people | Notes on preferences (usual order, stylist, allergies) in the booking tool |
| Festival and birthday messages | Only with consent, not too often, with a genuine reason |
| Easy rebooking | "Book your next visit" before they leave; a booking link in every message |
| Win back lapsed regulars | Personal message after twice the usual gap: "We miss you" plus what's new; ask why if they don't return |
| Service recovery | A complaint handled fast and generously often creates a more loyal customer than no problem at all |

Referral asks fit naturally after a good visit (see the **referrals** skill).

## Subscriptions and recurring payments by region

| Market | What to know |
|---|---|
| India | Recurring card and UPI AutoPay mandates follow RBI's e-mandate framework: the customer registers the mandate, gets a pre-debit notification before each charge, and extra authentication applies above a set amount. Failed mandates are a big source of involuntary churn: offer a one-click UPI payment link as the fallback. Check current RBI limits. |
| Brazil | Pix Automático (launched 2025) supports recurring Pix; boleto and card are common fallbacks. Card instalments are common for annual plans. |
| Europe | SEPA Direct Debit for recurring euro payments (customers can request refunds of authorised debits within 8 weeks); strong customer authentication (3-D Secure) for many card payments: send customers a link to authenticate when required. |
| Mexico, others | Many customers pay by cash vouchers or transfers: plan renewal reminders and pay links, not only auto-debit. |

## Cancellation rules to check

- **Germany:** online contracts need a clearly labelled cancellation button ("Verträge hier kündigen") under § 312k BGB (since July 2022), and many contracts can be cancelled monthly after the minimum term.
- **EU generally:** consumer withdrawal rights; data retention and export rules under GDPR after cancellation.
- **UK:** DMCC Act 2024 subscription rules (phasing in) on reminders and easy exit.
- **US:** ROSCA requires simple cancellation for online subscriptions, plus state automatic-renewal laws. (The FTC's 2024 click-to-cancel rule was vacated in 2025.)
- **India:** the 2023 dark-pattern guidelines list "subscription trap" (making cancellation hard, hidden auto-renewal) as banned.

Always keep a visible "continue cancelling" path in a save flow; never require a phone call to cancel something bought online. General guidance, not legal advice.
