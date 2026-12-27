"""Shot 2, CPU step: winter valley (Elk Mountains, Colorado), cloth simulation of the snow sheet, trees, powder. -> cache/s2*.np*, cache/vol/pow2_*.npz"""
import numpy as np, numba as nb, land, sys, timeline as T, puff
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
AX,AY=T.s2w(300.,-1800.); CAB=(-70.,-350.)                      # fan apex, cabin (a,b)
N1,N2,H=226,251,6.                                               # sheet points along b, along a, spacing
@nb.njit(parallel=True,cache=True)
def solve(X,P,idx,L,w,start,stiff):
    """distance constraints, one colour after the other (no two constraints of a colour share a point)"""
    for c in range(len(start)-1):
        for q in nb.prange(start[c],start[c+1]):
            i=idx[q,0]; j=idx[q,1]; wi=w[i]; wj=w[j]; s=wi+wj
            if s==0: continue
            dx=P[i,0]-P[j,0]; dy=P[i,1]-P[j,1]; dz=P[i,2]-P[j,2]; l=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-9; k=stiff[c]
            if l<L[q]: k*=.35 if c<4 else 1.                     # snow cloth can be squeezed more easily than stretched
            g=k*(l-L[q])/l/s; P[i,0]-=wi*g*dx; P[i,1]-=wi*g*dy; P[i,2]-=wi*g*dz; P[j,0]+=wj*g*dx; P[j,1]+=wj*g*dy; P[j,2]+=wj*g*dz
@nb.njit(parallel=True,cache=True)
def collide(X,P,G,x0,y0,c,off,mu,w):
    for i in nb.prange(len(P)):
        if w[i]==0: continue
        u=min(max((P[i,1]-y0)/c,0.),G.shape[0]-1.001); v=min(max((P[i,0]-x0)/c,0.),G.shape[1]-1.001); a=int(u); b=int(v); p=u-a; q=v-b; h=(G[a,b]*(1-q)+G[a,b+1]*q)*(1-p)+(G[a+1,b]*(1-q)+G[a+1,b+1]*q)*p+off
        if P[i,2]<h:
            d=h-P[i,2]; P[i,2]=h; tx=P[i,0]-X[i,0]; ty=P[i,1]-X[i,1]; t=np.sqrt(tx*tx+ty*ty)+1e-9; k=min(1.,mu*d/t); P[i,0]-=tx*k; P[i,1]-=ty*k
def cons():
    I=np.arange(N1*N2).reshape(N1,N2); C=[]; st=[]
    def add(A,B,k):
        C.append(np.c_[A.ravel(),B.ravel()]); st.append(k)
    for o in(0,1): add(I[o:-1:2],I[o+1::2],.95)
    for o in(0,1): add(I[:,o:-1:2],I[:,o+1::2],.95)
    for o in(0,1): add(I[o:-1:2,:-1],I[o+1::2,1:],.30)
    for o in(0,1): add(I[o:-1:2,1:],I[o+1::2,:-1],.30)
    for o in(0,1,2,3): add(I[o:-2:4],I[o+2::4][:len(I[o:-2:4])],.22)
    for o in(0,1,2,3): A=I[:,o:-2:4]; add(A,I[:,o+2::4][:,:A.shape[1]],.22)
    return np.concatenate(C),np.r_[0,np.cumsum([len(c) for c in C])],np.array(st)
def cabin_h(a,b): 
    da,db=np.abs(a-CAB[0]),np.abs(b-CAB[1]); return np.where((da<21)&(db<16),13+13*(1-db/16),0.)
