# Mission 5 — the tool is a contract: read the door's

## 1. The tests

```
python3 mcp/test_company_door.py
...
----------------------------------------------------------------------
Ran 11 tests in 0.029s

OK
```

## 2. The three tools (from the TOOLS list in `mcp/company_door.py`)

| Tool | Arguments | Required | Returns |
|---|---|---|---|
| `list_files` | `subdir` (string) | none — optional | every company/ file with owner/updated/status |
| `get_file` | `path` (string) | required | the file body with a metadata header, or a refusal with the reason |
| `search` | `pattern` (string) | required | matching lines across company/ files, capped at 50 hits |

## 3. The contract, judged against the principles

- **Names are verb+intent, written for the agent:** `list_files`, `get_file`, `search` — each says what it does in two words. No internal jargon, no REST route names.
- **Flat primitive arguments, no config dict:** every argument is a top-level named string. Nothing like `options: {mode, depth, …}` — nothing needs a second documentation source that can drift from the code.
- **Enums where values are limited:** partially — the tools take free strings; `get_file`'s refusal then teaches the valid space (registered paths, current status). An explicit improvement: an optional `subdir` could enumerate the company subfolders.
- **Descriptions like for a new hire:** yes — each description states what it returns and when it refuses ("refused if the file is old or not registered in index.json, and it tells you the reason"), so the agent can predict behavior before calling.

## 4. The consolidation trap: one story-tool instead of two calls

"Answering the agent's story 'what is the approved price of ATL-WM-105'":

- `search "ATL-WM-105"` then `get_file prices_us.csv` — the get_file leg returns the **whole file**. `wc -l company/orders.csv` shows the scale problem in this repo: 6001 lines for a whole-file read of just one data file; prices_us.csv is read the same way.
- The story-tool: **`get_approved_price(sku)`** — one argument, the sku string, required; returns the approved price and its start date (~2 lines), refuses unregistered skus with the reason, and never hands the agent a full price list.

That replaces the two-call `search` → `get_file` sequence: the server composes, the agent just asks for the outcome — one tool, one agent story, and about 2 lines into the context instead of thousands.
