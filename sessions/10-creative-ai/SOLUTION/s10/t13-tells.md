# t13 — the slop tells (idea 16)

Scanner run on `data/landing_draft.html` (PRACTICE DATA):

```
TELL 1: purple gradient background
TELL 2: gradient logo
TELL 3: italic headline
TELL 4: emoji spam in the headline
TELL 5: letter-spaced all-caps pill
TELL 6: scroll to explore
TELL 7: random decorative blob
slop tells: 7
```

**The fix table — tell → concrete replacement:**

| # | Tell | Replacement |
|---|------|-------------|
| 1 | purple gradient background | one flat background color taken from a real reference page, no gradient |
| 2 | gradient logo | solid-color wordmark, one color, no `<linearGradient>` |
| 3 | italic headline | upright headline, weight carried by the font, not by `font-style:italic` |
| 4 | emoji spam in the headline | no emoji in headings; icons only where they name a real feature |
| 5 | letter-spaced all-caps pill | normal-case label, default letter-spacing |
| 6 | "Scroll to explore" | say what the page offers and let the layout invite the scroll |
| 7 | random decorative blob | no decorative shapes — only graphics that carry meaning |

**The closing rule:** hand the agent real references and screenshots of what you want —
not adjectives; give it the three apps whose look you mean and it stops averaging into
slop.
