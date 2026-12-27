"""Shared geometry tools for the system Python (numpy, scipy, skimage): distance fields -> meshes, noise, hair roots."""
import numpy as np
from scipy.ndimage import map_coordinates
from skimage.measure import marching_cubes
def grid(lo,hi,h):
    ax=[np.arange(a,b+h,h,dtype=np.float32) for a,b in zip(lo,hi)]; return np.stack(np.meshgrid(*ax,indexing='ij'),-1)
def L(v): return np.sqrt((v*v).sum(-1))
def ell(p,c,r,rot=None):
    q=p-np.float32(c)
    if rot is not None: q=q@np.float32(rot)
    r=np.float32(r); k0=L(q/r); return k0*(k0-1)/np.maximum(L(q/(r*r)),1e-6)
def rbox(p,c,b,r):
    q=np.abs(p-np.float32(c))-np.float32(b)+r; return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def cap(p,a,b,ra,rb=None):
    a,b=np.float32(a),np.float32(b); rb=ra if rb is None else rb; d=b-a; h=np.clip(((p-a)@d)/(d@d),0,1); return L(p-a-h[...,None]*d)-(ra+(rb-ra)*h)
def chain(p,P,R,k=0.):
    d=None
    for a,b,ra,rb in zip(P[:-1],P[1:],R[:-1],R[1:]): e=cap(p,a,b,ra,rb); d=e if d is None else(np.minimum(d,e) if k==0 else su(d,e,k))
    return d
def su(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def ss(a,b,k): return -su(-a,b,k)          # a minus b, smooth
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_R={}
def noise(p,s=1.,seed=0,oct=1):
    if seed not in _R: _R[seed]=np.random.RandomState(seed).rand(32,32,32).astype(np.float32)*2-1
    out=0; a=1.
    for o in range(oct):
        q=np.asarray(p)*s*2**o+o*7.3+seed*1.7; out=out+a*map_coordinates(_R[seed],[q[...,i] for i in range(3)],order=1 if q.size>9e6 else 3,mode='grid-wrap',prefilter=False); a*=.5
    return out
def mc(d,lo,h):
    v,f,n,_=marching_cubes(d,0.,spacing=(h,)*3); return (v+np.float32(lo)).astype(np.float32),f.astype(np.int32),n
def smooth_mesh(v,f,it=2,lam=.5):
    from scipy.sparse import coo_matrix
    n=len(v); e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; d=np.asarray(A.sum(1)).ravel()
    for _ in range(it): v=v+lam*(A@v/d[:,None]-v); v=v-lam*1.04*(A@v/d[:,None]-v)*.9
    return v.astype(np.float32)
def vnormals(v,f):
    a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); n=np.zeros_like(v)
    for i in range(3): np.add.at(n,f[:,i],a)
    return n/np.maximum(L(n)[:,None],1e-12)
def scatter(v,f,n,seed=0,w=None):
    """n random surface points -> position, normal"""
    rs=np.random.RandomState(seed); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); a=L(c)
    if w is not None: a=a*w[f].mean(1)
    i=rs.choice(len(f),n,p=a/a.sum()); r=rs.rand(n,2); r=np.where(r.sum(1)[:,None]>1,1-r,r); N=vnormals(v,f)
    p=v[f[i,0]]+r[:,:1]*(v[f[i,1]]-v[f[i,0]])+r[:,1:]*(v[f[i,2]]-v[f[i,0]]); m=N[f[i,0]]*(1-r.sum(1))[:,None]+N[f[i,1]]*r[:,:1]+N[f[i,2]]*r[:,1:]; return p,m/L(m)[:,None]
def hairs(p,n,length,lean,seed=0,pts=5,curl=.25,var=.35,jit=.25):
    """hair curves: grow along n, lean towards the vector field `lean`; returns (N,pts,3)"""
    rs=np.random.RandomState(seed+99); N=len(p); ln=np.asarray(length)*(1+var*(rs.rand(N)*2-1)); d=n+lean+jit*rs.randn(N,3); d/=L(d)[:,None]; g=np.asarray(lean)-0*n; g=g+jit*rs.randn(N,3)
    t=np.linspace(0,1,pts)[None,:,None]; return (p[:,None]-n[:,None]*.01*ln[:,None,None]+ln[:,None,None]*(d[:,None]*t+curl*g[:,None]*t*t)).astype(np.float32)
def ico(n):
    """icosphere: vertices on the unit sphere, triangles"""
    g=(1+5**.5)/2; v=np.array([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)],float); v/=L(v)[:,None]
    f=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    for _ in range(n):
        e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.reshape(-1)+len(v); m=v[u].sum(1); v=np.concatenate([v,m/L(m)[:,None]]); k=len(f); a,b,c=i[:k],i[k:2*k],i[2*k:]
        f=np.concatenate([np.stack(t,1) for t in((f[:,0],a,c),(f[:,1],b,a),(f[:,2],c,b),(a,b,c))])
    return v,f
