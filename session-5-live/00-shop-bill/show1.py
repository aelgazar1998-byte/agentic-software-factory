"""show1.py -- step 1: the 12 messages of the morning, the label hidden behind a dash."""
import lib
print("12 customer messages came in this morning. The shop must sort every one of them.")
print("a person already wrote the right label of each one, we keep it aside to check")
for m in lib.messages():
    t = m["text"]
    if len(t) > 78:
        t = t[:75] + "..."
    print("m%02d  %s - ?" % (m["id"], t))
