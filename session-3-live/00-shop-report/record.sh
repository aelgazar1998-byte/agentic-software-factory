#!/bin/bash
# record.sh -- asks the real AI until it has one run without the rule ($631) and one with it ($455), and keeps their replies.
# agent.py uses them only when the AI does not answer in time.
cd "$(dirname "$0")" || exit 1
rm -f last_run.json
get() { # $1 = number wanted, $2 = file
  for i in 1 2 3 4 5 6; do
    rm -f last_run.json
    AI_SECONDS=90 python3 agent.py | tail -2
    if [ -f last_run.json ] && python3 -c "import json,sys; r=json.load(open('last_run.json')); sys.exit(0 if r[-1].get('number')==$1 and len(r)==3 else 1)"; then
      cp last_run.json "$2"; echo "kept a real run: \$$1"; return 0
    fi
  done
  echo "no run gave \$$1"; return 1
}
bash 0-start.sh >/dev/null
mv saved_run.json saved_run.old 2>/dev/null
get 631 run_no.json && bash 5-rule.sh >/dev/null && get 455 run_rule.json &&
python3 -c "import json; json.dump({'no rule': json.load(open('run_no.json')), 'rule': json.load(open('run_rule.json'))}, open('saved_run.json','w'), indent=2)"
rm -f run_no.json run_rule.json last_run.json
bash 0-start.sh >/dev/null
ls -la saved_run.json && echo recorded
