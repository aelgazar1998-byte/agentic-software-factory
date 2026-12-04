#!/usr/bin/env python3
"""company_door — the company door of "Atlas Home" (a fictional training company).

A local MCP server (stdio + JSON-RPC, stdlib only).
It serves the company/ folder only, and every file has owner/updated/status in company/index.json.
Any file marked "old" is refused with the reason — that is the lesson: the agent must not work with stale data.

Tools:
  list_files(subdir?)  — list the company/ files and their state
  get_file(path)       — read a file (refused if old or outside the index)
  search(pattern)      — search a word across all company/ files
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPANY = os.path.join(ROOT, "company")
INDEX = os.path.join(COMPANY, "index.json")
TEXT_EXT = (".md", ".csv", ".json", ".txt")
PROTOCOL_VERSION = "2024-11-05"


def _load_index():
    with open(INDEX, encoding="utf-8") as f:
        return json.load(f)


def _safe_path(rel):
    """Return the full path only if it is inside company/, else None."""
    rel = (rel or "").strip().lstrip("/")
    full = os.path.realpath(os.path.join(COMPANY, rel))
    if full != COMPANY and not full.startswith(COMPANY + os.sep):
        return None
    return full


def _meta(index, rel):
    return index.get("files", {}).get(rel)


def tool_list_files(args):
    index = _load_index()
    subdir = (args.get("subdir") or "").strip().lstrip("/")
    base = _safe_path(subdir)
    if base is None or not os.path.isdir(base):
        return _err_text("the folder does not exist inside company/: %s" % subdir)
    rows = []
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = [d for d in sorted(dirnames) if d != "index.json" or dirpath != COMPANY]
        dirnames.sort()
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, COMPANY)
            if rel == "index.json":
                continue
            meta = _meta(index, rel)
            if meta is None:
                rows.append("%s | ⚠️ not in the index" % rel)
            else:
                rows.append("%s | owner=%s | updated=%s | status=%s"
                            % (rel, meta.get("owner"), meta.get("updated"), meta.get("status")))
    if not rows:
        return _ok_text("no files.")
    return _ok_text("company/ files (anything marked old must not be used):\n" + "\n".join(rows))


def tool_get_file(args):
    rel = (args.get("path") or "").strip().lstrip("/")
    index = _load_index()
    full = _safe_path(rel)
    if full is None:
        return _err_text("refused: the path is outside company/ — the door serves the company only.")
    if not os.path.isfile(full):
        return _err_text("refused: the file does not exist: %s" % rel)
    meta = _meta(index, rel)
    if meta is None:
        return _err_text(
            "refused: %s is not registered in company/index.json — a file without owner/status does not open. "
            "register it in the index first." % rel)
    if meta.get("status") == "old":
        return _err_text(
            "🚫 refused: %s is marked status=old (last updated %s), reason: %s — "
            "look for the current version instead (search or list_files)."
            % (rel, meta.get("updated"), meta.get("reason", "not written")))
    with open(full, encoding="utf-8") as f:
        body = f.read()
    header = ("# file: %s | owner=%s | updated=%s | status=%s\n\n"
              % (rel, meta.get("owner"), meta.get("updated"), meta.get("status")))
    return _ok_text(header + body)


def tool_search(args):
    pattern = (args.get("pattern") or "").strip()
    if not pattern:
        return _err_text("write a word to search for.")
    index = _load_index()
    hits = []
    for dirpath, _, filenames in os.walk(COMPANY):
        for name in sorted(filenames):
            if not name.endswith(TEXT_EXT):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, COMPANY)
            if rel == "index.json":
                continue
            try:
                with open(full, encoding="utf-8") as f:
                    for i, line in enumerate(f, 1):
                        if pattern.lower() in line.lower():
                            meta = _meta(index, rel) or {}
                            tag = " [old]" if meta.get("status") == "old" else ""
                            hits.append("%s:%d%s: %s" % (rel, i, tag, line.strip()[:160]))
                            if len(hits) >= 50:
                                break
            except (OSError, UnicodeDecodeError):
                continue
            if len(hits) >= 50:
                break
        if len(hits) >= 50:
            break
    if not hits:
        return _ok_text("no results for: %s" % pattern)
    return _ok_text("\n".join(hits))


TOOLS = [
    {
        "name": "list_files",
        "description": "list the company/ files (of the fictional Atlas Home) and their state: owner/updated/status. anything with status=old must not be used.",
        "inputSchema": {
            "type": "object",
            "properties": {"subdir": {"type": "string", "description": "a subfolder inside company/ (optional)"}},
        },
    },
    {
        "name": "get_file",
        "description": "read a file from company/. refused if the file is old or not registered in index.json, and it tells you the reason.",
        "inputSchema": {
            "type": "object",
            "required": ["path"],
            "properties": {"path": {"type": "string", "description": "a path relative to company/ like prices.md"}},
        },
    },
    {
        "name": "search",
        "description": "search a word across all company/ files. results favor current files, and the [old] tag means do not use it.",
        "inputSchema": {
            "type": "object",
            "required": ["pattern"],
            "properties": {"pattern": {"type": "string"}},
        },
    },
]


def _ok_text(text):
    return {"content": [{"type": "text", "text": text}], "isError": False}


def _err_text(text):
    return {"content": [{"type": "text", "text": text}], "isError": True}


def _rpc_result(msg_id, result):
    return {"jsonrpc": "2.0", "id": msg_id, "result": result}


def _rpc_error(msg_id, code, message):
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": code, "message": message}}


def handle(msg):
    """Take a JSON message and return the reply (or None if no reply is needed)."""
    method = msg.get("method", "")
    msg_id = msg.get("id")
    if method == "initialize":
        return _rpc_result(msg_id, {
            "protocolVersion": msg.get("params", {}).get("protocolVersion", PROTOCOL_VERSION),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "company_door", "version": "1.0.0"},
        })
    if method == "notifications/initialized" or method.startswith("notifications/"):
        return None
    if method == "ping":
        return _rpc_result(msg_id, {})
    if method == "tools/list":
        return _rpc_result(msg_id, {"tools": TOOLS})
    if method == "tools/call":
        params = msg.get("params", {})
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "list_files":
            return _rpc_result(msg_id, tool_list_files(args))
        if name == "get_file":
            return _rpc_result(msg_id, tool_get_file(args))
        if name == "search":
            return _rpc_result(msg_id, tool_search(args))
        return _rpc_error(msg_id, -32602, "unknown tool: %s" % name)
    return _rpc_error(msg_id, -32601, "unknown method: %s" % method)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            resp = _rpc_error(None, -32700, "unreadable JSON")
        else:
            resp = handle(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
