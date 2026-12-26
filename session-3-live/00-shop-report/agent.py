# agent.py -- the loop: the AI asks for a query, our code runs it, the result goes back to the AI
import json, os, re, sqlite3, subprocess, sys, time
LIMIT = 6
DB = "file:shop.db?mode=ro"          # ro = read only: this door can look, it can not change anything

def run_sql(sql):
    try:
        con = sqlite3.connect(DB, uri=True)
        return json.dumps(con.execute(sql).fetchmany(20))
    except (sqlite3.Error, sqlite3.Warning) as e:
        return f"ERROR: {e}"

WAIT = int(os.environ.get("AI_SECONDS", "20"))    # longer than this and the saved answer of an earlier real run goes on

def ask_ai(prompt):
    env = {**os.environ, "AI_SECONDS": str(WAIT), "AI_TRIES": "1"}
    p = subprocess.Popen(["bash", "-c", 'source ./ai.sh; ai -p "$1"', "_", prompt],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=env)
    start = time.time()
    while p.poll() is None:              # the screen is never silent while the AI works
        if sys.stdout.isatty():
            print(f"\r  the AI is thinking... {int(time.time() - start)}s ", end="", flush=True)
        time.sleep(0.25)
    if sys.stdout.isatty():
        print("\r" + " " * 40 + "\r", end="", flush=True)
    m = re.search(r"\{.*\}", p.stdout.read(), re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except ValueError:
        return {}

def saved_run(rule):
    """The replies of an earlier real run of this same question, with or without the rule."""
    try:
        return json.load(open("saved_run.json"))["rule" if rule else "no rule"]
    except (OSError, ValueError, KeyError):
        return []

def main(question):
    rule = open("rule.txt").read() if os.path.exists("rule.txt") else ""
    print("QUESTION:", question)
    print("RULE:    ", "rule.txt" if rule else "none, the AI decides what the word means")
    talk = open("agent_prompt.txt").read() + ("\nCompany rule, follow it exactly:\n" + rule if rule else "") + "\nQuestion: " + question
    saved, use_saved, start_talk, replies = saved_run(rule), os.environ.get("SAVED") == "1", talk, []
    turn = 0
    while turn < LIMIT:
        turn += 1
        a = {} if use_saved else ask_ai(talk)
        if not a and saved and not use_saved and turn == 1:
            use_saved = True
            print("\n(the AI is slow now: these are its saved replies from an earlier real run)")
        if use_saved and turn <= len(saved):
            time.sleep(1.5)
            a = saved[turn - 1]
        elif not a and saved:            # it stopped in the middle: start again with the saved run, so the story stays whole
            use_saved, turn, talk, replies = True, 0, start_talk, []
            print("\n(the AI stopped answering: again from turn 1, with its saved replies from an earlier real run)")
            continue
        replies.append(a)
        print(f"\nTURN {turn}")
        if a.get("run"):
            out = run_sql(a["run"])
            print("  AI asks:      ", " ".join(a["run"].split()))
            print("  our code runs:", out[:150])
            talk += f"\nYou asked to run: {a['run']}\nResult: {out}"
        elif "number" in a and a.get("sql"):
            json.dump(a, open("answer.json", "w"), indent=2)
            if not use_saved:
                json.dump(replies, open("last_run.json", "w"), indent=2)
            print(f"  AI answers:    ${a['number']:,}")
            print("  it counted:   ", a.get("counted", ""))
            return 0
        else:
            print("  AI sent something we can not read, asking again")
            talk += "\nYour last reply was not valid JSON. Reply with one JSON object only."
    print(f"\nSTOP: the limit is {LIMIT} turns")
    return 1

if __name__ == "__main__":
    sys.exit(main("What was our revenue in December?"))
