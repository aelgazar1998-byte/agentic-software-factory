# Lab 1 - the agent loop

Goal: watch a tiny agent loop turn one question into tool calls, then an answer.

Run:
  python3 agent.py 'what is the total paid amount?' --model 'python3 offline_model.py'
  python3 agent.py q --model 'python3 stuck_model.py' --max-turns 3

What you should see (copied from a real run):
  turn 1: model asked for list_files (none)
  code ran it: files in data/: orders.csv, policy.txt
  turn 2: model asked for sum_column (orders.csv, amount, paid)
  code ran it: sum of amount where status=paid in orders.csv = 433.34 over 9 rows
  turn 3: model answered: Total paid amount: $433.34
  STOP: done in 3 turns

The stuck model never answers, so you get 'STOP: max turns' and exit code 1.
One thing to change and try: in offline_model.py, switch the playbook to sum
status 'refunded' instead of 'paid' - predict the answer first, then run it.
read_file outside data/ is refused: point a model at '../agent.py' and watch.
Without --model, agent.py calls 'claude -p' (your subscription, real tokens).
All data is fictional.
