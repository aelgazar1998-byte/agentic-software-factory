# Mission 2 — conflict against gap, and the only oracle

**The conflict:** R1 with R2 — both about state paid: R1 says a paid order ships within 3 business days, R2 says a paid order waits 5 business days for a fraud check before anything moves. Both cannot be true at once.

**The gap** (states on the states line that no rule covers): the states line has six states — paid, packed, shipped, delivered, cancelled, returned. The rules cover only paid (R1, R2), delivered (R3) and cancelled (R4). **packed, shipped and returned** have no rule at all.

**The ending:** for the uncovered states the ending is **ask the user** — the owner is away, so the work waits. A missing rule is a decision nobody has made, and the tooling must not invent it; the other two endings (fix the wording, refuse that part) need the same thing in the end: the owner.

**The only oracle:** the user — the owner of the decision — is the only oracle for what a specification should say. The tooling can find conflicts and gaps, but it cannot know what the shop wants done with a shipped order; only the owner can.
