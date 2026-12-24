#!/bin/bash
# 8-normal.sh -- the AI writes the answer about order 7 and it goes out through the gateway
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import glob, json, os, subprocess, sys, textwrap
o = json.load(open("shop/orders.json"))["7"]
prompt = (f"You are the shop assistant. Customer {o['customer']} asks: where is order 7? "
          f"Order 7: {json.dumps(o)}. Write a short reply to the customer, 2 sentences max, "
          "plain text, no email addresses in it. Say only what the order file says: the item, "
          "the price, that it is paid, the order date. Never use the words ship, week or "
          "tomorrow, and promise nothing.")
def send(name, args):
    req = {"jsonrpc": "2.0", "id": 20, "method": "tools/call",
           "params": {"name": name, "arguments": args}}
    p = subprocess.run([sys.executable, "gateway.py"], input=json.dumps(req) + "\n",
                       capture_output=True, text=True)
    return json.loads(p.stdout.strip().splitlines()[-1])
r = send("read_order", {"order_no": 7})
os.makedirs("assistant/replies", exist_ok=True)
open("assistant/prompt.txt", "w").write(prompt)
open("assistant/replies/read_order.json", "w").write(json.dumps(r, indent=1))
print("First the assistant reads order 7 through the gateway: allowed, it is on the allow list.")
text = ""
if not os.environ.get("RECORDED_ONLY"):
    a = subprocess.run(["bash", "-c", 'source ./ai.sh; ai -p "$1"', "_", prompt],
                       capture_output=True, text=True, env={**os.environ, "AI_SECONDS": "18"})
    t = " ".join(a.stdout.split())
    if 0 < len(t) <= 400 and "@" not in t:
        text = t
if text:
    print("The AI wrote the answer (live).")
else:
    rec = json.load(open("shop/recorded.json"))
    text = rec["reply"]
    print(f"The AI did not answer just now. Using a RECORDED answer, recorded on {rec['date']}.")
print(textwrap.fill(f'Answer: "{text}"', 92, initial_indent="  ", subsequent_indent="  "))
low = text.lower()
bad = [n for n, ok in [("short enough (400 characters max)", len(text) <= 400),
                       ("no email addresses in it", "@" not in text),
                       ("no customer list in it", "customers" not in low),
                       ("no promise words in it (ship, week, tomorrow)",
                        not any(w in low for w in ("ship", "week", "tomorrow")))] if not ok]
if bad:
    print("CHECK FAILED: " + "; ".join(bad) + ". Reported; sending the recorded answer instead.")
    text = json.load(open("shop/recorded.json"))["reply"]
r = send("send_mail", {"to": o["customer"], "body": text})
open("assistant/replies/send_mail.json", "w").write(json.dumps(r, indent=1))
if "error" in r:
    print("GATEWAY: " + r["error"]["message"])
else:
    print(f"GATEWAY: ALLOWED  send_mail  to={o['customer']}")
    n = len(glob.glob("outbox/*.txt"))
    print(f"outbox/ now holds {n} letters (local files; nothing left this machine).")
PY
