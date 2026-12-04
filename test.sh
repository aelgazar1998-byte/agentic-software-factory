#!/bin/zsh
# test.sh — test the whole factory. exit: 0 = everything healthy · 1 = a real failure.
set -u
# python must not write .pyc into __pycache__ — those files confuse the hygiene check (item 7)
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")"
FAIL=0
ok()   { echo "PASS — $1"; }
bad()  { echo "FAIL — $1"; FAIL=1; }

echo "===== 1) unit tests ====="
python3 mcp/test_company_door.py >/dev/null 2>&1 && ok "MCP tests" || bad "MCP tests"
python3 tools/test_flow.py >/dev/null 2>&1 && ok "flow + render tests" || bad "flow + render tests"
python3 tests/test_run_check.py >/dev/null 2>&1 && ok "run evidence: the run check rejects scripted self-writing" || bad "run evidence: test_run_check failed"
python3 tests/test_runner_fake.py >/dev/null 2>&1 && ok "the runner with fake RUN_CLI: separate processes + plant + one-chat" || bad "the runner with fake RUN_CLI: test_runner_fake failed"
python3 tests/test_roles.py >/dev/null 2>&1 && ok "roles: models.conf parses, every role has an agent file, RUN_CLI_<ROLE> wins" || bad "roles: test_roles failed"
python3 tests/test_policy_check.py >/dev/null 2>&1 && ok "policy check: a clean refusal exits 1 without a Traceback" || bad "policy check: test_policy_check failed"

echo "===== 2) company index ====="
python3 checks/check_index.py >/dev/null 2>&1 && ok "index consistent" || bad "index inconsistent"

echo "===== 3) the checks catch every planted trap ====="
python3 checks/check_numbers.py --company >/dev/null 2>&1
[ $? -eq 1 ] && ok "trap: the non-aggregating cell is detected" || bad "trap: check_numbers --company must fail"
for c in check_old_refs check_claims check_numbers; do
  python3 checks/$c.py tests/fixtures/bad_report.md >/dev/null 2>&1
  [ $? -eq 1 ] && ok "trap: $c rejected the bad report" || bad "trap: $c passed the bad report"
  python3 checks/$c.py tests/fixtures/good_report.md >/dev/null 2>&1
  [ $? -eq 0 ] && ok "$c passed the good report" || bad "$c rejected the good report"
done

echo "===== 4) flow.svg: valid XML everywhere + render check on the written files (sessions) ====="
# XML is checked across all runs and sessions. The render (crowding/font) runs on sessions only: run SVGs are a frozen
# archive and the run's evidence — if two texts overlap there, it is recorded in the report and not fixed; it is not redrawn.
SVG_BAD=0
NSVG=0
for f in $(find runs sessions -name "flow.svg" 2>/dev/null); do
  NSVG=$((NSVG+1))
  python3 -c "import xml.etree.ElementTree,sys; xml.etree.ElementTree.parse(sys.argv[1])" "$f" 2>/dev/null || { echo "  broken XML: $f"; SVG_BAD=1; }
done
[ "$NSVG" -ge 1 ] && [ "$SVG_BAD" -eq 0 ] && ok "all flow.svg files are valid XML ($NSVG files)" || bad "a flow.svg is not valid XML, or no SVG found at all"
RENDER_OUT=$(python3 tools/check_render.py sessions 2>&1)
[ $? -eq 0 ] && ok "SVG render (sessions): no crowding, readable font — $RENDER_OUT" || { bad "SVG render has problems:"; echo "$RENDER_OUT" | head -8; }

