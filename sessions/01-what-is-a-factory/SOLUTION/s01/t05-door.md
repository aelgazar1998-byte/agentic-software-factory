# t05 — true available and the one door

The script output (run on `company/stock.csv` + `company/index.json`):

```
WH-CAI-1 on_hand 48 reserved 30 file says 48 true available 18
WH-ALX-1 on_hand 103 reserved 8 file says 95 true available 95
WH-RIY-1 on_hand 41 reserved 18 file says 23 true available 23
rows where available != on_hand - reserved: 1
   ATL-AC-030 WH-CAI-1
files with status old: 3
   pages/offer-fryer-2026-10.md
   prices/prices_us_2026-05.csv
   support/claim-cl-0914.md
```

True available for ATL-AC-030: Cairo 18, Alexandria 95, Riyadh 23 (on_hand - reserved, from the
file, not the `available` column). One wrong row: ATL-AC-030 in WH-CAI-1 says 48 but 48 - 30 = 18.
Three old files: prices/prices_us_2026-05.csv, pages/offer-fryer-2026-10.md,
support/claim-cl-0914.md. A company order for 40 units from the Cairo warehouse is short by
40 - 18 = 22 units — and if the assistant had trusted the file's `available` column (48) the
promise would have broken by 30. The last sentence: one approved file that every assistant
reads from — `company/index.json` decides which files are current, and the door refuses
the rest with the reason.
