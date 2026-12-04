---
description: human gate — present what is ready to leave and ask for explicit approval
allowed-tools: Read, Bash, Write, Edit
---

Goal: **$ARGUMENTS** (a run folder or a line name)

1. Read `gate.md` and `review-v1.md` (or the latest review) in the requested folder.
2. Present to the human:
   - What the final output exactly is (file name + its first 5 lines).
   - Who reviewed it and what their verdict was.
   - What the risks are if it goes out without review.
3. Ask explicitly: "Do you approve release?" — **no publishing or sending action is allowed without an explicit yes from the human in the same session.**
4. Record the decision at the end of gate.md: the date + the human's decision verbatim + who approved.
