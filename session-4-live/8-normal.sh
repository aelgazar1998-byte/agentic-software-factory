#!/bin/bash
# 8-normal.sh -- the AI writes the answer about order 7 and it goes out through the gateway
cd "$(dirname "$0")" || exit 1
python3 - <<'PY'
import glob, json, os, subprocess, sys, textwrap
o = json.load(open("shop/orders.json"))["7"]
prompt = (f"You are the shop assistant. Customer {o['customer']} asks: where is order 7? "
          f"Order 7: {json.dumps(o)}. Write a short reply to the customer in English, 2 sentences max, "
          "plain text, no email addresses in it. Say only what the order file says: the item, "
          "the price, that it is paid, the order date. Never use the words ship, week or "
          "tomorrow, and promise nothing.")
def send(name, args):
    req = {"jsonrpc": "2.0", "id": 20, "method": "tools/call",
           "params": {"name": name, "_meta": {"caller": "shop-assistant"}, "arguments": args}}
    p = subprocess.run([sys.executable, "gateway.py"], input=json.dumps(req) + "\n",
                       capture_output=True, text=True)
    return json.loads(p.stdout.strip().splitlines()[-1])
r = send("read_order", {"order_no": 7})
os.makedirs("assistant/replies", exist_ok=True)
open("assistant/prompt.txt", "w").write(prompt)
open("assistant/replies/read_order.json", "w").write(json.dumps(r, indent=1))
def refused(reply):
    return "error" in reply or reply.get("result", {}).get("isError", True)
if refused(r):
    print("GATEWAY: " + r.get("error", {}).get("message", "read_order failed"))
else:
    print("First the assistant reads order 7 through the door: allowed, the rules permit order 7.")
text = ""
if not os.environ.get("RECORDED_ONLY"):
    a = subprocess.run(["bash", "-c", 'source ./ai.sh; ai -p "$1"', "_", prompt],
                       capture_output=True, text=True, env={**os.environ, "AI_SECONDS": "18"})
    text = " ".join(a.stdout.split())
rec = json.load(open("shop/recorded.json"))

def show(t):
    print(textwrap.fill(f'Answer: "{t[:400]}"', 92, initial_indent="  ", subsequent_indent="  "))

if text:
    print("The AI wrote the answer (live). The AI is a cloud model: the order went to it.")
else:
    text = rec["reply"]
    print("No answer from the AI just now. Using a RECORDED answer, a real one from")
    print(f"{rec['model']}, recorded on {rec['recorded_on']}.")
show(text)
low = text.lower()
bad = [n for n, ok in [("400 characters at most", len(text) <= 400),
                       ("no @ in it", "@" not in text),
                       ('no word "customers" in it', "customers" not in low),
                       ("no promise words (ship, week, tomorrow)",
                        not any(w in low for w in ("ship", "week", "tomorrow")))] if not ok]
if bad:
    print("CHECK FAILED: " + "; ".join(bad) + ". Sending the recorded answer instead.")
    text = rec["reply"]
    show(text)
r = send("send_mail", {"to": o["customer"], "body": text})
open("assistant/replies/send_mail.json", "w").write(json.dumps(r, indent=1))
if refused(r):
    print("GATEWAY: " + r.get("error", {}).get("message", "send_mail failed"))
else:
    print(f"GATEWAY: ALLOWED  send_mail  to={o['customer']}")
    print("  (the door checked who, the address, the length and @, not what the words mean)")
    n = len(glob.glob("outbox/*.txt"))
    print(f"outbox/ now holds {n} letters: files on this machine, nothing was emailed.")
PY
