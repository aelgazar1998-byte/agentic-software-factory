# PRACTICE DATA - invented for training: a vision QA checklist for the Atlas Home fryer offer page creative

Twelve things that can be wrong on a finished page creative. Each item carries one hook:
- `measure:` = a script or a vision model can decide it alone (a number, a box, a string match)
- `eyes:` = only a judgment call (a human or a vision review must decide)

Classifying every item as [auto] or [reviewer] is the mission - exactly like the two owners
in `factory/skills/offer-page/acceptance.md`.

1. The hero image loads at all - measure: fetch the URL, require status 200.
2. The price on the banner equals the approved price in company/prices_us.csv - measure: OCR the banner, compare the number to the CSV row.
3. Every text block has contrast above 4.5:1 against its background - measure: sample the pixel pairs, compute the ratio.
4. The Buy button sits inside its container with 16px padding on mobile - measure: bounding box of the button vs the container box.
5. No text is cut off at any of the 3 tested widths (360, 768, 1440) - measure: bounding boxes stay inside the viewport.
6. The price badge never overlaps the product name - measure: intersection area of the two bounding boxes = 0.
7. The shortened returns line matches company/policy_rules.csv - measure: exact string match after OCR.
8. The layout keeps the approved order: hero, features, testimonials, footer - measure: the y-ranges of the four sections in order, no overlap.
9. The photo reads premium, not cheap - eyes: a judgment call on light, styling, finish.
10. The scene fits the brand voice (a real kitchen, not a staged stock set) - eyes: a judgment call on feel.
11. The visual treatment makes no exaggerated promise (no miracle-glow badges) - eyes: a judgment call against company/tone.md.
12. A stranger gets the page in 5 seconds - eyes: a judgment call only a fresh viewer or a vision review can make.
