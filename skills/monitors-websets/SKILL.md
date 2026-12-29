---
name: monitors-websets
description: Manage ApiClay Scheduled Monitors, bulk Webset enrichment jobs, and API spec import/listing creation across 9 ApiClay MCP tools with mandatory approval and publishing guardrails.
license: MIT
metadata:
  author: ApiClay Team
  version: "1.0.0"
---

# Scheduled Monitors, Websets, and API Publishing

ApiClay exposes 9 MCP tools for Scheduled Monitors, Websets, and API listing creation (subject to shared account limits of 240 management calls/min, including 60 imports/min and 30 webset creates/min).

## 1. Scheduled Monitors (4 Tools)

Monitors call a route on a schedule (billed like `apiclay_call_api` on each run; up to 50 monitors/account; interval `300` to `604800` seconds or `{kind: "once_at", run_at: <unix>}`) and POST a signed `monitor.changed` webhook (`X-ApiClay-Signature-256`, 3 delivery retries) when the response changes.

- `apiclay_monitor_list` *(free)*: optional `monitor_id` (returns detail + last stored answer; webhook secrets are never shown).
- `apiclay_monitor_create` *(mutating, billed per run)*: required `name` (1-80), `target` (`{vendor, path, method (GET|POST), query, body, headers}`), `schedule`, `webhook` (`{url, secret (8-256 chars)}`); optional `diff` (`{mode: "sha256"}` or `{mode: "jsonpath", paths: [...]}` up to 20 paths), `active`. Never ask users to paste webhook secrets into chat; generate or load them privately. Test the target route once with `apiclay_call_api` first (with approval).
- `apiclay_monitor_update` *(mutating, full update)*: required `monitor_id`, `name`, `target`, `schedule`; optional `diff`, `webhook` (omit `secret` to keep stored secret), `active`, `trigger_route`, `alert_on_failure`, `save_run_history`. Always read via `apiclay_monitor_list(monitor_id)` first, copy ONLY those mutable fields, and strip read-only response fields (`state`, `created_at`, `updated_at`, `automation_id`, `webhook.secret_set`) because `apiclay_monitor_update` rejects unknown properties (`additionalProperties: false`).
- `apiclay_monitor_delete` *(destructive, irreversible)*: required `monitor_id`. Deletes monitor and delivery log; always confirm explicitly first.
- Note: "Run now" (`POST /v1/monitors/<id>/run`) and delivery history (`GET /v1/monitors/<id>/deliveries`) are REST-only endpoints.

## 2. Bulk Websets (3 Tools)

Websets run a vendor route (`kind: "route"`, default) or URL extraction (`kind: "extract"`) in the background across up to 10,000 rows and 100 columns (20 active websets/account; billed per row; optional `max_cost_credits` cap; ~1 MB MCP body limit or up to 6 MB / CSV via REST `POST /v1/websets`).

- `apiclay_webset_create` *(billed per row)*: required `name` (1-80), `rows` (flat objects, <= 2048 bytes/cell; `extract` reads column `url`); optional `kind`, `target` (`{vendor, path, method, headers}`), `mapping` (1-50 `{column, target (query|body|header|path), name}`), `extract` (`{output_mode, render_mode, html_selector, proxy}` where `proxy` is `{hostname, username, password}` or `{visibility: "apiclay", type, country, cap_bytes}`), `concurrency` (1-50, default 8), `max_cost_credits`. Always confirm row count, cost cap, and target before creating.
- `apiclay_webset_status` *(free)*: optional `webset_id` (omit to list newest 100 websets). Terminal status is `"done"` (not `"completed"`), row counts live under `counts: {total, done, ok, failed, skipped}`, and `*_at` timestamps are Unix seconds.
- `apiclay_webset_results` *(free)*: required `webset_id`; optional `offset`, `limit` (1-500, default 50), or `export` (`"jsonl"` or `"csv"` for a short-lived download link). Answers over 256 KB return `truncated: true`.
- Note: REST-only lifecycle endpoints are `POST /v1/websets/<id>/pause`, `POST /v1/websets/<id>/resume` (accepts optional `{"max_cost_credits": ...}` body to raise or update the spend cap), `POST /v1/websets/<id>/cancel`, and `DELETE /v1/websets/<id>`.

## 3. Import Spec and Create API Listing (2 Tools)

- `apiclay_import_spec` *(free, read-only)*: parses pasted `content` (`kind`: `auto`, `curl`, `postman`, `openapi`, `har`, or `recorder`; `live_url` is refused) into route `drafts`, `kind_detected`, and `warnings`. Nothing is called or saved.
- `apiclay_api_create` *(mutating, sends owner email)*: required `name`, `short_title` (2-100), `version` (1-20), `about` (10-20000), `category` (must match an existing category from `apiclay_search_apis`), `tags` (1-20, <= 30 chars each), `pay_as_you_go_price`, **`status`** (`"public"` or `"private"`), and **`is_active`** (`true` = Publish, `false` = Save draft); always pass `datasource_type` (for example `"custom_http_api"` or `"swagger"`) as required by the API endpoint (note the response does not echo back `status` or `is_active`).
  - **NEVER guess `status` or `is_active`:** always ask the user explicitly before calling `apiclay_api_create`.
  - When converting `apiclay_import_spec` drafts to `custom_http_routes` (1-100 routes): rename `url` -> `upstream_url`, require `proxy` (`{visibility: "public"}`, `{visibility: "private", value: {...}}`, or `{visibility: "apiclay", type, country, cap_bytes}`), strip owner keys from buyer-visible `name` / `playground_path`, set explicit `visibility` (`private` for owner secrets/constants; `public` with empty value for buyer inputs) and `type` on every row (`is_secret` is only a guess), and keep `body_payload.private` restricted to fixed/secret fields only.
