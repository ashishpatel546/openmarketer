<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/google-tag-manager/SKILL.md and REFERENCE.md. See CREDITS.md. -->
# GTM Container Audit

Audit a Google Tag Manager container from what the user can share: an exported container JSON (Admin, Export Container), screenshots of the Tags, Triggers and Variables lists, or a walk-through in Preview mode. This skill reads and recommends; the user (or their developer) makes the changes in a named workspace. The upstream API-based implementer is not included.

## Tag types, briefly

- **Google tag** (formerly the GA4 Configuration tag): one per GA4 property, measurement ID kept in a Constant variable. GA4 Event tags send named events with parameters from Data Layer Variables.
- **Google Ads Conversion Tracking**: conversion ID and label, value and currency from the data layer, plus a Conversion Linker tag.
- **Google Ads Remarketing**: only with consent where required.
- **Meta Pixel, LinkedIn Insight, TikTok Pixel, Microsoft UET**: prefer vetted Community Template Gallery templates over Custom HTML.
- **Custom HTML**: unsandboxed JavaScript; a security and Content Security Policy risk. Only when no template exists.

## Trigger principles

- Custom Event triggers for dataLayer events, exact match on the event name.
- Consent Initialization trigger for consent defaults, before every measurement tag.
- Page View / DOM Ready / Window Loaded only where the tag truly needs them.
- **Never All Pages for conversion or remarketing tags.**

## Variable principles

- Constant variables for every measurement ID, conversion ID and container ID.
- Data Layer Variables (version 2) with dot paths for ecommerce (`ecommerce.value`, `ecommerce.transaction_id`).
- Lookup tables to map internal names; Custom JavaScript variables only for derived values.
- An Event Settings variable to reuse GA4 parameters across event tags.

## Eight-step audit

1. **Conversion tracking:** Google tag present; measurement ID in a Constant; Google Ads conversion tags configured with value and currency where relevant; enhanced conversions considered (with consent).
2. **Tag inventory:** name, type, status, trigger, firing option for every tag. Flag unused, paused, duplicated (for example two Google tags for one property, or a tag both hard-coded on the site and in GTM).
3. **Trigger review:** flag conversion or remarketing tags on All Pages; check URL or event specificity on conversion triggers.
4. **Variable audit:** built-in variables enabled (Page URL, Page Path, Click Classes, Click ID, Form ID); any user-defined variable returning undefined; data layer paths matching the real pushes.
5. **Organisation:** folders; named workspaces rather than "Default Workspace"; version history with useful descriptions.
6. **Naming:** a consistent pattern such as `Type - Platform - Purpose` (for example `GA4 Event - generate_lead - Contact form`). Inconsistency is a maintenance risk.
7. **Consent:** a consent default tag on Consent Initialization with all four parameters; a certified CMP template; non-Google tags gated on consent; checked in Preview's Consent tab (see `consent-by-region.md`).
8. **Recommendations:** ranked by impact (revenue, data quality, compliance) and effort (low, medium, high); quick wins first.

## Hard rules

1. Never recommend DOM scraping when a data layer is available; the data layer is the contract between developers and analytics.
2. Never put conversion or remarketing tags on All Pages.
3. Never use Custom HTML when a community template exists.
4. Always verify the consent default fires before measurement tags.
5. Always use Constant variables for IDs; never hard-code them in tags.
6. Flag leftover Universal Analytics tags for removal (UA stopped processing data in July 2024).
7. Clear ecommerce data before each ecommerce push: `dataLayer.push({ ecommerce: null })`.
8. One change set per named workspace; never work directly in Default Workspace.

## Debugging

- GTM **Preview** (Tag Assistant): event timeline, tags fired or not, variable values and data layer at each event, Consent tab.
- Browser console: `window.dataLayer` (filter by event name).
- Network tab: GA4 `collect` requests and their parameters; `gcs` for consent state.

## Server-side GTM (advice only)

Moves tag processing to a server container: better resilience to ad blockers and browser limits, server enrichment, and a route for Meta CAPI and other server APIs. Costs hosting (upstream cites about US$30 to 50 a month on Google Cloud for small sites; check current pricing) and technical upkeep. The server does not see browser consent automatically: consent state must be sent with each request and checked before server tags fire. Recommend only when data loss is material and someone can maintain it.

<!-- phase6: script candidate: claude-marketing/skills/google-tag-manager (container JSON export parser for the audit) -->
