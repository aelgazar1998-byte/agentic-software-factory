#!/usr/bin/env python3
# app_v2.py -- the new release. It starts, but every page fails, so customers see errors too.
import sys
from http.server import HTTPServer
import app_v1

class Broken(app_v1.Handler):
    def route(self, path):
        if path.startswith("/health"):
            return 500, "broken: the new release cannot serve the shop"
        return 500, "error: this page is broken in the new release"

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Broken).serve_forever()
