---
name: url-extract
description: Extract Markdown, structured JSON, semantic trees, text, links, or intercepted XHR JSON from public web pages using apiclay_extract_url (or apiclay_call_api vendor apiclay, path extract) for single pages or batches up to 20 URLs.
license: MIT
metadata:
  author: ApiClay Team
  version: "1.0.0"
---

# ApiClay URL Extraction (`apiclay_extract_url`)

Use the dedicated `apiclay_extract_url` MCP tool to read one public web page (`url`) or up to 20 pages in a single call (`urls`, returning one NDJSON line per page). It runs the same gateway call as `apiclay_call_api` with `vendor: "apiclay"` and `path: "extract"` at the exact same price.

Note: `apiclay/extract` does not support `X-ApiClay-Async` and cannot be added to a Client App (vendor APIs only).

## Approval and Cost Disclosure

URL extraction is billed per extracted URL (`X-ApiClay-Extract-Cost`) plus browser rendering fees (`X-ApiClay-Browser-Fee`) and ApiClay proxy data fees (`X-ApiClay-Proxy-Fee`). Failed URLs are refunded automatically. Disclose target URLs, format, render mode, proxy choice, and applicable fees and wait for explicit user approval before calling `apiclay_extract_url` or `apiclay_call_api`.

## Tool Arguments (`apiclay_extract_url`)

- Send either `url` (single page) **or** `urls` (array of 1 to 20 URLs), not both.
- `format` *(optional)*: `json` (default), `markdown`, `text`, `links`, `semantic_tree`, or `xhr_json`.
- `render` *(optional)*: `static` (default, no browser), `js` (browser renders page), or `auto`.
- `selector` *(optional)*: CSS selector (max 256 bytes) scoping extraction.
- **Mandatory proxy configuration** (pick one):
  - **ApiClay proxy (pay per byte, no credentials):** `proxy_type` (e.g. `"residential"`), `country` (e.g. `"US"`), `cap_bytes` (e.g. `2000000`).
  - **Buyer's own proxy:** `hostname` (`"host:port"`), `username`, `password` (never ask users to paste proxy passwords into chat or hardcode credentials in files; prefer an ApiClay managed proxy unless the user explicitly supplies their own via environment or secret store).
- For slow or multi-page extractions (since `apiclay/extract` does not accept `X-ApiClay-Async: true`), prefer `apiclay_webset_create` with `kind: "extract"`. For slow vendor routes, use `X-ApiClay-Async: true` on `apiclay_call_api` and poll (`GET`), cancel (`DELETE`), or approve Stage 2 (`POST .../approve`) at `/v1/api/apiclay/runs/<run_id>` (`vendor: "apiclay"`, `path: "runs/<run_id>"`).

## Advanced Options via `apiclay_call_api`

When you need `page_json`, `browser_engine` (`X-ApiClay-Browser`), `wait_until` (`X-ApiClay-Wait-Until`), `eval_js` (`X-ApiClay-Eval`), `intercept_url` (`X-ApiClay-Intercept-Url`), or structured `extract` (`X-ApiClay-Extract`), call `apiclay_call_api` directly with `vendor: "apiclay"`, `path: "extract"` (`GET` with `query: {url}` + `X-Proxy-Config` header, or `POST` with JSON `body`).
