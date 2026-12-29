# ApiClay Plugin for Codex and ChatGPT (MCP Server with OAuth 2.1)

Connect Codex and ChatGPT to 1,500+ REST APIs, web extraction, Client Apps, monitors, and websets via 18 ApiClay MCP tools.

## Why Use ApiClay with Codex and ChatGPT

ApiClay exposes marketplace APIs, your private APIs, live web extraction, browser-safe Client Apps, scheduled monitors, batch websets, and API publishing through one hosted POST-only, stateless Streamable HTTP MCP server (`https://api.apiclay.com/v1/mcp`):

- **One API key or OAuth 2.1 sign-in for 1,500+ APIs:** Sign in with OAuth 2.1 (Authorization Code + PKCE `S256`) in ChatGPT, Cursor, Claude, Claude Code, VS Code, and other Client ID Metadata Document clients, or use a personal `APICLAY_API_KEY` in local Codex.
- **Automatic refunds on failed calls:** Billing draws from vendor trial requests first, then your plan, then pay-as-you-go credits, and automatically refunds failed requests.
- **Dedicated URL extraction and async execution:** Extract single or up to 20 URLs into Markdown, JSON, text, links, semantic trees, or intercepted XHR JSON with `apiclay_extract_url`, and run slow routes in the background with `X-ApiClay-Async: true`.
- **Browser-safe Client Apps, scheduled monitors, and batch websets:** Ship public `app_...` IDs for vendor APIs in web and mobile code, schedule webhook change monitors, run up to 10,000-row batch enrichments, and import OpenAPI/Postman/cURL/HAR specs.

## Key Features

- **Live multi-client OAuth 2.1 + PKCE (`S256`):** Advertises RFC 9728 protected resource metadata (`https://api.apiclay.com/.well-known/oauth-protected-resource`) and RFC 8414 authorization server metadata (`https://apiclay.com/.well-known/oauth-authorization-server`) with Client ID Metadata Documents (`client_id_metadata_document_supported: true`) and RFC 9207 `iss` verification.
- **Approval-gated paid and mutating MCP calls:** [`.mcp.json`](.mcp.json) sets `approval_mode: "prompt"` on all 8 billed or mutating tools (`apiclay_call_api`, `apiclay_client_app_call`, `apiclay_extract_url`, `apiclay_webset_create`, `apiclay_monitor_create`, `apiclay_monitor_update`, `apiclay_monitor_delete`, and `apiclay_api_create`).
- **All 18 ApiClay MCP tools:** Covers discovery, live execution, URL extraction, Client Apps, scheduled monitors, batch websets, spec import, and API listing creation.
- **Four bundled skills:** [`skills/get-started/SKILL.md`](skills/get-started/SKILL.md), [`skills/client-apps/SKILL.md`](skills/client-apps/SKILL.md), [`skills/url-extract/SKILL.md`](skills/url-extract/SKILL.md), and [`skills/monitors-websets/SKILL.md`](skills/monitors-websets/SKILL.md).

## Common Use Cases

- **Search and compare REST APIs before writing code:** Run free `apiclay_search_apis` and `apiclay_describe_api` lookups to compare schemas, rate limits, and per-call pricing.
- **Extract web pages into Markdown or structured JSON:** Call `apiclay_extract_url` for single or batch URLs with static or JS rendering and managed or BYO proxies.
- **Run slow API calls asynchronously:** Send header `X-ApiClay-Async: true` on `apiclay_call_api` (supported on slow routes except `path: "extract"`) and poll `vendor: "apiclay"`, `path: "runs/<run_id>"` until `done: true`.
- **Build browser and mobile apps without a proxy server:** Provision route-locked Client Apps for vendor APIs via `apiclay_client_app_create` (`apiclay/extract` cannot be added to a Client App and returns `ROUTE_NOT_ALLOWED_IN_APPS`).
- **Schedule monitors, enrich CSV batches, or publish APIs:** Create webhook monitors (`apiclay_monitor_create`), launch batch websets (`apiclay_webset_create`), or parse specs (`apiclay_import_spec`) and publish listings (`apiclay_api_create`).

## Quick Start and Installation

### 1. Connect in ChatGPT / OpenAI MCP Connectors (OAuth 2.1)

