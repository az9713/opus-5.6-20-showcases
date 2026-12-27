# python data/bake.py : OSM extract (ODbL) + terrarium elevation -> data/world.json. No names go into the file.
import json,math,base64,numpy as np
from scipy import ndimage as N
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box,LinearRing
from shapely.ops import unary_union,polygonize,linemerge
from shapely import prepared
import sys; sys.stdout.reconfigure(encoding='utf8')
out={}
CFG={'harbour':dict(bb=(43.7270,7.4110,43.7460,7.4340),w=5.6,sm=10,far=430),'marina':dict(bb=(1.2820,103.8450,1.2990,103.8690),w=6.6,sm=12,far=520)}
for name,c in CFG.items():
    E=json.load(open(f'data/{name}.raw.json',encoding='utf8'))['elements']; by={(e['type'],e['id']):e for e in E}
    circ=next(e for e in E if e.get('tags',{}).get('type')=='circuit')
    W=[[ (p['lon'],p['lat']) for p in m['geometry']] for m in circ['members'] if m['type']=='way' and 'pit' not in m['role']]
    lon0=np.mean([p[0] for w in W for p in w]); lat0=np.mean([p[1] for w in W for p in w]); K=111320*math.cos(math.radians(lat0))
    xy=lambda lon,lat:((lon-lon0)*K,-(lat-lat0)*110574)            # x east, z south
    W=[[xy(*p) for p in w] for w in W]
    # stitch by nearest end points
    loop=list(W.pop(0)); g=0
    while W:
        e=loop[-1]; b=min(((math.dist(e,w[0]),i,0) for i,w in enumerate(W)),default=None); b2=min((math.dist(e,w[-1]),i,1) for i,w in enumerate(W)); b=min(b,b2)
        if math.dist(e,loop[0])<1 and b[0]>1: print(' left out',len(W),'ways at',b[0]); break
        w=W.pop(b[1]); w=w[::-1] if b[2] else w; g=max(g,b[0]); loop+=w[1:] if b[0]<.5 else w
    # direction from a oneway raceway
    ow=next(e for e in E if e['type']=='way' and e.get('tags',{}).get('highway')=='raceway' and e['tags'].get('oneway')=='yes' and 'it' not in e['tags'].get('name','')[:3] and len(e['geometry'])>10 and 'stands' not in e['tags'].get('name',''))
    a=[xy(p['lon'],p['lat']) for p in ow['geometry']]; L=np.array(loop); i0=np.argmin(np.hypot(*(L-a[1]).T)); i1=np.argmin(np.hypot(*(L-a[-2]).T))
    if (i1-i0)%len(L)>len(L)/2: loop=loop[::-1]
    P=np.array(loop); P=P[np.r_[True,np.hypot(*np.diff(P,axis=0).T)>.3]]; P=np.vstack([P,P[:1]]) if math.dist(P[0],P[-1])>.3 else P
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=int(s[-1]/2); t=np.linspace(0,s[-1],n,endpoint=False); Q=np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
    raw=Q.copy(); Q=np.c_[N.gaussian_filter1d(Q[:,0],c['sm']/2/1.4,mode='wrap'),N.gaussian_filter1d(Q[:,1],c['sm']/2/1.4,mode='wrap')]
    # limit the curvature: radius of 11 m or more
    for _ in range(400):
        d1=(np.roll(Q,-3,0)-np.roll(Q,3,0))/12; d2=(np.roll(Q,-3,0)-2*Q+np.roll(Q,3,0))/36; k=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.maximum(np.hypot(*d1.T)**3,1e-6); m=N.maximum_filter1d((k>1/12).astype(float),9,mode='wrap'); m=N.gaussian_filter1d(m,3,mode='wrap')
        if m.max()<.01: break
        Q+=((np.roll(Q,1,0)+np.roll(Q,-1,0))/2-Q)*m[:,None]*.9
    # hairpin: the two legs must be 25 m apart, thus the turn becomes a drop shape
    m_=len(Q); ii=np.abs(np.arange(m_)[:,None]-np.arange(m_)); ii=np.minimum(ii,m_-ii); near=(ii>17)&(ii<70)
    for q_ in range(500 if name=='harbour' else 0):
        dx=Q[:,None]-Q[None]; dd=np.hypot(dx[...,0],dx[...,1])+1e-6; w_=np.where(near&(dd<25),(25-dd)/dd*.035,0); mv=(dx*w_[...,None]).sum(1); 
        if np.abs(mv).max()<.004: break
        Q=Q+np.clip(mv,-.3,.3); mk=N.maximum_filter1d((np.hypot(*mv.T)>.001).astype(float),41,mode='wrap'); mk=N.gaussian_filter1d(mk,6,mode='wrap')[:,None]; Q=Q+((np.roll(Q,2,0)+np.roll(Q,-2,0))/2-Q)*.3*mk
    
    P=np.vstack([Q,Q[:1]]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; n=round(s[-1]/2); t=np.linspace(0,s[-1],n,endpoint=False); Q=np.c_[np.interp(t,s,P[:,0]),np.interp(t,s,P[:,1])]
    # start line of the relation
    sf=[m for m in circ['members'] if m['type']=='node' and m['role'] in('start-finish','finish','start')]; sf=[m for m in sf if m['role']!='start'] or sf
    if sf and 'lat' in sf[0]: q=xy(sf[0]['lon'],sf[0]['lat']); Q=np.roll(Q,-int(np.argmin(np.hypot(*(Q-q).T))),0)
    D=np.hypot(Q[:,None,0]-Q[None,:,0],Q[:,None,1]-Q[None,:,1]); I=np.abs(np.arange(n)[:,None]-np.arange(n)); I=np.minimum(I,n-I); D[I<40]=1e9; o=D.min(1); print(name,'length',round(s[-1]),'gap',round(g,1),'closest other part',round(o.min(),1),'at',int(o.argmin())*2,'dev',round(np.hypot(*(raw[::20,None]-Q[None]).transpose(2,0,1)).min(1).max(),1))
    wid=np.minimum(c['w'],np.maximum(o/2-2.2,3.8)); wid=N.gaussian_filter1d(N.minimum_filter1d(wid,15,mode='wrap'),5,mode='wrap')
    # elevation
    d=np.load(f'data/{name}.dem.npz'); M=d['M']; M=np.where((M<-3)|(M>480),0,M); M=N.median_filter(M,7); M=N.gaussian_filter(M,1.5); z=2**int(d['z'])
    def dem(x,y):
        lo=np.asarray(x)/K+lon0; la=-np.asarray(y)/110574+lat0; px=((lo+180)/360*z-d['x0'])*256; py=((1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*z-d['y0'])*256; return N.map_coordinates(M,[py,px],order=1,mode='nearest')
    e=dem(Q[:,0],Q[:,1]); 
    if name=='marina': e=e*.35+2.5
    e=np.maximum(N.gaussian_filter1d(e,20,mode='wrap'),2.2); 
    for _ in range(60): # largest slope 9 %
        ds=np.diff(np.r_[e,e[:1]])/2; 
        if np.abs(ds).max()<.09: break
        e=N.gaussian_filter1d(e,6,mode='wrap')
    print('  elevation',e.min().round(1),e.max().round(1),'slope',np.abs(np.diff(e)/2).max().round(3))
    # water
    B=c['bb']; x0,z1=xy(B[1],B[0]); x1,z0=xy(B[3],B[2]); R=box(x0,z0,x1,z1)
    ln=lambda g:LineString([xy(p['lon'],p['lat']) for p in g])
    coast=[ln(e_['geometry']) for e_ in E if e_['type']=='way' and e_.get('tags',{}).get('natural')=='coastline' and len(e_['geometry'])>1]
    cells=list(polygonize(unary_union([*[l.intersection(R) for l in coast],R.boundary]))) if coast else []
    sea=[]
    for p in cells: # the sea is to the right of a coastline
        vote=0
        for l in coast:
            q=list(l.coords)
            for a,b in zip(q[:-1:3],q[1::3]):
                mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; dx,dy=b[0]-a[0],b[1]-a[1]; h=math.hypot(dx,dy) or 1; 
                if p.contains(Point(mx-dy/h*.6,my+dx/h*.6)): vote+=1
                if p.contains(Point(mx+dy/h*.6,my-dx/h*.6)): vote-=1
        if vote>0: sea.append(p)
    def rel(e_):
        o_=[ln(m['geometry']) for m in e_['members'] if m['type']=='way' and m['role']!='inner' and len(m.get('geometry',[]))>1]; i_=[ln(m['geometry']) for m in e_['members'] if m['type']=='way' and m['role']=='inner' and len(m.get('geometry',[]))>1]
        a=unary_union(list(polygonize(unary_union(o_)))); 
        if a.is_empty and o_: a=unary_union([x for x in polygonize(unary_union([*[l.intersection(R) for l in o_],R.boundary])) if False] or [Polygon()])
        return a.difference(unary_union(list(polygonize(unary_union(i_))))) if i_ else a
    for e_ in E:
        t=e_.get('tags',{})
        if t.get('natural')=='water' and 'geometry' in e_ and len(e_['geometry'])>3: sea.append(Polygon([xy(p['lon'],p['lat']) for p in e_['geometry']]).buffer(0))
        if t.get('natural')=='water' and e_['type']=='relation': sea.append(rel(e_))
    sea=unary_union(sea).intersection(R) if sea else Polygon()
    cor=LinearRing(Q); road=cor.buffer(c['w']+(4.5 if name=='harbour' else 7)); pc=prepared.prep(road)
    piers=[]
    for e_ in E:
        t=e_.get('tags',{})
        if t.get('man_made') in('pier','breakwater','quay') and 'geometry' in e_ and len(e_['geometry'])>1:
            q=[xy(p['lon'],p['lat']) for p in e_['geometry']]; piers.append(Polygon(q).buffer(0) if q[0]==q[-1] and len(q)>3 else LineString(q).buffer(1.6))
    piers=unary_union(piers).intersection(sea) if piers else Polygon()
    if name=='harbour': # the water comes to the road between the chicane and the next turn: a place for the boats
        r_=np.arange(985,1160); tx=np.roll(Q,-1,0)-np.roll(Q,1,0); tx/=np.hypot(*tx.T)[:,None]; off=lambda d:np.c_[Q[:,0]-tx[:,1]*d,Q[:,1]+tx[:,0]*d][r_]; strip=Polygon(np.vstack([off(-(c['w']+4.2)),off(-46)[::-1]])).buffer(0); sea=unary_union([sea,strip.difference(cor.buffer(c['w']+4.0))])
    sea=sea.difference(road).difference(piers.buffer(.05)) if not sea.is_empty else sea
    sea=unary_union([p for p in (sea.geoms if hasattr(sea,'geoms') else [sea]) if p.area>150]) if not sea.is_empty else sea
    print('  water km2',round(sea.area/1e6,3))
    # raster of the signed distance to the water, 4 m
    X0,X1,Z0,Z1=Q[:,0].min()-c['far'],Q[:,0].max()+c['far'],Q[:,1].min()-c['far'],Q[:,1].max()+c['far']; S=2.0; nx,nz=int((X1-X0)/S),int((Z1-Z0)/S)
    from PIL import Image,ImageDraw
    im=Image.new('L',(nx*2,nz*2),0); dr=ImageDraw.Draw(im); f=lambda r:[((x-X0)/S*2,(y-Z0)/S*2) for x,y in r.coords]
    for p in (sea.geoms if hasattr(sea,'geoms') else [sea]):
        if p.is_empty: continue
        dr.polygon(f(p.exterior),fill=1); [dr.polygon(f(r),fill=0) for r in p.interiors]
    A=np.asarray(im); sd=(N.distance_transform_edt(A)-N.distance_transform_edt(1-A))*S/2; sd=sd[::2,::2][:nz,:nx]
    # quay edges
    quay=[]
    for p in (sea.geoms if hasattr(sea,'geoms') else [sea]):
        if p.is_empty: continue
        for r in [p.exterior,*p.interiors]:
            l=LineString(r.coords).simplify(.25).intersection(box(X0,Z0,X1,Z1).buffer(-3)).difference(R.boundary.buffer(2)); 
            for g_ in (l.geoms if hasattr(l,'geoms') else [l]):
                if g_.length>3 and g_.distance(cor)<330: quay.append([round(v*10) for q in g_.coords for v in q])
    # buildings
    bl=[]; src=[]
    for e_ in E:
        t=e_.get('tags',{}); 
        if not('building' in t or 'building:part' in t): continue
        if t.get('building') in('roof','no') : continue
        if 'geometry' in e_ and len(e_['geometry'])>3: p=Polygon([xy(q['lon'],q['lat']) for q in e_['geometry']]).buffer(0)
        elif e_['type']=='relation': p=rel(e_)
        else: continue
        def num(k):
            try: return float(str(t[k]).split()[0].replace('m',''))
            except: return None
        h=num('height'); lv=num('building:levels'); mh=num('min_height') or (num('building:min_level') or 0)*3.2; src.append((p,h or (lv*3.2+1.2 if lv else None),mh,'building:part' in t and 'building' not in t))
    parts=unary_union([p for p,h,m,q in src if q and h]) if any(q for *_,q in src) else Polygon(); rng=np.random.default_rng(5); cut=0
    for p,h,mh,part in src:
        for g_ in (p.geoms if hasattr(p,'geoms') else [p]):
            if g_.is_empty or g_.geom_type!='Polygon' or g_.area<28: continue
            dist=g_.distance(cor)
            if dist>c['far']-40: continue
            if name=='harbour' and strip.intersection(g_).area>.2*g_.area: continue
            if not part and h and parts.intersects(g_) and parts.intersection(g_).area>.6*g_.area: continue
            if part and not h: continue
            H=h
            if H is None:
                H=(rng.choice([4,5,6,7,8,9,11,13],p=[.08,.14,.2,.2,.14,.1,.08,.06])*3.2+1.2) if g_.area>150 else rng.integers(2,6)*3.2+1
            if pc.intersects(g_):
                r=g_.difference(road); r=max(r.geoms,key=lambda a:a.area) if hasattr(r,'geoms') and len(r.geoms) else r; cut+=1
                if r.is_empty or r.area<60: continue
                g_=r.buffer(-.6).buffer(.6); g_=max(g_.geoms,key=lambda a:a.area) if hasattr(g_,'geoms') and len(g_.geoms) else g_
                if g_.is_empty: continue
            q=Polygon(g_.exterior).simplify(.35 if dist<150 else 1.); 
            if q.is_empty or q.geom_type!='Polygon' or q.area<25: continue
            co=np.array(q.exterior.coords)[:-1]
            if q.exterior.is_ccw: co=co[::-1]
            bl.append([round(H*10),round(mh*10),round(dist),*[int(round(v*10)) for a in co for v in a]])
    # height grid 10 m
    G=10.; gx,gz=int((X1-X0)/G)+1,int((Z1-Z0)/G)+1; X,Z=np.meshgrid(X0+np.arange(gx)*G,Z0+np.arange(gz)*G); H=dem(X,Z)
    if name=='marina': H=H*.35+2.5
    H=np.maximum(N.gaussian_filter(H,1.0),1.6); from scipy.spatial import cKDTree
    dd,ii=cKDTree(Q).query(np.c_[X.ravel(),Z.ravel()]); dd=dd.reshape(H.shape); ii=ii.reshape(H.shape); w=np.clip((dd-14)/34,0,1); w=w*w*(3-2*w); H=e[ii]*(1-w)+H*w
    # tunnel of the harbour circuit: the part below the hotel
    TN=None
    if name=='harbour':
        tun=[e_ for e_ in E if e_['type']=='way' and e_.get('tags',{}).get('tunnel')=='yes' and 'highway' in e_['tags']]; hit=np.zeros(n,bool)
        for e_ in tun: hit|=np.array([LineString([xy(p['lon'],p['lat']) for p in e_['geometry']]).distance(Point(q))<3.5 for q in Q])
        ix=np.where(hit)[0]; lab,k_=N.label(np.r_[hit]); runs=[(int(np.where(lab==i+1)[0][0]),int(np.where(lab==i+1)[0][-1])) for i in range(k_)]; print('  tunnel runs',[(a*2,b*2) for a,b in runs]); 
        r_=max(runs,key=lambda r:r[1]-r[0]) if runs else None; TN=[r_[0]*2,r_[1]*2] if r_ else None
    out[name]=dict(track=[int(round(v*100)) for a,b,h_,w_ in zip(Q[:,0],Q[:,1],e,wid) for v in (a,b,h_,w_)],grid=[round(X0,2),round(Z0,2),gx,gz],hgt=[int(round(v*10)) for v in H.ravel()],sdf=[nx//2,nz//2,base64.b64encode(np.clip(sd[::2,::2][:nz//2,:nx//2]*4+128,0,255).astype('u1').tobytes()).decode()],quay=quay,b=bl,tunnel=TN)
    print('  buildings',len(bl),'cut',cut,'quay',len(quay),'verts',sum(len(b)-3 for b in bl)//2,'json KB',len(json.dumps(out[name],separators=(',',':')))//1024)
    # plan picture
    s_=1.0; im=Image.new('RGB',(int(X1-X0),int(Z1-Z0)),(225,222,214)); dr=ImageDraw.Draw(im); im.paste(Image.fromarray(((sd>0)*255).astype('u1')).resize(im.size).point(lambda v:v and 255),(0,0)) if False else None
    a=np.asarray(im).copy(); sm=np.asarray(Image.fromarray((sd>0).astype('u1')*255).resize(im.size))>0; a[sm]=(120,170,210); im=Image.fromarray(a); dr=ImageDraw.Draw(im)
    for b in bl: q=[(b[i]/10-X0,b[i+1]/10-Z0) for i in range(3,len(b),2)]; v=int(200-min(b[0]/10,120)); dr.polygon(q,fill=(v,v,v))
    q=[(a-X0,b-Z0) for a,b in Q]; dr.line(q+q[:1],fill=(220,30,30),width=6)
    for i in range(0,n,100): dr.text(q[i],str(i*2),fill=(0,0,160)); dr.ellipse((q[i][0]-4,q[i][1]-4,q[i][0]+4,q[i][1]+4),fill=(0,0,160))
    im.save(f'data/{name}.png')
out['marina']['wheel']=[round((103.8631-lon0)*K,1),round(-(1.2893-lat0)*110574,1)]
json.dump(out,open('data/world.json','w'),separators=(',',':'))
