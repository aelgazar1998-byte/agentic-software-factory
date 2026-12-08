# Mission 8 — drive the MCP server by hand

## 1. The two lines (`s11/ask_door.jsonl`)

```
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
```

```
python3 mcp/company_door.py < s11/ask_door.jsonl > s11/door_out.jsonl
```

`door_out.jsonl` — 2 reply lines:

```
line 1: {"jsonrpc": "2.0", "id": 1, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "company_door", "version": "1.0.0"}}}
line 2: {"jsonrpc": "2.0", "id": 2, "result": {"tools": [ ... 3 tool declarations ... ]}}
```

## 2. What the server declared

- **protocolVersion:** `2024-11-05` — the door speaks the older protocol generation.
- **serverInfo:** `company_door`, version `1.0.0`.
- **3 tools declared**, each with its metadata (description + input schema): `list_files` (optional `subdir`), `get_file` (required `path`), `search` (required `pattern`). This is dynamic discovery in action: I asked `tools/list` and the server fully described itself — a new tool would appear in this reply without any change on my side.

## 3. The architecture in this repo

- **Host:** Claude Code — the app the user talks to; it holds the **MCP client** library, owns the config (`mcp-config.json`), and orchestrates everything.
- **Server:** `mcp/company_door.py` — the translator: MCP JSON-RPC on one side, plain file reads of `company/` on the other.
- **The flow of one tools/call:** you ask "what is the approved price of ATL-WM-105" → the host sends the question **plus the tool declarations** to the LLM → the LLM declares an intent (`get_file {"path":"prices_us.csv"}`) without executing anything → the **host** executes it against the server (`tools/call`) → the result text returns into the LLM's context → the LLM answers in your language. The LLM never opens a connection; connections belong to the client inside the host.

## 4. Spec check — three sentences

**Stateless:** yes — every line is handled on its own (`handle(msg)` is a pure function, no session id, no initialize requirement; my `tools/list` worked without even sending `notifications/initialized`), which already matches the stateless direction of the current spec.

**Transport:** stdio — the door reads JSON-RPC lines from stdin and writes replies to stdout; there is no HTTP layer at all, so routing headers and server scaling do not apply to it as built.

**Production upgrade:** the door would need the current-spec items — OAuth 2.1 instead of "no auth" the moment it leaves localhost, `MCP-method`/`MCP-name` header routing if it moves to Streamable HTTP behind a gateway, and a TTL cache for the `tools/list` answer so refetching the tool list does not break prompt caching.
