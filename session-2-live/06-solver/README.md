# Lab 6 - prove the rule, do not just test it

Goal: Z3 proves the free-shipping rule loses no money, and catches a $10 leak in the old rule.

Commands:
  ./setup.sh          # one time: .venv with z3-solver (safe to run twice)
  ./prove.sh before   # old rule: free shipping when LIST price >= $400
  ./prove.sh after    # new rule: free shipping when DISCOUNTED price >= $400

What you should see (real runs):

  $ ./prove.sh before
  rule: free shipping when LIST price >= $400
  COUNTEREXAMPLE
  price: $400 list
  paid:  $280.00 (30 percent off)
  loss:  $10.00 per order
  100 losing prices (counted over $50..$999)      exit code 1

  $ ./prove.sh after
  rule: free shipping when DISCOUNTED price >= $400
  PROVEN
  0 losing prices (counted over $50..$999)        exit code 0

Try: change FREE_AT in gate.py from 40000 to 42000 and prove the new rule again.
