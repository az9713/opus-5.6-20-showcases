"""Grid functions without numba, for Blender. land.py imports them."""
import numpy as np
def fan(ax,ay,head,half,r0,r1,na,nr,dens=()):
    """grid points on circles around (ax,ay). head, half in degrees (0 = north). dens = ((ra,rb,factor),...): more rows between ra and rb"""
    q=np.linspace(np.log(r0),np.log(r1),6000); w=np.ones_like(q)
    for a,b,f in dens: w+=(f-1)*np.exp(-np.maximum(np.maximum(np.log(a)-q,q-np.log(b)),0)**2/.03)
    c=np.cumsum(w); c=(c-c[0])/(c[-1]-c[0]); r=np.exp(np.interp(np.linspace(0,1,nr),c,q)); t=np.radians(head+np.linspace(-half,half,na)); R,A=np.meshgrid(r,t,indexing='ij'); return ax+R*np.sin(A),ay+R*np.cos(A)
def faces(nu,nv,flip=True):
    i=np.arange(nu*nv,dtype=np.int32).reshape(nu,nv); f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); return f[:,::-1] if flip else f
