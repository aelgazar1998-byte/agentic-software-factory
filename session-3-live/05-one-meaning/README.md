# Lab 5: one meaning

Goal: one shared metric definition turns three wordings into one number, while ad-hoc guesses give three.

Commands (in this folder, Docker running):

    bash up.sh          # throwaway postgres 17, shop data, read-only role agent_ro
    bash guess.sh       # three ad-hoc readings of "revenue" -- they disagree
    bash three.sh       # three wordings through ask.py -- one number
    bash down.sh        # remove the lab container

What you should see (from a real run):

    $ bash guess.sh
    1. all gross:            3755.13
    2. gross minus discount: 3445.53
    3. paid orders only:     2454.55
    $ bash three.sh
    metric: revenue
    SQL: SELECT sum(gross - discount - refund) AS revenue FROM orders WHERE status <> 'test'
    answer: 2388.55
    SAME

The model only picks a name from metrics.json; ask.py owns the SQL, so wording cannot move the number.
Try it: change the last wording in three.sh to "How much revenue did we make by month?" and rerun -- same metric, now grouped by month.
