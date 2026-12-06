# SOLUTION — session 05, cost and tokens

Solved by really running every mission on the repo files. The commands run, in order:

```bash
python3 checks/check_run.py runs/2026-12-03-offer-page-1        # mission 1 sanity — PASS
python3 - <<'EOF'                                                # mission 1 counts
import json,collections
rows=[json.loads(l) for l in open('runs/2026-12-03-offer-page-1/log.jsonl') if l.strip()]
print(len(rows), len(set(r['who'] for r in rows)), round(sum(r['seconds'] for r in rows),2),
      sum(1 for r in rows if r['who']=='writer' and r['result']=='sent'),
      sum(1 for r in rows if r['result']=='rejected'))
EOF
python3 - <<'EOF'                                                # mission 2 and 9 costs
import csv
def cost(inp,cac,out): return (inp-cac)*3.0/1e6 + cac*0.30/1e6 + out*15.0/1e6
rows=list(csv.DictReader(open('sessions/05-cost-and-tokens/data/s05_calls.csv')))
ti=sum(int(r['input_tokens']) for r in rows); tc=sum(int(r['cached_tokens']) for r in rows)
to=sum(int(r['output_tokens']) for r in rows)
print(len(rows), ti, tc, round(tc/ti*100,2), '%.4f'%cost(ti,tc,to), '%.4f'%cost(ti,0,to), '%.2f'%(cost(ti,0,to)/cost(ti,tc,to)))
p=list(csv.DictReader(open('sessions/05-cost-and-tokens/data/s05_prompts.csv')))
for v in 'AB':
    g=[r for r in p if r['variant']==v]
    i=sum(int(r['input_tokens']) for r in g); c=sum(int(r['cached_tokens']) for r in g)
    o=sum(int(r['output_tokens']) for r in g)
    print(v, round(c/i*100,2), '%.4f'%cost(i,c,o))
EOF
python3 - <<'EOF'                                                # mission 10 trim
t=open('sessions/05-cost-and-tokens/data/s05_tool_result.txt').read()
kept=t[:800]+'%d characters removed'%(len(t)-1600)+t[-800:]
open('sessions/05-cost-and-tokens/SOLUTION/s05/t10-trimmed.txt','w').write(kept)
print(len(t), 1600, len(t)-1600, '%.1f%%'%((len(t)-1600)/len(t)*100))
EOF
python3 - <<'EOF'                                                # mission 16 bill
import csv
rows=list(csv.DictReader(open('sessions/05-cost-and-tokens/data/s05_delegation.csv')))
d={r['participant']:int(r['total_tokens']) for r in rows}
chat=d['coordinator-chat']; helpers=sum(v for k,v in d.items() if k!='coordinator-chat')
print(chat, helpers, round(helpers/chat,1), '%.4f'%(chat*4.5/1e6), '%.4f'%((chat+helpers)*4.5/1e6))
EOF
python3 sessions/05-cost-and-tokens/check_s05.py sessions/05-cost-and-tokens/SOLUTION/s05   # 9/9 checks passed
```

Missions 4, 5 and 19 are read-and-quote missions: `factory/agents/routing.md`, `factory/ROLES.md`, `RESULTS.md`, and `runs/2026-12-03-offer-page-1/brief.md` were opened and the rules copied verbatim (the verification greps are recorded inside each deliverable). Every deliverable in `s05/` here is the model answer; the scorer passes 9/9 on it.
