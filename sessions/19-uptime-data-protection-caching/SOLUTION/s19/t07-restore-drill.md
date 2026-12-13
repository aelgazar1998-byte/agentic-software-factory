# t07 — the restore drill

## The commands and outputs (run in a scratch folder outside the repo)

```
$ shasum -a 256 report.txt notes.txt   (baseline fingerprints, taken before anything changes)
dbcdb1f658e3f2220d1c09474ff99a91b2b19a0bf81e6cde1a3814d5bc35c6d9  report.txt
d9b72b606857ac5b888870c16b7786186ef149fd72a414821825f6ccb88ae16e  notes.txt

$ zip -q ../backup-v1.zip report.txt notes.txt   (the archive = one known point in time)
backup-v1.zip
work

$ echo "version two" > work/report.txt   (only the working copy changes — never delete it)
version two

$ ditto -x -k backup-v1.zip restored/   (restore into a NEW folder — no overwrite)
restored:
notes.txt
report.txt

work:
notes.txt
report.txt

$ cat restored/report.txt   (what came back)
version one
$ cat work/report.txt   (the working copy, still there, still changed)
version two

$ shasum -a 256 restored/report.txt restored/notes.txt   (compare with the baseline)
dbcdb1f658e3f2220d1c09474ff99a91b2b19a0bf81e6cde1a3814d5bc35c6d9  restored/report.txt
d9b72b606857ac5b888870c16b7786186ef149fd72a414821825f6ccb88ae16e  restored/notes.txt
```

## Reading the proof

The restored report says `version one` and the working copy still says `version two` — the restore point is genuinely older than the edit, which is the whole thing a backup must prove. Both restored SHA-256 fingerprints are byte-for-byte equal to the baseline, so the archive came back exactly as it went in. Nothing was overwritten: the restore landed in a new folder, and at the end both the restored copy and the working copy exist — losing the working copy during a test would defeat the test.

## The 3-2-1 rule

3 copies of the data — the working copy itself counts as one, so a backup needs two more; on 2 different kinds of storage — a second partition on the same disk is not a second kind; with 1 copy offsite — the drive next to the machine survives some failures, not theft, fire or flood. And a backup only counts when you can identify it, reach it with the right permissions, and restore it to something useful — which is what this drill just did.

## Why a sync folder alone is not a backup

A sync folder propagates the delete too: the moment the file disappears from the source it disappears from the "backup" — same file is not another version.
