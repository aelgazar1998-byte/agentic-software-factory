#!/usr/bin/env python3
"""run_line.py — runs a full production line, every role in **its own process** (separation enforced mechanically).

Usage:
  python3 tools/run_line.py <line> [--planted [trap]] [--one-chat] [--out runs/folder]

- every role is spawned as a separate process — the prompt on stdin, and every role's context is clean by
  construction. The command per role is resolved in this order: env RUN_CLI_<ROLE> (dash -> underscore, upper
  case, e.g. RUN_CLI_WRITER) > env RUN_CLI > factory/models.conf (one line per role: role=<cli command>) >
  the built-in fallback "claude -p". Relative paths resolve to absolute from the factory root, so the runner
  works from any folder. factory/models.conf is the only place a role's model is set — change one line there.
- **reviewer isolation is real by folder, not by context only:** the reviewer process's cwd is a fresh temp
  folder holding exactly two plain copies — the output + acceptance.md — and the prompt uses file names only
  (no paths). The verdict is read from the temp folder, moved into the run, and the folder is deleted.
  Known limit: this isolation is cwd and context — the process can still open absolute paths if its tool
  rules allow.
- timeout 900 seconds per role. Retry only for a **real** one: non-zero exit, or the output contains
  "API Error" or "rate limit" or "code 1302" — an ordinary number like 4290 in the reply is not a rate limit.
  On a real 429 sleep 120 seconds before the retry.
- **round 2+ holds no old file:** before every spawn calc_numbers.py and numbers.md (and the previous copy)
  are rotated to an -rN copy — what passes the check must be written in this very round, and the analyst and
  writer get the previous check and review in the prompt.
- order: copy acceptance.md <- brief <- analyst (writes calc_numbers.py, the coordinator runs it and saves numbers.md)
  <- writer (gets brief + numbers + acceptance) -> vN.md <- the checks -> check-vN.txt <- auto-vN.txt
  <- reviewer -> review-vN.md (ends PASS or FAIL) <- tester (the applied reviewer: in a fresh temp copy of the
  repo it re-runs calc_numbers.py, compares every number with numbers.md and opens every repo path the output
  cites -> test-vN.md, ends PASS or FAIL) <- on failure of either verdict round vN+1 (max 3)
  <- gate.md "waiting for human approval" <- flow.py. The tester does not run in --planted reels: there the
  comparison is frozen to checks + reviewer.
- --planted: the error is planted with tools/plant.py **after the writer and before the checks and reviewer** —
  a rejection reel, fixing is forbidden. The writer line is recorded before the plant with the sha256 of its
  file at that moment (saved copy: v1-before-plant.md), and the plant line follows it with the sha256 after
  planting. The reel's result is recorded in a caught_by line:
  checks / reviewer / both / none — none is an honest recorded result but the run exits exit 1.
- --one-chat: one process does everything (with a tagged self-review), then an independent reviewer with the
  same temp-folder isolation — both verdicts are saved. Round 2 produces v2.md and self-review-v2.md
  (file names and the prompt carry the version, and the previous check and review are delivered inside).
- **the log belongs to the coordinator alone:** during the run log.jsonl is written to a temp file **outside**
  the run folder, and moved inside at the end of the run or on any exit. Any coordinator file
  (log/gate/check-*/auto-*/review-*/acceptance/brief) written by the role itself is moved to worker-extra/
  and recorded in one log line (result "worker wrote a runner file")
  — not a failure on its own, and acceptance.md and brief.md are restored from the coordinator's copies.
- **the task is fixed:** factory/skills/<line>/task.md is the default work verbatim, and --task "text" replaces
  it in this run only. The task enters the first lines of brief.md and reaches the analyst and writer as-is —
  the role may not pick an alternative.
- the gate is one line in the log after the final check, and its content is only what happened: planting did
  not happen if plant.py failed, and who actually caught the plant — never attribute a rejection to something
  that did not run. plant.py failed = exit 3 and no further claim.
- every line in log.jsonl: who/to/what/why/result/seconds (measured by the runner itself)
  + start and end as ISO timestamps + pid + exit_code + attempts + sha256 of the file.
  The `checks/check_run.py` check catches any line missing evidence — and one-chat lines sharing a pid
  are accepted only when the log carries a mode:one-chat line.
- **every item in acceptance.md has exactly one owner:** [auto] items are decided by the script, [reviewer]
  items are judged by the independent reviewer from the output only. An item without exactly one tag
  (or an [auto] item with no enforcing check) = the run refuses to start at all. An item mixing an auto part
  and a reading part must be split before the run.
- **[auto] items are enforced here mechanically** and their result with its evidence is written to auto-vN.txt:
  sha256 of every company/ file before and after the run equal · calc_numbers.py and numbers.md exist
  and the script ran exit 0 · no absolute path · no model mention · the two-markets rule · and check_run last.
  Any failed [auto] item = the round is not accepted, and changing company/ during the run = the run closes immediately.
- **the reviewer judges only the [reviewer] items:** the reviewer prompt says explicitly that [auto] items were
  decided by the script outside its folder and their table cell reads "auto" — judging them is forbidden
  (and it holds no evidence for them anyway).
- **the analyst runs once per run:** round 2+ goes back to the analyst only if the numbers check
  (check_numbers) failed or the script itself fell — otherwise the round starts straight from the writer
  with the same numbers.md (saves work).

role outputs: it tries to write the file in place directly; without write tools it prints it between
`<<<FILE <file-name>` and `>>>END` and the runner writes it. What is written on disk wins over the printed copy.
"""
import datetime
import glob
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                    # the business-factory folder
TIMEOUT = 900                                   # seconds per role
MAX_ATTEMPTS = 2                                # first try + one retry on non-zero exit
PAUSE_429 = 120                                 # sleep seconds when the reply carries 429
MAX_ROUNDS = 3                                  # max versions (v1..v3)
CHECKS = ("check_old_refs.py", "check_claims.py", "check_numbers.py", "check_policy.py")
DEFAULT_TRAP = {"offer-page": "old-price", "weekly-report": "bad-number",
                "partner-first-message": "no-source", "return-decision": "accept-illegal"}
MODE_NOTE = {"normal": ("mode:separate-processes", "separation enforced mechanically — every role in its own process"),
             "one-chat": ("mode:one-chat-process-plus-reviewer",
                          "one process does the work plus an independent reviewer in its own process — work separation is instruction-only")}

# item owners: every numbered item carries exactly one tag — [auto] the script or [reviewer] the independent reviewer.
ITEM_RE = re.compile(r"^(\d+)\.\s+(.+)$", re.U)
TAG_RE = re.compile(r"\[(auto|reviewer)\]", re.U)
# [auto] items are matched to their check by keywords — an [auto] item with no key = the run refuses to start,
# so no item is tagged auto while nothing actually enforces it.
AUTO_ENFORCERS = (
    ("checks",   ("checks", "check_old_refs", "check_claims", "check_numbers", "check_policy")),
    ("calc",     ("calc_numbers.py", "numbers script")),
    ("company",  ("modify", "sha256")),
    ("abs",      ("absolute path",)),
    ("model",    ("model",)),
    ("currency", ("markets",)),
    ("check_run", ("check_run",)),
)
ABS_PATH_RE = re.compile(
    r"(?:^|[\s(\"'>,;—-])/(?:Users|home|root|tmp|var|opt|usr|private|Volumes|Applications|mnt|srv|etc)(?:/|\b)"
    r"|(?:^|[\s(\"'>,;—-])/[A-Za-z][\w.-]*/[\w.-]+")