def prep():
    L=land.Land('winter',5.,3600.,-500.,300.,drops=350000,amp=.8,smooth=1.6); g=lambda R,x,y:L.ras(R,x,y)
    X,Y=land.fan(AX,AY,T.S2H,38,180,46000,1200,1650,((500,2900,2.4),)); x,y=X.ravel(),Y.ravel(); z=L.h(X,Y,(AX,AY)).ravel(); a,b=T.s2l(x,y)
    wob=lambda a,b:26*land.fbm(a,b,190.,4,.55,3); foot=lambda a,b:T.ss(22,-22,np.maximum(np.abs(a)-S_A,np.abs(b)-S_B)+wob(a,b)); S_A,S_B=T.S2W/2,T.S2L/2; su=foot(a,b)
    # stream through the green valley
    sb=np.linspace(-1000,1100,500); H2=gaussian_filter(L.H,4); sa=np.empty_like(sb); p=60.
    for i,q in enumerate(sb): c=np.arange(p-14,p+15,2.); xx,yy=T.s2w(c,0*c+q); p=c[np.argmin(g(H2,xx,yy)+.02*(c-60)**2*.02)]; sa[i]=p
    sa=gaussian_filter(sa,8)+26*np.sin(sb/95.)+10*np.sin(sb/41.); S=np.c_[sa,sb]; ds=np.minimum(cKDTree(S).query(np.c_[a,b],distance_upper_bound=60)[0],60)
    pa=CAB[0]+30+45*np.sin((sb-CAB[1])/170.)+.10*(sb-CAB[1]); dp=np.minimum(cKDTree(np.c_[pa,sb]).query(np.c_[a,b],distance_upper_bound=60)[0],60)
    z2=z+4.5*(1-su)-2.*np.exp(-(ds/7)**4)*su; np.savez('cache/s2.npz',V=np.c_[x,y,z2],shape=X.shape,sum=su,stream=ds,path=dp,slope=g(L.slope,x,y),flow=g(np.log1p(L.flow),x,y))
    # trees: on the winter slopes, on the sheet (snow), below the sheet (summer)
    rs=np.random.RandomState(6); n=260000; r=200+rs.rand(n)**.75*8500; t=np.radians(T.S2H+(rs.rand(n)*2-1)*36); tx,ty=AX+r*np.sin(t),AY+r*np.cos(t); ta,tb=T.s2l(tx,ty); tz=L.h(tx,ty,(AX,AY)); f=foot(ta,tb); sl=g(L.slope,tx,ty); cl=land.fbm(tx,ty,330.,4,.6,8); dens=np.clip(.35+cl*1.5+(sl-.18)*1.3,0,1)*T.ss(3420,3250,tz+60*cl)*T.ss(1.1,.8,sl); k=(rs.rand(n)<dens)&(f<.02); k&=~((np.abs(ta)<S_A+30)&(np.abs(tb)<S_B+30)); W=np.c_[tx,ty,tz+3.5][k]; cell=8.; key=np.floor(W[:,0]/cell)*1e5+np.floor(W[:,1]/cell); _,i=np.unique(key,return_index=True); W=W[i]
    n=30000; ta=(rs.rand(n)*2-1)*(S_A-25); tb=(rs.rand(n)*2-1)*(S_B-25); cl=land.fbm(ta,tb,260.,3,.6,18); de=np.clip((cl-.02)*2.6,0,1)+.02+.6*T.ss(430,700,np.abs(ta)); dst=cKDTree(S).query(np.c_[ta,tb])[0]; k=(rs.rand(n)<de*.55)&(dst>14)&(np.hypot(ta-CAB[0],tb-CAB[1])>60)&(np.abs(ta-np.interp(tb,sb,pa))>9); ta,tb=ta[k],tb[k]; key=np.floor(ta/9)*1e5+np.floor(tb/9); _,i=np.unique(key,return_index=True); ta,tb=ta[i],tb[i]; tx,ty=T.s2w(ta,tb); tz=L.h(tx,ty,(AX,AY))
    cx,cy=T.s2w(*CAB); np.savez('cache/s2_t.npz',W=W,U=np.c_[tx,ty,tz],ab=np.c_[ta,tb],cab=(cx,cy,float(L.h(np.array([cx]),np.array([cy]),(AX,AY))[0]))); print('trees',len(W),len(ta))
    gc=5.; xs=np.arange(-1700,1400,gc); ys=np.arange(-1700,1200,gc); GX,GY=np.meshgrid(xs,ys); G=L.h(GX,GY,(AX,AY)); ga,gb=T.s2l(GX,GY); G=gaussian_filter(G,1.)+cabin_h(ga,gb); np.savez('cache/s2_g.npz',G=G,x0=xs[0],y0=ys[0],c=gc)
