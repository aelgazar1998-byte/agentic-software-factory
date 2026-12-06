# Mission 1 — same engine, different wiring

Command run (from the repo root):

```
python3 - <<'EOF'
import re,glob
conf=[l for l in open('factory/models.conf') if re.match(r'^\w+=',l)]
sk=glob.glob('factory/skills/*/SKILL.md')
print('roles with a command:',len(conf))
print('distinct commands:',len(set(l.split('=',1)[1].strip() for l in conf)))
print('skill files:',len(sk))
print('production lines:',len([s for s in sk if '_template' not in s]))
acc={'Acceptance':0,'Accept':0}
for s in sk:
    h=set(re.findall(r'^## (.+)',open(s).read(),re.M))
    for k in acc:
        if k in h: acc[k]+=1
print('acceptance section spelled Acceptance:',acc['Acceptance'])
print('acceptance section spelled Accept:',acc['Accept'])
EOF
```

Output:

```
roles with a command: 4
distinct commands: 3
skill files: 5
production lines: 4
acceptance section spelled Acceptance: 2
acceptance section spelled Accept: 3
```

The four shared sections every skill file keeps: Goal, Inputs, Steps, Handoffs (plus the acceptance section, spelled `Acceptance` in 2 files and `Accept` in 3).

**The sentence:** 4 roles share only 3 engine commands and all 5 skill files run on the same wiring skeleton (Goal, Inputs, Steps, Handoffs + acceptance) — so the engine is the same, and it is the wiring (which company files go in, which steps run, which acceptance items count) that changes the job, not the engine line.
