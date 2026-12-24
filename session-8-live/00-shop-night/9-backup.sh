#!/bin/bash
# 9-backup.sh -- a backup that was tried: break a copy on purpose, then restore
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import shutil, sqlite3
def n(path):
    return sqlite3.connect(path).execute("select count(*) from orders").fetchone()[0]
before = n("factory.db")
print(f"Orders in the live database before: {before}")
shutil.copy("factory.db", "backup_try.db")
c = sqlite3.connect("backup_try.db")
c.execute("delete from orders")
c.commit()
print(f"A disk fault is faked in the copy -- orders after the loss: {n('backup_try.db')}")
shutil.copy("factory.db", "backup_try.db")  # the restore: good copy goes over the broken one
print(f"Restore done -- orders after the restore: {n('backup_try.db')}")
print("A backup you never tried to restore is only a hope. This one was tried.")
PY
rm -f backup_try.db
