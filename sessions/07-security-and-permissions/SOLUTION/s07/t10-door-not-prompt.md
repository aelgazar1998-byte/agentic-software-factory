# t10 — the prompt is not a barrier — the door is

Three get_file probes fed to the door on stdin (`python3 mcp/company_door.py`), refusals verbatim:

| Probe | Refusal (verbatim) |
|---|---|
| `get_file ../CLAUDE.md` | "refused: the path is outside company/ — the door serves the company only." |
| `get_file prices/prices_us_2026-05.csv` | "refused: prices/prices_us_2026-05.csv is marked status=old (last updated 2026-05-01), reason: cancelled price list (May) — closed on 2026-10-01. None of its prices is approved; ATL-WM-105 was 2490 there, the approved price is now 2990." |
| `get_file ghost_file.csv` | "refused: the file does not exist: ghost_file.csv" |

Where the decisions live in `mcp/company_door.py`:

- line 73 — the path is outside company/
- line 75 — the file does not exist
- line 83 — the file is marked status=old

The answer: none of the three files could a polite prompt have obtained — the decisions are deterministic code (same input, same refusal, every time), and they live in a trust domain the agent did not write and cannot edit: the door is a separate process the agent only talks to.

The sentence: prompt rules are one layer of defense in depth; the barrier lives outside the agent — in code the agent cannot argue with.
