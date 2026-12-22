<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/cro-auditor/SKILL.md and EXAMPLES.md, and coreyhaines31/marketingskills (MIT), skills/signup/SKILL.md and skills/cro/references/experiments.md. Region payment notes are OpenMarketer's own. See CREDITS.md. -->
# Cart and checkout

Use for e-commerce carts, checkout pages, booking payment steps and paid sign-ups.

## Map the funnel first

Get step-by-step numbers before guessing: product page → cart → shipping/details → payment → confirmation. Find the step with the biggest drop in percentage points; fix that one first.

Example (illustrative): Cart 100% → Shipping 72% → Payment 48% → Confirmation 32%. The biggest loss is Shipping → Payment (24 points). Typical root causes there: delivery cost revealed late, forced account creation, long forms.

## Checklist

### Cost and surprises
- [ ] Total cost visible early: delivery charges, taxes and fees shown on the product page or cart, not first at payment. Unexpected extra costs are a widely reported top reason for abandonment.
- [ ] Prices shown the way the market expects (tax-inclusive for consumers in the EU, UK and India, for example). See the **pricing** skill for region notes.
- [ ] Delivery date or time window shown before payment
- [ ] Coupon field doesn't send people off-site to hunt for codes (a small "Have a code?" link rather than a big empty box)

### Friction
- [ ] Guest checkout is the default; account creation offered after purchase
- [ ] Minimum fields; address lookup or autocomplete; postcode/PIN-code auto-fills city and state where possible
- [ ] Correct keyboard types and autofill attributes on phones
- [ ] Progress shown for multi-step checkouts; easy to go back without losing data
- [ ] Errors are specific, next to the field, and never clear the form

### Payment options (match the market)
- [ ] The methods local buyers expect are offered and visible before the last step:
  - **India:** UPI (QR and app intent), cards, net banking, wallets, EMI and "no-cost EMI" on larger amounts, and cash on delivery (COD) for many categories. COD increases orders but also returns and failed deliveries; a small COD fee or prepaid discount is a common trade-off to test.
  - **Brazil:** Pix, cards with instalments (parcelamento), boleto.
  - **Europe:** cards plus local methods — iDEAL (Netherlands), Bancontact (Belgium), SEPA Direct Debit, Klarna or other buy-now-pay-later, PayPal; Twint (Switzerland), BLIK (Poland).
  - **Elsewhere:** check which wallets and bank transfers dominate (for example M-Pesa in Kenya, GCash in the Philippines). Ask the user rather than guessing.
- [ ] Payment step shows recognisable payment logos and a security note
- [ ] Failed payment gives a clear retry path and an alternative method, and keeps the cart

### Trust
- [ ] Returns and refund policy, delivery policy and contact details one tap away
- [ ] Reviews or ratings near the buy button (truthful, permissioned)
- [ ] Order summary with product images visible throughout

### Recovery
- [ ] Cart and checkout abandonment reminders by email, SMS or WhatsApp, only where the shopper opted in (see **email-marketing** and **sms-whatsapp**)
- [ ] Cart persists across sessions and devices

## Experiment ideas

- Guest checkout default versus account first
- Delivery cost shown on product page versus in cart
- One-page versus multi-step checkout
- Payment-method order (put the most-used local method first)
- COD fee or prepaid discount (India and other COD markets)
- Trust badges or reviews next to the pay button
- Express wallets (Apple Pay, Google Pay, UPI intent) at the top
