<!-- Adapted from thatrebeccarae/claude-marketing (MIT), skills/klaviyo-analyst/SKILL.md, skills/klaviyo-analyst/REFERENCE.md and skills/klaviyo-developer/REFERENCE.md. See CREDITS.md. -->
# Klaviyo MCP server

Klaviyo publishes an official MCP server that wraps its REST API. Any agent that supports MCP can use it; it is optional. Without it, work from exports or screenshots the user shares, or the API ([developer-reference.md](developer-reference.md)).

Facts below are as of upstream's last check (May 2026). Verify against Klaviyo's docs before telling a user they're current.

## Connection

| Mode | Setup |
|------|-------|
| **Remote (recommended)** | URL `https://mcp.klaviyo.com/mcp`. Transport: Streamable HTTP. Auth: OAuth (dynamic client registration), so no API key is stored anywhere |
| **Read-only** | Append `?read-only=true` to the remote URL. This disables every write tool at the protocol layer. Use it for all audits |
| **Local** | `uvx klaviyo-mcp-server@latest` with a private API key (`PRIVATE_API_KEY`) and `READ_ONLY=true` in the server's environment. For CI or offline work |
| **API revision** | Pinned to `2026-04-15` at upstream's check |
| **Required Klaviyo role** | Owner, Admin or Manager. Lower roles can't authorize the connection |

How to add a remote MCP server depends on the agent: a connector directory in chat apps, a command or a config file in coding agents (for example, in Claude Code: `claude mcp add klaviyo --transport http "https://mcp.klaviyo.com/mcp?read-only=true"`). Upstream reports Klaviyo listed in Claude's connector directory since 2026-05-07; connectors there need a paid Claude plan.

Never put an API key in the workspace. If the local server is used, the key lives in the agent's MCP configuration or an environment variable, and `connectors.json` records only that Klaviyo is connected and where the credential lives.

## Tool inventory

Read-only unless marked **(write)**.

| Category | Tools |
|----------|-------|
| Accounts | `get_account_details` (config, timezone, integrations) |
| Campaigns | `get_campaigns`, `get_campaign`, `create_campaign` *(write)*, `assign_template_to_campaign_message` *(write)* |
| Catalogs | `get_catalog_items` |
| Events & Metrics | `get_events` (sample payloads, nested structure), `create_event` *(write)*, `get_metrics` (all metric names and IDs), `get_metric` (one metric, with property schema), `query_metric_aggregates` (time-series rollups, like in-app Metric Reporting) |
| Flows | `get_flows`, `get_flow` (trigger, actions, filters) |
| Groups | `get_lists`, `get_list`, `get_segments`, `get_segment` (condition definitions) |
| Images | `upload_image_from_file` *(write)*, `upload_image_from_url` *(write)* |
| Profiles | `get_profiles`, `get_profile`, `create_profile` *(write)*, `update_profile` *(write)*, `subscribe_profile_to_marketing` *(write)*, `unsubscribe_profile_from_marketing` *(write)* |
| Reporting | `get_campaign_report` (opens, clicks, unsubscribes, revenue), `get_flow_report` (revenue, conversion, engagement) |
| Templates | `get_email_template`, `create_email_template` *(write)* |
| Translations *(beta)* | `get_translations`, `get_translation`, `create_translation` *(write)*, `update_translation` *(write)*, `delete_translation` *(write)* |

## Audit sequence (read-only)

| Step | Tool | Purpose |
|------|------|---------|
| 1 | `get_account_details` | Account config, timezone, integrations |
| 2 | `get_metrics` | Full event inventory |
| 3 | `get_metric` (per key metric) | Property structure for Placed Order, Started Checkout, Viewed Product |
| 4 | `get_flows` | All flows with status |
| 5 | `get_flow` (per live flow) | Trigger, actions, filters |
| 6 | `get_flow_report` (per flow) | Revenue, conversion, engagement |
| 7 | `get_campaigns` | Recent campaigns with send dates |
| 8 | `get_campaign_report` (per campaign) | Open, click, unsubscribe, revenue |
| 9 | `get_segments` + `get_segment` | Segment inventory and conditions |
| 10 | `get_lists` + `get_list` | List inventory |
| 11 | `get_catalog_items` | Catalog sync health |
| 12 | `query_metric_aggregates` | Deliverability and revenue trends |
| 13 | `get_events` (filtered) | Recent payloads: property structure, nested objects |

Write tools are for confirmed changes only (for example, assigning a template to a campaign you are building with the user). Ask before each write, and switch to a read-write connection only for that work.

## Integration debugging recipes

| Problem | Tool sequence |
|---------|---------------|
| "Why doesn't this event fire my flow?" | `get_metrics` → `get_metric` (confirm name and property schema) → `get_events` (sample payloads) → `get_flow` (check the trigger filter) |
| "Are my profile properties syncing?" | `get_profile` (by email or ID) → inspect `attributes.properties` |
| "Is my catalog up to date?" | `get_catalog_items` → check the `updated` timestamp and item count |
| "What does the campaign report look like before I build a dashboard?" | `get_campaigns` → `get_campaign_report` for a sample ID → confirm the shape |
| "Are nested event properties making it through?" | `get_events` filtered to the metric → inspect the property tree → confirm `query_metric_aggregates` can roll up the flattened top-level fields |

## When the MCP is the wrong tool

- **CI, cron jobs, deployed services:** use the SDK with a scoped private API key. The MCP is interactive and OAuth-bound.
- **Bulk operations** (imports, suppression jobs, catalog bulk sync above a few hundred records): use the bulk-job endpoints through the SDK. The MCP has single-record write tools only.
- **Webhook handlers:** inbound, verified with the webhook signing secret; not an MCP concept.
- **Third-party apps using Klaviyo OAuth for merchants:** implement the OAuth integration directly.

## Troubleshooting

- **Not showing up in the agent:** check the agent's MCP configuration and that the OAuth step finished.
- **Permission denied on OAuth:** the Klaviyo user needs the Owner, Admin or Manager role.
- **Write tools failing:** the URL has `?read-only=true`. That's by design for audits.
- **Wrong account's data:** the MCP supports several accounts; re-authenticate or check the active account in Klaviyo.
