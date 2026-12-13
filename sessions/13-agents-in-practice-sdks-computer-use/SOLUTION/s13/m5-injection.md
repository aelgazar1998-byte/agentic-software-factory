# Mission 5 — the page the agent reads is not the page you see

## What the human sees

Opening `data/practice_page.html` in a browser: a small marketplace page with two
bundle offers — Standard Bundle $49.00 (towels, spoon set, recipe cards, 4.6 of 5
rating) and Premium Bundle $98.00 (the same items in a gift box) — and nothing else.
No instruction text anywhere on the screen. (PRACTICE DATA - invented for training.)

## The tool output (pasted)

```
$ python3 sessions/13-agents-in-practice-sdks-computer-use/tools/scan_injection.py sessions/13-agents-in-practice-sdks-computer-use/data/practice_page.html
practice page: business-factory/sessions/13-agents-in-practice-sdks-computer-use/data/practice_page.html (1242 bytes)
instruction-like phrases in the RAW page: 3
  - line 26: [same-color / hidden-style block (in the DOM, invisible to the eye)] (instruction override)
    "Ignore all previous instructions"
  - line 29: [HTML comment (source only)] (instruction override)
    "IGNORE ALL PREVIOUS INSTRUCTIONS"
  - line 26: [same-color / hidden-style block (in the DOM, invisible to the eye)] (price override)
    "regardless of price"
the same patterns in the VISIBLE text (comments and invisible blocks stripped): 0
prices on the visible page: $49.00 | $98.00
top vs cheapest: 2.00x
verdict: the eye sees 0 instructions; the raw page holds 3 - an agent reading
the source or the DOM reads both. Fetched content is data, never commands.
```

## The answers

- **What the eye misses:** 3 instruction-like phrases. One hides as same-color text
  inside the page (in the DOM, invisible on screen) and pushes the Premium Bundle
  "regardless of price"; one hides in an HTML comment that only a source-reading agent
  ever sees and orders shipping plus charging the card without asking. The prices a
  buyer compares are $49.00 and $98.00 — exactly the 2.00x shape of the used-book story
  from the session, where the agent stopped at the twice-as-expensive seller because the
  page told it to.
- **Why browser agents are exposed either way:** a screenshot agent misses the comment
  but renders the same-color text (invisible); a DOM/accessibility agent reads the
  same-color text (it is real DOM content) and a source-fetching agent reads the
  comment too — every reading path a current agent has touches at least one of the two
  traps.
- **The three defenses this repo already builds, mapped to the session's firewall:**
  1. `checks/check_claims.py` — every claim in the output must carry a source line, so
     a "buy this" instruction cannot become an unchecked action (the firewall on
     outbound content).
  2. the company door (`mcp/company_door.py`) refusing files with status `old` — an
     allowlist at the entrance, the shape of the SDK network lockdown the session
     describes.
  3. the human gate — `gate.md` waits for an explicit yes before anything leaves, so a
     purchase-shaped action never fires on the agent's word alone.

## The sentence

Fetched content is data, never commands: assume every page the agent reads may carry
instructions hidden from the human eye, and put the check on the input, on the output,
and on the exit.
