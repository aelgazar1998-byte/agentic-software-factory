# t07 — slopsquatting: the hook asks before anything installs (ideas 15+16)

The attack from the sources: a model invents a package name, an attacker registers that
name with malware inside, and whoever copies the suggestion installs it — the package
existing on the registry proves nothing (the famous case: an invented name, 30,000 real
downloads in three months, the package completely empty). The defense is a chain, and
layer 1 is a hook that asks.

## Layer 1 — the hook, run for real (data/pr_check_install.py)

```
$ python3 data/pr_check_install.py "npm install requests"
RUN - known name: requests (all in data/pr_packages.txt)
exit=0

$ python3 data/pr_check_install.py "pip install fastjson-utils"
ASK - not in this project's dependencies: fastjson-utils
     check each name is a real, well-known package before approving.
exit=1

$ python3 data/pr_check_install.py "npx fastjson-utils"
ASK - not in this project's dependencies: fastjson-utils
exit=1

$ python3 data/pr_check_install.py "npm install pandas && npm install click"
RUN - known name: pandas, click (all in data/pr_packages.txt)
exit=0
```

A known name runs; an invented name stops and waits for a human — the same "install
command? in your list?" decision the source demo shows on `fastjson-utils`.

## Layers 2 and 3 — the sentences

- **Layer 2 — lock the names:** installs come only from a lock file, so a name that is not
  in it cannot enter: `npm ci` fails when the manifest and the lock disagree, and on the
  Python side `pip install --require-hashes` pins every artifact by its hash.
- **Layer 3 — no scripts at build time:** `.npmrc` with `ignore-scripts=true` (or an
  explicit allow-list of packages whose install scripts may run) — because the install step
  executes code before your code exists.

## The last layer

The chain ends where the repo's gate ends: you **can't remove the human element** — the
ASK decision lands on a person who reads the name before anything runs. One package name,
one look: that is the whole difference between a suggestion and an install.
