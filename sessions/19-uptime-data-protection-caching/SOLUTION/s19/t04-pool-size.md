# t04 — the pool math

## Script output (data/pool_fleet.csv + data/db_server.txt — PRACTICE DATA)

```
app servers: 8 x pool 80 = 640 connections configured
HikariCP cap = cores x 2 + spindles = 104 x 2 + 1 = 209
overcommit: 640 / 209 = 3.06 x the documented cap
Little's Law, normal day: 50 tx/s x 0.1 s = 5.0 connections actually needed
Black Friday: 100 tx/s x 2.0 s SLA = 200 connections needed
Black Friday per app server: 25.0 connections per JVM
safe ceiling at 75% utilization: 156 connections
```

## The two sentences

A pool sized under 200 on Black Friday starves the queues: requests wait FIFO for a free connection, the 2-second SLA dies in the queue while the database CPU still looks half idle — the classic "the server is fine, the customers are gone". The 640-connection fleet does the opposite damage on an ordinary Tuesday: each open connection holds roughly 10–30 MB of memory on the database and 3.06x more than the 209 the hardware can use, so the database spends its time sharing out connections instead of serving them — small pools hurt, big pools hurt more.

## The numbers behind the sentences

- Normal day needs 5 connections total (Little's Law: 50 x 0.1) — a fraction of one pool per server.
- Black Friday needs 200 total, 25 per app server — the right pool is between 5 and 200 depending on the day, and never near 640.
- The 75% ceiling says even the correct 209-cap server should be driven to about 156 connections: past ~75–80% utilization, small utilization increases multiply the waiting time non-linearly.
- The cap formula needs the hardware you actually have: cores x 2 + effective spindles (here 104 x 2 + 1 SSD = 209) — know the machine before you size the pool.
