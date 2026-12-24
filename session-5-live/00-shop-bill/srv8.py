"""srv8.py -- step 8: a small local server that sends two different errors."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

hits = {"busy": 0}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, code, msg):
        b = json.dumps({"answer": msg}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/busy":
            hits["busy"] += 1
            if hits["busy"] <= 2:
                self.reply(503, "server busy")
            else:
                self.reply(200, "done")
        elif self.path == "/nomoney":
            self.reply(402, "no money left on key shop-key-123-demo")
        else:
            self.reply(404, "no such job")

try:
    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
except OSError:
    raise SystemExit(3)  # this machine does not allow a small local server; say so outside
os.makedirs("out", exist_ok=True)
open("out/srv8.port", "w").write(str(s.server_port))
s.serve_forever()
