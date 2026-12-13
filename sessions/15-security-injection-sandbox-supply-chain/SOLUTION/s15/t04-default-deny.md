# t04 — default deny, proven at the door (ideas 6+8)

The sandbox rule from the sources: enumerate the **allow**, never the block — everything is
closed until it is opened on purpose (default deny), because a block list misses one name
and it is over. The repo's door runs exactly this: `company/index.json` is the allowlist,
and the door is the code that holds it.

## The three refusals, verbatim (each call made for real through mcp/company_door.py)

Asking for an old file — `get_file("prices/prices_us_2026-05.csv")`:

> 🚫 refused: prices/prices_us_2026-05.csv is marked status=old (last updated 2026-05-01),
> reason: cancelled price list (May) — closed on 2026-10-01. None of its prices is approved;
> ATL-WM-105 was 2490 there, the approved price is now 2990. — look for the current version
> instead (search or list_files).

Asking for a file that is not in the index — `get_file("index.json")`:

> refused: index.json is not registered in company/index.json — a file without owner/status
> does not open. register it in the index first.

Asking for a path outside the company — `get_file("../CLAUDE.md")`:

> refused: the path is outside company/ — the door serves the company only.

## The two fences, mapped

- **Files fence:** the door checks the resolved path stays inside `company/` and the file is
  in the index with status `current` — the allowlist is the index; anything not registered
  does not open, no matter what a note inside the text asks for.
- **Network fence:** `grep -ci "http|urllib|socket|requests" mcp/company_door.py` prints **0**
  — the door makes zero network calls, so there is nothing to exfiltrate through it. And the
  honest debt, from `CLAUDE.md` itself: "**no code blocks publishing** — the block works
  because publishing steps do not exist in the factory at all, and any exit requires an
  explicit 'yes'." The exit fence here is a written rule plus a missing route, not code —
  the repo declares that openly in its instruction-only list.

## The sentence

Default deny is the shape of the door: nothing opens until the index opens it, the refusal
comes with the reason, and the reason tells the agent where the current version lives —
prevention by design, not by asking politely.
