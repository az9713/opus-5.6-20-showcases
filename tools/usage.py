# API-equivalent cost of Claude Code work on this PC, from the local transcripts.
# Usage: python usage.py <start-epoch-seconds> [text that the transcript path must contain]
# Prices: platform.claude.com, 2026-12-25. Not counted: claude.ai chats, other computers, cloud sessions.
import json,sys,glob,os,datetime as D,collections as C
start=float(sys.argv[1]); flt=sys.argv[2] if len(sys.argv)>2 else ''
# $/MTok: in, out, 5m write, 1h write, read. Verified for opus-5-6; others from docs table (cache read share: fable 2.5%, sonnet 5%)
P={'claude-opus-5-6':(4,20,5,8,.2),'claude-opus-5-5':(4,20,5,8,.2),'claude-sonnet-5-6':(2,10,2.5,4,.1),'claude-sonnet-5-5':(2,10,2.5,4,.1),'claude-fable-5-2':(8,40,10,16,.2),'claude-haiku-5-5':(.1,.5,.125,.2,.01)}
seen={}
for f in glob.glob(os.path.expanduser('~/.claude/projects/**/*.jsonl'),recursive=True):
    if os.path.getmtime(f)<start or flt not in f: continue
    for l in open(f,encoding='utf-8',errors='replace'):
        if '"usage"' not in l: continue
        try: o=json.loads(l)
        except: continue
        m=o.get('message') or {}; u=m.get('usage') if isinstance(m,dict) else None
        if not u or not o.get('timestamp'): continue
        t=D.datetime.fromisoformat(o['timestamp'].replace('Z','+00:00')).timestamp()
        if t>=start:
            k=m.get('id') or o.get('uuid'); seen[k]=(m.get('model'),u,t)
            # advisor calls are billed to their own model and are not in the top-level totals
            for n,i in enumerate(u.get('iterations') or []):
                if i.get('type')=='advisor_message': seen[f'{k}#{n}']=(i.get('model'),i,t)
A=C.defaultdict(lambda:[0]*6)
for mo,u,t in seen.values():
    cc=u.get('cache_creation') or {}; h=cc.get('ephemeral_1h_input_tokens',0); w=u.get('cache_creation_input_tokens',0)
    for i,v in enumerate((1,u.get('input_tokens',0),u.get('output_tokens',0),w-h,h,u.get('cache_read_input_tokens',0))): A[mo][i]+=v
T=0
for mo,a in A.items():
    p=next((v for k,v in P.items() if (mo or '').startswith(k)),None); c=sum(x*y for x,y in zip((a[1],a[2],a[3],a[4],a[5]),p))/1e6 if p else 0; T+=c
    print(mo,'calls',a[0],'in',a[1],'out',a[2],'w5m',a[3],'w1h',a[4],'read',a[5],f'${c:.2f}' if p else 'UNPRICED')
print(f'TOTAL ${T:.2f}')
