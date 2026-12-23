# check_answer.py <file> -- checks an answer file against schema.json: first the shape, then the fact.
# Run it: python3 check_answer.py good.json   (exit 0 both pass, 2 shape rejected, 1 wrong number)
import json, os, re, sqlite3, sys

KEYS = {"value", "sql", "as_of"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def die_shape(reason):
    print("shape: REJECTED %s" % reason)
    sys.exit(2)

def shape_ok(ans):
    if not isinstance(ans, dict):
        die_shape("not a JSON object")
    missing = KEYS - set(ans)
    extra = set(ans) - KEYS
    if missing:
        die_shape("no key: %s" % ", ".join(sorted(missing)))
    if extra:
        die_shape("extra key: %s" % ", ".join(sorted(extra)))
    if isinstance(ans["value"], bool) or not isinstance(ans["value"], (int, float)):
        die_shape("value: not a number")
    if not isinstance(ans["sql"], str) or not ans["sql"].strip().startswith("SELECT"):
        die_shape("sql: must start with SELECT")
    if not isinstance(ans["as_of"], str) or not DATE.match(ans["as_of"]):
        die_shape("as_of: want YYYY-MM-DD")

def main():
    if len(sys.argv) != 2:
        print("usage: python3 check_answer.py <answer.json>")
        sys.exit(2)
    path = sys.argv[1]
    try:
        with open(path, encoding="utf-8") as f:
            ans = json.load(f)
    except OSError:
        print("no %s" % path)
        sys.exit(2)
    except ValueError:
        die_shape("not valid JSON")
    shape_ok(ans)
    if not os.path.exists("shop.db"):
        print("no shop.db (run: python3 make_db.py)")
        sys.exit(2)
    print("shape: OK")
    try:
        conn = sqlite3.connect("file:shop.db?mode=ro", uri=True)
    except sqlite3.Error:
        print("no shop.db (run: python3 make_db.py)")
        sys.exit(2)
    try:
        row = conn.execute(ans["sql"]).fetchone()
    except sqlite3.Error as e:
        print("fact: WRONG, sql failed: %s" % e)
        sys.exit(1)
    finally:
        conn.close()
    if row is None or row[0] is None:
        print("fact: WRONG, sql returned no value")
        sys.exit(1)
    truth = float(row[0])
    if abs(float(ans["value"]) - truth) < 0.005:
        print("fact: OK")
        sys.exit(0)
    print("fact: WRONG, answer says %s, database says %s" % (ans["value"], round(truth, 2)))
    sys.exit(1)

main()