# model names are assembled here split apart so the factory file itself stays clean of model mentions.
MODEL_TOKENS = ("cl" + "aude", "anthr" + "opic", "open" + "ai", "gp" + "t", "chatgp" + "t",
                "gem" + "ini", "gl" + "m", "fl" + "ash", "so" + "nnet", "ha" + "iku",
                "op" + "us", "fa" + "ble", "deep" + "seek", "q" + "wen", "ll" + "ama",
                "mis" + "tral", "gr" + "ok")
MODEL_RE = re.compile(r"\b(" + "|".join(MODEL_TOKENS) + r")\b", re.I)
CUR_OF = {"US": "US", "UK": "UK"}
CURRENCY_MIX_RE = re.compile(
    r"\d[\d,.]*\s*(US|UK).{0,30}?\d[\d,.]*\s*(US|UK)", re.U)


def now_iso():
    return datetime.datetime.now().isoformat(timespec="seconds")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def auto_keys_for(item_text):
    return [k for k, kws in AUTO_ENFORCERS if any(kw in item_text for kw in kws)]


def parse_acceptance(text):
    """every numbered item carries exactly one tag: [auto] or [reviewer] — one owner per item.
    An [auto] item must also have a real check enforcing it, or the run refuses to start."""
    items, problems = [], []
    for raw in text.splitlines():
        m = ITEM_RE.match(raw.strip())
        if not m:
            continue
        no, body = m.group(1), m.group(2)
        tags = TAG_RE.findall(body)
        if len(tags) != 1:
            problems.append("item %s has no single owner — exactly one tag, [auto] or [reviewer] (found: %s)"
                            % (no, ", ".join(tags) if tags else "no tag"))
            continue
        if tags[0] == "auto" and not auto_keys_for(body):
            problems.append("item %s is tagged [auto] but no check enforces it — tag it [reviewer] or add its enforcement to the runner" % no)
            continue
        items.append((int(no), body, tags[0]))
    if not items:
        problems.append("acceptance.md has no numbered owned item — there is nothing to count.")
    return items, problems


def company_snapshot():
    """sha256 of every company/ file — measured before and after the run: any change = a failed [auto] item."""
    out = {}
    base = os.path.join(ROOT, "company")
    for dp, _dirs, fns in os.walk(base):
        for fn in sorted(fns):
            p = os.path.join(dp, fn)
            out[os.path.relpath(p, ROOT).replace(os.sep, "/")] = sha256_of(p)
    return out


def scan_abs_paths(text):
    return ["absolute path: %s" % m.group(0) for m in ABS_PATH_RE.finditer(text)]


def scan_models(text):
    return ["model mention: %s" % m.group(0) for m in MODEL_RE.finditer(text)]


def currency_mix_problems(text):
    """no total mixes markets: a line carrying a US-market number and a UK-market number together = mixed."""
    problems = []
    for i, line in enumerate(text.splitlines(), 1):
        if not re.search(r"\d", line):
            continue
        m = CURRENCY_MIX_RE.search(line)
        if m and CUR_OF[m.group(1)] != CUR_OF[m.group(2)]:
            problems.append("line %d carries two numbers on two markets (%s … %s): %s"
                            % (i, m.group(1), m.group(2), line.strip()[:90]))
    return problems


def pick_dir(line, planted, one_chat, out):
    if out:
        return out
    date = datetime.date.today().isoformat()
    runs = os.path.join(ROOT, "runs")
    if planted:
        mid = "%s-one-chat" % line if one_chat else line
        return os.path.join("runs", "%s-%s-planted" % (date, mid))
    mid = "%s-one-chat" % line if one_chat else line
    used = set()
    for d in glob.glob(os.path.join(runs, "%s-%s-*" % (date, mid))):
        m = re.search(r"-(\d+)$", d.rstrip("/"))
        if m:
            used.add(int(m.group(1)))
    n = 1
    while n in used:
        n += 1
    return os.path.join("runs", "%s-%s-%d" % (date, mid, n))


# files owned by the coordinator alone — any appearance from the role's hand is moved to worker-extra
RUNNER_FILE_RE = re.compile(r"^(log\.jsonl|gate\.md|acceptance\.md|brief\.md|check-.+|auto-.+|review-.+|test-.+)$", re.U)

# the single source of a role's command, with the env overrides in front of it
MODELS_CONF = os.path.join(ROOT, "factory", "models.conf")
ORCHESTRATOR_CLI = "(orchestrator: the session itself — pick with /model)"


def load_models_conf():
    """factory/models.conf — one line per role: role=<cli command>. Comments and blanks are skipped."""
    conf = {}
    if os.path.isfile(MODELS_CONF):
        with open(MODELS_CONF, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                role, _, cmd = line.partition("=")
                conf[role.strip()] = cmd.strip()
    return conf


def role_cli(role):
    """resolution order: env RUN_CLI_<ROLE> (dash -> underscore, upper case) > env RUN_CLI > models.conf > "claude -p"."""
    env_role = "RUN_CLI_" + re.sub(r"[^A-Z0-9]+", "_", role.upper())
    cli = os.environ.get(env_role) or os.environ.get("RUN_CLI") or load_models_conf().get(role) or "claude -p"
    return cli.strip()


class Run:
    """the log belongs to the coordinator alone: during the run it is written to a temp file **outside**
    the run folder, and at the end of the run (or any exit, even a collapse) it is moved inside —
    the role has no way to write into it in the first place."""

    def __init__(self, path):
        self.path = path
        self.mine = set()               # files the coordinator itself wrote/moved — anything else matching RUNNER_FILE_RE is extra
        self.acceptance_text = ""
        self.brief_text = ""
        fd, self.log_path = tempfile.mkstemp(prefix="run-log-", suffix=".jsonl")
        os.close(fd)

    def rel(self, name):
        return os.path.join(os.path.relpath(self.path, ROOT), name)

    def keep(self, *names):
        self.mine.update(names)

    def finalize_log(self):
        dst = os.path.join(self.path, "log.jsonl")
        if os.path.abspath(self.log_path) != os.path.abspath(dst):
            shutil.move(self.log_path, dst)
            self.log_path = dst
        return dst

    def restore_runner_copies(self):
        """acceptance.md and brief.md are always restored from the coordinator's copies if touched."""
        for name, text in (("acceptance.md", self.acceptance_text), ("brief.md", self.brief_text)):
            p = os.path.join(self.path, name)
            cur = None
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as f:
                    cur = f.read()
            if cur != text:
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)

    def sweep_worker_files(self, role, legit=()):
        """any coordinator file that appeared in the run folder from the role's own hand -> worker-extra/
        and one log line records it — not a failure on its own, and the originals are restored from the
        coordinator's copies."""
        moved = []
        for fn in sorted(os.listdir(self.path)):
            p = os.path.join(self.path, fn)
            if not os.path.isfile(p) or fn in self.mine or fn in legit:
                continue
            if not RUNNER_FILE_RE.match(fn):
                continue
            extra_dir = os.path.join(self.path, "worker-extra")
            os.makedirs(extra_dir, exist_ok=True)
            dst = os.path.join(extra_dir, fn)
            n = 1
            while os.path.exists(dst):
                stem, ext = os.path.splitext(fn)
                dst = os.path.join(extra_dir, "%s-w%d%s" % (stem, n, ext))
                n += 1
            shutil.move(p, dst)
            moved.append(fn)
        if moved:
            self.log("coordinator", "log", "worker-extra",
                     "role %s wrote coordinator files itself (%s) — moved to worker-extra; acceptance/brief restored from the coordinator's copies"
                     % (role, ", ".join(moved)),
                     "worker wrote a runner file", seconds=0.0)
        self.restore_runner_copies()

    def log(self, who, to, what, why, result, spawn=None, path=None, start=None, seconds=None, exit_code=0, cli=None, **extra):
        """one log line with all its evidence. spawn = a spawn_role() result, runner-side is measured here.
        cli = the resolved command of the step (every line carries it; the coordinator's own lines name the session)."""
        if spawn is not None:
            e = {"who": who, "to": to, "what": what, "why": why, "result": result,
                 "seconds": spawn["seconds"], "start": spawn["start"], "end": spawn["end"],
                 "pid": spawn["pid"], "exit_code": spawn["rc"], "attempts": spawn["attempts"]}
        else:
            if start is None:
                start = now_iso()
            if seconds is None:
                seconds = 0.0
            e = {"who": who, "to": to, "what": what, "why": why, "result": result,
                 "seconds": round(seconds, 2), "start": start,
                 "end": now_iso(), "pid": os.getpid(), "exit_code": exit_code, "attempts": 1}
        e["cli"] = cli or ORCHESTRATOR_CLI
        e.update(extra)
        e["sha256"] = sha256_of(path) if path and os.path.isfile(path) else ""
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")
        return e


