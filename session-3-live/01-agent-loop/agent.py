#!/usr/bin/env python3
# agent.py: a tiny agent loop - asks a model command for one JSON object, runs the tool it names, feeds the result back, until the model answers.
# Run: python3 agent.py 'what is the total paid amount?' [--model 'claude -p'] [--max-turns 6]
import argparse, csv, json, os, shlex, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
TOOLS = {
    "list_files": "list_files () - list the files inside data/",
    "read_file": "read_file (name) - show one file inside data/, refuse anything outside data/",
    "sum_column": "sum_column (file, column, status) - add up a column over rows whose status matches",
}

def clip(text, width):
    text = " ".join(str(text).split())
    return text[:width] if len(text) > width else text

def inside_data(name):
    path = os.path.realpath(os.path.join(DATA, str(name)))
    return path if path.startswith(os.path.realpath(DATA) + os.sep) else None

def t_list_files():
    names = sorted(n for n in os.listdir(DATA) if os.path.isfile(os.path.join(DATA, n)))
    return "files in data/: " + (", ".join(names) if names else "(empty)")

def t_read_file(name):
    path = inside_data(name)
    if path is None:
        return "ERROR: refused: read_file only opens files inside data/ (got %s)" % clip(name, 40)
    return open(path, encoding="utf-8", errors="replace").read()[:2000] if os.path.isfile(path) else "ERROR: no file named %s inside data/" % name

def t_sum_column(name, column, status):
    path = inside_data(name)
    if path is None:
        return "ERROR: refused: sum_column only reads files inside data/"
    if not os.path.isfile(path):
        return "ERROR: no file named %s inside data/" % name
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0].keys()) if rows else []
    if column not in cols:
        return "ERROR: no column %s in %s (columns: %s)" % (column, name, ", ".join(cols) or "(no header)")
    total, count = 0.0, 0
    for row in rows:
        if (row.get("status") or "").strip().lower() != str(status).strip().lower():
            continue
        try:
            total += float(row.get(column) or 0)
        except ValueError:
            return "ERROR: bad number %r in column %s" % (row.get(column), column)
        count += 1
    return "sum of %s where status=%s in %s = %.2f over %d rows" % (column, status, name, total, count)

def run_tool(tool, args):
    if tool == "list_files":
        return t_list_files()
    if tool == "read_file" and len(args) == 1:
        return t_read_file(args[0])
    if tool == "sum_column" and len(args) == 3:
        return t_sum_column(args[0], args[1], args[2])
    if tool in TOOLS:
        return "ERROR: %s needs %d args, got %d" % (tool, 1 if tool == "read_file" else 3, len(args))
    return "ERROR: unknown tool %s (tools: list_files, read_file, sum_column)" % clip(tool, 30)

def ask_model(command, context):
    argv = shlex.split(command)
    try:
        done = subprocess.run(argv, input=json.dumps(context), capture_output=True, text=True, timeout=120)
    except FileNotFoundError:
        print("ERROR: model command not installed: %s. Install it and put it on your PATH." % argv[0])
        sys.exit(2)
    except subprocess.TimeoutExpired:
        return None, "ERROR: model did not answer within 120s"
    return done.stdout, None

def parse_reply(text):
    for cand in [text.strip()] + [line.strip() for line in text.splitlines()]:
        if cand.startswith("{"):
            try: obj = json.loads(cand)
            except ValueError: continue
            if isinstance(obj, dict):
                return obj
    return None

def main():
    ap = argparse.ArgumentParser(description="tiny agent loop over a model command")
    ap.add_argument("question")
    ap.add_argument("--model", default="claude -p")
    ap.add_argument("--max-turns", type=int, default=6)
    args = ap.parse_args()
    for name in ("orders.csv", "policy.txt"):
        if not os.path.isfile(os.path.join(DATA, name)):
            print("missing file: data/%s - run this from a copy of the lab folder that has data/" % name)
            sys.exit(2)
    history = []
    rules = 'Reply with ONLY one JSON object: {"tool": name, "args": [...]} to call a tool, or {"answer": "..."} when you can answer the question.'
    for turn in range(1, args.max_turns + 1):
        context = {"question": args.question, "tools": TOOLS, "rules": rules, "history": history}
        out, err = ask_model(args.model, context)
        used_tool, obj = None, (None if err else parse_reply(out))
        if err:
            result = err; print("model call failed; code feeds the error back")
        elif obj is None:
            result = "ERROR: reply was not one JSON object: %s" % clip(out, 50); print("model reply was not one JSON object; code feeds the error back")
        elif "answer" in obj:
            print("turn %d: model answered: %s" % (turn, clip(obj["answer"], 54)))
            print("STOP: done in %d turns" % turn)
            return 0
        else:
            tool = str(obj.get("tool", "")); raw = obj.get("args", [])
            shown = [str(a) for a in raw] if isinstance(raw, list) else [str(raw)]
            print("turn %d: model asked for %s (%s)" % (turn, clip(tool, 20), clip(", ".join(shown), 42) or "none"))
            result, used_tool = run_tool(tool, shown), tool
        print("code ran it: %s" % clip(result, 80 - len("code ran it: ")))
        history.append({"turn": turn, "tool": used_tool, "result": result})
    print("STOP: max turns")
    return 1

if __name__ == "__main__":
    sys.exit(main())
