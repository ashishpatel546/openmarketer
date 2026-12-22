<!-- Adapted from AgriciDaniel/claude-seo (MIT), skills/seo-google/references/auth-setup.md and skills/seo-google/SKILL.md. See CREDITS.md. -->
# Setting up Google's free data sources

All of these are free. Walk the user through one level at a time, and stop at the level they need. Never ask them to paste a key, token or private key into the chat or the workspace: they store it themselves, and you record only *where* it is.

| Level | What it unlocks | Needs |
|---|---|---|
| 0 | Search Console and GA4 numbers from files the user exports; PageSpeed Insights without a key at low volume | nothing |
| 1 | PageSpeed Insights at volume, CrUX field data, CrUX History (up to 40 weeks) | an API key |
| 2 | Search Console: queries, pages, URL Inspection, sitemaps | OAuth sign-in or a service account, plus access to the property |
| 3 | GA4: organic sessions, landing pages, AI-assistant referrals | Level 2 credentials plus Viewer access to the GA4 property |

## Level 0: no set-up

- **Search Console export:** Performance → Search results → pick dates (last 3 months, or the dates around a drop) → Export → CSV or Google Sheets. The download holds tables for queries, pages, countries, devices and dates. Ask the user to put the files in the working directory.
- **Pages report export:** Indexing → Pages → Export, for why pages are not indexed.
- **GA4:** Reports → Acquisition → Traffic acquisition, filter to Organic Search, then Share → Download file (CSV).
- **PageSpeed Insights:** the API answers without a key at low volume, or the user can use pagespeed.web.dev.

## Step 1: a Google Cloud project (Levels 1–3)

1. Go to console.cloud.google.com → Select a project → New Project. Name it (for example "SEO data") and note the project ID.
2. APIs & Services → Library → enable what's needed:

| API | For |
|---|---|
| PageSpeed Insights API | Lighthouse lab data |
| Chrome UX Report API | CrUX field data and history |
| Google Search Console API | Search Analytics, URL Inspection, sitemaps |
| Google Analytics Data API | GA4 reports |
| Web Search Indexing API | Indexing API (job postings and livestream videos only) |

## Step 2: API key (Level 1)

1. APIs & Services → Credentials → Create credentials → API key.
2. **Restrict the key**: API restrictions → PageSpeed Insights API and Chrome UX Report API only.
3. The user stores it as an environment variable, for example `GOOGLE_API_KEY`, in their shell profile or a secrets manager. Not in the workspace, not in git.

Test:

```bash
curl -s -H "X-Goog-Api-Key: $GOOGLE_API_KEY" -H 'Content-Type: application/json' \
  -d '{"origin":"https://example.com","formFactor":"PHONE"}' \
  https://chromeuxreport.googleapis.com/v1/records:queryRecord | head -c 400
```

A 404 means the site has too little Chrome traffic for CrUX, not a key problem.

## Step 3a: OAuth sign-in (Level 2–3, simplest for one person)

With the Google Cloud CLI (`gcloud`) installed, the user signs in with their own Google account, read-only:

```bash
gcloud auth application-default login \
  --scopes=https://www.googleapis.com/auth/webmasters.readonly,https://www.googleapis.com/auth/analytics.readonly,https://www.googleapis.com/auth/cloud-platform
gcloud auth application-default set-quota-project PROJECT_ID
TOKEN=$(gcloud auth application-default print-access-token)
```

Send `Authorization: Bearer $TOKEN` (and, if Google asks for one, `x-goog-user-project: PROJECT_ID`). Tokens expire after about an hour: print a new one when a call returns 401. The account must already have access to the Search Console property and the GA4 property.

Only if the user needs the Indexing API, add `https://www.googleapis.com/auth/indexing`. The full read/write Search Console scope isn't needed.

## Step 3b: service account (Level 2–3, best for agencies and scheduled runs)

1. IAM & Admin → Service Accounts → Create service account (for example `seo-reader`). Skip the optional role steps.
2. Open it → Keys → Add key → Create new key → JSON. The user saves the file **outside the workspace and outside any git repository** (for example `~/.config/openmarketer/google-sa.json`) and points `GOOGLE_APPLICATION_CREDENTIALS` at it.
3. Copy the `client_email` from the file.
4. Search Console → the property → Settings → Users and permissions → Add user → paste `client_email` → **Full** (read is enough for reports and URL Inspection; **Owner** only for the Indexing API).
5. GA4 → Admin → Property access management → + → paste `client_email` → **Viewer**. Note the numeric property ID from Admin → Property details.

