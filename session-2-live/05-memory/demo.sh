# Seeds 23 short sample lessons, then loads the newest 20 and archives the rest.
# Run it from this folder: bash demo.sh   (safe to run more than once)
set -e
stamp="demo $(date +%H:%M:%S)"
while read -r lesson; do
  python3 add.py "$lesson" --source "$stamp" > /dev/null
done <<'EOF'
one task per brief
a short acceptance command beats a long reply
the worker runs the test, the runner checks the test
price beats copy, measure before you write
if the brief cannot name the ACCEPT, it is not ready
every claim in a report needs a file or a number behind it
ship the smallest thing that can fail loudly
two tries on the same error means the brief is wrong, not the worker
load memory before work or the same lesson gets bought twice
archive old lessons, keep the newest 20 near the prompt
a failed test with a log beats a pass with no log
date the lessons or the newest is a guess
one folder per lab, one command to see it work
count what changed, do not describe it
the checker is the judge, not the worker's own word
quiet scripts print three lines and a verdict
run it twice before you trust it once
cheap model first, escalate only on a red test
a lesson without a source cannot be reused
write the brief so the weakest reader cannot misread it
if it needs a screenshot to prove, take one screenshot
the memory file grows forever, the prompt must not
end every run with the measured number
EOF
echo "seeded 23 lessons (source: $stamp)"
python3 load.py
