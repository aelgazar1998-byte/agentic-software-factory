#!/usr/bin/env python3
"""lap.py — measures the real-wall-clock seconds of every step and writes them into log.jsonl. no number is written by hand.

usage:
  python3 tools/lap.py <run> init <mode>              run mode: subagent-contexts or inline-personas (first line in the log)
  python3 tools/lap.py <run> start                    mark the start of the step (before you send the work)
  python3 tools/lap.py <run> log <who> <to> <what> <why> <result>
                                                      record the delivery; seconds = from the last start/log until now
"""
import json
import os
import sys
import time

MODES = {
    "subagent-contexts": "separation enforced mechanically (each role in its own context)",
    "inline-personas": "separation here is written instruction, not enforced",
}


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        return 2
    run, cmd = a[0], a[1]
    mark = os.path.join(run, ".lap")
    log = os.path.join(run, "log.jsonl")
    if cmd == "init":
        mode = a[2]
        if mode not in MODES:
            print("wrong mode")
            return 2
        e = {"who": "coordinator", "to": "log", "what": "mode:" + mode, "why": MODES[mode],
             "result": "passed", "seconds": 0}
        open(log, "a", encoding="utf-8").write(json.dumps(e, ensure_ascii=False) + "\n")
        open(mark, "w").write(repr(time.time()))
    elif cmd == "start":
        open(mark, "w").write(repr(time.time()))
    elif cmd == "log":
        who, to, what, why, result = a[2:7]
        now = time.time()
        t0 = float(open(mark).read()) if os.path.isfile(mark) else now
        e = {"who": who, "to": to, "what": what, "why": why, "result": result,
             "seconds": round(now - t0)}
        open(log, "a", encoding="utf-8").write(json.dumps(e, ensure_ascii=False) + "\n")
        open(mark, "w").write(repr(now))
        print("seconds=%d" % e["seconds"])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
