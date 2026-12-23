# agent.py -- the loop: the AI asks for a query, our code runs it, the result goes back to the AI
import json, os, re, sqlite3, subprocess, sys
LIMIT = 6
DB = "file:shop.db?mode=ro"          # ro = read only: this door can look, it can not change anything

def run_sql(sql):
    try:
        con = sqlite3.connect(DB, uri=True)
        return json.dumps(con.execute(sql).fetchmany(20))
    except (sqlite3.Error, sqlite3.Warning) as e:
        return f"ERROR: {e}"

def ask_ai(prompt):
    r = subprocess.run(["bash", "-c", 'source ./ai.sh; ai -p "$1"', "_", prompt], capture_output=True, text=True)
    m = re.search(r"\{.*\}", r.stdout, re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except ValueError:
        return {}

def main(question):
    rule = open("rule.txt").read() if os.path.exists("rule.txt") else ""
    print("QUESTION:", question)
    print("RULE:    ", "rule.txt" if rule else "none, the AI decides what the word means")
    talk = open("agent_prompt.txt").read() + ("\nCompany rule, follow it exactly:\n" + rule if rule else "") + "\nQuestion: " + question
    for turn in range(1, LIMIT + 1):
        a = ask_ai(talk)
        print(f"\nTURN {turn}")
        if a.get("run"):
            out = run_sql(a["run"])
            print("  AI asks:      ", " ".join(a["run"].split()))
            print("  our code runs:", out[:150])
            talk += f"\nYou asked to run: {a['run']}\nResult: {out}"
        elif "number" in a and a.get("sql"):
            json.dump(a, open("answer.json", "w"), indent=2)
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
