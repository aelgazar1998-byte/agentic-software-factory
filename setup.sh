#!/bin/zsh
# setup.sh — installs the factory once: copies factory/ into .claude/ and mcp-config.json into .mcp.json
# why the copy? because Claude Code reads agents, commands, skills and MCP only from files whose name starts with a dot (.claude/ and .mcp.json).
# safe to run more than once, and the comparison is **file by file**, not folder by folder: a missing file gets installed,
# an identical file is left as-is, and if a file carries your own edits it is left untouched and the new copy is saved
# **next to it in the same folder** with a .new extension. nothing of yours is ever overwritten.
set -e
cd "$(dirname "$0")"
CLAUDE_DIR="${CLAUDE_DIR:-.claude}"      # for testing only — in real use leave it as-is
MCP_FILE="${MCP_FILE:-.mcp.json}"        # for testing only — in real use leave it as-is

install_file() {  # $1 = the source (file), $2 = the wanted place (file)
  if [ ! -e "$2" ]; then
    mkdir -p "$(dirname "$2")"
    cp "$1" "$2"
    echo "  + installed: $2"
  elif cmp -s "$1" "$2"; then
    echo "  = unchanged: $2"
  else
    cp "$1" "$2.new"
    echo "  ! you have local edits in $2 — the new copy is next to it in $2.new. compare and decide yourself; nothing of yours was overwritten."
  fi
}

install_tree() {  # $1 = the source (file or folder), $2 = the wanted place
  if [ -f "$1" ]; then
    install_file "$1" "$2"
  else
    # folder: walk every file inside and install it one by one — so a user edit in one file never touches the rest
    find "$1" -type f | sort | while IFS= read -r src; do
      install_file "$src" "$2/${src#$1/}"
    done
  fi
}

install_tree factory/agents   "$CLAUDE_DIR/agents"
install_tree factory/skills   "$CLAUDE_DIR/skills"
install_tree factory/commands "$CLAUDE_DIR/commands"
install_tree mcp-config.json  "$MCP_FILE"
echo "setup done. make sure the company door is connected:"
echo "  claude mcp list   ← it must show company_door connected"
echo "  quick door test:   python3 mcp/test_company_door.py"
echo "then try: claude \"/run-line offer-page\""
