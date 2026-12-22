<!-- OpenMarketer's own checklist (no upstream source). -->
# Local business: contact, call, WhatsApp, directions and booking

For shops, clinics, restaurants, salons, tutors, trades and other businesses whose "conversion" happens off the website: a phone call, a WhatsApp message, a visit, a booking. The page's job is to make that next step effortless.

## What counts as a conversion

Agree these with the owner and record them in `profile.md` (main goal):

| Action | How it's measured (free first) |
|---|---|
| Phone call | Clicks on `tel:` links (analytics event); calls asked "how did you find us?"; a separate tracking number only if the owner wants it |
| WhatsApp enquiry | Clicks on the WhatsApp link (event); a pre-filled first message that names the page ("Hi, I saw your website...") so enquiries can be counted |
| Directions / visit | Clicks on the directions link (event); Google Business Profile "directions" metric |
| Booking | Completed bookings in the booking tool; "thank you" page views |
| Form enquiry | Form submissions ("thank you" page or event) |
| Walk-in | Ask at the counter; a "mention the website" offer |

Set these up with the **analytics-tracking** skill. Without tracking, say so and use the counter question plus Business Profile metrics as evidence.

## Checklist

### First phone screen
- [ ] Business name, what you do and where ("Dental clinic in Kothrud, Pune")
- [ ] A tap-to-call button (`<a href="tel:+9198XXXXXXXX">`) in international format
- [ ] A WhatsApp button where customers use WhatsApp: `https://wa.me/<number in international format, digits only>?text=<URL-encoded message>` (prefilled source codes per page or QR: see the whatsapp-business skill)
- [ ] Open now / today's hours
- [ ] One proof point (rating and number of reviews, years in business)

### Contact page
- [ ] Name, address and phone written exactly as on Google Business Profile and directories (NAP consistency; see **local-seo**)
- [ ] Embedded map plus a directions link (`https://www.google.com/maps/dir/?api=1&destination=<URL-encoded address or place>`); landmarks for areas where street addresses are hard to find ("opposite the bus stand", "2nd floor, above the bank")
- [ ] Opening hours, including holidays and festival closures
- [ ] Parking, public transport, accessibility notes
- [ ] Expected reply time on each channel ("We reply on WhatsApp within 30 minutes, 9 am to 8 pm")
- [ ] Languages spoken, if customers speak more than one
- [ ] A short form only as an extra option; a long form instead of a phone number loses enquiries

### Booking
- [ ] "Book now" goes straight to available slots; no account required
- [ ] Price or price range and duration shown before booking
- [ ] Confirmation and reminder by the channel customers read (SMS, WhatsApp or email, with consent)
- [ ] Easy reschedule and cancel links (reduces no-shows)

### Trust for local buyers
- [ ] Real photos of the place, team and work (before/after where allowed)
- [ ] Recent reviews, linked to the source
- [ ] Registrations or licences customers look for (medical council number, trade licence, GST number in India, CNPJ in Brazil)
- [ ] Payment methods accepted at the shop (UPI, cards, cash, Pix)

### Offline-to-online
- [ ] A QR code at the counter, on receipts and on the shop board that opens the WhatsApp chat, the review page or the booking page
- [ ] Same offer on the site and in the shop

## Common problems

| Problem | Fix |
|---|---|
| Phone number is an image or only in the footer | Text link, top of every page, tap-to-call |
| WhatsApp link opens a broken chat | Use the international number without `+`, spaces or leading zero in `wa.me` links; test on a phone |
| Map embed but no directions link | Add a "Get directions" button |
| Hours missing or out of date | Add them and keep them in sync with Google Business Profile |
| Contact form only | Add call and WhatsApp buttons above it |
