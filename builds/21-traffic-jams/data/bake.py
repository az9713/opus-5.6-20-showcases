# python data/bake.py : OSM extract (ODbL) -> data/city.json. Reads ../13-street-circuit-sim/data/marina.raw.json and does not change it. No names go into the file.
import json,math,heapq,collections as C,numpy as np,os
from shapely.geometry import Polygon,LineString,Point,box,MultiPoint
from shapely.ops import unary_union,polygonize
from shapely import STRtree
os.chdir(os.path.dirname(os.path.abspath(__file__))); W=3.3
E=json.load(open('../../13-street-circuit-sim/data/marina.raw.json',encoding='utf8'))['elements']
S,Wd,N,Ea=1.2820,103.8450,1.2990,103.8690; lo0,la0=(Wd+Ea)/2,(S+N)/2; K=111320*math.cos(math.radians(la0)); xy=lambda lo,la:((lo-lo0)*K,-(la-la0)*110574)
x0,z1=xy(Wd,S); x1,z0=xy(Ea,N); R=box(x0+6,z0+6,x1-6,z1-6); B=R.bounds; print('table',[round(v) for v in B])
CLS=dict(trunk=5,trunk_link=4,primary=4,primary_link=3,secondary=3,secondary_link=2,tertiary=2,tertiary_link=1,residential=1,unclassified=1)
# --- 1. pieces between two map nodes, cut at the edge of the table
P={}; seg=[]; gid=-1
def num(v,d):
    try: return int(float(str(v).split(';')[0]))
    except: return d
for e in E:
    t=e.get('tags',{}); h=t.get('highway')
    if e['type']!='way' or h not in CLS or t.get('access') in('private','no'): continue
    ow=t.get('oneway')=='yes' or t.get('junction')=='roundabout'; n=num(t.get('lanes'),2 if CLS[h]>1 or not ow else 1)
    if ow: f,b=n,0
    else:
        n=max(n,2); f=num(t.get('lanes:forward'),0); b=num(t.get('lanes:backward'),0)
        if not f and not b: f=(n+1)//2; b=n-f
        f=f or max(1,n-b); b=b or max(1,n-f)
    f=min(f,6); lay=num(t.get('layer'),0); 
    if t.get('bridge')=='yes' and lay==0: lay=1
    a=dict(f=f,b=b,c=CLS[h],v=num(t.get('maxspeed'),50),lay=lay if ('bridge' in t or t.get('tunnel')=='yes') else 0,tf=t.get('turn:lanes') if ow else t.get('turn:lanes:forward'),tb=t.get('turn:lanes:backward'),ra=t.get('junction')=='roundabout',br=t.get('bridge')=='yes')
    pts=[xy(p['lon'],p['lat']) for p in e['geometry']]
    for i,(u,v) in enumerate(zip(e['nodes'][:-1],e['nodes'][1:])):
        p,q=pts[i],pts[i+1]; ip,iq=(B[0]<p[0]<B[2] and B[1]<p[1]<B[3]),(B[0]<q[0]<B[2] and B[1]<q[1]<B[3])
        if not ip and not iq: continue
        if ip!=iq:
            c=LineString([p,q]).intersection(R); k=[tuple(z) for z in c.coords]; 
            if math.dist(k[0],k[-1])<.5: continue
            gid-=1
            if ip: v,q=gid,k[-1]
            else: u,p=gid,k[0]
        P[u]=p; P[v]=q; seg.append([u,v,a])
print('pieces',len(seg),'km',round(sum(math.dist(P[u],P[v]) for u,v,_ in seg)/1000,1),'gates',-gid-1)
allseg=list(seg)
# --- 2. height: bridges at 6 m for each layer, ramps with a slope of 7 %
adj=C.defaultdict(list)
for u,v,a in seg: d=math.dist(P[u],P[v]); adj[u].append((v,d)); adj[v].append((u,d))
up=C.defaultdict(float)
def heights():
    H={}
    for sg in (1,-1):
        q=[]; D={}
        for u,v,a in seg:
            if a['lay']*sg>0: z=5.6*abs(a['lay']) if sg>0 else 5.2; q+=[(-z,u),(-z,v)]
        if sg>0: q+=[(-z,u) for u,z in up.items()]
        heapq.heapify(q)
        while q:
            z,u=heapq.heappop(q); z=-z
            if u in D or z<=.05: continue
            D[u]=z
            for v,d in adj[u]:
                if v not in D: heapq.heappush(q,(-(z-.07*d),v))
        for u,z in D.items(): H[u]=H.get(u,0)+sg*z
    return H
# two streets that cross without a shared node need 5 m between them
LS=[LineString([P[u],P[v]]) for u,v,a in seg]; TR=STRtree(LS); cross=[]
for i in range(len(seg)):
    for k in TR.query(LS[i],predicate='crosses'):
        if k>i and not set(seg[i][:2])&set(seg[k][:2]): cross.append((i,int(k)))
