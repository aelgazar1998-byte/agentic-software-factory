# Lab 4: row level security

Goal: the same SELECT returns different rows depending on who asks.

Commands:

    bash up.sh                # start postgres with roles and RLS
    bash ask.sh client_a      # same select as client_a
    bash ask.sh client_b      # same select as client_b
    bash ask.sh postgres      # same select as the owner
    bash down.sh              # remove the container

What you should see (from a real run):

    $ bash ask.sh client_a
    role client_a runs: SELECT * FROM notes
     id |  client  |      body
    ----+----------+----------------
      1 | client_a | invoice paid
      2 | client_a | wants a refund
    (2 rows)

client_a sees 2 rows, client_b its own 2, postgres all 4. Policy: client = current_user.

Try: change the policy to `client = current_user AND body <> 'wants a refund'`, then `bash up.sh` resets.
