# Two workers add 50 lines to a report: one shared file loses lines, owned files plus handoffs lose none.
# Run: python3 team.py --mode shared   (or: python3 team.py --mode owned)
import argparse, json, os, shutil, subprocess, sys, time

WORKERS, LINES, OUT = 2, 50, "out"


def clean_out():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)


def count_lines(path):
    with open(path, encoding="utf-8") as f:
        t = f.read()
    return t.count("\n") + (0 if t.endswith("\n") else 1)


def line_of(n, i):
    return "worker %d line %d of %d" % (n, i, LINES)


def worker_shared(n):
    # read whole file, wait, write whole file back: the classic lost update
    path = os.path.join(OUT, "report.md")
    for i in range(1, LINES + 1):
        text = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
        time.sleep(0.3 if i == 1 else 0.02)  # first wait: both workers read before either writes
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + line_of(n, i) + "\n")
    print("worker %d done" % n, flush=True)


def worker_owned(n):
    mine = os.path.join(OUT, "worker_%d.md" % n)
    with open(mine, "w", encoding="utf-8") as f:
        for i in range(1, LINES + 1):
            f.write(line_of(n, i) + "\n")
    hand = os.path.join(OUT, "handoff_%d.json" % n)
    with open(hand, "w", encoding="utf-8") as f:
        json.dump({"done": LINES, "left": 0, "evidence": mine}, f)
    print("worker %d done -> %s" % (n, mine), flush=True)


def spawn(mode):
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__),
                               "--worker", str(n), "--mode", mode])
             for n in range(1, WORKERS + 1)]
    for p in procs:
        p.wait()


def finish(mode):
    path = os.path.join(OUT, "report.md")
    if mode == "owned":
        parts = []
        for n in range(1, WORKERS + 1):
            hand = os.path.join(OUT, "handoff_%d.json" % n)
            if not os.path.exists(hand):
                print("missing %s" % hand)
                sys.exit(2)
            h = json.load(open(hand, encoding="utf-8"))
            ev = h.get("evidence", "")
            if not os.path.exists(ev):
                print("missing %s (evidence of worker %d)" % (ev, n))
                sys.exit(2)
            if h.get("done", -1) + h.get("left", -1) != LINES or count_lines(ev) != LINES:
                print("handoff %d does not match its evidence" % n)
                sys.exit(1)
            print("handoff %d ok (done %d, left %d)" % (n, h["done"], h["left"]))
            parts.append(open(ev, encoding="utf-8").read())
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(parts))  # only the orchestrator writes the report
    found = count_lines(path) if os.path.exists(path) else 0
    want = WORKERS * LINES
    print("expected %d lines, found %d" % (want, found))
    if found == want:
        print("COMPLETE")
        sys.exit(0)
    print("LOST %d lines" % (want - found))
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("shared", "owned"), required=True)
    ap.add_argument("--worker", type=int)
    a = ap.parse_args()
    if a.worker:
        (worker_shared if a.mode == "shared" else worker_owned)(a.worker)
        return
    clean_out()
    if a.mode == "shared":
        open(os.path.join(OUT, "report.md"), "w").close()  # start empty
        print("mode shared: %d workers x %d lines, one file %s/report.md" % (WORKERS, LINES, OUT), flush=True)
    else:
        print("mode owned: %d workers x %d lines, own file + handoff each" % (WORKERS, LINES), flush=True)
    spawn(a.mode)
    finish(a.mode)


main()
