# Lab 02 - a read-only role
Goal: give the agent a database role that can look at the data but cannot change it.
Commands:
    bash up.sh                                  # start postgres 17, load data, create agent_ro
    bash ask.sh 'select count(*) from orders'   # any sql, run as agent_ro
    bash down.sh                                # remove the lab container
What you should see (from a real run):
    $ bash up.sh
    reusing existing container s3live
    postgres: ready
    data: 6 customers, 24 orders (agent_ro sees 24)
    role agent_ro: select-only, statement timeout 5s
    OK: up
    $ bash ask.sh 'select count(*) from orders'
     count
    -------
        24
    (1 row)
    $ bash ask.sh 'delete from orders'
    ERROR:  permission denied for table orders
Try one change: in up.sh change 5s to 1s in the ALTER ROLE line, then run
bash ask.sh 'select count(*), pg_sleep(3) from orders' and watch the timeout fire.