When connecting to `https://api.apiclay.com/v1/mcp` in ChatGPT or an OAuth 2.1 MCP client, click **Connect** to complete the ApiClay OAuth 2.1 PKCE consent flow at `https://apiclay.com/oauth/authorize`. Authorizing issues a revocable API key named `"ChatGPT"` visible in [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys).

### 2. Install Locally in Codex CLI or Desktop

Register a local Codex plugin marketplace pointing at this plugin directory (or add `.mcp.json` and `skills/` directly) and install `apiclay`:

```sh
codex plugin marketplace add <path-to-marketplace-root>
codex plugin add apiclay@apiclay-local
```

Generate a personal buyer API key in [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys) and start Codex with `APICLAY_API_KEY` set in your shell (entered without echo):

```sh
(
  printf 'ApiClay API key: ' >&2
  IFS= read -rs APICLAY_API_KEY || exit 1
  printf '\n' >&2
  export APICLAY_API_KEY
  codex
)
```

Test the connection with a free discovery prompt:

> "Use ApiClay to list up to three available APIs. Discovery only, do not call any route."

## Configuration and Working Examples

### Local Codex `.mcp.json`

```json
{
  "mcpServers": {
    "apiclay": {
      "url": "https://api.apiclay.com/v1/mcp",
      "bearer_token_env_var": "APICLAY_API_KEY",
      "tools": {
        "apiclay_call_api": { "approval_mode": "prompt" },
        "apiclay_client_app_call": { "approval_mode": "prompt" },
        "apiclay_extract_url": { "approval_mode": "prompt" },
        "apiclay_webset_create": { "approval_mode": "prompt" },
        "apiclay_monitor_create": { "approval_mode": "prompt" },
        "apiclay_monitor_update": { "approval_mode": "prompt" },
        "apiclay_monitor_delete": { "approval_mode": "prompt" },
        "apiclay_api_create": { "approval_mode": "prompt" }
      }
    }
  }
}
```

### Included MCP Tools (18)

