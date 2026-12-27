#!/usr/bin/env python3
# app_v1.py -- the shop web page.  Start: python3 app_v1.py PORT
# OWNER_CHECK=1 turns on the rule that a customer may open only their own order.
import os, sqlite3, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "factory.db")

def one(sql, value):
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True).execute(sql, (value,)).fetchone()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, text):
        body = text.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def who(self):
        # the login: this customer's secret token, made at setup. Changing the URL cannot change it.
        token = self.headers.get("Authorization", "").removeprefix("Bearer ")
        row = one("select customer from logins where token=?", token)
        return row[0] if row else None

    def route(self, path):
        u = urlparse(path)
        if u.path == "/health":
            return 200, "ok"
        if u.path.startswith("/order/"):
            no = u.path[len("/order/"):]
            who = self.who()
            if who is None:
                return 401, "log in first"
            row = one("select customer, item, price from orders where order_no=?", no)
            if row is None:
                return 404, f"no order {no}"
            if os.environ.get("OWNER_CHECK") == "1" and row[0] != who:
                return 403, "REFUSED: only the owner of this order may open it."
            return 200, f"order {no}: {row[1]}, ${row[2]}, customer {row[0]}"
        return 404, "no such page"

    def do_GET(self):
        code, text = self.route(self.path)
        self.send(code, text)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