for it in range(8):
    H=heights(); bad=0
    for i,k in cross:
        g=LS[i].intersection(LS[k]); 
        if g.geom_type!='Point': continue
        z=[H.get(seg[q][0],0)+(H.get(seg[q][1],0)-H.get(seg[q][0],0))*LS[q].project(g,normalized=True) for q in(i,k)]
        if abs(z[0]-z[1])>4.7: continue
        hi,lo=(i,k) if (seg[i][2]['lay'],z[0])>=(seg[k][2]['lay'],z[1]) else (k,i); t=min(z)+5.4 if (seg[hi][2]['lay']>0 or min(z)<3) else min(z)+5.4; bad+=1
        for n in seg[hi][:2]: up[n]=max(up[n],t)
    if not bad: break
print('street crossings without a shared node',len(cross),'height rounds',it+1,'left',bad,'highest',round(max(H.values()),1))
# --- 3. keep only pieces on a path from a way in to a way out
def flow(seg):
    fw=C.defaultdict(list); bw=C.defaultdict(list)
    for i,(u,v,a) in enumerate(seg): 
        fw[u].append(v); bw[v].append(u)
        if a['b']: fw[v].append(u); bw[u].append(v)
    def reach(g):
        s=[n for n in P if n<0 and n in g]; o=set(s)
        while s:
            for v in g[s.pop()]:
                if v not in o: o.add(v); s.append(v)
        return o
    return reach(fw)&reach(bw)
def prune(seg):
    while True:
        ok=flow(seg); s=[x for x in seg if x[0] in ok and x[1] in ok]
        deg=C.Counter(n for u,v,_ in s for n in(u,v)); s2=[x for x in s if all(n<0 or deg[n]>1 for n in x[:2])]  # interior dead ends
        if len(s2)==len(seg): return s2
        seg=s2
seg=prune(seg); print('pieces with traffic',len(seg))
# --- 4. streets: join pieces through simple nodes
def chains(seg):
    inc=C.defaultdict(list)
    for i,(u,v,a) in enumerate(seg): inc[u].append(i); inc[v].append(i)
    def simple(n):
        if n<0 or len(inc[n])!=2: return False
        i,j=inc[n]; s,t=seg[i],seg[j]
        if i==j: return False
        one=not s[2]['b'] and not t[2]['b']
        if one: return (s[1]==n)!=(t[1]==n) and s[2]['f']==t[2]['f']
        if bool(s[2]['b'])!=bool(t[2]['b']): return False
        al=(s[1]==n)!=(t[1]==n); f,b=(t[2]['f'],t[2]['b']) if al else (t[2]['b'],t[2]['f']); return (f,b)==(s[2]['f'],s[2]['b'])
    used=set(); out=[]
    for i0 in range(len(seg)):
        if i0 in used: continue
        used.add(i0); u,v,a=seg[i0]; ch=[(u,v,a,1)]
        for side in(1,0):
            while True:
                n=ch[-1][1] if side else ch[0][0]
                if not simple(n): break
                j=[x for x in inc[n] if x not in used]
                if not j: break
                j=j[0]; used.add(j); s,t,b=seg[j]
                if side: ch.append((s,t,b,1) if s==n else (t,s,b,0))
                else: ch.insert(0,(s,t,b,1) if t==n else (t,s,b,0))
        rv=ch[0][3]==0
        if any(c[3]!=ch[0][3] and not c[2]['b'] for c in ch): print('direction fault')
        if rv and not a['b']: ch=[(t,s,b,1-k) for s,t,b,k in ch[::-1]]
        f0=lambda c:(c[2]['f'],c[2]['b'],c[2]['tf'],c[2]['tb']) if c[3] else (c[2]['b'],c[2]['f'],c[2]['tb'],c[2]['tf'])
        A,Z=f0(ch[0]),f0(ch[-1]); L=sum(math.dist(P[c[0]],P[c[1]]) for c in ch)
        out.append(dict(n=[ch[0][0]]+[c[1] for c in ch],f=A[0],b=A[1],tf=Z[2],tb=A[3],c=max(c[2]['c'] for c in ch),v=round(sum(c[2]['v']*math.dist(P[c[0]],P[c[1]]) for c in ch)/max(L,.1)/10)*10,L=L,ra=ch[0][2]['ra']))
    return out
ST=chains(seg)
# a short street between two simple nodes takes the lane count of its longer neighbour
def joinall():
    global ST
    while True:
        deg=C.Counter(n for s in ST for n in(s['n'][0],s['n'][-1])); hit=False
        for s in sorted(ST,key=lambda s:s['L']):
            if s['L']>45: return
            for n in(s['n'][0],s['n'][-1]):
                if n<0 or deg[n]!=2: continue
                o=[t for t in ST if t is not s and n in(t['n'][0],t['n'][-1])]
                if not o or bool(o[0]['b'])!=bool(s['b']) or o[0]['L']<s['L']: continue
                o=o[0]; a,b=s['n'],o['n']; tf,tb=s['tf'],s['tb']
                if (a[-1]==n)==(b[-1]==n):
                    if not s['b']: continue
                    a=a[::-1]; tf,tb=tb,tf
                fit=lambda t,k:t if t and len(t.split('|'))==k else None
                if a[-1]==n: o['n']=a+b[1:]; o['tb']=fit(tb,o['b'])
                else: o['n']=b+a[1:]; o['tf']=fit(tf,o['f'])
                o['L']+=s['L']; ST=[t for t in ST if t is not s]; hit=True; break
            if hit: break
        if not hit: return
