#!/bin/bash
# 9-outside.sh -- one question the job never asks. Did training break the general model?
cd "$(dirname "$0")" || exit 1
. ./common.sh
. ./ai.sh
Q="In one short sentence, what is the sun?"
echo "Question outside the job: $Q"
echo "Its answer:"
# The verdict comes from a real answer only: ai says no (rc 1) or an empty answer
# from the model means this check was not tested this time, never "still works".
if ans=$(ai "$Q"); then
  ANSWER="$ans" "$PY" - <<'PY'
import os, textwrap
ans = " ".join(os.environ.get("ANSWER", "").split())
if not ans:
    print("  (the model gave no answer)")
    print("No answer means this check is not tested this time. The story goes on.")
    raise SystemExit(0)
print(textwrap.fill(ans, 78, initial_indent="  ", subsequent_indent="  ")[:480])
words = len(ans.split())
codes = any(c in ans for c in ("RF-", "DL-", "DM-", "PR-", "OT-"))
if 5 <= words <= 60 and not codes:
    print(f"still works: yes. {words} words and no shop code, which is all this check counts.")
    print("One question is a quick look, not proof. Read the answer yourself.")
else:
    extra = " Shop codes leaked into it." if codes else ""
    print(f"still works: unsure. The answer has {words} words.{extra} The story goes on.")
PY
else
  echo "  (the model gave no answer)"
  echo "No answer means this check is not tested this time."
  echo "It needs a Mac that can run the model, and the added part. The story goes on."
fi
