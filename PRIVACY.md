# Privacy Policy for ApiClay Codex and OpenAI Plugin

Published by **ApiClay Team** (`hello@apiclay.com`). This plugin connects Codex and ChatGPT / OpenAI MCP clients to ApiClay's hosted POST-only, stateless Streamable HTTP MCP server at `https://api.apiclay.com/v1/mcp`.

## Authentication and OAuth 2.1 Credentials

- **ChatGPT and OAuth 2.1 MCP clients:** ApiClay supports live OAuth 2.1 Authorization Code + PKCE (`S256`) with Client ID Metadata Documents (`https://api.apiclay.com/.well-known/oauth-protected-resource` and `https://apiclay.com/.well-known/oauth-authorization-server`). Supported OAuth 2.1 clients include ChatGPT (fixed `https://chatgpt.com/oauth/client.json`), Cursor (`apiclay-cursor`), Claude, Claude Code, VS Code, and other HTTPS Client ID Metadata Document clients. Authorization codes are single-use, hashed in storage, and expire in 60 seconds. Completing sign-in creates a revocable ApiClay buyer API key named after the client (such as `"ChatGPT"`) visible in [ApiClay Dashboard -> API Keys](https://apiclay.com/dashboard/keys). Deleting that key (or resetting your password) disconnects the client immediately.
- **Local Codex CLI and Desktop:** Reads your personal `APICLAY_API_KEY` from your local process environment and sends it only over HTTPS in the `Authorization: Bearer` header to `https://api.apiclay.com/v1/mcp`.

## Data Sent and Upstream API Forwarding

- **Read-only discovery, status, and spec parsing:** Catalog searches (`apiclay_search_apis`), vendor lookups (`apiclay_describe_api`), Client App configuration (`apiclay_client_apps_list`, `apiclay_client_app_create`, `apiclay_client_app_add`, `apiclay_client_app_update`), monitor listing (`apiclay_monitor_list`), webset status and result reads (`apiclay_webset_status`, `apiclay_webset_results`), and read-only spec parsing (`apiclay_import_spec`) are processed by ApiClay and do not contact third-party API providers.
- **Upstream forwarding and buyer-supplied proxies:** When you approve `apiclay_call_api`, `apiclay_extract_url`, `apiclay_client_app_call`, or a batch run via `apiclay_webset_create`, ApiClay forwards only the route's declared public query parameters, JSON body fields, allowed headers (including optional `X-ApiClay-Async: true` for background runs), or target URLs to the selected third-party API provider or public website. Credentials, cookies, and framing headers passed in tool arguments are dropped by the gateway. If you supply your own proxy (`hostname`, `username`, `password`), ApiClay uses it only for that call, never adds it to your account's saved proxies, and may keep it encrypted inside a background run record only until ApiClay deletes that run record.
- **Monitors and API listing creation:** Approved `apiclay_monitor_create` and `apiclay_monitor_update` calls store your schedule, target route, and webhook URL + signing secret to deliver change notifications. Approved `apiclay_api_create` calls save or publish an API listing under your account and send a confirmation email to the account owner.
- **Browser and mobile Client Apps:** Apps built with ApiClay Client Apps carry only a public `app_...` App ID locked to approved vendor API routes (`apiclay/extract` cannot be added to Client Apps), HTTPS origins, and rate limits, never your secret `apiclay_*` API key.

## What This Plugin Does Not Do

- It does not upload local repository files, scan unrelated environment variables, or send third-party analytics.
- It never stores static API keys or tokens in plugin manifests.

## Policies and Contact

- Full ApiClay Privacy Policy: https://apiclay.com/privacy
- Terms of Service: https://apiclay.com/terms
- Privacy and Support Email: hello@apiclay.com
- Contact Page: https://apiclay.com/contact