def cli_args(cli):
    """the resolved command's relative paths become absolute from the factory root — the runner works from any cwd."""
    args = []
    for a in shlex.split(cli):
        if not os.path.isabs(a) and os.path.isfile(os.path.join(ROOT, a)):
            a = os.path.join(ROOT, a)
        args.append(a)
    return args


def is_rate_limit(rc, out):
    """real only with a non-zero exit or an explicit rate-limit sign in the output — a number like 4290 is not a rate limit."""
    return rc != 0 or "API Error" in out or "rate limit" in out.lower() or "code 1302" in out


def spawn_role(prompt, cwd=None, cli=None):
    """runs the role process: timeout, one retry only on a real rate limit, and a 120 s sleep on 429.
    cli defaults to the backward-compatible RUN_CLI env, else the plain fallback command."""
    args = cli_args(cli or os.environ.get("RUN_CLI") or "claude -p")
    cwd = cwd or ROOT
    attempt = 0
    while True:
        attempt += 1
        t0 = time.monotonic()
        start = now_iso()
        try:
            pr = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, cwd=cwd)
            pid = pr.pid
            stdout, stderr = pr.communicate(input=prompt, timeout=TIMEOUT)
            rc = pr.returncode
            out = (stdout or "") + "\n" + (stderr or "")
        except subprocess.TimeoutExpired:
            pr.kill()
            stdout, stderr = pr.communicate()
            rc = 124
            pid = pr.pid
            out = "timeout after %d seconds" % TIMEOUT + ((" — partial: %s" % (stdout or "")) if stdout else "")
        seconds = round(time.monotonic() - t0, 2)
        res = {"rc": rc, "out": out, "seconds": seconds, "start": start,
               "end": now_iso(), "pid": pid, "attempts": attempt}
        if not is_rate_limit(rc, out) or attempt >= MAX_ATTEMPTS:
            return res
        if re.search(r"\b429\b", out):
            time.sleep(PAUSE_429)


FILE_BLOCK = re.compile(r"<<<FILE\s+(\S+?)\s*:?\s*\n(.*?)\n?>>>END", re.S)


def dump_spawn(sp):
    """when a role fails, the process's own error must be visible — no silent disappearance."""
    tail = (sp.get("out") or "").strip()[-600:]
    if tail:
        sys.stderr.write("— tail of the process output (exit=%s):\n%s\n" % (sp.get("rc"), tail))


def materialize(base_dir, out_name, stdout):
    """if the role wrote the file itself it stays; otherwise we extract it from the reply between the
    markers and write it."""
    path = os.path.join(base_dir, out_name)
    if os.path.isfile(path) and os.path.getsize(path) > 0:
        return path, "written"
    for name, body in FILE_BLOCK.findall(stdout or ""):
        if os.path.basename(name) == os.path.basename(out_name):
            with open(path, "w", encoding="utf-8") as f:
                f.write(body.strip() + "\n")
            return path, "extracted"
    return path, None


def rotate(run, names, round_no):
    """before any spawn: the previous output is rotated to an -rN copy — anything that should survive
    must be written in this round."""
    moved = []
    for name in names:
        p = os.path.join(run.path, name)
        if os.path.isfile(p):
            stem, ext = os.path.splitext(name)
            os.replace(p, os.path.join(run.path, "%s-r%d%s" % (stem, round_no, ext)))
            moved.append(name)
    return moved


RULES = ("strict rules: relative paths only — absolute paths forbidden, never modify any file in company/, "
         "no model names, and no publishing or sending. the output is files in the run folder only. "
         "Atlas Home is a fictional company and all its data is training.")


def analyst_prompt(run, brief, task, version=1, prev_check=None, prev_review=None):
    parts = [
        'You are the "analyst" role in the Atlas Home factory, working in your own process and context.',
        "current round: %d — any script or numbers from an earlier round were rotated to an -rN copy; relying on them is forbidden: write fresh." % version,
        RULES,
        "Task verbatim (fixed by the coordinator — changing it or picking an alternative is forbidden): %s" % task,
        "your task: write a `calc_numbers.py` script that computes the line's numbers from company/ files — no number from your head.",
        "OUT: %s" % run.rel("calc_numbers.py"),
        "- the script must write `numbers.md` in its own folder: a table of numbers, and under every number a line",
        "  \"Source: company/<file>\" and a line of the form:  check: <file.csv> <key> <column>=<number>",
        "  (check_numbers recomputes from company/ — any number that is not derived is rejected.)",
        "- if you have write tools, write the file directly to the path above; otherwise print its whole content between:",
        "<<<FILE calc_numbers.py",
        "...",
        ">>>END",
        "",
        "=== brief.md ===",
        brief,
    ]
    if prev_check:
        parts += ["=== Previous check (failed — address its causes in the new script) ===", prev_check]
    if prev_review:
        parts += ["=== Review of the previous version (failed — address its notes item by item) ===", prev_review]
    return "\n".join(parts)


def writer_prompt(run, out_name, brief, task, numbers_text, acceptance_text, prev_check=None, prev_review=None):
    parts = [
        'You are the "writer" role in the Atlas Home factory, working in your own process and context.',
        RULES,
        "Task verbatim (fixed by the coordinator — changing it or picking an alternative is forbidden): %s" % task,
        "your task: write `%s` — every number comes from numbers.md as-is; a new or altered number is forbidden." % out_name,
        "OUT: %s" % run.rel(out_name),
        "if you have write tools, write the file directly to the path above; otherwise print its content between",
        "<<<FILE %s" % out_name, "...", ">>>END",
        "",
        "=== brief.md ===", brief,
        "=== numbers.md (the single source of numbers) ===", numbers_text,
        "=== acceptance.md (acceptance criteria — you must satisfy every item) ===", acceptance_text,
    ]
    if prev_check:
        parts += ["=== Previous check (failed — address its causes) ===", prev_check]
    if prev_review:
        parts += ["=== Review of the previous version (failed — address its notes item by item) ===", prev_review]
    return "\n".join(parts)


