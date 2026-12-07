# t11 — pay for the difficulty

The table from `factory/agents/routing.md`, copied exactly:

| Level | Examples | Tier |
|---|---|---|
| easy | summarizing, classifying, converting one format to another, pulling a number from a file | cheap tier |
| medium | analysis, prioritization, a draft with ready numbers | mid tier |
| hard | a decision involving money, an obligation, or policy | strong tier |

The three lines, classified with the table:

- `weekly-report` — easy for the analyst part (pulling numbers from files is the table's own
  example) and medium for the writer part (a draft with ready numbers): cheap/mid tier.
- `offer-page` — medium: a draft with ready numbers from numbers.md, mid tier.
- `return-decision` — hard: a refund decision involving money and policy, strong tier.

The money rule in routing.md: "Any money or refund above 3,000 USD -> strong tier + a human
follows up on the decision, whatever the classification." For the return-decision line that
means the decision sheet may be prepared by the strongest tier, but the approve/reject itself
is never the factory's — the human signs it, exactly like the SKILL.md says ("the final
decision is the human's").

The cast the routing applies to — script output over `factory/agents/`:

```
$ python3 -c "import os; print(sorted(os.listdir('factory/agents')))"
['analyst.md', 'brief-check.md', 'reviewer.md', 'routing.md', 'tester.md', 'writer.md']
```

Agent files: analyst, brief-check, reviewer, routing, tester, writer.
