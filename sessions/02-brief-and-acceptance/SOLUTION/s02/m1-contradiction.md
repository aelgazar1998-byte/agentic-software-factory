# Mission 1 — the spec that argues with itself

The contradicting pair: **R2 with R5**, and they disagree about **back order**.

- R2: "When an order is confirmed and the warehouse shows no stock for it, put the order on back order automatically."
- R5: "No order is ever put on back order. This was decided by the owner on 2026-11-10."

Each rule is sensible on its own — R2 handles the no-stock case, R5 records an owner decision. The contradiction only appears when both are read together: both cannot hold at the same time.

What the executor would probably do if the spec was sent as-is: it would guess one of the two rules and build on it confidently — either back-ording orders the owner forbade, or refusing orders R2 wanted back-ordered. The guess is silent: nothing in the run flags it.

The fix: one rewritten sentence. Delete the automatic from R2 and make it: "When an order is confirmed and the warehouse shows no stock for it, stop and ask the owner." Now R2 and R5 both hold.
