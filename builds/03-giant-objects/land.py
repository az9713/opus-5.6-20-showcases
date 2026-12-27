"""Terrain library (system Python, numba): elevation tiles -> metric height function with fine relief, erosion, fan-shaped camera grid, masks."""
import numpy as np, numba as nb, os
from scipy.ndimage import map_coordinates,gaussian_filter,zoom
@nb.njit(cache=True)
def _h(i,j,s):
    n=(i*374761393+j*668265263+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return (n^(n>>16))&0xffffffff
@nb.njit(cache=True)
def _gn(x,y,s):
    i=int(np.floor(x)); j=int(np.floor(y)); u=x-i; v=y-j; a=u*u*u*(u*(u*6-15)+10); b=v*v*v*(v*(v*6-15)+10); r=0.
    for di in(0,1):
        for dj in(0,1):
            t=_h(i+di,j+dj,s)*(6.283185307/4294967296.); r+=(np.cos(t)*(u-di)+np.sin(t)*(v-dj))*(a if di else 1-a)*(b if dj else 1-b)
    return r*1.5
@nb.njit(parallel=True,cache=True)
def fbm(x,y,L,oct,gain=.5,seed=0,ridge=False):
    """noise with first wavelength L (same unit as x). result about -1..1 (ridge: 0..1)"""
    o=np.empty(x.size,np.float32); X=x.ravel(); Y=y.ravel()
    for k in nb.prange(X.size):
        f=1./L; a=1.; s=0.; n=0.; w=1.
        for q in range(oct):
            v=_gn(X[k]*f+q*17.3,Y[k]*f-q*9.1,seed+q)
            if ridge: v=1-abs(v)*1.6; v=max(v,0.); v=v*v*w; w=min(max(v*1.6,0.),1.)
            s+=v*a; n+=a; a*=gain; f*=2.03
        o[k]=s/n
    return o
@nb.njit(parallel=True,cache=True)
def worley(x,y,L,seed=0,jit=.9):
    """F1, F2, cell id (0..1); distances in units of L"""
    n=x.size; A=np.empty(n,np.float32); B=np.empty(n,np.float32); C=np.empty(n,np.float32); X=x.ravel()/L; Y=y.ravel()/L
    for k in nb.prange(n):
        i=int(np.floor(X[k])); j=int(np.floor(Y[k])); d1=9.; d2=9.; c=0.
        for a in range(-1,2):
            for b in range(-1,2):
                h=_h(i+a,j+b,seed); g=_h(i+a,j+b,seed+77); px=i+a+.5+jit*(h/4294967296.-.5); py=j+b+.5+jit*(g/4294967296.-.5); d=np.sqrt((px-X[k])**2+(py-Y[k])**2)
                if d<d1: d2=d1; d1=d; c=_h(i+a,j+b,seed+5)/4294967296.
                elif d<d2: d2=d
        A[k]=d1; B[k]=d2; C[k]=c
    return A,B,C
@nb.njit(cache=True)
def erode(H,cell,n,seed=1,cap=3.,er=.35,dep=.25,steps=48):
    """droplet erosion on a height raster (after H. T. Beyer 2015, rewritten). Returns sediment/flow map"""
    np.random.seed(seed); R,C=H.shape; F=np.zeros((R,C),np.float32)
    for q in range(n):
        x=np.random.random()*(C-3)+1; y=np.random.random()*(R-3)+1; dx=dy=0.; v=1.; w=1.; s=0.
        for k in range(steps):
            i=int(y); j=int(x); u=x-j; t=y-i; a=H[i,j]; b=H[i,j+1]; c=H[i+1,j]; d=H[i+1,j+1]; h=(a*(1-u)+b*u)*(1-t)+(c*(1-u)+d*u)*t
            gx=((b-a)*(1-t)+(d-c)*t)/cell; gy=((c-a)*(1-u)+(d-b)*u)/cell; dx=dx*.25-gx*.75; dy=dy*.25-gy*.75; l=np.sqrt(dx*dx+dy*dy)
            if l<1e-5: break
            dx/=l; dy/=l; x+=dx; y+=dy
            if x<1 or y<1 or x>C-3 or y>R-3: break
            i2=int(y); j2=int(x); u2=x-j2; t2=y-i2; h2=(H[i2,j2]*(1-u2)+H[i2,j2+1]*u2)*(1-t2)+(H[i2+1,j2]*(1-u2)+H[i2+1,j2+1]*u2)*t2; dh=h2-h; F[i,j]+=w
            cp=max(-dh/cell,.02)*v*w*cap
            if dh>0 or s>cp: m=min(dh,s) if dh>0 else (s-cp)*dep; s-=m
            else: m=-min((cp-s)*er,-dh); s-=m
            H[i,j]+=m*(1-u)*(1-t); H[i,j+1]+=m*u*(1-t); H[i+1,j]+=m*(1-u)*t; H[i+1,j+1]+=m*u*t
            v=np.sqrt(max(v*v-dh*2/cell,.05)); v=min(v,4.); w*=.985
    return F
class Land:
    """h(x,y) in metres, x = east, y = north of the area centre. cell = size of the refined raster cell, half = half size of that raster (m), (cx,cy) = its centre"""
    def __init__(s,area,cell=3.,half=3000.,cx=0.,cy=0.,drops=600000,amp=1.,smooth=1.2,fix=None,seed=3):
        for l in('near','far'):
            d=np.load(f'dl/dem-{area}/{l}.npz'); setattr(s,l,(d['M'].astype('f4'),float(d['mpp']),float(d['ox']),float(d['oy'])))
        s.cell,s.half,s.cx,s.cy=cell,half,cx,cy; n=int(2*half/cell); s.n=n; a=(np.arange(n)+.5)*cell-half; X,Y=np.meshgrid(a+cx,a+cy); s.X,s.Y=X,Y
        H=s.base(X.ravel(),Y.ravel()).reshape(n,n); H=gaussian_filter(H,smooth); gy,gx=np.gradient(H,cell); sl=np.hypot(gx,gy); k=np.clip(sl*1.6,.04,1.2)
        if fix: H=fix(X,Y,H)
        H=H+amp*k*(5*fbm(X,Y,90.,5,.5,seed).reshape(n,n)+7*(fbm(X,Y,160.,5,.5,seed+9,True).reshape(n,n)-.5)); H=H.astype('f4')
        s.flow=erode(H,cell,drops,seed) if drops else np.zeros_like(H); s.H=H; gy,gx=np.gradient(gaussian_filter(H,1.),cell); s.slope=np.hypot(gx,gy); s.curv=gaussian_filter(H,6.)-H; s.aspect=(gx,gy)
    def samp(s,L,x,y,order=1):
        M,m,ox,oy=L; return map_coordinates(M,[(oy-y)/m-.5,(x-ox)/m-.5],order=order,mode='nearest')
    def base(s,x,y):
        M,m,ox,oy=s.near; w=np.minimum.reduce([x-ox,ox+M.shape[1]*m-x,oy-y,y-(oy-M.shape[0]*m)]); w=np.clip(w/600.,0,1); a=s.samp(s.near,x,y,3 if x.size<4e7 else 1); b=s.samp(s.far,x,y,1); return a*w+b*(1-w)
    def ras(s,R,x,y,fill=0.): return map_coordinates(R,[(y-s.cy+s.half)/s.cell-.5,(x-s.cx+s.half)/s.cell-.5],order=1,mode='nearest')
    def w(s,x,y): return np.clip((s.half-np.maximum(np.abs(x-s.cx),np.abs(y-s.cy)))/(s.half*.15),0,1)
    def h(s,x,y,curve=None,micro=1.):
        """curve = (x0,y0): lower the ground by the curvature of the Earth seen from there (standard refraction)"""
        x=np.asarray(x,float); y=np.asarray(y,float); sh=x.shape; x=x.ravel(); y=y.ravel(); w=s.w(x,y); b=s.base(x,y); r=b.copy(); k=w>0; r[k]=b[k]*(1-w[k])+s.ras(s.H,x[k],y[k])*w[k]
        if curve is not None: r=r-((x-curve[0])**2+(y-curve[1])**2)/(2*6371000*1.16)
        return r.reshape(sh)
from land_np import fan,faces
