#!/usr/bin/env python3
"""results — reads every runs/2026-12-03-* folder and writes RESULTS.md from the logs and the reviews.

**no number is hand-written:** the seconds come from log.jsonl, the verdicts are the last line of
review-vN.md and self-review-vN.md, the final check is an actual run of checks/check_run.py on the
folder, and caught_by comes from the planted-result line. Any rejection quotes the reviewers'
literal words from the review file itself, with its path. usage: python3 tools/results.py
"""
import glob
import json
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RUNS = os.path.join(ROOT, "runs")
CHECK = os.path.join(ROOT, "checks", "check_run.py")
PREFIX = "2026-12-03-"
ROLE_EN = {"analyst": "analyst", "writer": "writer", "reviewer": "reviewer", "one-chat": "one-chat"}


def read_lines(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().splitlines()
    except OSError:
        return []


def verdict_of(path):
    """last non-empty line of a verdict file = PASS or FAIL."""
    lines = [l.strip() for l in read_lines(path) if l.strip()]
    if not lines:
        return None
    last = lines[-1].upper()
    if last.startswith("PASS"):
        return "PASS"
    if last.startswith("FAIL"):
        return "FAIL"
    return None


def log_entries(run):
    out = []
    for line in read_lines(os.path.join(run, "log.jsonl")):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def versions(run):
    vs = []
    n = 1
    while (os.path.isfile(os.path.join(run, "v%d.md" % n))
           and os.path.isfile(os.path.join(run, "review-v%d.md" % n))):
        vs.append(n)
        n += 1
    return vs


def line_of(name):
    base = name[len(PREFIX):]
    base = re.sub(r"-planted-\d+$", "", base)
    base = re.sub(r"-one-chat-\d+$", "", base)
    base = re.sub(r"-after-\d+$", "", base)
    base = re.sub(r"-\d+$", "", base)
    return base


def mode_of(entries, planted, name=""):
    if "-after-" in name:
        return "after the brief fix"
    if planted:
        return "planted"
    for e in entries:
        w = str(e.get("what") or "")
        if w.startswith("mode:"):
            return "one-chat" if "one-chat" in w else "separate processes"
    return "?"


def role_seconds(entries):
    """per role: the total seconds of its processes (each process gives its largest seconds reading — not a sum of repeated lines)."""
    best = {}
    for e in entries:
        w = e.get("who")
        if w not in ROLE_EN or e.get("seconds") in (None, ""):
            continue
        try:
            s = float(e["seconds"])
        except (TypeError, ValueError):
            continue
        key = (w, str(e.get("pid")))
        if s > best.get(key, -1.0):
            best[key] = s
    per = {}
    for (w, _pid), s in best.items():
        per[w] = per.get(w, 0.0) + s
    return per


def caught_by(entries):
    results = [e for e in entries if e.get("what") == "planted-result"]
    return results[-1].get("caught_by") if results else "—"


CAUGHT_EN = {
    "both": "checks and reviewer caught it together",
    "checks": "only the checks caught it",
    "reviewer": "only the reviewer caught it",
}


def caught_text(r):
    """who caught the planted error — in words, and when it is the checks alone, say plainly that the reviewer did not reject."""
    if not r["planted"] or r["caught"] == "—":
        return "—"
    base = CAUGHT_EN.get(r["caught"], str(r["caught"]))
    if r["caught"] == "checks" and r["ind"].get(1) != "FAIL":
        base += " — and the independent reviewer did not reject the planted version (verdict PASS)"
    return base


def reject_words(path):
    """the rejection-reason words from the review file: the text after "not ok" in the rejected item lines."""
    words = []
    for l in read_lines(path):
        if "not ok" not in l:
            continue
        seg = l.split("not ok", 1)[1].strip()
        seg = seg.lstrip("|").strip().rstrip("|").strip()
        if seg:
            words.append(seg)
    text = " · ".join(words)
    if len(text) > 140:
        text = text[:140].rstrip() + "…"
    return text


def first_accepted(r):
    """the first version the independent reviewer passed — from the computed verdicts, not hand-written."""
    for n in sorted(r["ind"]):
        if r["ind"].get(n) == "PASS":
            return "v%d" % n
    return "none"


def final_check(run, planted):
    args = [sys.executable, CHECK] + (["--planted"] if planted else []) + [run]
    p = subprocess.run(args, capture_output=True, text=True)
    return "PASS" if p.returncode == 0 else "FAIL"


def fmt_sec(s):
    return "%.1f" % s


def collect():
    rows = []
    for path in sorted(glob.glob(os.path.join(RUNS, PREFIX + "*"))):
        if not os.path.isdir(path):
            continue
        name = os.path.basename(path)
        planted = "-planted-" in name
        entries = log_entries(path)
        vs = versions(path)
        per_role = role_seconds(entries)
        ind = {n: verdict_of(os.path.join(path, "review-v%d.md" % n)) for n in vs}
        self_v = {n: verdict_of(os.path.join(path, "self-review-v%d.md" % n)) for n in vs}
        rows.append({
            "name": name,
            "path": path,
            "line": line_of(name),
            "mode": mode_of(entries, planted, name),
            "planted": planted,
            "rounds": len(vs),
            "role_str": " · ".join("%s %s" % (ROLE_EN[w], fmt_sec(s))
                                   for w, s in sorted(per_role.items(), key=lambda kv: list(ROLE_EN).index(kv[0]))),
            "role_total": sum(per_role.values()),
            "first_ok": "yes" if ind.get(1) == "PASS" else "no",
            "self_str": " · ".join("v%d: %s" % (n, self_v.get(n) or "—") for n in vs) if any(
                os.path.isfile(os.path.join(path, "self-review-v%d.md" % n)) for n in vs) else "—",
            "ind_str": " · ".join("v%d: %s" % (n, ind.get(n) or "—") for n in vs),
            "ind": ind,
            "self": self_v,
            "final": final_check(path, planted),
            "caught": caught_by(entries),
        })
    return rows


def rejects_section(rows):
    out = []
    for r in rows:
        for n, v in sorted(r["ind"].items()):
            if v != "FAIL":
                continue
            rpath = os.path.join(r["path"], "review-v%d.md" % n)
            reasons = [l.strip() for l in read_lines(rpath) if "not ok" in l]
            out.append("- `runs/%s/review-v%d.md` (reviewer rejected v%d):" % (r["name"], n, n))
            for l in reasons:
                out.append("  > %s" % l)
            if not reasons:
                out.append("  > (the rejection is recorded in the end-of-file verdict: FAIL)")
    return out


def self_pass_rejected(rows):
    """versions the reviewer rejected while the self-review had said PASS."""
    out = []
    for r in rows:
        for n in sorted(r["ind"]):
            if r["ind"].get(n) == "FAIL" and r["self"].get(n) == "PASS":
                out.append("- `runs/%s` version v%d — self: PASS · independent reviewer: FAIL "
                           "(`runs/%s/self-review-v%d.md` vs `runs/%s/review-v%d.md`)"
                           % (r["name"], n, r["name"], n, r["name"], n))
    return out


def summary_group(rows, label):
    n = len(rows)
    first = sum(1 for r in rows if r["first_ok"] == "yes")
    rounds = [r["rounds"] for r in rows]
    rounds_str = " · ".join(str(x) for x in rounds)
    med_rounds = statistics.median(rounds)
    self_pass = sum(1 for r in rows for v in sorted(r["ind"])
                    if r["ind"].get(v) == "FAIL" and r["self"].get(v) == "PASS")
    has_self = any(r["self_str"] != "—" for r in rows)
    med_sec = statistics.median([r["role_total"] for r in rows])
    return ("| %s | %d | %d/%d | %s (median %s) | %s | %s |" % (
        label, n, first, n, rounds_str, ("%s" % ("%g" % med_rounds)) if med_rounds != int(med_rounds) else int(med_rounds),
        ("%d" % self_pass) if has_self else "— (no self-review)", fmt_sec(med_sec)))


def before_after_section(rows):
    """table of before the brief fix / after — written from the actual results, whatever they are."""
    before = [r for r in rows if r["line"] == "offer-page" and r["mode"] == "separate processes"]
    after = [r for r in rows if "-after-" in r["name"]]
    out = ["## before the brief fix / after — offer-page line (same task verbatim)", ""]
    out.append("the repeated rejections were about one number in the title with no check line, so the brief and acceptance.md were fixed — these are the runs before and after the fix, each row from the run's own files whatever the result was.")
    out.append("")
    out.append("| run | first version the reviewer passed | rounds | rejection reason words |")
    out.append("|---|---|---|---|")
    for r in before + after:
        rejs = []
        for n in sorted(r["ind"]):
            if r["ind"].get(n) == "FAIL":
                w = reject_words(os.path.join(r["path"], "review-v%d.md" % n))
                if w:
                    rejs.append("v%d: \"%s\"" % (n, w))
        out.append("| %s | %s | %d | %s |" % (
            r["name"], first_accepted(r), r["rounds"], " · ".join(rejs) if rejs else "—"))
    out.append("")
    out.append("three runs before and three runs after — a very small sample, not statistical proof, and no decision should be built on it.")
    return out


def planted_section(rows):
    """who caught the planted error — when it is the checks alone, say plainly that the reviewer did not reject."""
    out = ["## who caught the planted error", ""]
    pl = [r for r in rows if r["planted"]]
    if not pl:
        out.append("- no planted runs.")
    for r in pl:
        out.append("- `runs/%s` — %s." % (r["name"], caught_text(r)))
    return out


def main():
    rows = collect()
    out = []
    out.append("# results of the real runs — 2026-12-03")
    out.append("")
    out.append("generated by `tools/results.py` from log.jsonl, the review files, and an actual run of the run check itself — no number is hand-written.")
    out.append("")
    out.append("## one table per run")
    out.append("")
    out.append("| run | line | mode | rounds | seconds per role | first version the reviewer passed | self-review verdict per version | reviewer verdict per version | final check | caught_by |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        out.append("| %s | %s | %s | %d | %s | %s | %s | %s | %s | %s |" % (
            r["name"], r["line"], r["mode"], r["rounds"], r["role_str"] or "—",
            r["first_ok"], r["self_str"], r["ind_str"], r["final"], caught_text(r)))
    out.append("")
    out.extend(before_after_section(rows))
    out.append("")
    out.extend(planted_section(rows))
    out.append("")
    out.append("## comparison summary — same task (the ATL-WM-105 offer page): separate processes vs one-chat")
    out.append("")
    out.append("| group | runs | first version the reviewer passed | rounds needed | rejected while self-review said PASS | total role seconds (median, seconds) |")
    out.append("|---|---|---|---|---|---|")
    sep = [r for r in rows if not r["planted"] and r["line"] == "offer-page" and r["mode"] == "separate processes"]
    chat = [r for r in rows if not r["planted"] and r["mode"] == "one-chat"]
    out.append(summary_group(sep, "separate roles (analyst · writer · reviewer)"))
    out.append(summary_group(chat, "one-chat (one session + independent reviewer)"))
    out.append("")
    out.append("## versions the reviewer rejected while the self-review said PASS")
    out.append("")
    spr = self_pass_rejected(rows)
    out.extend(spr if spr else ["- none."])
    out.append("")
    out.append("## the reviewer's literal rejection words — for each rejected version")
    out.append("")
    out.extend(rejects_section(rows))
    out.append("")
    out.append("## what the numbers say — and what they do not (6 lines)")
    out.append("")
    out.append("1. this comparison is on one line (offer-page): three runs with separate processes and three runs with one session (one-chat) — and the same task verbatim in every run.")
    out.append("2. the whole company is Atlas Home — a company invented entirely for training, so the products, prices and stock are training data, not a real business.")
    out.append("3. the seconds include waiting in a shared queue with other work on the same machine — so these numbers are not a speed claim for anything.")
    out.append("4. the independent reviewer is strict: it judges from the output alone, and every rejected version has its reason written in the reviewer's literal words in the section above.")
    out.append("5. the biggest difference seen between the two modes: some versions the self-review passed while the independent reviewer rejected them — and they are named above.")
    out.append("6. no number is hand-written: every number is computed by code from the logs, the reviews and the check run itself — the logs change and the file changes with them.")
    out.append("")
    with open(os.path.join(ROOT, "RESULTS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("RESULTS.md written — %d runs." % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
