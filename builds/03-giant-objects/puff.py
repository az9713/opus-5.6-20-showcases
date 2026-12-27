"""Smoke, steam, dust and fog as density grids (numba, system Python). Each frame is a closed form of time: no state between frames. Files: cache/vol/<name>_<frame>.npz (uint8)"""
import numpy as np, numba as nb, os
from land import _h
@nb.njit(cache=True)
def gn3(x,y,z,s):
    i=int(np.floor(x)); j=int(np.floor(y)); k=int(np.floor(z)); u=x-i; v=y-j; w=z-k; a=u*u*(3-2*u); b=v*v*(3-2*v); c=w*w*(3-2*w); r=0.
    for di in(0,1):
        for dj in(0,1):
            for dk in(0,1):
                h=_h(i+di,j+dj,s+(k+dk)*131); p=u-di; q=v-dj; t=w-dk; m=h&7; g=(p if m&1 else -p)+(q if m&2 else -q)+(t if m&4 else -t); r+=g*(a if di else 1-a)*(b if dj else 1-b)*(c if dk else 1-c)
    return r
@nb.njit(cache=True)
def f3(x,y,z,oct,s,g=.55):
    r=0.; a=1.; n=0.
    for q in range(oct): r+=a*gn3(x,y,z,s+q); n+=a; a*=g; x*=2.07; y*=2.07; z*=2.07
    return r/n
@nb.njit(parallel=True,cache=True)
def splat(P,R,A,S,nx,ny,nz,ox,oy,oz,vx,rough,freq):
    """each puff = ball of radius R with an edge that is broken by noise fixed to the puff. A = density, S = seed"""
    D=np.zeros((nx,ny,nz),np.float32); n=len(R)
    for i in nb.prange(nx):
        X=ox+i*vx
        for q in range(n):
            r=R[q]; dx=X-P[q,0]
            if abs(dx)>r: continue
            j0=max(int((P[q,1]-r-oy)/vx),0); j1=min(int((P[q,1]+r-oy)/vx)+1,ny-1); k0=max(int((P[q,2]-r-oz)/vx),0); k1=min(int((P[q,2]+r-oz)/vx)+1,nz-1); sh=S[q]*37.7
            for j in range(j0,j1+1):
                dy=oy+j*vx-P[q,1]
                for k in range(k0,k1+1):
                    dz=oz+k*vx-P[q,2]; d=np.sqrt(dx*dx+dy*dy+dz*dz)/r
                    if d<1.:
                        e=1.-d+rough*f3(dx/r*freq+sh,dy/r*freq-sh,dz/r*freq+sh*.7,3,11)-.12
                        if e>0: D[i,j,k]+=A[q]*min(e*2.2,1.)*min((1-d)*4,1.)
    return D
def save(name,f,D,org,vx,mx=4.):
    """D = density in units where 1 = normal; values above mx are cut"""
    os.makedirs('cache/vol',exist_ok=True); p=f'cache/vol/{name}_{f:04d}.npz'; q=np.clip(D/mx*255,0,255).astype('u1')
    k=np.argwhere(q>1)
    if len(k)==0: np.savez_compressed(p,D=np.zeros((2,2,2),'u1'),org=org,vx=vx,mx=mx); return
    a,b=np.maximum(k.min(0)-1,0),k.max(0)+2; np.savez_compressed(p,D=q[a[0]:b[0],a[1]:b[1],a[2]:b[2]],org=np.asarray(org)+a*np.asarray(vx),vx=vx,mx=mx)
class Emit:
    """puffs born at frame b (float) at contact points: position(age) = p0 + v0*(1-exp(-k age))/k + buoyancy + wind; radius grows"""
    def __init__(s,b,p0,v0,r0,grow,life,drag=1.2,rise=2.,wind=(0,0,0),seed=0,dens=1.,turb=0.):
        rs=np.random.RandomState(seed); s.b,s.p0,s.v0=b,p0,v0; n=len(b); s.r0=np.broadcast_to(r0,(n,)); s.grow=np.broadcast_to(grow,(n,)); s.life=np.broadcast_to(life,(n,)); s.k,s.rise,s.wind=drag,rise,np.asarray(wind,float); s.seed=rs.rand(n); s.ph=rs.rand(n,3)*6.28; s.dens=dens; s.turb=turb
    def at(s,f):
        a=(f-s.b)/30.; k=(a>0)&(a<s.life); a=a[k]; q=(1-np.exp(-s.k*a))/s.k; p=s.p0[k]+s.v0[k]*q[:,None]+s.wind*(a-q)[:,None]; p[:,2]+=s.rise*(a-q)
        p=p+s.turb*np.sin(a[:,None]*np.array([.9,1.1,.7])+s.ph[k])*np.minimum(a,1.)[:,None]; r=s.r0[k]+s.grow[k]*a**.75; u=a/s.life[k]; return p,r,s.dens*np.minimum(a*6,1)*(1-u)**1.5*(s.r0[k]/r)**.8,s.seed[k]
def grid_for(P,R,vx,cap=260):
    lo=(P-R[:,None]).min(0); hi=(P+R[:,None]).max(0); n=np.minimum(((hi-lo)/vx).astype(int)+2,cap); return lo,n