Getting a token from a service-account key needs a signed request: the scripts do it when `google-auth` is installed (below); otherwise use the user's tools: the Google client library for their language, `gcloud` with the service account activated, or a Search Console / GA4 connector or MCP server the agent already has.

## How the scripts find credentials

The scripts in `scripts/` ([scripts.md](scripts.md)) never store or print a key or token.

- **API key** (`pagespeed.py`, `crux.py`): `GOOGLE_API_KEY` (or `OM_GOOGLE_API_KEY`). PageSpeed works without one at a low quota; CrUX needs one.
- **OAuth** (`gsc.py`, `ga4.py`), first match wins:
  1. `OM_GOOGLE_ACCESS_TOKEN`: any valid access token with the right scope (for example `export OM_GOOGLE_ACCESS_TOKEN=$(gcloud auth application-default print-access-token)`, or one from the OAuth Playground). Expires after about an hour.
  2. `GOOGLE_APPLICATION_CREDENTIALS`: the service-account JSON from Step 3b. Needs the optional `pip install google-auth requests`; the scripts ask for the scope they need.
  3. The gcloud CLI, after the Step 3a login (the `--scopes` list must include `cloud-platform`, which gcloud requires, plus `webmasters.readonly` and `analytics.readonly`):
     ```bash
     gcloud auth application-default login \
       --scopes=https://www.googleapis.com/auth/webmasters.readonly,https://www.googleapis.com/auth/analytics.readonly,https://www.googleapis.com/auth/cloud-platform
     ```
     If Google shows "This app is blocked" for these scopes, create an OAuth client (APIs & Services → Credentials → OAuth client ID → Desktop app), download its JSON outside the workspace, and add `--client-id-file=PATH`.
- **Quota project:** with gcloud user credentials, Google bills quota to a project. The scripts send the project from `OM_GOOGLE_QUOTA_PROJECT` or `GOOGLE_CLOUD_QUOTA_PROJECT`, else the one saved by `gcloud auth application-default set-quota-project` (as the `$userProject` URL parameter, the same as the `x-goog-user-project` header).

## Property formats

| Format | Example | When |
|---|---|---|
| Domain property | `sc-domain:example.com` | all URLs on the domain (recommended) |
| URL-prefix property | `https://example.com/` | only that prefix (keep the trailing slash); also handy per language folder |

In API paths the property is URL-encoded (`sc-domain%3Aexample.com`, `https%3A%2F%2Fexample.com%2F`). Only query the property that belongs to the active client's website: never fall back to another site's property.

## Recording the set-up in `connectors.json`

Merge into the client's `connectors.json` (keep other keys). Record status and where credentials live, **never the secret itself**:

```json
{
  "google": {
    "pagespeed_crux": {"status": "ready", "auth": "api_key", "credential_env": "GOOGLE_API_KEY", "checked": "2026-12-22"},
    "search_console": {"status": "ready", "auth": "oauth_adc", "property": "sc-domain:example.com", "checked": "2026-12-22"},
    "ga4": {"status": "ready", "auth": "service_account", "credential_env": "GOOGLE_APPLICATION_CREDENTIALS", "property_id": "properties/123456789", "checked": "2026-12-22"},
    "indexing_api": {"status": "not_set_up"}
  }
}
```

`status` is `ready`, `not_set_up`, `no_access` (credentials work but the property isn't shared) or `error` (with a short `note`). `auth` is `none`, `api_key`, `oauth_adc`, `service_account`, `connector` or `manual_export`. Property IDs are not secrets.

## Troubleshooting

| Error | Fix |
|---|---|
| 403 on Search Console | the account or `client_email` isn't a user on the property, or the permission is too low |
| 403 on GA4 | not a Viewer on the GA4 property |
| 404 on Search Console | wrong property format: `sc-domain:` or the URL-prefix with trailing slash |
| 404 on CrUX | not enough Chrome traffic; not a credentials problem |
| "API not enabled" | enable it under APIs & Services → Library |
| "quota project" / `SERVICE_DISABLED` with user credentials | run `set-quota-project`, or send `x-goog-user-project` |
| 429 | wait and retry with backoff ([rate-limits-quotas.md](rate-limits-quotas.md)) |