echo "===== 5) real runs — every line: 3 runs passing the evidence check + one planted rejected correctly ====="
# production-line readiness is measured on the normal runs only
for line in offer-page weekly-report partner-first-message return-decision; do
  n_ok=0
  for d in $(find runs -maxdepth 1 -type d -name "*-$line-[0-9]*" 2>/dev/null); do
    python3 checks/check_run.py "$d" >/dev/null 2>&1 || continue
    n_ok=$((n_ok+1)); ok "$d PASS"
  done
  p_ok=0
  for d in $(find runs -maxdepth 1 -type d -name "*-$line-planted-[0-9]*" 2>/dev/null); do
    python3 checks/check_run.py --planted "$d" >/dev/null 2>&1 || continue
    p_ok=$((p_ok+1)); ok "$d (planted) rejected correctly"
  done
  if [ "$n_ok" -ge 3 ] && [ "$p_ok" -ge 1 ]; then
    ok "line $line: $n_ok real runs + $p_ok planted"
  else
    bad "line $line: $n_ok real runs passing and $p_ok planted (required: 3+ and 1+)"
  fi
done
# offer-page-after runs (after the brief fix) are checked exactly like the rest
a_ok=0
for d in $(find runs -maxdepth 1 -type d -name "*-offer-page-after-[0-9]*" 2>/dev/null); do
  python3 checks/check_run.py "$d" >/dev/null 2>&1 && { a_ok=$((a_ok+1)); ok "$d PASS (after the brief fix)"; } || bad "after-the-fix run failed: $d"
done
[ "$a_ok" -ge 1 ] && ok "after the brief fix: $a_ok runs pass the check" || bad "no after-the-brief-fix runs pass the check"
# one-chat runs = the same task compared without agents (not a production line of its own) — checked only, they do not enter line readiness
for d in $(find runs -maxdepth 1 -type d -name "*-one-chat-[0-9]*" 2>/dev/null); do
  python3 checks/check_run.py "$d" >/dev/null 2>&1 && ok "$d PASS (one-chat — comparison)" || bad "one-chat run failed: $d"
done

echo "===== 6) teaching files: session 01 + STRUCTURE + GLOSSARY ====="
S=sessions/01-what-is-a-factory
for f in LESSON.md EXERCISE.md flow.mmd flow.svg; do
  [ -f "$S/$f" ] && ok "$S/$f exists" || bad "missing $S/$f"
done
[ -f "$S/SOLUTION/log.jsonl" ] && ok "$S/SOLUTION holds a saved real run" || bad "missing $S/SOLUTION (a real run)"
[ -s FALLBACK.md ] && ok "FALLBACK.md — alternatives for the live-session steps" || bad "missing FALLBACK.md"
n_out=$(ls "$S/outputs" 2>/dev/null | wc -l | tr -d ' ')
[ "${n_out:-0}" -ge 4 ] && ok "$S/outputs: $n_out files saved for the alternatives" || bad "$S/outputs incomplete (required: 4 saved files)"
[ -f STRUCTURE.md ] && ok "STRUCTURE.md exists" || bad "missing STRUCTURE.md"
[ -f GLOSSARY.md ] && ok "GLOSSARY.md exists" || bad "missing GLOSSARY.md"
TERMS=$(grep -c "^| " GLOSSARY.md 2>/dev/null | tr -d ' ')
[ "${TERMS:-0}" -ge 15 ] && ok "glossary: $TERMS terms" || bad "glossary: only $TERMS (need 15+)"
[ -f .gitignore ] && ok ".gitignore exists" || bad "missing .gitignore"
grep -q "What a factory is and why it fails" README.md && ok "README keeps the official session-1 title" || bad "README lost the official COURSE_MAP title"
grep -rq "the elephant refuses\|flumperdink" README.md sessions factory 2>/dev/null && bad "weird phrases still present (the elephant refuses/flumperdink)" || ok "no weird phrases"

