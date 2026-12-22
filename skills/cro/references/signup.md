<!-- Adapted from coreyhaines31/marketingskills (MIT), skills/signup/SKILL.md. See CREDITS.md. -->
# Sign-up, registration and trial-start flows

Use when the action creates an account (free trial, freemium, paid account, waitlist, app registration). For lead and contact forms that don't create an account, use [forms.md](forms.md). What happens after sign-up (activation) belongs to the **retention** skill.

## First understand

1. **Flow type:** free trial, freemium, paid account, waitlist, B2B or B2C.
2. **Current state:** steps and screens, required fields, completion rate, where people drop off.
3. **Constraints:** what data is truly needed at sign-up, compliance or verification rules, what happens straight after.

## Principles

1. **Minimise required fields.** For each field ask: do we need this before they can use the product? Can we collect it later (progressive profiling)? Can we infer it?
   - Essential: email (or phone), password (or a passwordless option)
   - Often needed: name
   - Usually deferrable: company, role, team size, phone, address
2. **Show value before asking for commitment.** Can they try something before creating an account?
3. **Reduce perceived effort:** progress if multi-step, grouped fields, smart defaults, pre-fill.
4. **Remove uncertainty:** "Takes 30 seconds", show what happens next, no hidden steps.

## Field by field

- **Email:** single field (no "confirm email"), inline format validation, typo suggestions (gmial.com → gmail.com), clear errors.
- **Password:** show-password toggle, requirements shown up front and updated live, allow paste, strength meter rather than rigid rules, consider passwordless (magic link, one-time code).
- **Name:** one "Full name" field versus first/last (test it); require only if used right away.
- **Social sign-in:** often converts better than email; show the options your audience uses (B2C: Google, Apple, Facebook; B2B: Google, Microsoft, SSO). Clear separation from the email form.
- **Phone:** defer unless needed (SMS or WhatsApp verification, calling leads). If required, explain why. In markets where phone-number sign-up with a one-time code is the norm (India, Indonesia, much of Africa and Latin America), phone-first can beat email-first: test it.
- **Company, role, use case:** defer to onboarding where possible; if needed, one question.

## Single step or multi-step

- **Single step** works for 3 or fewer fields, simple B2C products and high-intent visitors.
- **Multi-step** works for 4+ fields or B2B segmentation. Show progress, start easy, put harder questions later, let people go back, save progress.

Progressive commitment: (1) email only, (2) password and name, (3) optional customisation questions.

## Trust and errors

- "No credit card required" (only if true), trial length, privacy note, a testimonial near the form.
- Inline validation; specific errors ("Email already registered" plus a sign-in or reset link); never clear the form on error; focus the problem field.
- Labels stay visible (placeholders disappear when typing); placeholders are examples.

## Phones

44 px+ tap targets, right keyboard types (email, tel), autofill, social sign-in to reduce typing, single column, sticky button, test on real devices.

## After submit

- Clear confirmation and the immediate next step.
- If email verification is required: explain it, easy resend, check-spam reminder, a way to fix a wrong address. Consider letting people explore before verifying, or a magic link instead.

## Measure

Form start rate, completion rate, field-level drop-off, time to complete, error rate by field, mobile versus desktop, social versus email ratio, step-to-step progression.

## Common patterns

| Product | Flow |
|---|---|
| B2B SaaS trial | Email + password (or Google) → name + company (role optional) → onboarding |
| B2C app | Google/Apple or phone OTP → product → profile later |
| Waitlist | Email only → optional one question → confirmation |
| E-commerce account | Guest checkout by default → optional account after purchase |

## Check before delivering

Every field you keep required must trace to data the business needs at sign-up; if not, cut or defer it. A drop-off claim without the completion rate or field data is a hypothesis: say so and add the tracking (the **analytics-tracking** skill). Confirm you reviewed the phone flow and the post-submit step.

## Experiment ideas

- Single-step versus multi-step; progress bar or not
- Minimum fields (email + password only); phone field in or out; one name field versus two
- Which social sign-in options; social-first versus email-first; phone OTP versus email
- Button text: "Create account" versus "Start free trial" versus "Get started"; trial length in the button
- "No credit card required" messaging; testimonial beside the form
- Card required versus not for trial; 7 versus 14 versus 30-day trial; reverse trial
- Email verification required versus delayed; CAPTCHA impact
- Instant product access versus confirm-email first
