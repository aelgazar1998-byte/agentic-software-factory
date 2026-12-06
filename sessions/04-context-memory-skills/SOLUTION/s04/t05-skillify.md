# Mission 5 — never a one-off: skillify

Command run (from the repo root):

```
python3 - <<'EOF'
import re,difflib
b=open('factory/skills/offer-page/acceptance.before.md').read()
a=open('factory/skills/offer-page/acceptance.md').read()
print('before:',len(re.findall(r'^\d+\. ',b,re.M)),'items')
print('after:',len(re.findall(r'^\d+\. ',a,re.M)),'items')
d=[l for l in difflib.unified_diff(b.splitlines(),a.splitlines()) if l[:1] in '+-' and l[:3] not in ('+++','---')]
print('changed lines:',len(d))
print('item 5 carries the new rule:', 'headline numbers' in a)
ch=open('factory/skills/offer-page/CHANGE.md').read()
rej=[l for l in ch.splitlines() if l.startswith('Rejected:')][0]
print('Rejected line:',rej.count('runs/'),'run folders cited')
EOF
```

Output:

```
before: 10 items
after: 10 items
changed lines: 2
item 5 carries the new rule: True
Rejected line: 5 run folders cited
```

**What changed:** item 5 — one line replaced (`changed lines: 2` = the old line out, the new line in), the item count untouched (before: 10, after: 10). The diff between `acceptance.before.md` and `acceptance.md` shows the new rule: "every number" now includes **headline numbers**, the product line, and any written date — and a number without a source and a check line is removed from the page, not left there.

**Why:** `CHANGE.md` records it — the Rejected line: 5 run folders rejected on the same item 5 (a "5 L" headline with no source that some reviewers let pass as metadata). The lesson did not stay in the chat: the rule moved into the acceptance item, and `task.md` got a matching line with a right and a wrong headline for the writer.

**The sentence:** a rejection has to end in the skill file — the acceptance item — so the next run inherits the fix; done only in the chat, the same mistake is rediscovered on every new run.