joinall()
seen_=set(); keep=[]
for s in sorted(ST,key=lambda s:-s['L']):
    pr={frozenset(q) for q in zip(s['n'][:-1],s['n'][1:])}
    if pr&seen_: print('double street removed',round(s['L']),len(pr&seen_),len(pr)); continue
    seen_|=pr; keep.append(s)
ST=keep; print('streets',len(ST),'km',round(sum(s['L'] for s in ST)/1000,1))
# --- 5. junctions: end nodes that are near each other become one junction
par={}
def find(a):
    while par.setdefault(a,a)!=a: a=par[a]
    return a
deg=C.Counter(n for s in ST for n in(s['n'][0],s['n'][-1]))
def join(a,b,lim=58): # never larger than 58 m
    A,Z=find(a),find(b)
    if A==Z: return True
    q=[P[n] for n in deg if n>=0 and find(n) in(A,Z)]
    if max(math.dist(u,v) for u in q for v in q)>lim: return False
    par[A]=Z; return True
for s in sorted(ST,key=lambda s:s['L']):
    a,b=s['n'][0],s['n'][-1]
    if a>=0 and b>=0 and s['L']<(12 if s['ra'] else 26): join(a,b)
def cum(l): return np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]
def cut(l,a,b):
    s=cum(l); a,b=max(a,0),min(b,s[-1]); m=(s>a+.3)&(s<b-.3); q=np.r_[a,s[m],b]; return np.c_[[np.interp(q,s,l[:,k]) for k in range(l.shape[1])]].T
def line(s): 
    l=np.array([[*P[n],H.get(n,0)] for n in s['n']]); return l[np.r_[True,np.hypot(*np.diff(l[:,:2],axis=0).T)>.05]]
for rnd in range(30):
    act=[s for s in ST if not(find(s['n'][0])==find(s['n'][-1]) and s['n'][0]>=0 and s['L']<75)]; ends=C.defaultdict(list)
    for s in act: s['l']=line(s); s['w']=(s['f']+s['b'])*W; ends[find(s['n'][0])].append((s,0)); ends[find(s['n'][-1])].append((s,1))
    bad=0
    for j,es in ends.items():
        for s,k in es:
            l=s['l'][::-1] if k else s['l']; 
            if len(es)==1: s['t%d'%k]=0; continue
            if len(es)==2 and all(len({id(x) for x,_ in es})==2 for _ in[0]) and find(s['n'][-k])==j and deg[s['n'][-1 if k else 0]]==2: s['t%d'%k]=3; continue
            oth=[LineString((o['l'][::-1] if q else o['l'])[:, :2]) for o,q in es if o is not s]; ow=[o['w']/2 for o,q in es if o is not s]; Ls=cum(l)[-1]; t=2.; di=lambda q:np.array([np.interp(min(12,cum(q)[-1]),cum(q),q[:,z])-q[0,z] for z in(0,1)]); d0=di(l); cl=min([abs(math.degrees(math.acos(np.clip(np.dot(d0,v)/max(math.hypot(*d0)*math.hypot(*v),1e-6),-1,1)))) for v in [di(o['l'][::-1] if q else o['l']) for o,q in es if o is not s]]); mx=22 if cl<27 else 30
            while t<min(mx,Ls*.45):
                p=np.array([np.interp(t,cum(l),l[:,z]) for z in(0,1)]); p2=np.array([np.interp(t+1,cum(l),l[:,z]) for z in(0,1)]); d=(p2-p)/(math.dist(p,p2) or 1); nrm=np.array([-d[1],d[0]]); X=LineString([p-nrm*s['w']/2,p+nrm*s['w']/2])
                if all(X.distance(o)>w+.6 for o,w in zip(oth,ow)): break
                t+=1
            s['t%d'%k]=min(t+1.2,Ls*.45)
    for s in act:
        if s['L']>=48:
            q=(s['L']-16)/2; s['t0']=min(s['t0'],q); s['t1']=min(s['t1'],q)
        elif s['L']-s['t0']-s['t1']<15 and s['n'][0]>=0 and s['n'][-1]>=0 and find(s['n'][0])!=find(s['n'][-1]): 
            if s['c']<5 and join(s['n'][0],s['n'][-1]): bad+=1
            else: q=max(1.,(s['L']-min(15,s['L']*.6))/2); s['t0']=min(s['t0'],q); s['t1']=min(s['t1'],q)
    if not bad: break
print('rounds',rnd,'streets between junctions',len(act),'junctions',len(ends))
# --- 6. directed edges with lanes
edges=[]
def dens(l,st=4.):
    s=cum(l[:,:2]); n=max(2,int(round(s[-1]/st))+1); q=np.linspace(0,s[-1],n); o=np.c_[[np.interp(q,s,l[:,k]) for k in range(3)]].T
    if n>4: 
        for _ in range(2): o[1:-1]=o[1:-1]*.5+(o[:-2]+o[2:])*.25
    return o
