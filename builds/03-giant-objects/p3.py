"""Shot 3, CPU step: canyon (Marble Canyon, Arizona), seam axis, foot pose, dust, falling rocks. -> cache/s3.npz, cache/vol/dust3_*.npz"""
import numpy as np, land, sys, timeline as T, canyon as K, puff
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter
from scipy.spatial import cKDTree
from multiprocessing import Pool
AX,AY,HEAD=-360.,-3000.,-2.
def prep():
    L=land.Land('canyon',4.,3300.,-300.,0.,drops=450000,amp=1.,smooth=1.); H2=gaussian_filter(L.H,2.); g=lambda R,x,y:L.ras(R,x,y)
    ry=np.arange(-3250,3250,10.); rx=np.empty_like(ry); k0=len(ry)//2; px=-300.; j=np.arange(-600,300,5.); px=j[np.argmin(g(H2,j,0*j))]
    for rng,p in((range(k0,len(ry)),px),(range(k0-1,-1,-1),px)):
        for i in rng: c=np.arange(p-45,p+46,5.); p=c[np.argmin(g(H2,c,0*c+ry[i])+.0015*(c-p)**2)]; rx[i]=p
    P=np.c_[g1(rx,9),ry]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; S=np.arange(0,l[-1],5.); P=np.c_[np.interp(S,l,P[:,0]),np.interp(S,l,P[:,1])]; P=g1(P,14,axis=0)
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); N=np.c_[t[:,1],-t[:,0]]; C=dict(S=S,P=P,N=N)
    off=np.arange(20,420,4.); W={}
    for sg in(1,-1):
        h=np.array([g(H2,P[:,0]+N[:,0]*sg*o,P[:,1]+N[:,1]*sg*o) for o in off]); rim=np.percentile(h[-40:],40,axis=0); a=(h>rim-14); W[sg]=g1(np.minimum(off[a.argmax(0)],190.),12)
    print('axis',S[-1],'half width',[(round(v.min()),round(v.mean()),round(v.max())) for v in W.values()],'river z',g(H2,*P[::200].T).round())
    X,Y=land.fan(AX,AY,HEAD,37,250,52000,1150,1650,((800,3600,2.6),)); Z=L.h(X,Y,(AX,AY)); x,y,z=X.ravel(),Y.ravel(),Z.ravel()
    tr=cKDTree(P); D,i=tr.query(np.c_[x,y],distance_upper_bound=1500); ok=np.isfinite(D); i=np.where(ok,np.minimum(i,len(P)-1),0); v=np.c_[x,y]-P[i]; d=(v*N[i]).sum(1); s=S[i]+(v*t[i]).sum(1); w=np.where(d>0,W[1][i],W[-1][i]); d=np.where(ok,d,9e3)
    r0=g1(np.minimum.accumulate(g(H2,*P.T)[::1]),20); riv=np.where(ok&(np.abs(d)<w),z-r0[i],99.)
    # road with a bridge over the canyon
    bs=3400.; bi=int(bs/5); bp=P[bi]; bn=N[bi]; road=np.array([bp-bn*3600+np.array([-300,-900]),bp-bn*2000+np.array([0,-260]),bp-bn*900+np.array([40,60]),bp-bn*330,bp-bn*(W[-1][bi]+6),bp+bn*(W[1][bi]+6),bp+bn*330,bp+bn*1000+np.array([60,-160]),bp+bn*2300+np.array([200,-120]),bp+bn*4200+np.array([700,500])]); q=np.linspace(0,1,len(road)); R=T.hermite(np.linspace(0,1,4000),np.c_[q,road]); r2=np.array([[-3400,-2300],[-2300,-1650],[-1700,-1500],[-1250,-900],[-1050,-300],[bp[0]-900*bn[0],bp[1]-900*bn[1]+60]]); R2=T.hermite(np.linspace(0,1,2500),np.c_[np.linspace(0,1,6),r2])
    dr=np.minimum(cKDTree(R).query(np.c_[x,y],distance_upper_bound=60)[0],60); dr2=np.minimum(cKDTree(R2).query(np.c_[x,y],distance_upper_bound=60)[0],60)
    sl=L.ras(L.slope,x,y); fl=L.ras(np.log1p(L.flow),x,y); zb=L.h(bp[:1]-bn[0]*(W[-1][bi]+20),bp[1:]-bn[1]*(W[-1][bi]+20))
    dyn=ok&(np.abs(d)<1450)&(s>150)&(s<K.feed(450)+340); np.savez('cache/s3.npz',V=np.c_[x,y,z],shape=X.shape,s=s,d=d,w=w,dyn=dyn,S=S,P=P,N=N,Wp=W[1],Wm=W[-1],river=riv,road=np.minimum(dr,dr2+3),slope=sl,flow=fl,strat=L.h(X,Y,None).ravel(),bridge=np.r_[bp,bn,W[-1][bi],W[1][bi],zb])
    # deformed height for contact tests: coarse raster in (s,d)
    ss_=np.arange(200,2600,8.); dd=np.arange(-420,421,8.); A,B=np.meshgrid(ss_,dd,indexing='ij'); px=np.interp(A,S,P[:,0])+np.interp(A,S,N[:,0])*B; py=np.interp(A,S,P[:,1])+np.interp(A,S,N[:,1])*B; np.savez('cache/s3_g.npz',A=A,B=B,X=px,Y=py,Z=L.h(px,py,(AX,AY)),W=np.where(B>0,np.interp(A,S,W[1]),np.interp(A,S,W[-1])))
def ground(f,G,C):
    x,y,z=K.warp(G['X'].ravel(),G['Y'].ravel(),G['Z'].ravel(),G['A'].ravel(),G['B'].ravel(),G['W'].ravel(),C,K.feed(f)); return np.c_[x,y,z]
