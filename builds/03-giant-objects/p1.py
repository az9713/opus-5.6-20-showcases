"""Shot 1, CPU step: foam history of the sea tiles, distance map of the iron, steam and spray. -> cache/s1*.npz, cache/vol/steam1_*.npz"""
import numpy as np, sys, timeline as T, puff
from sea import Sea,TI,flat
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
def plan(L,W,N=400):
    t=np.linspace(0,T.TAU,N,endpoint=False); x=np.cos(t); s=np.sin(t); u=(1-x)/2; w=np.clip(u,1e-6,1)**.62*1.04*(1-np.clip((u-.80)/.2,0,1)**2.6*.999)**.5; return np.c_[L*x,W*np.sign(s)*w]
def prep():
    from PIL import Image,ImageDraw
    c=.5; x0,y0=-120.,-90.; n=(480,360); im=Image.new('L',n); ImageDraw.Draw(im).polygon([tuple((q-[x0,y0])/c) for q in plan(76.4,31.8)],fill=1); M=np.asarray(im).T; SD=(edt(M==0)-edt(M>0))*c; np.savez('cache/s1_sd.npz',R=SD.astype('f4'),c=c,x0=x0,y0=y0)
    S=Sea(); F=[np.zeros((t[1],)*2,'f4') for t in TI]; th=[np.percentile(S.tile(i,0.,True),q) for i,q in enumerate((4.5,2.5,2.))]; sd=[S.tile(i,0.,True).std() for i in range(3)]; out=[]; print('Jacobian: limits',np.round(th,2),'spread',np.round(sd,2))
    for f in range(-70,152):                                      # foam: born where the surface folds, dies slowly
        for i in range(3):
            J=S.tile(i,f/30.,True); b=np.clip((th[i]-J)/sd[i]*2.4+.25,0,1)*(J<th[i]); F[i]=np.maximum(F[i]*np.exp(-1/30./(2.2,1.5,.5)[i]),b); F[i]=F[i]+.06*(gaussian_filter(F[i],1,mode='wrap')-F[i])
        if f>=0: out.append(np.stack([np.clip(q*255,0,255).astype('u1') for q in F]))
    np.save('cache/s1_foam.npy',np.array(out)); print('foam cover',[float((q>60).mean()) for q in out[0]])
def boat():
    """the boat floats on the plane that fits the sea below its hull"""
    S=Sea(); u=np.array([(a,b) for a in(-9,-4,1,6,10) for b in(-2.5,2.5)],float); P=[];N=[]
    for i in range(152):
        p=T.boat(i); g=S.at(p[0]+u[:,0],p[1]+u[:,1],i/30.); c=np.linalg.lstsq(np.c_[u,np.ones(len(u))],g[2],rcond=None)[0]; P.append((p[0]+g[0].mean(),p[1]+g[1].mean(),c[2]+.1)); N.append((-c[0]*.75,-c[1]*.75,1))
    k=np.hanning(13)/np.hanning(13).sum(); sm=lambda M:np.stack([np.convolve(np.pad(c,6,'edge'),k,'valid') for c in np.array(M).T],1); np.savez('cache/s1_boat.npz',P=sm(P),n=sm(N))
def emit():
    rs=np.random.RandomState(2); P=plan(76.0,31.4); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; B=[];Q=[];V=[];R=[];K=[]
    for f in range(-120,152):
        p=T.iron(f); m=rs.poisson(15); q=rs.randint(0,len(P),m); x,y=P[q].T; heel=x<-42; keep=heel|(rs.rand(m)<np.where(x<30,.42,.75)); q=q[keep]; m=len(q); x,y=P[q].T; heel=x<-42; bow=x>38
        nrm=np.c_[np.where(heel,-1.,.15),np.sign(y)*np.where(heel,.35,1.)]; sp=np.where(heel,rs.uniform(5,17,m),rs.uniform(3,9,m)); B.append(f+rs.rand(m)); Q.append(np.c_[P[q]+p[:2],np.full(m,1.2)]); V.append(np.c_[nrm*sp[:,None]+rs.randn(m,2)*2,np.where(heel,rs.uniform(1.5,8,m),rs.uniform(1,4.5,m))]+np.c_[np.where(heel,1.5,6.),np.zeros((m,2))]); R.append(np.where(heel,rs.uniform(3,6.5,m),rs.uniform(1.4,3.2,m))); K.append(np.where(heel,1.,.55))
    return [np.concatenate(z) for z in(B,Q,V,R,K)]
_E=None
def steam(f):
    global _E
    if _E is None: _E=emit()
    B,Q,V,R,K=_E; n=len(B); rs=np.random.RandomState(8); E=puff.Emit(B,Q,V,R,R*1.35,rs.uniform(1.6,4.6,n)*(.6+.4*K),drag=1.1,rise=1.7,wind=(-3.2,-1.2,0),seed=4,turb=1.6); p,r,a,s=E.at(f); p[:,2]=np.maximum(p[:,2],r*.25); lo,nn=puff.grid_for(p,r,1.0,330); lo[2]=max(lo[2],-2.); puff.save('steam1',f,puff.splat(p,r,a,s,*nn,*lo,1.0,1.6,2.8),lo,1.0,3.)
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0]=='pre': prep(); boat(); a=a[1:] if a else [','.join(map(str,range(*T.SHOTS[1])))]
    for f in(a[0].split(',') if a else []): steam(int(f))