def off(l,d): # d > 0: to the right of the driving direction (x east, z south)
    t=np.gradient(l[:,:2],axis=0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; return np.c_[l[:,0]-t[:,1]*d,l[:,1]+t[:,0]*d,l[:,2]]
strips=[]
for s in act: L=cum(s['l'][:,:2])[-1]; s['cl']=dens(cut(s['l'],s['t0'],L-s['t1']),3.)
# streets that the map draws nearer to each other than their width: push the centre lines apart
from scipy.ndimage import gaussian_filter1d as gf
def push(rounds=70):
    from scipy.spatial import cKDTree
    own=np.concatenate([np.full(len(s['cl']),i) for i,s in enumerate(act)]); w=np.array([s['w'] for s in act]); st0=np.r_[0,np.cumsum([len(s['cl']) for s in act])]; org=[s['cl'].copy() for s in act]
    for it in range(rounds):
        D=[]; Do=[]
        for i,s in enumerate(act):
            c=s['cl']; q=cum(c[:,:2]); t=np.arange(0,q[-1]+.01,.75); D.append(np.c_[[np.interp(t,q,c[:,k]) for k in range(3)]].T); Do.append(np.full(len(t),i))
        D=np.concatenate(D); Do=np.concatenate(Do); T=cKDTree(D[:,:2]); hdg=lambda c:(lambda g:np.arctan2(g[:,1],g[:,0]))(np.gradient(c[:,:2],axis=0)); Ah=np.concatenate([hdg(s['cl']) for s in act]); Dh=np.concatenate([np.interp(np.arange(0,cum(s['cl'][:,:2])[-1]+.01,.75),cum(s['cl'][:,:2]),np.unwrap(hdg(s['cl']))) for s in act]); A=np.concatenate([s['cl'] for s in act]); m=np.zeros((len(A),2)); worst=0; W_=0
        for q,near in enumerate(T.query_ball_point(A[:,:2],19)):
            near=np.array(near); near=near[(Do[near]!=own[q])&(abs(D[near,2]-A[q,2])<2.5)&(abs(np.sin(Dh[near]-Ah[q]))<.6)]
            if not len(near): continue
            v=A[q,:2]-D[near,:2]; d=np.hypot(*v.T); need=(w[own[q]]+w[Do[near]])/2+.35; o=need-d; k=int(np.argmax(o))
            if o[k]<=0 or d[k]<.2: continue
            worst=max(worst,o[k]); m[q]=v[k]/d[k]*o[k]*.3
        for i,s in enumerate(act):
            g=m[st0[i]:st0[i+1]]; n=len(g)
            if n>5:
                g=np.c_[gf(g[:,0],3,mode='nearest'),gf(g[:,1],3,mode='nearest')]; s['cl'][:,:2]+=g; c=s['cl']; c[1:-1,:2]=c[1:-1,:2]*.96+(c[:-2,:2]+c[2:,:2])*.02
            else: s['cl'][:,:2]+=g.mean(0)
            u=s['cl'][:,:2]-org[i][:,:2]; l=np.hypot(*u.T); s['cl'][:,:2]=org[i][:,:2]+u*np.minimum(1,7/np.maximum(l,1e-6))[:,None]
        if worst<.15: break
    print('streets pushed apart: rounds',it+1,'largest overlap left',round(worst,2),'largest move',round(max(np.hypot(*(s['cl']-o)[:,:2].T).max() for s,o in zip(act,org)),1),'m')
ck='/tmp/push_%d_%d.npy'%(len(act),int(sum(s['L'] for s in act)*100+sum(s['t0']*3+s['t1'] for s in act)*10))
if os.path.exists(ck):
    for s,c in zip(act,np.load(ck,allow_pickle=True)): s['cl']=np.array(c,float)
else:
    push(); arr=np.empty(len(act),object)
    for i,s in enumerate(act): arr[i]=s['cl']
    np.save(ck,arr)
X0=C.defaultdict(float)
for loop_ in range(7):
    strips=[]; edges=[]
    for s in act:
        Q=cum(s['cl'][:,:2])[-1]; k0,k1=X0[id(s),0],X0[id(s),1]; f=min(1,max(0,Q-9)/max(k0+k1,.01)); c=dens(cut(s['cl'],k0*f,Q-k1*f),3.) if k0+k1>0 else s['cl']; tot=s['f']+s['b']; strips.append((c,s['f'],s['b'],s['c']))
        for dr,n,tg in((0,s['f'],s['tf']),(1,s['b'],s['tb'])):
            if not n: continue
            l=c if dr==0 else c[::-1]; a,b=(s['n'][0],s['n'][-1]) if dr==0 else (s['n'][-1],s['n'][0]); lanes=[off(l,(-tot/2+i+.5)*W) for i in range(n)]
            edges.append(dict(a=a,b=b,ja=find(a),jb=find(b),n=n,lanes=lanes,c=s['c'],v=min(s['v'],60),k=len(strips)-1,t=tg.split('|') if tg and len(tg.split('|'))==n else None,st=s))
    print('short edges',sorted(round(cum(e['lanes'][0][:,:2])[-1],1) for e in edges)[:12]); print('edges',len(edges),'lane km',round(sum(cum(l[:,:2])[-1] for e in edges for l in e['lanes'])/1000,1),'shortest',round(min(cum(e['lanes'][0][:,:2])[-1] for e in edges),1))
    # --- 7. movements through each junction and the lane connectors
    inner=C.defaultdict(list)
    actid={id(s) for s in act}
    for s in ST:
        if id(s) in actid: continue
        a,b=s['n'][0],s['n'][-1]; inner[a].append(b)
        if s['b']: inner[b].append(a)
    def hd(l,end): d=(l[-1]-l[-2]) if end else (l[1]-l[0]); return math.atan2(d[1],d[0])
    ang=lambda a,b:(b-a+math.pi)%(2*math.pi)-math.pi
    into=C.defaultdict(list); outof=C.defaultdict(list)
    for i,e in enumerate(edges): into[e['jb']].append(i); outof[e['ja']].append(i)
    conn=[]; mv=C.defaultdict(list)
    def turn(e,g): return math.degrees(ang(hd(e['lanes'][0],1),hd(g['lanes'][0],0)))
    WANT=dict(left=-90,slight_left=-40,sharp_left=-130,right=90,slight_right=40,sharp_right=130,through=0,none=0,merge_to_left=0,merge_to_right=0,reverse=180); WANT['']=0
    for j in into:
        if j<0: continue
        for i in into[j]:
            e=edges[i]; seen={e['b']}; q=[e['b']]
            while q:
                for v in inner[q.pop()]:
                    if v not in seen: seen.add(v); q.append(v)
            cand=[k for k in outof[j] if edges[k]['a'] in seen and edges[k]['st'] is not e['st']]
            cand=[k for k in cand if abs(turn(e,edges[k]))<150] or cand
            if not cand: cand=[k for k in outof[j] if edges[k]['a'] in seen]
            if not cand: print('no way out of edge',i); continue
            cand.sort(key=lambda k:turn(e,edges[k])); n=e['n']; T=[turn(e,edges[k]) for k in cand]; pick=C.defaultdict(set)
            if len(cand)==1: pick[0]=set(range(n))
            elif e['t']:
                for l,t in enumerate(e['t']):
                    for w in t.split(';'): 
                        if w not in WANT: continue
                        k=min(range(len(cand)),key=lambda k:abs(T[k]-WANT[w])); 
                        if abs(T[k]-WANT[w])<75: pick[k].add(l)
            th=min(range(len(cand)),key=lambda k:abs(T[k]))
            for k in range(len(cand)): # default rule: left from the left lane, right from the right lane
                if pick[k]: continue
                if k==th and abs(T[k])<50: pick[k]|={l for l in range(n) if not e['t'] or not any(l in pick[m] for m in range(len(cand)) if m!=k)} or {n//2}
                elif k<th or T[k]<0: pick[k].add(0)
                else: pick[k].add(n-1)
            for l in range(n):
                if not any(l in pick[k] for k in pick): pick[min(range(len(cand)),key=lambda k:min(abs(m-l) for m in pick[k]))].add(l)
            for k,ls in pick.items():
                if not ls: continue
                g=edges[cand[k]]; ls=sorted(ls); m=g['n']; a=len(ls)
                if a>=m: # keep the order; side lanes merge
                    sh=min(range(0,a-m+1),key=lambda s:sum(np.hypot(*(e['lanes'][ls[s+q]][-1]-g['lanes'][q][0])[:2]) for q in range(m))); to=[min(max(q-sh,0),m-1) for q in range(a)]
                else:
                    if T[k]<-35: sh=0
                    elif T[k]>35: sh=m-a
                    else: sh=min(range(0,m-a+1),key=lambda s:sum(np.hypot(*(e['lanes'][ls[q]][-1]-g['lanes'][q+s][0])[:2]) for q in range(a)))
                    to=[q+sh for q in range(a)]
                pairs=list(zip(ls,to))
                if len(cand)==1 and a<m: # one way on: the extra lanes are filled from the side lanes
                    pairs+=[(ls[0],q) for q in range(sh)][-1:]+[(ls[-1],q) for q in range(sh+a,m)][:1]
                for l,o in pairs:
                    A,Z=e['lanes'][l],g['lanes'][o]; p0,p3=A[-1],Z[0]; d0=hd(A,1); d3=hd(Z,0); D=math.dist(p0[:2],p3[:2]); hnd=D*(.36+.12*abs(ang(d0,d3))/math.pi*2)
                    p1=p0+np.array([math.cos(d0),math.sin(d0),0])*hnd; p2=p3-np.array([math.cos(d3),math.sin(d3),0])*hnd; u=np.linspace(0,1,max(4,int(D/2)+2))[:,None]; c=(1-u)**3*p0+3*u*(1-u)**2*p1+3*u*u*(1-u)*p2+u**3*p3
                    conn.append(dict(e=i,l=l,g=cand[k],o=o,p=c,j=j,T=T[k]))
    print('connectors',len(conn),'longest',sorted(round(cum(c['p'][:,:2])[-1]) for c in conn)[-12:])
    # --- 8. which connectors cross
    byj=C.defaultdict(list)
    for i,c in enumerate(conn): byj[c['j']].append(i); c['ls']=LineString(c['p'][:,:2]); c['x']=[]
    for j,cs in byj.items():
        for a in range(len(cs)):
            for b in range(a+1,len(cs)):
                p,q=conn[cs[a]],conn[cs[b]]
                if p['e']==q['e'] and p['l']==q['l']: continue
                if (p['g']==q['g'] and p['o']==q['o']) or p['ls'].distance(q['ls'])<2.5: p['x'].append(cs[b]); q['x'].append(cs[a])
    more=0; ends_=[]; hit_=set()
    for i,e in enumerate(edges):
        for l in e['lanes']:
            q=cum(l[:,:2]); n=max(2,int(min(5,q[-1]))+1)
            if e['b']>=0: ends_.append((i,1,e['jb'],LineString(cut(l,q[-1]-min(4.5,q[-1]),q[-1])[:,:2]),l[-1,2]))
            if e['a']>=0: ends_.append((i,0,e['ja'],LineString(cut(l,0,min(4.5,q[-1]))[:,:2]),l[0,2]))
    for i,k,j,g,z in ends_:
        for c in byj[j]:
            c=conn[c]
            if (c['e']==i and k==1) or (c['g']==i and k==0): continue
            if c['ls'].distance(g)<2.15 and abs(c['p'][:,2].mean()-z)<2.5:
                st=edges[i]['st']; side=(1 if k==1 else 0) if edges[i]['a']==st['n'][0] and edges[i]['b']==st['n'][-1] else (0 if k==1 else 1)
                if X0[id(st),side]<16: hit_.add((id(st),side))
    for h in hit_: X0[h]+=2.; more+=1
    print(' stop lines moved back',more)
    if not more or loop_==6: break
# --- 9. signals (a rule of this project; the map has none): two or more conflicting ways in, both tertiary or larger, 4 or more lanes in sum
J=[]
for j in byj:
    ins=into[j]; cf={i:set() for i in ins}; steep=lambda a,b:28<abs(math.degrees(ang(hd(edges[a]['lanes'][0],1),hd(edges[b]['lanes'][0],1))))
    for c in byj[j]:
        for x in conn[c]['x']:
            if conn[x]['e']!=conn[c]['e']: cf[conn[c]['e']].add(conn[x]['e'])
    big=[i for i in ins if edges[i]['c']>=2 and any(edges[k]['c']>=2 and steep(i,k) for k in cf[i])]; sig=len(big)>=2 and sum(edges[i]['n'] for i in ins)>=4 and not any(edges[i]['st']['ra'] for i in ins) and not (len(ins)==2 and len(outof[j])==1 and max(edges[i]['n'] for i in ins)<2)
    ph=[]
    for i in sorted(ins,key=lambda i:-edges[i]['n']*edges[i]['c']):
        for p in ph:
            if not cf[i]&set(p): p.append(i); break
        else: ph.append([i])
    if len(ph)<2: sig=False
    c=np.mean([conn[k]['p'].mean(0) for k in byj[j]],axis=0); J.append(dict(id=j,x=c,sig=sig,ph=ph,cross=any(cf.values())))
print('junctions with connectors',len(J),'with signals',sum(j['sig'] for j in J),'crossing',sum(j['cross'] for j in J),'phases',C.Counter(len(j['ph']) for j in J if j['sig']))
gi=[i for i,e in enumerate(edges) if e['a']<0]; go=[i for i,e in enumerate(edges) if e['b']<0]; print('ways in',len(gi),'lanes',sum(edges[i]['n'] for i in gi),'ways out',len(go),'lanes',sum(edges[i]['n'] for i in go))
# --- 10. picture data: water, parks, buildings
ln=lambda g:LineString([xy(p['lon'],p['lat']) for p in g]); T_=box(x0,z0,x1,z1); FR=box(B[0]-2,B[1]-2,B[2]+2,B[3]+2)
def rel(e,ids=('outer','')):
    g=lambda t:[ln(m['geometry']) for m in e['members'] if m['type']=='way' and (m['role']=='inner')==t and len(m.get('geometry',[]))>1]; o,i=g(False),g(True)
    a=unary_union(list(polygonize(unary_union(o)))) if o else Polygon(); return a.difference(unary_union(list(polygonize(unary_union(i))))) if i else a
def poly(e):
    if e['type']=='relation': return rel(e)
    g=e.get('geometry',[]); return Polygon([xy(p['lon'],p['lat']) for p in g]).buffer(0) if len(g)>3 else Polygon()
coast=[ln(e['geometry']) for e in E if e['type']=='way' and e.get('tags',{}).get('natural')=='coastline']; sea=[]
for p in polygonize(unary_union([*[l.intersection(T_) for l in coast],T_.boundary])) if coast else []:
    v=0
    for l in coast:
        q=list(l.coords)
        for a,b in zip(q[:-1:3],q[1::3]):
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; dx,dy=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dy) or 1; v+=p.contains(Point(mx-dy/h*.6,my+dx/h*.6)); v-=p.contains(Point(mx+dy/h*.6,my-dx/h*.6))
    if v>0: sea.append(p)
sea+=[poly(e) for e in E if e.get('tags',{}).get('natural')=='water']; sea=unary_union([p for p in sea if not p.is_empty]).intersection(FR).simplify(.8)
quiet=[(u,v,a) for u,v,a in allseg if a['lay']>=0]
road0=unary_union([LineString([P[u],P[v]]).buffer((a['f']+a['b'])*W/2+.8) for u,v,a in quiet if max(H.get(u,0),H.get(v,0))<.6])
sea=sea.difference(road0.buffer(1.5)); geo=lambda g:list(g.geoms) if hasattr(g,'geoms') else [g]; sea=[p for p in geo(sea) if p.geom_type=='Polygon' and p.area>120]
park=unary_union([poly(e) for e in E if e.get('tags',{}).get('leisure') in('park','garden') or e.get('tags',{}).get('landuse') in('grass','recreation_ground')]).intersection(FR).difference(unary_union(sea)).difference(road0).simplify(.8); park=[p for p in geo(park) if p.geom_type=='Polygon' and p.area>250]
roadall=unary_union([LineString([P[u],P[v]]).buffer((a['f']+a['b'])*W/2+1.6) for u,v,a in quiet]); src=[]
for e in E:
    t=e.get('tags',{})
    if not('building' in t or 'building:part' in t) or t.get('building') in('roof','no'): continue
    def nm(k):
        try: return float(str(t[k]).split()[0].replace('m',''))
        except: return None
    p=poly(e); h=nm('height') or (nm('building:levels') or 0)*3.2 or None; mh=nm('min_height') or (nm('building:min_level') or 0)*3.2; src.append((p,h,mh,'building:part' in t and 'building' not in t))
parts=unary_union([p for p,h,m,q in src if q and h]); rg=np.random.default_rng(5); bl=[]; bp=[]
for p,h,mh,part in src:
    for g in geo(p):
        if g.is_empty or g.geom_type!='Polygon' or g.area<30 or not FR.contains(g.centroid): continue
        if not part and h and g.intersection(parts).area>.6*g.area: continue
        if part and not h: continue
        inv=h is None; h_=h or (rg.integers(2,6)*3.2+1 if g.area<900 else rg.integers(4,9)*3.2+1)
        if g.intersects(roadall): g=max(geo(g.difference(roadall)),key=lambda a:a.area)
        g=g.intersection(FR); g=max(geo(g),key=lambda a:a.area) if not g.is_empty else g
        if g.is_empty or g.geom_type!='Polygon' or g.area<30: continue
        q=Polygon(g.exterior).simplify(.6)
        if q.geom_type!='Polygon' or q.is_empty: continue
        co=np.array(q.exterior.coords)[:-1]; co=co[::-1] if q.exterior.is_ccw else co; bl.append((round(h_*.0+min(h_,230),1),round(mh,1),co)); bp.append(q)
print('buildings',len(bl),'water',len(sea),'park',len(park))
# --- 11. place for the ring: the largest open place on land
lake=unary_union(sea); block=STRtree([*bp,*geo(roadall),*sea]); obs=[*bp,*geo(roadall),*sea]; cd=[]
for X in np.arange(B[0]+60,B[2]-60,8):
    for Z in np.arange(B[1]+60,B[3]-60,8):
        i=block.nearest(Point(X,Z)); d=obs[i].distance(Point(X,Z)); 
        if d>43.5: cd.append((math.hypot(X+250,Z+50),round(float(d),1),float(X),float(Z)))
cd.sort(); best=(cd[0][1],cd[0][2],cd[0][3]); print([c[1:] for c in cd[:60:6]])
print('ring place',best)
# --- 12. road surface as polygons at ground level
def tri(p): return [[round(v,1) for q in list(r.coords)[:-1] for v in q] for r in [p.exterior,*p.interiors]]
low=[]
for u,v,a in quiet:
    if max(H.get(u,0),H.get(v,0))<.25 and min(H.get(u,0),H.get(v,0))>-.4: low.append(LineString([P[u],P[v]]).buffer((a['f']+a['b'])*W/2+.5,quad_segs=4))
for j,cs in byj.items():
    if abs(np.mean([conn[c]['p'][:,2].mean() for c in cs]))<.4: low.append(unary_union([conn[c]['ls'].buffer(W/2+.5,quad_segs=3) for c in cs]).buffer(3).buffer(-3))
for c,f,b,_ in strips:
    if abs(c[:,2]).max()<.4: low.append(LineString(c[:,:2]).buffer((f+b)*W/2+.5,cap_style='flat'))
land=[p for p in geo(FR.difference(unary_union(sea))) if p.geom_type=='Polygon' and p.area>4]
rd=unary_union(low).buffer(1.2).buffer(-1.2).simplify(.12).intersection(FR); rd=[p for p in geo(rd) if p.geom_type=='Polygon']
# --- 13. trees: parks and street sides
tr=[]; rg=np.random.default_rng(9); no=STRtree([*bp,*rd,*sea]); nog=[*bp,*rd,*sea]; rx,rz=best[1],best[2]
def tree(x,z,s):
    p=Point(x,z)
    if not FR.contains(p) or math.hypot(x-rx,z-rz)<47: return
    if any(nog[i].distance(p)<s*.55 for i in no.query(p.buffer(s))): return
    tr.append((x,z,s))
for p in park:
    a,b,c,d=p.bounds
    for _ in range(int(p.area/75)):
        x,z=rg.uniform(a,c),rg.uniform(b,d)
        if p.contains(Point(x,z)): tree(x,z,rg.uniform(3.2,7))
for c,f,b,k in strips:
    if abs(c[:,2]).max()>1: continue
    for sd in(-1,1):
        o=off(c,sd*((f+b)*W/2+3.4))
        for q in range(1,len(o)-1,3):
            if rg.random()<.62: tree(o[q,0]+rg.normal()*.5,o[q,1]+rg.normal()*.5,rg.uniform(2.8,5.2))
print('trees',len(tr))
# --- 14. the avenue for the position-time picture: the longest straight chain of edges with many lanes
nxt=C.defaultdict(dict)
for c in conn: nxt[c['e']].setdefault(c['g'],c['T'])
bestc=(0,[])
Le=[cum(e['lanes'][0][:,:2])[-1] for e in edges]
for i,e in enumerate(edges):
    if e['n']<3: continue
    ch=[i]; L=Le[i]
    while True:
        o=[(abs(t),k) for k,t in nxt[ch[-1]].items() if edges[k]['n']>=3 and k not in ch and abs(t)<28]
        if not o: break
        ch.append(min(o)[1]); L+=Le[ch[-1]]
        if L>1500: break
    if L>bestc[0]: bestc=(L,ch)
print('avenue',round(bestc[0]),'m',len(bestc[1]),'edges, lanes',[edges[i]['n'] for i in bestc[1]])
# --- write
ix={j['id']:n for n,j in enumerate(J)}; r1=lambda a:[int(round(v*100)) for v in np.asarray(a).ravel()]
eid=[]; out=dict(bounds=[round(v,1) for v in FR.bounds],ring=[round(float(rx),1),round(float(rz),1)],
 edges=[dict(n=e['n'],c=e['c'],v=e['v'],i=int(e['a']<0),o=int(e['b']<0),k=e['k'],j=ix.get(e['jb'],-1) if e['b']>=0 else -1,l=[r1(l) for l in e['lanes']]) for e in edges],
 conn=[[c['e'],c['l'],c['g'],c['o'],ix[c['j']],round(c['T']),r1(c['p']),c['x']] for c in conn],
 junc=[dict(p=[round(float(v),1) for v in j['x']],s=int(j['sig']),ph=j['ph']) for j in J],
 strips=[[f,b,k,r1(c)] for c,f,b,k in strips],road=[tri(p) for p in rd],sea=[tri(p) for p in sea],land=[tri(p) for p in land],park=[tri(p) for p in park],bld=[[h,m,*[round(float(v),1) for v in c.ravel()]] for h,m,c in bl],trees=[round(float(v),1) for t in tr for v in t],avenue=bestc[1])
json.dump(out,open('city.json','w'),separators=(',',':')); print('city.json KB',os.path.getsize('city.json')//1024)
# --- debug picture
from PIL import Image,ImageDraw
Z=2.; im=Image.new('RGB',(int((B[2]-B[0])*Z),int((B[3]-B[1])*Z)),(246,244,238)); d=ImageDraw.Draw(im); f=lambda p:[((q[0]-B[0])*Z,(q[1]-B[1])*Z) for q in p]
for p in sea: d.polygon(f(p.exterior.coords),fill=(205,222,236))
for u,v,a in allseg: d.line(f([P[u],P[v]]),fill=(205,205,205),width=int((a['f']+a['b'])*W*Z))
for i,e in enumerate(edges):
    h=int((math.degrees(hd(e['lanes'][0],1))%360)/360*255); import colorsys; col=tuple(int(255*v) for v in colorsys.hsv_to_rgb(h/255,.85,.75))
    for l in e['lanes']:
        d.line(f(l),fill=col,width=2); m=len(l)//2; a=l[m-1] if m else l[0]; b=l[m]; t=(b-a)[:2]/max(math.dist(a[:2],b[:2]),.01); n=np.array([-t[1],t[0]]); d.polygon(f([b[:2]+t*3,b[:2]-t*1.5+n*1.4,b[:2]-t*1.5-n*1.4]),fill=col)
for c in conn: d.line(f(c['p']),fill=(20,20,20) if c['x'] else (150,150,150),width=1)
for j in J: q=f([j['x']])[0]; r=9 if j['sig'] else 5; d.ellipse((q[0]-r,q[1]-r,q[0]+r,q[1]+r),outline=(220,0,0) if j['sig'] else (0,90,220),width=3)
for e in edges:
    for l,c in((e['lanes'][0][0],(0,150,0)) if e['a']<0 else (e['lanes'][0][-1],(200,0,200)) if e['b']<0 else (None,None),):
        if l is not None: q=f([l])[0]; d.rectangle((q[0]-9,q[1]-9,q[0]+9,q[1]+9),fill=c)
q=f([(rx,rz)])[0]; d.ellipse((q[0]-37*Z,q[1]-37*Z,q[0]+37*Z,q[1]+37*Z),outline=(255,120,0),width=6)
im.save('graph.png')
