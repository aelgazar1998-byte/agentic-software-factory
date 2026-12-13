# Session 19 — how the solution was produced

Every deliverable in `s19/` was produced by really running the mission: each
number below came out of a script or tool executed on the repo (or on the
clearly marked practice files under `data/`), not from memory. Scripts were
plain `python3` stdlib one-off readers, run from the repo root (the folder
that contains `company/`); the drill ran in a scratch folder outside the repo.

## What was run, per mission

- **t01 uptime says nothing** — a loop ran `python3 checks/check_run.py`
  over all 26 folders under `runs/`: 26 exist, 18 pass (exit 0), 8 fail
  (exit 1: the 4 `*-planted-1` reels plus `archive-old-company`,
  `archive-partial`, `archive-scripted`, `first-fail`). The verbatim FAIL
  line was copied from
  `runs/2026-12-03-offer-page-planted-1/check-v1.txt`.
- **t02 edge limits** — a script read `data/edge_requests.csv` (PRACTICE
  DATA): 40 requests, 15 blocked at the edge with 429 (`reached_origin=no`),
  25 reached the origin, 3 distinct blocked IPs; 8 POST /login attempts from
  203.0.113.40 — a 5-per-minute rule passes 5 and blocks 3.
- **t03 token bucket** — a script simulated both policies over
  `data/office_ip_requests.csv` (48 requests): policy A (10/min per IP)
  allows 20, blocks 28, 8 of them innocent office users; policy B (token
  bucket per user, refill every 30 s) allows 26, blocks 22, 0 innocent.
  Alice 4 allowed / 2 blocked (refill in 28 s, then 5 s); bob 6/0; carol
  6/0; dave 20 of 30 blocked by the per-IP fallback.
- **t04 pool math** — a script read `data/pool_fleet.csv` and
  `data/db_server.txt`: 8 x 80 = 640 configured; HikariCP cap 104 x 2 + 1 =
  209; 640/209 = 3.06x the cap; Little's Law normal day 50 x 0.1 = 5; Black
  Friday 100 x 2.0 = 200 (25 per app server); 75% ceiling = 156.
- **t05 cache layers** — a script read `data/image_requests.csv`: 60
  requests — browser 20, cdn 18, redis 12, database 10; database share
  16.7%; 8 responses 304 Not Modified; 2 stale-price rows inside the TTL.
- **t06 web cache deception** — the practice tool ran for real from `data/`:
  `python3 cache_sim.py reset`, then the four requests in
  `t06-cache-deception.md`, transcripts copied verbatim; `cache_store.json`
  (created by the run) was deleted afterwards and the cache reset.
- **t07 restore drill** — the drill ran in a scratch folder outside the
  repo: baseline `shasum -a 256` (two 64-hex fingerprints), `zip -q
  ../backup-v1.zip report.txt notes.txt`, working copy changed to
  `version two` (never deleted), restore with `ditto -x -k` into a new
  `restored/` folder — restored report says `version one`, hashes match the
  baseline byte-for-byte, nothing overwritten.
- **t08 secrets and logs** — a script scanned `company/`, `factory/`,
  `checks/`, `mcp/` (76 files, skipping `__pycache__`/`.pyc`) for
  secret-like shapes: 0 matches. It then read every `runs/*/log.jsonl`:
  337 entries total, 33 with result=rejected, 0 carrying an email-like
  string, 0 carrying a token-like string. The verbatim FAIL line comes from
  `runs/2026-12-03-offer-page-planted-1/check-v1.txt`.

## Notes

- `data/` and everything in it is PRACTICE DATA invented for training — the
  Atlas Shop, its edge logs, the office minute, the fleet, the mini cache
  and the vault letter are deliberately wrong or fake and must never be
  copied anywhere real.
- Nothing outside the session folder was created or modified: the drill and
  all scripts ran in a scratch folder or read the repo only.
