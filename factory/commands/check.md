---
description: check an existing run or output — read the failure reasons and fix them
allowed-tools: Bash, Read, Task
---

Goal: **$ARGUMENTS**

1. Run: `python3 checks/check_run.py <path>` (or `checks/check_numbers.py --company` if the company data is what needs checking).
2. If FAIL: read the printed reasons, and for each reason state who is responsible (the writer / the analyst / the coordinator) and the exact fix required.
3. Send the fixes to the `writer` agent (or `analyst` for numbers), and re-check until PASS (at most 3 rounds).
4. At the end of the reply: a table — check | result before | after | what was fixed.
