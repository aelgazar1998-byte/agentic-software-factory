# Lab 3 -- the answer schema

Goal: an agent's answer is not free text -- it is a JSON with a fixed shape, checked first for shape, then for fact against the database.

Commands:

    python3 make_db.py                      # builds shop.db (10 fictional orders, safe to run twice)
    python3 check_answer.py good.json       # right shape, right number
    python3 check_answer.py bad_shape.json  # no sql key
    python3 check_answer.py wrong_fact.json # right shape, wrong number

What you should see (from a real run):

    $ python3 check_answer.py good.json
    shape: OK
    fact: OK
    $ python3 check_answer.py bad_shape.json
    shape: REJECTED no key: sql
    $ python3 check_answer.py wrong_fact.json
    shape: OK
    fact: WRONG, answer says 900.0, database says 450.49

Exit codes: 0 both pass, 2 shape rejected, 1 wrong number. schema.json is the contract: value (number), sql (starts with SELECT), as_of (YYYY-MM-DD), no other keys.

Try: change the value in good.json to 450.49 minus 100, or set as_of to 16/12/2026 -- the shape check rejects the date before the database is even opened.
