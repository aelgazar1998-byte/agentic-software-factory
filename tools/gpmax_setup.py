#!/usr/bin/env python3
"""gpmax_setup.py — setup machinery for a GP MAX factory repo. Python stdlib only.

Commands:
  python3 tools/gpmax_setup.py inventory              # which CLIs exist, which env NAMES are set (never values)
  python3 tools/gpmax_setup.py validate gpmax.json    # check the manifest structure; exit 0 = sound
  python3 tools/gpmax_setup.py apply answers.json     # write factory/models.conf + .env.example from the
                                                      # answers, run setup.sh, run the smoke test, write
                                                      # SETUP_REPORT.md — never reads or writes a secret VALUE
  python3 tools/gpmax_setup.py doctor                 # health report: wiring, cards, gitignore, env names

The tool works on NAMES only: it reports whether an environment variable is set (a boolean), never what
it holds. Secret values are typed by the user into .env with their own hands; nothing here reads them.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST_DEFAULT = os.path.join(ROOT, "gpmax.json")
ENV_NAME_RE = re.compile(r"^[A-Z][A-Z0-9_]+$")

# env names reported in inventory/doctor — presence (a boolean) only, never a value
COMMON_ENV_NAMES = ["ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "RUN_CLI"]

MANIFEST_KEYS = ("name", "purpose", "harnesses", "roles", "secrets", "install", "smoke_test", "playbook")


def fail(msg):
    sys.stderr.write(msg + "\n")
    return 1


def load_json(path, what):
    if not os.path.isfile(path):
        return None, fail("no %s file: %s" % (what, path))
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f), None
    except (OSError, ValueError) as e:
        return None, fail("%s is not readable JSON: %s" % (what, e))


def which(cli):
    """cli found on PATH? 'claude -p --model x' style lines: take the first word."""
    if not cli:
        return False
    return shutil.which(cli.split()[0]) is not None


def env_set(name):
    return os.environ.get(name) is not None


# ---------------------------------------------------------------- inventory

def cmd_inventory():
    manifest, err = load_json(MANIFEST_DEFAULT, "manifest (gpmax.json)")
    if err is not None:
        manifest = None
    harnesses = (manifest or {}).get("harnesses", [])
    if not harnesses:
        print("manifest not found or has no harnesses — a generic inventory follows.")
    print("== inventory — %s ==" % datetime.date.today().isoformat())
    print("\n-- CLIs (found on PATH?) --")
    seen = set()
    for h in harnesses:
        cli = h.get("cli", "")
        key = cli.split()[0] if cli else h.get("id", "?")
        if key in seen:
            continue
        seen.add(key)
        print("  [%s] %-18s (%s)" % ("ok" if which(cli) else "missing", key, h.get("id", "?")))
    if not harnesses:
        for cli in ("claude", "codex", "antigravity", "opencode", "cursor-agent", "hermes", "openclaw", "ollama"):
            print("  [%s] %-18s (%s)" % ("ok" if which(cli) else "missing", cli, "generic probe"))
    print("\n-- env NAMES set? (a boolean — values are never read) --")
    names = list(COMMON_ENV_NAMES)
    for s in (manifest or {}).get("secrets", []):
        if s.get("env") and s["env"] not in names:
            names.append(s["env"])
    for n in names:
        print("  [%s] %s" % ("set" if env_set(n) else "unset", n))
    print("\n-- repo wiring --")
    for p, what in (("factory/models.conf", "role commands"), (".env.example", "env contract"),
                    (".gitignore", "ignore rules"), ("gpmax.json", "manifest")):
        print("  [%s] %-22s (%s)" % ("ok" if os.path.isfile(os.path.join(ROOT, p)) else "missing", p, what))
    print("\nnext: say \"setup\" to your main agent, or: python3 tools/gpmax_setup.py doctor")
    return 0


# ---------------------------------------------------------------- validate

def validate_manifest(m, path):
    errors = []
    for k in MANIFEST_KEYS:
        if k not in m:
            errors.append("no key '%s'" % k)
    harnesses = m.get("harnesses", [])
    if len(harnesses) < 4:
        errors.append("harnesses: need at least 4, found %d" % len(harnesses))
    hids = set()
    for h in harnesses:
        hid = h.get("id")
        if not hid:
            errors.append("a harness has no id")
            continue
        if hid in hids:
            errors.append("duplicate harness id: %s" % hid)
        hids.add(hid)
        for k in ("cli", "headless", "notes"):
            if not h.get(k):
                errors.append("harness %s: missing '%s'" % (hid, k))
    roles = m.get("roles", [])
    rids = []
    for r in roles:
        rid = r.get("id")
        if not rid:
            errors.append("a role has no id")
            continue
        if rid in rids:
            errors.append("duplicate role id: %s" % rid)
        rids.append(rid)
        for k in ("job", "needs", "must_differ_from", "default"):
            if k not in r:
                errors.append("role %s: missing '%s'" % (rid, k))
        for other in r.get("must_differ_from", []) or []:
            if other not in rids:
                errors.append("role %s: must_differ_from names an unknown role: %s" % (rid, other))
    for rid in ("orchestrator", "worker", "reviewer", "validator"):
        if rid not in rids:
            errors.append("role missing: %s" % rid)
    rev = next((r for r in roles if r.get("id") == "reviewer"), None)
    if rev is not None and "writer" not in (rev.get("must_differ_from") or []):
        errors.append("role reviewer: must_differ_from must include 'writer' (independence)")
    for s in m.get("secrets", []):
        name = s.get("env", "")
        if not ENV_NAME_RE.match(name):
            errors.append("secret env name is not UPPER_SNAKE: %r" % name)
        if "value" in s:
            errors.append("secret %s carries a 'value' — a manifest never holds a value" % name)
        for k in ("what_for", "required", "where"):
            if k not in s:
                errors.append("secret %s: missing '%s'" % (name, k))
    st = m.get("smoke_test")
    if not isinstance(st, dict) or not st.get("cmd") or not st.get("expected"):
        errors.append("smoke_test needs 'cmd' and 'expected'")
    pb = m.get("playbook")
    if pb and not os.path.isfile(os.path.join(ROOT, pb)):
        errors.append("playbook file missing: %s" % pb)
    if errors:
        print("manifest %s: %d problem(s)" % (path, len(errors)))
        for e in errors:
            print("  - %s" % e)
        return 1
    print("manifest %s: ok — %d harnesses, %d roles, %d env names, smoke test + playbook present"
          % (path, len(harnesses), len(roles), len(m.get("secrets", []))))
    return 0


def cmd_validate(path):
    m, err = load_json(path, "manifest")
    if err:
        return 1
    return validate_manifest(m, path)


# ---------------------------------------------------------------- apply

def validate_answers(a, m):
    """answers vs manifest: every id must exist; independence pairs must differ. Returns error strings."""
    errors = []
    hids = {h.get("id") for h in m.get("harnesses", [])}
    main_h = a.get("main_harness")
    if main_h not in hids:
        errors.append("main_harness %r is not a manifest harness id" % main_h)
    for t in a.get("tools", []):
        if t not in hids:
            errors.append("tools entry %r is not a manifest harness id" % t)
    role_cmds = a.get("roles", {})
    if not role_cmds:
        errors.append("roles: empty — pick a command per role")
    manifest_roles = {r.get("id"): r for r in m.get("roles", [])}
    for rid, cmd in role_cmds.items():
        if rid not in manifest_roles:
            errors.append("role %r is not in the manifest" % rid)
            continue
        if not cmd or not isinstance(cmd, str):
            errors.append("role %s: command must be a non-empty string" % rid)
    for rid, cmd in role_cmds.items():
        r = manifest_roles.get(rid, {})
        for other in r.get("must_differ_from", []) or []:
            if other in role_cmds and role_cmds[other] == cmd:
                errors.append("independence: role %s must differ from %s — both are %r" % (rid, other, cmd))
    for k in ("budget", "human_gates"):
        if k not in a:
            errors.append("answers: missing '%s' — the setup skill must ask about it" % k)
    return errors


def write_models_conf(a, m):
    """one line per chosen role: role=<cli command>. The runner parses exactly this shape."""
    order = [r.get("id") for r in m.get("roles", [])]
    role_cmds = a.get("roles", {})
    lines = [
        "# models.conf — generated by tools/gpmax_setup.py apply from the setup answers.",
        "# The ONLY place a role's engine is set. Change ONE line here to switch a role.",
        "# Override order per run: env RUN_CLI_<ROLE> > env RUN_CLI > this file > built-in fallback.",
        "# Independence rule: reviewer must differ from writer — two roles on one engine review their own work.",
        "",
    ]
    for rid in order:
        if rid in role_cmds:
            lines.append("%s=%s" % (rid, role_cmds[rid]))
    extras = [r for r in role_cmds if r not in order]
    for rid in extras:
        lines.append("%s=%s" % (rid, role_cmds[rid]))
    path = os.path.join(ROOT, "factory", "models.conf")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path, len(role_cmds)


def write_env_example(m):
    """one line per manifest env name — the NAME, what it is for, where to get it. Never a value."""
    lines = [
        "# .env.example — the env contract, generated by tools/gpmax_setup.py apply.",
        "# Copy to .env and type your values yourself:   cp .env.example .env && $EDITOR .env",
        "# .env is git-ignored. No tool in this repo reads or writes your values.",
        "",
    ]
    for s in m.get("secrets", []):
        req = "required" if s.get("required") else "optional"
        lines.append("%s=  # %s — %s (%s)" % (s["env"], s.get("what_for", ""), s.get("where", ""), req))
    path = os.path.join(ROOT, ".env.example")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return path


def run_step(label, args, cwd=ROOT, timeout=600):
    t0 = datetime.datetime.now()
    try:
        p = subprocess.run(args, capture_output=True, text=True, cwd=cwd, timeout=timeout)
        out = (p.stdout + p.stderr).strip()
        rc = p.returncode
    except subprocess.TimeoutExpired:
        out, rc = "timeout after %ss" % timeout, 124
    secs = (datetime.datetime.now() - t0).total_seconds()
    print("  [%s] %s (%.1fs)" % ("ok" if rc == 0 else "FAIL", label, secs))
    if out:
        tail = "\n".join(out.splitlines()[-12:])
        print("    " + tail.replace("\n", "\n    "))
    return rc, out


def cmd_apply(answers_path):
    m, err = load_json(MANIFEST_DEFAULT, "manifest (gpmax.json)")
    if err:
        return 1
    a, aerr = load_json(answers_path, "answers")
    if aerr:
        return 1
    mpath = a.get("manifest", "gpmax.json")
    if mpath != "gpmax.json":
        m, err = load_json(mpath, "manifest (%s)" % mpath)
        if err:
            return 1
    errors = validate_answers(a, m)
    # manifest structure must be sound too before anything is written
    if cmd_validate(mpath) != 0:
        return 1
    if errors:
        print("answers %s rejected — %d problem(s):" % (answers_path, len(errors)))
        for e in errors:
            print("  - %s" % e)
        return 1

    print("== apply — %s ==" % datetime.date.today().isoformat())
    conf_path, n_roles = write_models_conf(a, m)
    print("  wrote %s (%d role lines)" % (os.path.relpath(conf_path, ROOT), n_roles))
    env_path = write_env_example(m)
    print("  wrote %s (names only — values are yours to type into .env)" % os.path.relpath(env_path, ROOT))

    setup_rc, setup_out = 0, "(setup.sh not found — skipped)"
    if os.path.isfile(os.path.join(ROOT, "setup.sh")):
        setup_rc, setup_out = run_step("setup.sh", ["zsh", "setup.sh"])
    smoke = m.get("smoke_test", {})
    smoke_rc, smoke_out = 1, "(no smoke test in manifest)"
    if smoke.get("cmd"):
        smoke_rc, smoke_out = run_step("smoke test", ["zsh", "-c", smoke["cmd"]])

    names = list(COMMON_ENV_NAMES)
    for s in m.get("secrets", []):
        if s.get("env") and s["env"] not in names:
            names.append(s["env"])
    report = [
        "# SETUP_REPORT — %s" % datetime.date.today().isoformat(),
        "",
        "generated by `python3 tools/gpmax_setup.py apply %s` — names and booleans only, never a value." % os.path.basename(answers_path),
        "",
        "## Choices",
        "- main harness: **%s**" % a.get("main_harness"),
        "- other tools: %s" % ", ".join(a.get("tools", [])),
        "",
        "| role | command |",
        "|---|---|",
    ]
    for rid, cmd in a.get("roles", {}).items():
        report.append("| %s | `%s` |" % (rid, cmd))
    report += ["", "## Budget and human gates",
               "- budget: %s" % json.dumps(a.get("budget", {}), ensure_ascii=False),
               "- human gates: %s" % "; ".join(a.get("human_gates", [])),
               "", "## Env names (a boolean each — the value never leaves your .env)",
               "| name | set in this shell? | required? |",
               "|---|---|---|"]
    req_of = {s.get("env"): bool(s.get("required")) for s in m.get("secrets", [])}
    for n in names:
        report.append("| %s | %s | %s |" % (n, "yes" if env_set(n) else "no", "yes" if req_of.get(n) else "no"))
    report += ["", "## Steps run",
               "- setup.sh: exit %d" % setup_rc,
               "- smoke test (`%s`): exit %d — expected: %s" % (smoke.get("cmd", ""), smoke_rc, smoke.get("expected", "")),
               "", "## Verdict: %s" % ("SETUP OK" if smoke_rc == 0 and setup_rc == 0 else "SETUP FAILED — read the steps above"),
               "", "## Next",
               "1. `cp .env.example .env` and type your values in yourself. Nothing else writes that file.",
               "2. `python3 tools/gpmax_setup.py doctor` — the health check.",
               "3. Run a line on the practice company, read the evidence, then swap `company/` for your own data (see PLAYBOOK.md).",
               ""]
    rpath = os.path.join(ROOT, "SETUP_REPORT.md")
    with open(rpath, "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    print("  wrote %s" % os.path.relpath(rpath, ROOT))
    return 0 if (smoke_rc == 0 and setup_rc == 0) else 1


# ---------------------------------------------------------------- doctor

def cmd_doctor():
    problems = []
    print("== doctor — %s ==" % datetime.date.today().isoformat())
    m, err = load_json(MANIFEST_DEFAULT, "manifest (gpmax.json)")
    if err:
        return 1
    print("  [ok] gpmax.json parses (%d harnesses, %d roles)" % (len(m.get("harnesses", [])), len(m.get("roles", []))))

    conf, nlines = {}, 0
    cpath = os.path.join(ROOT, "factory", "models.conf")
    if os.path.isfile(cpath):
        with open(cpath, encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                role, _, cmd = line.partition("=")
                conf[role.strip()] = cmd.strip()
        nlines = len(conf)
        print("  [ok] factory/models.conf parses (%d roles: %s)" % (nlines, ", ".join(sorted(conf))))
        if conf.get("writer") and conf.get("reviewer") and conf["writer"] == conf["reviewer"]:
            problems.append("independence: reviewer runs the writer's exact command in models.conf")
    else:
        problems.append("factory/models.conf missing — say \"setup\" or run apply")

    missing_cards = [r for r in conf if not os.path.isfile(os.path.join(ROOT, "factory", "agents", r + ".md"))]
    if missing_cards:
        print("  [note] roles with no agent card (fine for roles the runner never spawns): %s" % ", ".join(missing_cards))

    gi = os.path.join(ROOT, ".gitignore")
    if os.path.isfile(gi):
        with open(gi, encoding="utf-8") as f:
            gtext = f.read()
        if re.search(r"^\.env\b", gtext, re.M):
            print("  [ok] .gitignore covers .env")
        else:
            problems.append(".gitignore does not cover .env — add a '.env' line before anyone types a key")
    else:
        problems.append(".gitignore missing")

    if os.path.isfile(os.path.join(ROOT, ".env.example")):
        print("  [ok] .env.example present (names only)")
    else:
        problems.append(".env.example missing — run apply to generate it from the manifest")

    if os.path.isfile(os.path.join(ROOT, ".env")):
        print("  [ok] .env exists (its values were never read by this tool)")
    else:
        print("  [note] no .env — optional unless a role needs a key-bearing endpoint")

    st = m.get("smoke_test", {})
    if st.get("cmd"):
        print("  [note] smoke test (run it yourself): %s" % st["cmd"])

    names = list(COMMON_ENV_NAMES) + [s.get("env") for s in m.get("secrets", []) if s.get("env")]
    for n in names:
        print("  [%s] env %s %s" % ("set" if env_set(n) else "unset", n, "" if env_set(n) else "(boolean only — value never read)"))

    if problems:
        print("\ndoctor: %d problem(s):" % len(problems))
        for p in problems:
            print("  - %s" % p)
        return 1
    print("\ndoctor: no problems found.")
    return 0


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    cmd = args[0]
    if cmd == "inventory":
        return cmd_inventory()
    if cmd == "validate":
        if len(args) != 2:
            return fail("usage: gpmax_setup.py validate <manifest>")
        return cmd_validate(args[1])
    if cmd == "apply":
        if len(args) != 2:
            return fail("usage: gpmax_setup.py apply <answers.json>")
        return cmd_apply(args[1])
    if cmd == "doctor":
        return cmd_doctor()
    return fail("unknown command: %s (inventory | validate | apply | doctor)" % cmd)


if __name__ == "__main__":
    sys.exit(main())
