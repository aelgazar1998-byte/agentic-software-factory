#!/bin/sh
# scan.sh — content-hygiene scan over the whole repo except .git.
# It fails (exit 1) on any violation outside runs/: secrets, absolute paths, emails, model names, and the words Roots and Rise.
# What is inside runs/ is only reported, without failing: it is a frozen archive and evidence — recorded in the report, never fixed.
cd "$(dirname "$0")/.." || exit 1
# patterns are generic shapes only — no real number, name or email stem is embedded here:
# the Egyptian-mobile regex already matches every 01[0125]+8-digits literal, and personal
# sentinels are synthetic placeholders (XOWNERNAMEX / xownernamex@example) that stand in for the real ones.
PATS='sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,}|ghp_[A-Za-z0-9]{20,}|xox[bap]-|api[_-]?key["'"'"' ]*[:=]|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z0-9]{2,}|01[0125][0-9]{8}|2010XXXXXXX|/[U]sers/|/home/[a-z]|C:\\\\|XOWNERNAMEX|xownernamex@example'
MODEL_PATS='glm-|flash|sonnet|haiku|opus|gemini|gpt-|deepseek|mistral|llama[0-9.]'
# model names live only in factory/models.conf, agent frontmatter, factory/ROLES.md and factory/delegation/ —
# this scanner and the test script hold the forbidden words as pattern definitions — both are excluded from the scan by name
FOUND=$(grep -rniI --exclude-dir=.git --exclude-dir=__pycache__ --exclude=scan.sh --exclude=test.sh --exclude="*.pyc" -E "$PATS" . 2>/dev/null \
  | sed 's|^\./||' \
  | grep -viE "@example\.(com|org)")
FOUND_MODELS=$(grep -rniI --exclude-dir=.git --exclude-dir=__pycache__ --exclude=scan.sh --exclude=test.sh --exclude="*.pyc" -E "$MODEL_PATS" . 2>/dev/null \
  | sed 's|^\./||' \
  | grep -viE "@example\.(com|org)" \
  | grep -vE '^factory/(models\.conf|ROLES\.md|delegation/|agents/)')
WORDS=$(grep -rniI --exclude-dir=.git --exclude-dir=__pycache__ --exclude=scan.sh --exclude=test.sh --exclude="*.pyc" -wiE 'roots|rise' . 2>/dev/null | sed 's|^\./||')
ALL="$FOUND
$FOUND_MODELS"
[ -n "$WORDS" ] && ALL="$ALL
$WORDS"
BAD=$(printf '%s\n' "$ALL" | grep -vE '^runs/' | grep -vE '^$')
INSIDE=$(printf '%s\n' "$ALL" | grep -E '^runs/' | grep -vE '^$')
if [ -n "$INSIDE" ]; then
  echo "inside runs/ (frozen archive — reported only, never fixed):"
  printf '%s\n' "$INSIDE"
  echo ""
fi
if [ -n "$BAD" ]; then
  echo "violations outside runs/ — must be fixed:"
  printf '%s\n' "$BAD"
  exit 1
fi
echo "the repo is clean outside runs/ — no secrets/paths/emails/models/Roots/Rise."
exit 0
