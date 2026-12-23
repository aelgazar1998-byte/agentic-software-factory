#!/usr/bin/env python3
# ask.py -- route a plain question through the metric catalog in metrics.json, then run that metric's SQL as agent_ro.
# Run it from this folder: python3 ask.py 'how much revenue did we make?' [--model 'claude -p']
import json
import os
import re
import shlex
import subprocess
import sys

NAME = "s3live"


def fail(msg, code=2):
    print(msg)
    sys.exit(code)


def parse_args(argv):
    model_cmd, question, i = "claude -p", None, 0
    usage = "usage: python3 ask.py '<question>' [--model '<command>']"
    while i < len(argv):
        if argv[i] == "--model":
            if i + 1 >= len(argv):
                fail(usage)
            model_cmd, i = argv[i + 1], i + 2
        elif question is None:
            question, i = argv[i], i + 1
        else:
            fail(usage)
    if not question:
        fail(usage)
    return question, model_cmd


def build_sql(spec, dimension):
    sql = spec["sql"]
    if not dimension:
        return "%s WHERE %s" % (sql, spec["filter"]), None
    expr = spec["dimensions"][dimension]
    head, rest = sql.split(" FROM ", 1)
    sql = "%s, %s AS %s FROM %s WHERE %s GROUP BY %s ORDER BY 2"
    return sql % (head, expr, dimension, rest, spec["filter"], expr), dimension


def main():
    question, model_cmd = parse_args(sys.argv[1:])
    if not os.path.exists("metrics.json"):
        fail("missing file: metrics.json")
    try:
        catalog = json.load(open("metrics.json", encoding="utf-8"))
    except ValueError:
        fail("metrics.json is not valid JSON")

    prompt = (
        "You route questions to metrics. Here is the whole metric catalog:\n"
        + json.dumps(catalog)
        + "\nQuestion: " + question
        + '\nReply with ONLY one JSON object: {"metric": "<a metric name above or null>", '
        + '"dimension": "<a dimension of that metric or null>"}'
    )
    try:
        cmd = shlex.split(model_cmd) + [prompt]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    except FileNotFoundError:
        fail("model command not found: %s. Install it, then run this again." % cmd[0])
    if r.returncode != 0:
        fail("model command failed (rc=%d): %s" % (r.returncode, (r.stderr or r.stdout).strip()[:120]))

    m = re.search(r"\{.*\}", r.stdout, re.S)
    if not m:
        fail("model did not return a JSON object. It said: %s" % r.stdout.strip()[:100])
    try:
        ans = json.loads(m.group(0))
    except ValueError:
        fail("model returned JSON that does not parse: %s" % m.group(0)[:100])

    metric, dimension = ans.get("metric"), ans.get("dimension")
    if metric not in catalog:
        fail('refused: metric "%s" is not in metrics.json. I only answer metrics defined there.' % metric)
    if dimension is not None and dimension not in catalog[metric]["dimensions"]:
        fail('refused: dimension "%s" is not defined for metric "%s".' % (dimension, metric))

    sql, dimension = build_sql(catalog[metric], dimension)
    label = metric if not dimension else "%s by %s" % (metric, dimension)

    running = subprocess.run(["docker", "ps", "--format", "{{.Names}}"], capture_output=True, text=True)
    if NAME not in running.stdout.split():
        fail("container %s is not running. Run: bash up.sh" % NAME)

    print("metric: %s" % label)
    print("SQL: %s" % sql)
    r = subprocess.run(
        ["docker", "exec", NAME, "psql", "-U", "agent_ro", "-d", "postgres", "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=60,
    )
    if r.returncode != 0:
        print((r.stderr or r.stdout).strip()[:200])
        sys.exit(1)
    rows = [line for line in r.stdout.strip().splitlines() if line]
    if not rows:
        fail("database returned no rows", 1)
    if len(rows) == 1:
        print("answer: %s" % rows[0])
    else:
        print("answer:")
        for line in rows:
            print("  %s" % line)


if __name__ == "__main__":
    main()