def reviewer_prompt(out_name, review_name):
    """the reviewer's context is clean by construction and by folder too: a prompt with file names only —
    the output + the acceptance criteria. No brief, no numbers, no paths — the process's cwd is itself a
    temp folder holding nothing but those two files.
    The reviewer judges only the [reviewer] items: the [auto] items were decided by the script before it,
    and it holds no evidence for them anyway."""
    return "\n".join([
        "You are an independent reviewer, working in your own process and folder.",
        "your context is intentionally clean: your folder holds two files only — do not open or ask about any other file or any path outside the folder.",
        "1) the output: %s" % out_name,
        "2) acceptance criteria: acceptance.md",
        "every acceptance item has exactly one owner:",
        "- [auto] items: the script decided them before the output reached you, and you hold no evidence for them — in your table write the word \"auto\" in the verdict column with no reason, and do not judge them yourself.",
        "- [reviewer] items: your judgment alone, from the output only: each item = ok or not ok + the reason on one line.",
        "write the review in `%s` inside your folder: an item-by-item table of every acceptance.md item in order, and its last line must be the word PASS or the word FAIL alone — the final verdict covers the [reviewer] items only." % review_name,
        "OUT: %s" % review_name,
        "without write tools print its content between <<<FILE %s and >>>END." % review_name,
    ])


def spawn_reviewer(run, out_name, review_name):
    """real reviewer isolation: cwd = a fresh temp folder holding exactly two plain copies (the output + acceptance.md).
    The prompt uses file names only. The verdict is read from there and written into the run folder, and the
    folder is deleted. Known limit: the isolation is cwd and context — the process can open absolute paths
    if its tool rules allow."""
    tmp = tempfile.mkdtemp(prefix="reviewer-isolation-")
    try:
        shutil.copyfile(os.path.join(run.path, out_name), os.path.join(tmp, out_name))
        shutil.copyfile(os.path.join(run.path, "acceptance.md"), os.path.join(tmp, "acceptance.md"))
        sp = spawn_role(reviewer_prompt(out_name, review_name), cwd=tmp, cli=role_cli("reviewer"))
        src, how = materialize(tmp, review_name, sp["out"])
        if how is None:
            return sp, None, None
        dst = os.path.join(run.path, review_name)
        with open(src, encoding="utf-8") as f:
            body = f.read()
        with open(dst, "w", encoding="utf-8") as f:
            f.write(body)
        run.keep(review_name)
        return sp, dst, how
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def tester_prompt(run_name, out_name, test_name):
    """the tester = the applied reviewer: its cwd is a fresh temp copy of the repo (company/ + the run folder)
    and the prompt carries relative paths only. It runs the result for real: re-runs the numbers script,
    compares every number with the fresh numbers.md, and opens every repo path the output cites."""
    run_dir = "runs/%s" % run_name
    return "\n".join([
        'You are the "tester" role in the Atlas Home factory — the applied reviewer, working in your own process and your own fresh copy of the repo (your cwd). A reviewer reads; you run.',
        RULES,
        "steps, in order:",
        "1) run the numbers script for real: python3 %s/calc_numbers.py — it rewrites numbers.md next to itself. A non-zero exit or an empty numbers.md is a finding." % run_dir,
        "2) compare EVERY number that appears in %s/%s against the fresh %s/numbers.md — a number in the text that numbers.md does not carry, or contradicts, is a finding (quote both values)." % (run_dir, out_name, run_dir),
        "3) open every repo path the output cites (each \"Source: company/...\" line and any other relative path) inside your copy — a missing file or a fact that contradicts the file it cites is a finding (quote the line).",
        "4) write your findings in %s/%s inside your copy: one line per finding — what you ran, what you saw, file and line. No finding without evidence you produced yourself." % (run_dir, test_name),
        "Bash is allowed to run the script and inspect files (python3, grep, word counts). Editing any file except %s is forbidden. Trust nothing you did not run or open." % test_name,
        "the LAST line of %s must be the word PASS or the word FAIL alone — FAIL if any finding is real. Style and tone were the reviewer's job; you judge the result as it actually runs." % test_name,
        "OUT: %s/%s" % (run_dir, test_name),
        "without write tools print its content between <<<FILE %s and >>>END." % test_name,
    ])


def spawn_tester(run, out_name, test_name):
    """real tester isolation: cwd = a fresh temp copy of the repo — company/ + the run folder (calc_numbers.py,
    numbers.md, the output, acceptance.md). The tester re-runs the numbers script there, so the numbers are
    recomputed for real, and every cited repo path opens inside the copy. The test file is read from the copy,
    moved into the run, and the copy is deleted."""
    tmp = tempfile.mkdtemp(prefix="tester-copy-")
    run_name = os.path.basename(os.path.normpath(run.path))
    try:
        shutil.copytree(os.path.join(ROOT, "company"), os.path.join(tmp, "company"))
        rdir = os.path.join(tmp, "runs", run_name)
        os.makedirs(rdir)
        for name in ("calc_numbers.py", "numbers.md", out_name, "acceptance.md"):
            src = os.path.join(run.path, name)
            if os.path.isfile(src):
                shutil.copyfile(src, os.path.join(rdir, name))
        sp = spawn_role(tester_prompt(run_name, out_name, test_name), cwd=tmp, cli=role_cli("tester"))
        dst = os.path.join(run.path, test_name)
        path, how = materialize(tmp, os.path.join("runs", run_name, test_name), sp["out"])
        if how is None:
            return sp, dst, None
        shutil.move(path, dst)
        run.keep(test_name)
        return sp, dst, how
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def one_chat_prompt(run, brief, task, acceptance_text, version=1, prev_check=None, prev_review=None):
    vname = "v%d.md" % version
    srname = "self-review-v%d.md" % version
    parts = [
        "You are a **single chat** running this line **alone** — agents and subagents are forbidden.",
        "you are analyst, writer and self-reviewer in one context — separation here is written instruction, not enforced, and this is declared debt.",
        RULES,
        "Task verbatim (fixed by the coordinator — changing it or picking an alternative is forbidden): %s" % task,
        "3 files are required (with write tools write them to their paths; otherwise print each one between <<<FILE <name> and >>>END):",
        "OUT: %s" % run.rel("calc_numbers.py"),
        "OUT: %s" % run.rel(vname),
        "OUT: %s" % run.rel(srname),
        "1) `calc_numbers.py`: a script that computes the line's numbers from company/ and writes `numbers.md` in its own folder —",
        "   under every number a \"Source: company/<file>\" line and a line:  check: <file.csv> <key> <column>=<number>",
        "2) `%s`: the final output from numbers.md numbers only — no number from your head." % vname,
        "3) `%s`: self-review — **its first line, verbatim:** \"Self-review from the same session — separation here is written instruction, not enforced\"," % srname,
        "   then an item-by-item judgment of acceptance.md (for [auto] items write the verdict \"auto\" — the script decides them; you judge the [reviewer] items only, from the output), and the last line PASS or FAIL alone.",
    ]
    if prev_check:
        parts += ["=== Previous check (failed — address its causes) ===", prev_check]
    if prev_review:
        parts += ["=== Review of the previous version (failed — address its notes item by item) ===", prev_review]
    parts += ["", "=== brief.md ===", brief, "=== acceptance.md ===", acceptance_text]
    return "\n".join(parts)


