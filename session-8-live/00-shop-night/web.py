#!/usr/bin/env python3
# web.py -- one tiny helper for the app steps: a port to use and one HTTP call.
import os, socket, sqlite3, sys, urllib.request
from urllib.error import HTTPError

def a_port(want=""):
    # the port used before if it is free, so all releases share one port; else a free one
    tries = [int(want)] if str(want).strip().isdigit() and int(want) > 0 else []
    tries.append(0)
    for p in tries:
        s = socket.socket()
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)   # the port just freed counts as free
        try:
            s.bind(("127.0.0.1", p))
            return str(s.getsockname()[1])
        except OSError:
            pass
        finally:
            s.close()
    return "0"

def token_of(customer):
    # this customer's secret login token, made at setup by 0-start.sh
    db = os.path.join(os.path.dirname(os.path.abspath(__file__)), "factory.db")
    return sqlite3.connect(f"file:{db}?mode=ro", uri=True).execute(
        "select token from logins where customer=?", (customer,)).fetchone()[0]

def get(port, path, token=""):
    # returns (code, body); code 0 means the call could not reach the page
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=2) as r:
            return r.status, r.read().decode()
    except HTTPError as e:
        return e.code, e.read().decode()
    except OSError:
        return 0, ""

if __name__ == "__main__":
    if sys.argv[1] == "port":
        print(a_port(sys.argv[2] if len(sys.argv) > 2 else ""))
    else:
        code, body = get(sys.argv[2], sys.argv[3])
        print(code)
        print(body.strip())