echo "===== 7) content hygiene: no secrets/emails/phones/real names/absolute paths; model names only in their 4 homes ====="
# runs and RESULTS.md are not here: they are a frozen archive and saved evidence — tools/scan.sh checks them and reports without failing
# Model names are allowed in exactly four places (see factory/models.conf and factory/ROLES.md): the conf itself,
# agent frontmatter, factory/ROLES.md, and factory/delegation/ — nowhere else.
SCAN="company sessions factory checks tools mcp tests README.md CLAUDE.md STRUCTURE.md GLOSSARY.md EXAMPLE.md FALLBACK.md setup.sh mcp-config.json factory/models.conf factory/ROLES.md factory/delegation"
# same generic-shape-only rule as tools/scan.sh: no real number/name/email stem in the patterns themselves.
BASE_PATS='sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,}|ghp_[A-Za-z0-9]{20,}|xox[bap]-|api[_-]?key["'"'"' ]*[:=]|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z0-9]{2,}|01[0125][0-9]{8}|2010XXXXXXX|/[U]sers/|/home/[a-z]|C:\\\\|XOWNERNAMEX|xownernamex@example'
MODEL_PATS='glm-|flash|sonnet|haiku|opus|gemini|gpt-|deepseek|mistral|llama[0-9.]'
FOUND=$(grep -rniIE --exclude-dir=__pycache__ --exclude="*.pyc" "$BASE_PATS" $SCAN --include="*" 2>/dev/null | grep -viE "@example\.(com|org)" | grep -vE '^(tools/scan\.sh|test\.sh):' | head -5)
FOUND_MODELS=$(grep -rniIE --exclude-dir=__pycache__ --exclude="*.pyc" "$MODEL_PATS" $SCAN --include="*" 2>/dev/null | grep -viE "@example\.(com|org)" | grep -vE '^(tools/scan\.sh|test\.sh):' | grep -vE '^factory/(models\.conf|ROLES\.md|delegation/|agents/)' | head -5)
if [ -z "$FOUND" ] && [ -z "$FOUND_MODELS" ]; then
  ok "content is clean (no secrets/emails/phones/names/paths; model names only in models.conf, agent frontmatter, ROLES.md, delegation/)"
else
  bad "violations found:"; echo "$FOUND"; echo "$FOUND_MODELS"
fi

echo "===== 8) setup.sh: safe to run twice and never overwrites user edits ====="
# we rehearse the same install logic with test file names, so the real .claude and .mcp.json are never touched
T=".tmp-setup-test"
rm -rf "$T"
mkdir -p "$T/repo"
cp -R factory mcp-config.json setup.sh "$T/repo/" 2>/dev/null
( cd "$T/repo" && CLAUDE_DIR=.claude-test MCP_FILE=.mcp-test.json ./setup.sh >/dev/null 2>&1 && CLAUDE_DIR=.claude-test MCP_FILE=.mcp-test.json ./setup.sh >/dev/null 2>&1 )
if [ -f "$T/repo/.mcp-test.json" ] && [ -f "$T/repo/.claude-test/agents/writer.md" ]; then ok "setup installed the folders and .mcp and ran twice"; else bad "setup did not install correctly"; fi
echo "user edit" > "$T/repo/.claude-test/agents/writer.md"
( cd "$T/repo" && CLAUDE_DIR=.claude-test MCP_FILE=.mcp-test.json ./setup.sh >/dev/null 2>&1 )
if grep -q "user edit" "$T/repo/.claude-test/agents/writer.md" && [ -f "$T/repo/.claude-test/agents/writer.md.new" ]; then
  ok "setup does not overwrite a user edit (saves .new next to it)"
else
  bad "setup changed the user edit or did not save .new"
fi
rm -rf "$T"

echo "===== 9) run files and commands ====="
[ -x setup.sh ] && [ -x test.sh ] && [ -f mcp-config.json ] && [ -f CLAUDE.md ] && ok "setup/test/config exist" || bad "missing run files"
for f in factory/commands/run-line.md factory/commands/run-planted.md factory/commands/one-chat.md factory/commands/check.md factory/commands/gate.md factory/commands/new-line.md; do
  [ -f "$f" ] && ok "$f exists" || bad "missing $f"
done
grep -q "acceptance.md" factory/commands/run-line.md && ok "run-line passes acceptance to the writer and the reviewer" || bad "run-line does not pass acceptance"

echo "==================================="
if [ "$FAIL" -eq 1 ]; then echo "a real failure — review above."; exit 1; fi
echo "every check passed and the real runs are present — the factory is ready."; exit 0