SOLE=np.array([(a,b) for b in np.arange(-190,231,14.) for a in np.r_[np.arange(-96,-18,12.),np.arange(24,100,12.)]])*K.FS   # sole points: across, along
def pose():
    """foot frame for each video frame: position, tangent, and the contact solution (z so that the sole rests on the highest 4 % of the ground below it)"""
    D=np.load('cache/s3.npz'); C={k:D[k] for k in 'SPN'}; G=np.load('cache/s3_g.npz'); G={k:G[k] for k in G.files}; out=[]
    fs=np.arange(270,452)
    for f in fs:
        sn=K.feed(f); p=np.array([np.interp(sn,C['S'],C['P'][:,k]) for k in(0,1)]); n=np.array([np.interp(sn+60,C['S'],C['N'][:,k]) for k in(0,1)]); n/=np.linalg.norm(n); t=np.array([-n[1],n[0]]); g=ground(f,G,C); q=cKDTree(g[:,:2]); X=p+SOLE[:,:1]*n+SOLE[:,1:]*t; h=g[q.query(X)[1],2]; out.append((*p,np.percentile(h,95),*n))
    o=np.array(out); o[:,2]=g1(o[:,2],2.5); np.savez('cache/s3_pose.npz',f=fs,o=o); print('foot z',o[::30,2].round(1)); return fs,o
def emitters():
    D=np.load('cache/s3.npz'); C={k:D[k] for k in 'SPN'}; G=np.load('cache/s3_g.npz'); G={k:G[k] for k in G.files}; q=np.load('cache/s3_pose.npz'); fs,o=q['f'],q['o']; rs=np.random.RandomState(7); B,P0,V0,R0,rb,rp,rv,rr=[],[],[],[],[],[],[],[]
    for a,f in enumerate(fs[:-1]):
        sp=K.feed(f+1)-K.feed(f); g=ground(f,G,C); g2=ground(f+1,G,C); mv=np.linalg.norm(g2-g,axis=1); u=np.abs(G['B'].ravel()); w=G['W'].ravel(); p,z,n=o[a,:2],o[a,2],o[a,3:]; t=np.array([-n[1],n[0]])
        # 1. contact line of the sole: edge points where the sole is less than 9 m above the ground
        ed=np.concatenate([np.c_[sg*np.full(60,x),np.linspace(-195,225,60)] for sg in(-1,1) for x in(100,)]+[np.c_[np.linspace(-100,100,24),np.full(24,-195)]]); X=p+ed[:,:1]*n+ed[:,1:]*t; h=g[cKDTree(g[:,:2]).query(X)[1],2]; k=np.where((z-h<24)&(rs.rand(len(X))<(.16+sp*.12)*np.clip(1.6*np.sin(np.arange(len(X))*.9+f*.23)+.3,0,1)))[0]
        if len(k): outd=np.sign(ed[k,:1])*n*rs.uniform(12,42,(len(k),1))-t*sp*5+rs.randn(len(k),2)*17; B.append(f+rs.rand(len(k))); P0.append(np.c_[X[k],h[k]+3]); V0.append(np.c_[outd,rs.uniform(2,30,len(k))]); R0.append(rs.uniform(3.5,12,len(k)))
        # 2. rims that move: dust goes up from the closing gap, rocks fall into it
        k=np.where((np.abs(u-w)<14)&(mv>.35)&(np.abs((g[:,:2]-p)@t-40)<240)&(rs.rand(len(u))<.012+mv*.022))[0]
        if len(k): sg=-np.sign(G['B'].ravel()[k])[:,None]; B.append(f+rs.rand(len(k))); P0.append(g[k]-[0,0,4]); V0.append(np.c_[sg*n*rs.uniform(2,16,(len(k),1))+rs.randn(len(k),2)*7,rs.uniform(0,16,len(k))]); R0.append(rs.uniform(5,10,len(k)))
        k=np.where((np.abs(u-w)<16)&(mv>.3)&(rs.rand(len(u))<.05))[0]
        for j in k:
            m=rs.randint(3,9); sg=-np.sign(G['B'].ravel()[j]); rb.append(f+rs.rand(m)); rp.append(g[j]+rs.randn(m,3)*[6,6,2]); rv.append(np.c_[sg*n*rs.uniform(3,17,(m,1))+rs.randn(m,2)*3,rs.uniform(-2,9,m)]); rr.append(np.exp(rs.randn(m)*.55)*2.1)
    np.savez('cache/s3_em.npz',b=np.concatenate(B),p=np.concatenate(P0),v=np.concatenate(V0),r=np.concatenate(R0),rb=np.concatenate(rb),rp=np.concatenate(rp),rv=np.concatenate(rv),rr=np.concatenate(rr)); print('puffs',sum(map(len,B)),'rocks',sum(map(len,rb)))
def dust(f):
    q=np.load('cache/s3_em.npz'); n=len(q['b']); rs=np.random.RandomState(3); E=puff.Emit(q['b'],q['p'],q['v'],q['r'],10.,rs.uniform(1.6,4.2,n),drag=.9,rise=5.,wind=(9,3,0),seed=1,turb=5.); p,r,a,s=E.at(f); lo,nn=puff.grid_for(p,r,3.4,250); puff.save('dust3',f,puff.splat(p,r,a,s,*nn,*lo,3.4,1.5,2.8),lo,3.4,2.5)
if __name__=='__main__':
    a=sys.argv[1:]
    if not a: prep(); pose(); emitters(); a=[','.join(map(str,range(*T.SHOTS[3])))]
    if a[0]=='pre': prep(); pose(); emitters(); a=a[1:]
    for f in(a[0].split(',') if a else []): dust(int(f))