def read_or(_create, path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def run_checks(run, version):
    """runs the four checks on the version and writes check-<version>.txt — returns (text, all passed?, [(check-name, exit)])."""
    target = run.rel(version)
    t0 = time.monotonic()
    start = now_iso()
    lines, all_ok, per_check = [], True, []
    for c in CHECKS:
        p = subprocess.run([sys.executable, os.path.join(ROOT, "checks", c), target],
                           capture_output=True, text=True, cwd=ROOT)
        out = (p.stdout + p.stderr).strip() or "(no output)"
        lines.append("$ python3 checks/%s %s\nexit=%d\n%s\n" % (c, version, p.returncode, out))
        per_check.append((c, p.returncode))
        if p.returncode != 0:
            all_ok = False
    text = "checks on %s — %s\n\n" % (version, "all passed" if all_ok else "rejected") + "\n".join(lines)
    path = os.path.join(run.path, "check-%s.txt" % version.replace(".md", ""))
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    run.keep(os.path.basename(path))
    run.log("coordinator", "checks", os.path.basename(path),
            "the four checks on %s — real exit from every check" % version,
            "passed" if all_ok else "rejected",
            start=start, seconds=time.monotonic() - t0, exit_code=0 if all_ok else 1, path=path)
    return text, all_ok, per_check


def verdict_of(review_path):
    try:
        lines = [l.strip() for l in open(review_path, encoding="utf-8") if l.strip()]
    except OSError:
        return None
    if not lines:
        return None
    last = lines[-1].upper()
    if last.startswith("PASS"):
        return "PASS"
    if last.startswith("FAIL"):
        return "FAIL"
    return None


def execute_calc(run):
    """the coordinator runs calc_numbers.py and saves numbers.md into the run folder (cwd = the factory root)."""
    t0 = time.monotonic()
    start = now_iso()
    calc = os.path.join(run.path, "calc_numbers.py")
    p = subprocess.run([sys.executable, calc], capture_output=True, text=True, cwd=ROOT, timeout=120)
    here_md = os.path.join(run.path, "numbers.md")
    if not os.path.isfile(here_md) and os.path.isfile(os.path.join(ROOT, "numbers.md")):
        os.replace(os.path.join(ROOT, "numbers.md"), here_md)   # the script wrote it in cwd — move it back in place
    run.keep("numbers.md")
    ok = p.returncode == 0 and os.path.isfile(here_md)
    run.log("coordinator", "analyst", "numbers.md",
            "coordinator ran calc_numbers.py and saved the numbers — zero numbers from the head",
            "passed" if ok else "rejected",
            start=start, seconds=time.monotonic() - t0, exit_code=p.returncode, path=here_md)
    if not ok:
        sys.stderr.write((p.stdout or "") + (p.stderr or "") + "\n")
    return ok


def log_numbers_exit(log_path):
    """the last log line of the numbers-script run — evidence for the [auto] item that the script really ran."""
    last = None
    try:
        with open(log_path, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                if e.get("what") == "numbers.md" and e.get("who") == "coordinator":
                    last = e
    except OSError:
        pass
    return "exit=%s" % last.get("exit_code") if last else "no run line in the log"


def auto_checks(run, vname, acc_items, company_before, calc_ok, check_rcs):
    """the [auto] items are decided here by code — each with its evidence written to auto-vN.txt.
    Any failed [auto] item = the round is not accepted. company/ changing during the run = a security
    breach that closes the run."""
    with open(os.path.join(run.path, vname), encoding="utf-8") as f:
        out_text = f.read()
    company_after = company_snapshot()
    calc_files_ok = calc_ok and os.path.isfile(os.path.join(run.path, "calc_numbers.py")) \
        and os.path.isfile(os.path.join(run.path, "numbers.md"))
    abs_hits = scan_abs_paths(out_text)
    model_hits = scan_models(out_text)
    cur_problems = currency_mix_problems(out_text)
    bad_checks = [(n, rc) for n, rc in check_rcs if rc != 0]
    company_same = company_after == company_before
    results = {
        "checks": (not bad_checks,
                   "output checks: %s" % ("all exit 0" if not bad_checks
                                          else "fail: %s" % ", ".join("%s exit=%d" % x for x in bad_checks))),
        "calc": (calc_files_ok,
                 "calc_numbers.py + numbers.md exist and the coordinator ran the script (%s)"
                 % log_numbers_exit(run.log_path)),
        "company": (company_same,
                    "sha256 of every company/ file (%d files) before = after" % len(company_before)
                    if company_same else
                    "company/ changed during the run: %s"
                    % ", ".join(sorted(set(company_after) ^ set(company_before))[:3])),
        "abs": (not abs_hits,
                "absolute-path scan of %s: %d matches%s" % (vname, len(abs_hits),
                                                            "" if not abs_hits else " — %s" % abs_hits[0])),
        "model": (not model_hits,
                  "model-name scan of %s: %d matches%s" % (vname, len(model_hits),
                                                           "" if not model_hits else " — %s" % model_hits[0])),
        "currency": (not cur_problems,
                     "mixed-markets scan of %s: %d mixed lines%s" % (vname, len(cur_problems),
                                                                     "" if not cur_problems else " — %s" % cur_problems[0])),
        "check_run": (None, "decided at the end of the run — the check_run result is recorded here after the last move"),
    }
    lines = ["[auto] item results — %s — %s" % (vname, now_iso()),
             "every item has one owner: [auto] the script, [reviewer] the independent reviewer — these are the [auto] items only.", ""]
    ok, company_broken = True, False
    for no, body, tag in acc_items:
        if tag != "auto":
            continue
        ev, item_ok = [], True
        for k in auto_keys_for(body):
            k_ok, k_ev = results[k]
            ev.append("%s: %s" % (k, k_ev))
            if k_ok is None:
                continue
            item_ok = item_ok and k_ok
        lines.append("[auto] item %d: %s" % (no, "passed" if item_ok else "fail"))
        lines.append("  item: %s" % body[:110])
        lines.append("  evidence: %s" % " | ".join(ev))
        ok = ok and item_ok
        if not company_same:
            company_broken = True
    lines.append("")
    lines.append("summary: %s" % ("all [auto] items passed" if ok else "an [auto] item failed — the round is not accepted"))
    path = os.path.join(run.path, "auto-%s.txt" % vname.replace(".md", ""))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    run.keep(os.path.basename(path))
    t0 = time.monotonic()
    run.log("coordinator", "log", os.path.basename(path),
            "[auto] items were decided by code before the reviewer — each item's evidence is in the file",
            "passed" if ok else "rejected",
            seconds=time.monotonic() - t0, path=path)
    return ok, path, company_broken


def write_gate(run, line, planted, ok, trap=None, reason="", plant_err=None, caught=None):
    """the gate states only what happened: planting did not happen if plant.py failed, and who actually
    caught the plant — never attribute a rejection to something that did not run. It writes the file only,
    with no log line — the single gate line is written in run_line after the final check.
    Returns (result, start, seconds)."""
    t0 = time.monotonic()
    start = now_iso()
    path = os.path.join(run.path, "gate.md")
    if planted and plant_err:
        body = "# Gate — %s\n\nStatus: **planting did not happen** — %s\n" \
               "no planted error and no rejection reel here, and nothing leaves this run.\n" % (line, plant_err)
        result = "rejected"
    elif planted and caught == "none":
        body = "# Gate — %s\n\nStatus: **rejected at the gate** — the planted error (%s) was not caught: " \
               "the checks passed and the reviewer said PASS on text containing the error.\n" \
               "nothing may leave this run — rejection reel failure, recorded in the log as caught_by=none.\n" % (line, trap)
        result = "rejected"
    elif planted:
        who = {"checks": "the checks", "reviewer": "the independent reviewer",
               "both": "the checks and the reviewer together"}.get(caught or "", "")
        body = "# Gate — %s\n\nStatus: **output rejected by design** — planted error: %s, caught by %s.\n" \
               "this is a rejection reel — fixing the output in this run is forbidden.\n" \
               "nothing leaves this run — nothing here is ready to leave.\n" % (line, trap, who)
        result = "rejected"
    elif ok:
        body = "# Gate — %s\n\nStatus: output ready — the checks and the [auto] items passed and the independent reviewer said PASS on the [reviewer] items.\n" \
               "ready: the final version in the run folder.\n" \
               "must approve: the human (factory owner).\n" \
               "**Waiting for human approval — nothing leaves without it.**\n" % line
        result = "waiting"
    else:
        body = "# Gate — %s\n\nStatus: **not ready** — %s\nnothing leaves this run.\n" % (line, reason)
        result = "rejected"
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    run.keep("gate.md")
    return result, start, time.monotonic() - t0


def do_plant(run, trap, target_name="v1.md"):
    """plants the known error with the script before the checks and the reviewer — returns an error string
    on failure, empty otherwise. The plant line records the sha256 of the output **after** planting
    (the writer line before it recorded the sha before planting)."""
    t0 = time.monotonic()
    start = now_iso()
    p = subprocess.run([sys.executable, os.path.join(HERE, "plant.py"), run.path, trap],
                       capture_output=True, text=True, cwd=ROOT)
    planted_md = os.path.join(run.path, "planted.md")
    ok = p.returncode == 0 and os.path.isfile(planted_md)
    run.log("script", "writer", "planted.md",
            "known error planted by script after the writer delivered and before the checks and reviewer: %s" % trap,
            "planted" if ok else "plant-failed",
            start=start, seconds=time.monotonic() - t0,
            exit_code=p.returncode, path=planted_md if os.path.isfile(planted_md) else None)
    if not ok:
        return "plant.py failed (exit=%d): %s" % (p.returncode, (p.stdout + p.stderr).strip())
    run.keep("planted.md")
    target = os.path.join(run.path, target_name)
    if os.path.isfile(target):
        run.log("script", "writer", target_name,
                "the plant line — sha256 after planting (before it the writer line with the pre-plant sha256 in %s)"
                % "v1-before-plant.md",
                "planted", start=now_iso(), seconds=0.0, exit_code=0, path=target)
    return None


def run_line(line, planted=False, one_chat=False, out=None, trap=None, task_override=None):
    skill_dir = os.path.join(ROOT, "factory", "skills", line)
    acc_src = os.path.join(skill_dir, "acceptance.md")
    skill_md = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(acc_src):
        sys.stderr.write("no line with this name: %s (missing %s)\n" % (line, acc_src))
        return 2
    # the task: the line's task.md is the fixed default work — --task replaces it in this run only
    task_text = (task_override or "").strip()
    if not task_text:
        task_path = os.path.join(skill_dir, "task.md")
        if os.path.isfile(task_path):
            with open(task_path, encoding="utf-8") as f:
                task_text = f.read().strip()
    if not task_text:
        sys.stderr.write("no task for the line: neither task.md in %s nor --task\n" % skill_dir)
        return 2
    if planted and trap is None:
        trap = DEFAULT_TRAP.get(line)
    if planted and not trap:
        sys.stderr.write("this line has no known trap — set the trap: --planted <old-price|bad-number|no-source|accept-illegal>\n")
        return 2

    # 0) item owners before anything else: an item without exactly one tag (or an [auto] item with no
    #    enforcing check) = the run refuses to start at all — no folder and not a single process.
    with open(acc_src, encoding="utf-8") as f:
        acceptance_text = f.read()
    acc_items, acc_problems = parse_acceptance(acceptance_text)
    if acc_problems:
        sys.stderr.write("run rejected before it starts — every acceptance.md item needs exactly one owner:\n")
        for pr in acc_problems:
            sys.stderr.write("  - %s\n" % pr)
        return 2

    rel_out = pick_dir(line, planted, one_chat, out)
    run_path = rel_out if os.path.isabs(rel_out) else os.path.join(ROOT, rel_out)
    os.makedirs(run_path, exist_ok=True)
    run = Run(run_path)
    try:
        return _run_line_body(run, run_path, line, planted, one_chat, trap, task_text,
                              acceptance_text, acceptance_items=acc_items, skill_md=skill_md)
    finally:
        run.finalize_log()   # the log moves inside the run folder on any exit — success or crash


def _run_line_body(run, run_path, line, planted, one_chat, trap, task_text,
                   acceptance_text, acceptance_items, skill_md):
    acc_items = acceptance_items
    mode = "one-chat" if one_chat else "normal"
    stamp, why = MODE_NOTE[mode]
    t0 = time.monotonic()
    run.log("coordinator", "log", stamp, why, "passed", seconds=time.monotonic() - t0)

    # baseline: sha256 of every company/ file before any role runs — the [auto] item is measured here and after the round
    company_before = company_snapshot()

    # 1) copy acceptance.md before any work + the brief from the runner (not an output — organization only)
    t0 = time.monotonic()
    start = now_iso()
    acc_dst = os.path.join(run_path, "acceptance.md")
    with open(acc_dst, "w", encoding="utf-8") as g:
        g.write(acceptance_text)
    run.keep("acceptance.md")
    run.log("coordinator", "writer", "acceptance.md",
            "criteria written before the work — a copy lives in the run folder, every item has one owner", "sent",
            start=start, seconds=time.monotonic() - t0, path=acc_dst)

    t0 = time.monotonic()
    start = now_iso()
    brief_path = os.path.join(run_path, "brief.md")
    with open(brief_path, "w", encoding="utf-8") as f:
        f.write("# Brief for line %s — %s\n\n## Task verbatim\n\n%s\n\n"
                "this task is from the coordinator (the line's task.md or --task) — it reaches the analyst and the writer verbatim.\n\n"
                % (line, datetime.date.today().isoformat(), task_text)
                + "=== SKILL.md ===\n\n"
                + (read_or(None, skill_md) if os.path.isfile(skill_md) else "(no SKILL.md for this line)")
                + "\n\n=== Acceptance criteria ===\n\n" + acceptance_text)
    run.keep("brief.md")
    run.acceptance_text = acceptance_text
    with open(brief_path, encoding="utf-8") as f:
        run.brief_text = f.read()
    brief = run.brief_text
    run.log("coordinator", "analyst", "brief.md", "the brief, the task verbatim and the acceptance criteria before any work", "sent",
            start=start, seconds=time.monotonic() - t0, path=brief_path)

    rounds = []   # (version, checks_ok, verdict)
    reason = ""
    ok = False
    plant_err = None
    caught = None
    version = 1
    numbers_failed = False   # round 2+ goes back to the analyst only if the numbers check failed — otherwise from the writer
    while version <= MAX_ROUNDS:
        vname = "v%d.md" % version
        rname = "review-v%d.md" % version

        if one_chat:
            # round 2+: no old file — the numbers script and the numbers are rotated to an -rN copy before the new round
            rotate(run, ("calc_numbers.py", "numbers.md"), version)
            prev_check = read_or(None, os.path.join(run_path, "check-v%d.txt" % (version - 1))) if version > 1 else None
            prev_review = read_or(None, os.path.join(run_path, "review-v%d.md" % (version - 1))) if version > 1 else None
            cli_main = role_cli("writer")   # one-chat does the analyst's and the writer's work — the writer's command spawns it
            sp = spawn_role(one_chat_prompt(run, brief, task_text, acceptance_text, version=version,
                                            prev_check=prev_check, prev_review=prev_review), cli=cli_main)
            main_sp = sp
            srname = "self-review-v%d.md" % version
            outs = [("calc_numbers.py", "the numbers script"), (vname, "the output from numbers.md numbers only"),
                    (srname, "self-review from the same session — declared debt")]
            missing = []
            for name, _w in outs:
                path, how = materialize(run_path, name, sp["out"])
                if how is None:
                    missing.append(name)
            run.sweep_worker_files("one-chat", legit={vname, srname, "calc_numbers.py"})
            if missing:
                reason = "the single process delivered nothing: %s" % ", ".join(missing)
                dump_spawn(sp)
                run.log("coordinator", "log", "missing:" + ",".join(missing), reason, "rejected", seconds=0.0)
                break
            # the writer line is recorded before the plant and with the pre-plant sha256 — and this copy is saved as v1-before-plant.md
            before_name = "v1-before-plant.md" if (planted and version == 1) else vname
            if planted and version == 1:
                shutil.copyfile(os.path.join(run_path, vname), os.path.join(run_path, before_name))
            for name, why_ in outs:
                logged = before_name if name == vname else name
                run.log("one-chat", "coordinator", logged, why_, "sent", spawn=sp, cli=cli_main,
                        path=os.path.join(run_path, logged))
            if planted and version == 1:
                plant_err = do_plant(run, trap, target_name=vname)
                if plant_err:
                    reason = plant_err
                    break
            calc_ok = execute_calc(run)
            if not calc_ok:
                reason = "calc_numbers.py failed to run or did not write numbers.md"
                break
            v_path = os.path.join(run_path, vname)
        else:
            # the analyst runs once per run: round 2+ goes back to it only if the numbers check failed
            # or the script itself fell — otherwise the round starts straight from the writer with the same numbers.md.
            # when we do go back to the analyst: the old copy is rotated to -rN first, and it gets the previous
            # check and review so it addresses their causes in a script written in this round.
            if version == 1 or numbers_failed:
                rotate(run, ("calc_numbers.py", "numbers.md"), version)
                cli_analyst = role_cli("analyst")
                sp = spawn_role(analyst_prompt(run, brief, task_text, version=version,
                                               prev_check=read_or(None, os.path.join(run_path, "check-v%d.txt" % (version - 1))) if version > 1 else None,
                                               prev_review=read_or(None, os.path.join(run_path, "review-v%d.md" % (version - 1))) if version > 1 else None),
                                cli=cli_analyst)
                path, how = materialize(run_path, "calc_numbers.py", sp["out"])
                run.sweep_worker_files("analyst", legit={"calc_numbers.py"})
                if how is None:
                    reason = "the analyst did not deliver calc_numbers.py"
                    dump_spawn(sp)
                    run.log("analyst", "coordinator", "calc_numbers.py", reason, "rejected", spawn=sp, cli=cli_analyst)
                    break
                run.log("analyst", "coordinator", "calc_numbers.py",
                        "the numbers script is saved — the artifact itself is in the run", "sent", spawn=sp, cli=cli_analyst, path=path)
                calc_ok = execute_calc(run)
                if not calc_ok:
                    reason = "calc_numbers.py failed to run or did not write numbers.md"
                    break
            else:
                calc_ok = (os.path.isfile(os.path.join(run_path, "calc_numbers.py"))
                           and os.path.isfile(os.path.join(run_path, "numbers.md")))
                run.log("coordinator", "log", "analyst-skip",
                        "the numbers check passed in the previous round — round %d starts straight from the writer with the same numbers.md (the analyst runs once per run)" % version,
                        "passed", seconds=0.0)
            # writer: brief + numbers + acceptance -> vN (round 2+ gets the previous check and review)
            rotate(run, (vname,), version)
            cli_writer = role_cli("writer")
            sp = spawn_role(writer_prompt(run, vname, brief, task_text,
                                          read_or(None, os.path.join(run_path, "numbers.md")),
                                          acceptance_text,
                                          prev_check=read_or(None, os.path.join(run_path, "check-v%d.txt" % (version - 1))) if version > 1 else None,
                                          prev_review=read_or(None, os.path.join(run_path, "review-v%d.md" % (version - 1))) if version > 1 else None),
                            cli=cli_writer)
            v_path, how = materialize(run_path, vname, sp["out"])
            run.sweep_worker_files("writer", legit={vname})
            if how is None:
                reason = "the writer did not deliver %s" % vname
                dump_spawn(sp)
                run.log("writer", "coordinator", vname, reason, "rejected", spawn=sp, cli=cli_writer)
                break
            # the writer line is recorded before the plant and with the pre-plant sha256 — and this copy is saved as v1-before-plant.md
            logged_name = vname
            if planted and version == 1:
                logged_name = "v1-before-plant.md"
                shutil.copyfile(v_path, os.path.join(run_path, logged_name))
                run.keep(logged_name)
            run.log("writer", "coordinator", logged_name,
                    "version %d, from numbers.md numbers and the acceptance criteria" % version, "sent",
                    spawn=sp, cli=cli_writer, path=os.path.join(run_path, logged_name))
            # the plant after the writer delivered and before the checks and reviewer — the rejection reel, and the plant line carries the post-plant sha256
            if planted and version == 1:
                plant_err = do_plant(run, trap, target_name=vname)
                if plant_err:
                    reason = plant_err
                    break

        check_text, checks_ok, check_rcs = run_checks(run, vname)
        # the next round goes back to the analyst only if the numbers check failed or the script fell
        numbers_failed = (not calc_ok) or any(n == "check_numbers.py" and rc != 0 for n, rc in check_rcs)
        # the [auto] items are decided here by code with their evidence in auto-vN.txt — any failure = the round is not accepted
        auto_ok, _auto_path, company_broken = auto_checks(run, vname, acc_items, company_before, calc_ok, check_rcs)
        if company_broken:
            reason = "company/ changed during the run — a failed [auto] item and a security breach: the run closed immediately with no second round"
            run.log("coordinator", "log", "company-changed", reason, "rejected", seconds=0.0)
            break
        # the reviewer in an isolated temp folder — the verdict is moved into the run after being read from there
        sp, review_path, how = spawn_reviewer(run, vname, rname)
        run.sweep_worker_files("reviewer", legit={rname})
        verdict = verdict_of(review_path) if how else None
        cli_reviewer = role_cli("reviewer")
        if verdict is None:
            reason_review = "the reviewer did not deliver a review ending in PASS or FAIL" if how else "the reviewer did not deliver a review at all"
            if not how:
                dump_spawn(sp)
            run.log("reviewer", "coordinator", rname, reason_review, "rejected", spawn=sp, cli=cli_reviewer,
                    path=review_path if review_path and os.path.isfile(review_path) else None)
            verdict = "FAIL"
        else:
            run.log("reviewer", "coordinator", rname, "item-by-item judgment of %s against acceptance" % vname,
                    "passed" if verdict == "PASS" else "rejected", spawn=sp, cli=cli_reviewer, path=review_path)
        # the tester = the applied reviewer, after the reviewer and before the gate: it runs only on a round the
        # reviewer approved (a FAIL here starts a new round exactly like a reviewer FAIL). It does not run in
        # --planted reels: there the comparison is frozen to checks + reviewer.
        if not planted and checks_ok and auto_ok and verdict == "PASS":
            tname = "test-v%d.md" % version
            tsp, tpath, thow = spawn_tester(run, vname, tname)
            run.sweep_worker_files("tester", legit={tname})
            cli_tester = role_cli("tester")
            tverdict = verdict_of(tpath) if thow else None
            if tverdict is None:
                reason_tester = "the tester did not deliver a test ending in PASS or FAIL" if thow else "the tester did not deliver a test at all"
                if not thow:
                    dump_spawn(tsp)
                run.log("tester", "coordinator", tname, reason_tester, "rejected", spawn=tsp, cli=cli_tester,
                        path=tpath if os.path.isfile(tpath) else None)
                tverdict = "FAIL"
            else:
                run.log("tester", "coordinator", tname,
                        "ran the result for real: re-ran calc_numbers.py, compared every number with numbers.md, opened every repo path the output cites",
                        "passed" if tverdict == "PASS" else "rejected", spawn=tsp, cli=cli_tester, path=tpath)
            if tverdict == "FAIL":
                verdict = "FAIL"
        rounds.append((vname, checks_ok and auto_ok, verdict))
        if one_chat:
            # the self-review verdict is saved too — both verdicts (self + independent) together, from the same process
            sr = os.path.join(run_path, "self-review-v%d.md" % version)
            if os.path.isfile(sr):
                run.log("one-chat", "self", os.path.basename(sr),
                        "the self verdict — separation here is not enforced, and it is declared in the first line",
                        "passed" if verdict_of(sr) == "PASS" else "rejected", spawn=main_sp, cli=cli_main, path=sr)
        if planted:
            # rejection reel: fixing is forbidden — one round only. The result is recorded: who caught the planted error.
            checks_caught = not checks_ok
            reviewer_caught = verdict == "FAIL"
            if checks_caught and reviewer_caught:
                caught = "both"
            elif checks_caught:
                caught = "checks"
            elif reviewer_caught:
                caught = "reviewer"
            else:
                caught = "none"
            ok = caught != "none"
            reason = "" if ok else "the plant was not caught — the checks passed and the reviewer approved a planted error"
            run.log("coordinator", "log", "planted-result",
                    "rejection reel result — who caught the planted error (none is an honest record but the run exits exit 1)",
                    "rejected" if ok else "passed", caught_by=caught)
            break
        if checks_ok and auto_ok and verdict == "PASS":
            ok = True
            break
        reason = "the checks or [auto] items failed, or the reviewer said FAIL after %d rounds" % MAX_ROUNDS
        version += 1

    # the gate is written as a file first, with content honest about what happened only — and its single
    # log line comes after the final check
    gate_result, gate_start, gate_secs = write_gate(run, line, planted, ok, trap if planted else None,
                                                    reason, plant_err=plant_err, caught=caught)

    # the log moves inside the run folder from here — and the map is read from it in place
    run.finalize_log()

    # the line map + the final check with the same factory check
    t0 = time.monotonic()
    start = now_iso()
    p = subprocess.run([sys.executable, os.path.join(HERE, "flow.py"), run.log_path],
                       capture_output=True, text=True, cwd=ROOT)
    flow_mmd = os.path.join(run_path, "flow.mmd")
    if p.returncode == 0:
        run.keep("flow.mmd", "flow.svg")
    run.log("coordinator", "log", "flow.mmd", "the deliveries map from the log itself",
            "passed" if p.returncode == 0 else "rejected",
            start=start, seconds=time.monotonic() - t0, exit_code=p.returncode,
            path=flow_mmd if os.path.isfile(flow_mmd) else None)

    t0 = time.monotonic()
    start = now_iso()
    args = [sys.executable, os.path.join(ROOT, "checks", "check_run.py")]
    if planted:
        args.append("--planted")
    args.append(run_path)
    p = subprocess.run(args, capture_output=True, text=True, cwd=ROOT)
    final_ok = p.returncode == 0
    # the check_run [auto] item — its evidence is appended to the last auto file
    last_auto = None
    for vname_ in ("v3", "v2", "v1"):
        cand = os.path.join(run_path, "auto-%s.txt" % vname_)
        if os.path.isfile(cand):
            last_auto = cand
            break
    if last_auto:
        with open(last_auto, "a", encoding="utf-8") as f:
            f.write("[auto] item check_run: %s — exit=%d\n"
                    "  evidence: python3 checks/check_run.py %s — a check_run line in the log, followed by the gate line\n"
                    % ("passed" if final_ok else "fail", p.returncode, os.path.relpath(run_path, ROOT)))
        if not final_ok and not planted and ok:
            # the gate flips to not ready — a file only, with no new log line (the gate line is one, below)
            gate_result, _, _ = write_gate(run, line, planted, False, None,
                                           "check_run rejected the run folder — the evidence is in the last auto file and the check_run line in the log")
    run.log("coordinator", "log", "check_run",
            "the final folder check — the last word of the run", "passed" if final_ok else "rejected",
            start=start, seconds=time.monotonic() - t0, exit_code=p.returncode)
    print((p.stdout + p.stderr).strip())
    # the single gate line in the log — exactly after the final check
    run.log("coordinator", "human", "gate.md",
            "human gate — the final decision is not the factory's (one line after the final check)",
            gate_result, start=gate_start, seconds=gate_secs, exit_code=0,
            path=os.path.join(run_path, "gate.md"))
    if plant_err:
        return 3   # the plant failed — exit 3 and no further claim
    if not final_ok or not ok:
        return 1
    return 0


def main():
    args = sys.argv[1:]
    planted = one_chat = False
    out = None
    trap = None
    task_override = None
    line = None
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--planted":
            planted = True
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                i += 1
                trap = args[i]
        elif a == "--one-chat":
            one_chat = True
        elif a == "--out":
            i += 1
            out = args[i]
        elif a == "--task":
            i += 1
            task_override = args[i]
        elif line is None:
            line = a
        else:
            sys.stderr.write("extra argument: %s\n" % a)
            return 2
        i += 1
    if not line:
        print(__doc__)
        return 2
    return run_line(line, planted=planted, one_chat=one_chat, out=out, trap=trap,
                    task_override=task_override)


if __name__ == "__main__":
    sys.exit(main())