def sim():
    q=np.load('cache/s2_g.npz'); G,x0,y0,c=q['G'].astype('f8'),float(q['x0']),float(q['y0']),float(q['c']); B,A=np.meshgrid(-T.S2L/2+np.arange(N1)*H,-T.S2W/2+np.arange(N2)*H,indexing='ij'); xx,yy=T.s2w(A,B); smp=lambda x,y:map_coordinates(G,[(y-y0)/c,(x-x0)/c],order=1,mode='nearest'); X=np.stack([xx,yy,smp(xx,yy)+4.],-1).reshape(-1,3); idx,start,stiff=cons(); L=np.linalg.norm(X[idx[:,0]]-X[idx[:,1]],axis=1)
    w=np.ones(len(X)); p0=T.peg(60); a0=-150.; gi=(np.abs(A-a0)<17)&(B<-T.S2L/2+17); pin=np.where(gi.ravel())[0]; w[pin]=0; off=X[pin]-X[pin].mean(0); g0=X[pin].mean(0); V=np.zeros_like(X); out=[]; sub=22; dt=1/30./sub; rs=np.random.RandomState(1)
    # the far edge and the two sides stay in place at first: heavier points there
    for f in range(56,302):
        for k in range(sub):
            ff=f+(k+1)/sub; pg=T.peg(ff); u=T.ss(-3.2,-2.,T.lt(ff,2)); hx,hy=T.s2w(pg[0],pg[1]); tgt=np.array([hx,hy,g0[2]+pg[2]]); o=off*np.array([.42,.42,1.])*u+off*(1-u)
            V[:,2]-=30.*dt; V*=1-.55*dt; P=X+V*dt; P[pin]=tgt+o
            for it in range(2): solve(X,P,idx,L,w,start,stiff)
            collide(X,P,G,x0,y0,c,4.,.42,w); V=(P-X)/dt; sp=np.linalg.norm(V,axis=1); m=sp>330; V[m]*=(330/sp[m])[:,None]; X=P
        if f>=149: out.append(X.astype('f4').copy())
        if f%30==0: print('sim',f,'z',X[:,2].min().round(),X[:,2].max().round(),'stretch',np.percentile(np.linalg.norm(X[idx[:,0]]-X[idx[:,1]],axis=1)/L,[1,50,99]).round(2),flush=True)
    np.save('cache/s2_cloth.npy',np.array(out)); np.savez('cache/s2_c.npz',A=A,B=B,g0=g0)
def cover():
    """for each summer tree: first frame without the sheet above it"""
    C=np.load('cache/s2_cloth.npy',mmap_mode='r'); U=np.load('cache/s2_t.npz')['U']; n=len(U); free=np.full(n,999.); cov=np.zeros(n,bool)
    for f in range(len(C)-1,-1,-1):
        d,_=cKDTree(C[f][:,:2]).query(U[:,:2],distance_upper_bound=9.); c=np.isfinite(d); new=c&~cov; cov|=c; free[new]=f+149+1
        free[~cov]=f+149-30
    free[free>=300]=999; np.save('cache/s2_free.npy',free); print('trees free during the shot',((free>150)&(free<300)).sum(),'never',(free>=999).sum())
_E=None
def emit():
    C=np.load('cache/s2_cloth.npy',mmap_mode='r'); q=np.load('cache/s2_g.npz'); G,x0,y0,c=q['G'],float(q['x0']),float(q['y0']),float(q['c']); rs=np.random.RandomState(4); I=np.arange(N1*N2).reshape(N1,N2); ed=np.r_[I[0],I[:,0],I[:,-1],I[1],I[-1]]; B,P,V,R=[],[],[],[]
    for k in range(len(C)-1):
        X=C[k]; v=(C[k+1]-X)*30; e=ed; h=X[e,2]-map_coordinates(G,[(X[e,1]-y0)/c,(X[e,0]-x0)/c],order=1); sp=np.linalg.norm(v[e],axis=1); m=(rs.rand(len(e))<np.clip(sp/90.,0,1)*.16)&(h<70); j=e[m]                       # contact line = edge of the sheet close to the ground
        a2=rs.randint(0,len(X),260); h2=X[a2,2]-map_coordinates(G,[(X[a2,1]-y0)/c,(X[a2,0]-x0)/c],order=1); s2=np.linalg.norm(v[a2],axis=1); a2=a2[(s2>50)&(h2<14)&(rs.rand(len(a2))<.2)]; j=np.r_[j,a2]
        if len(j): B.append(k+149+rs.rand(len(j))); P.append(X[j]+[0,0,1.]); V.append(v[j]*.22+rs.randn(len(j),3)*[7,7,4]+[0,0,5]); R.append(rs.uniform(7,15,len(j)))
    o=[np.concatenate(z) for z in(B,P,V,R)]; print('puffs',len(o[0])); np.savez('cache/s2_em.npz',b=o[0],p=o[1],v=o[2],r=o[3])
def powder(f):
    q=np.load('cache/s2_em.npz'); n=len(q['b']); rs=np.random.RandomState(3); E=puff.Emit(q['b'],q['p'],q['v'],q['r'],15.,rs.uniform(.9,2.6,n),drag=1.3,rise=.5,wind=(5,-2,0),seed=5,turb=4.); p,r,a,s=E.at(f); lo,nn=puff.grid_for(p,r,4.4,330); puff.save('pow2',f,puff.splat(p,r,a,s,*nn,*lo,4.4,1.05,2.6),lo,4.4,2.5)
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0]=='pre': prep(); sim(); cover(); emit(); a=a[1:] if a else [','.join(map(str,range(*T.SHOTS[2])))]
    elif a[0]=='sim': sim(); cover(); emit(); a=a[1:]
    for f in(a[0].split(',') if a else []): powder(int(f))
