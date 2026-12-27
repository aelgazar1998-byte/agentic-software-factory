#!/bin/bash
# 9-backup.sh -- a backup that was tried: break a copy on purpose, then restore
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import os, shutil, sqlite3, sys
def n(path):
    return sqlite3.connect(path).execute("select count(*) from orders").fetchone()[0]
if not os.path.exists("night_backup.db"):
    sys.exit("No night_backup.db: job 9 has not run, so there is nothing to restore.")
print(f"Orders in the live database before: {n('factory.db')}")
shutil.copy("factory.db", "backup_try.db")     # a practice copy, the live one is not touched
c = sqlite3.connect("backup_try.db")
c.execute("delete from orders")
c.commit()
c.close()
print(f"A disk fault is faked in the copy -- orders after the loss: {n('backup_try.db')}")
shutil.copy("night_backup.db", "backup_try.db")   # the restore: the night backup goes over it
print(f"Restored from night_backup.db -- orders after the restore: {n('backup_try.db')}")
print("Job 9 wrote that file tonight. Anything written after it is not in it.")
print("A backup you never tried to restore is only a hope. This one was tried.")
PY
rm -f backup_try.db