| Tool | Category | Billing / Action | Purpose |
| --- | --- | --- | --- |
| `apiclay_search_apis` | Discovery | Free | Search public approved APIs and private APIs you own by `query`, `category`, `datasource_type`, or `limit` (1-50). |
| `apiclay_describe_api` | Discovery | Free | Inspect a vendor's routes or tables, HTTP methods, paths, public parameters, delivery hints, and pricing. |
| `apiclay_call_api` | Execution | Billed (`prompt`) | Call `/v1/api/<vendor>/<path>` or run slow routes asynchronously with header `X-ApiClay-Async: true`. |
| `apiclay_extract_url` | Extraction | Billed (`prompt`) | Extract 1 `url` or 1-20 `urls` (NDJSON) into `json`, `markdown`, `text`, `links`, `semantic_tree`, or `xhr_json`. |
| `apiclay_client_apps_list` | Client Apps | Free | List Client Apps or inspect one `app_id` (routes, `web_origins`, SDK snippets, today's UTC usage, credits left). |
| `apiclay_client_app_create` | Client Apps | Free | Create a web, iOS, or Android Client App (`app_...`) scoped to exact vendor routes (up to 200 routes, 50 origins). |
| `apiclay_client_app_add` | Client Apps | Free | Add `https://` `web_origins` or vendor API routes to an existing Client App. |
| `apiclay_client_app_update` | Client Apps | Free | Remove origins or routes, pause or resume an app, or adjust `local_calls_per_hour` (0-10000) and `spend_alert_credits_per_day`. |
| `apiclay_client_app_call` | Client Apps | Billed (`prompt`) | Test-call one allowed vendor route as a Client App under its allowlist and rate limits (no custom headers). |
| `apiclay_monitor_list` | Monitors | Free | List scheduled monitors on your account (up to 50) or inspect one `monitor_id`. |
| `apiclay_monitor_create` | Monitors | Billed / Mutating (`prompt`) | Create a scheduled monitor (`300-604800s` interval or `once_at`) with webhook URL + HMAC secret (8-256 chars). |
| `apiclay_monitor_update` | Monitors | Mutating (`prompt`) | Full update of a monitor's `name`, `target`, `schedule`, `diff`, `webhook`, `active`, or alert settings. |
| `apiclay_monitor_delete` | Monitors | Destructive (`prompt`) | Permanently delete a scheduled monitor by `monitor_id`. |
| `apiclay_webset_create` | Websets | Billed per row (`prompt`) | Run a batch enrichment (`route` or `extract`) over up to 10,000 rows (100 columns, 20 active websets, optional `max_cost_credits`). |
| `apiclay_webset_status` | Websets | Free | List the newest 100 websets or inspect progress, counts, and spend for one `webset_id`. |
| `apiclay_webset_results` | Websets | Free | Read paginated rows (`limit <= 500`) or export `jsonl` / `csv` results for a `webset_id`. |
| `apiclay_import_spec` | Publishing | Free (read-only) | Parse cURL, Postman, OpenAPI, HAR, or recorder content (`<= 2 MB`, ~1 MB MCP) into draft route definitions. |
| `apiclay_api_create` | Publishing | Mutating (`prompt`) | Save (`is_active: false`) or publish (`is_active: true`) a `public` or `private` API listing (emails account owner). |

## Security and Privacy

- **Revocable OAuth 2.1 keys:** ChatGPT, Cursor, Claude, Claude Code, VS Code, and other CIMD OAuth sign-ins issue standard revocable API keys visible in [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys). Deleting the key or resetting your password revokes access immediately.
- **Zero hardcoded secrets:** Local Codex reads `APICLAY_API_KEY` from your environment, and the Agent Plugins 1.0.0 portal ZIP declares zero static headers.
- **Public App IDs for client code:** `skills/client-apps/SKILL.md` enforces public `app_...` Client App IDs for vendor APIs instead of embedding secret `apiclay_*` keys in frontend or mobile bundles.
- See [`PRIVACY.md`](PRIVACY.md) for upstream forwarding details or email `hello@apiclay.com`.

## FAQ

**Does ApiClay support OAuth 2.1 for ChatGPT and other MCP clients?**
Yes. ApiClay implements OAuth 2.1 Authorization Code + PKCE (`S256`) with Client ID Metadata Documents and RFC 9728 / RFC 8414 / RFC 9207 discovery endpoints at `https://api.apiclay.com/.well-known/oauth-protected-resource` and `https://apiclay.com/.well-known/oauth-authorization-server`. It works out of the box with ChatGPT, Cursor (`apiclay-cursor`), Claude, Claude Code, VS Code, and other HTTPS CIMD clients.

**How do I revoke ChatGPT's access to my ApiClay account?**
Open [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys) and delete the key named `"ChatGPT"`. Access is revoked immediately.

**Which tools prompt for approval in local Codex?**
All 8 billed or mutating tools (`apiclay_call_api`, `apiclay_client_app_call`, `apiclay_extract_url`, `apiclay_webset_create`, `apiclay_monitor_create`, `apiclay_monitor_update`, `apiclay_monitor_delete`, and `apiclay_api_create`) have `approval_mode: "prompt"` in `.mcp.json`.

**Can I add `apiclay/extract` to a browser Client App?**
No. Client Apps only allow vendor API routes; attempting to add `apiclay/extract` fails with `ROUTE_NOT_ALLOWED_IN_APPS`. Use `apiclay_extract_url` or backend API calls with your server-side API key instead.

**Can Codex run slow API calls without timing out?**
Yes. Send header `X-ApiClay-Async: true` with `apiclay_call_api` on any slow route (except `path: "extract"`) to get a `run_id`, then poll `vendor: "apiclay"`, `path: "runs/<run_id>"`, `method: "GET"` until `done: true`.

## Local Development and Testing

Run the manifest, skill, and packager validation suite (Python 3 stdlib, no network required):

```sh
python3 -m unittest discover -s tests -v
```

When building the Agent Plugins 1.0.0 / OpenAI Platform portal ZIP from the release packaging script:

```sh
python3 package-apiclay.py /tmp/apiclay-codex-plugin.zip
```

## Resources and License

- [ApiClay Platform](https://apiclay.com)
- [Discover APIs](https://apiclay.com/discover)
- [Client Apps Guide](https://apiclay.com/docs/apiclay-client-apps.md)
- [API Keys Dashboard](https://apiclay.com/dashboard/keys)
- [LLM Documentation (`llms.txt`)](https://apiclay.com/llms.txt)
- [Privacy Policy](https://apiclay.com/privacy)
- [Terms of Service](https://apiclay.com/terms)
- [Contact and Support](https://apiclay.com/contact) (`hello@apiclay.com`)

Licensed under the [MIT License](LICENSE) by **ApiClay Team**.
