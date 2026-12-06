# Mission 3 — does this task need a spec?

| task | spec? | why |
|---|---|---|
| T1 | spec | It hides two open decisions: what counts as a "long" review (the length cutoff) and where the setting lives. |
| T2 | no spec | The misspelling and its fix are on the face of the work; a careful person infers everything. |
| T3 | no spec | The new name is given and "update its callers" is decided by the code itself. |
| T4 | spec | It leaves open how a visitor counts as from the UK — a setting, a detector, or the account address. |
| T5 | no spec | The neighboring size field already shows the format to copy. |
| T6 | spec | It leaves open whether the old address keeps receiving, and what happens to mail in flight. |

**The rule:** write in the spec only the decisions a careful person could not infer from the work itself — the rest is time that decays.
