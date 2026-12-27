"""Life from the eyes of an ant - shot list, curves, shake. 1 unit = 1 mm. 30 frames per second, 1,650 frames = 55 s."""
import numpy as np
FPS,NF=30,1650; TAU=2*np.pi
SHOTS={'1':(0,150),'2':(150,270),'3a':(270,420),'3b':(420,540),'4a':(540,690),'4b':(690,810),'5a':(810,960),'5b':(960,1080),'6a':(1080,1200),'6b':(1200,1380),'7a':(1380,1530),'7b':(1530,1650)}
IMPACT=885                              # frame in which the shoe hits the pavement; second step below
IMPACT2=985                             # the phone hits the pavement
def sm(x,a=0.,b=1.): x=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return x*x*x*(x*(x*6-15)+10)
def keys(f,ks):
    """Hermite curve through (frame, value) keys with flat ends and limited slopes (no overshoot)."""
    f=np.asarray(f,float); x=np.array([k[0] for k in ks],float); y=np.array([np.atleast_1d(k[1]) for k in ks],float); d=np.diff(y,axis=0)/np.diff(x)[:,None]; m=np.zeros_like(y)
    if len(x)>2: a,b=d[:-1],d[1:]; m[1:-1]=np.where(a*b>0,2*a*b/np.where(a*b>0,a+b,1),0)
    i=np.clip(np.searchsorted(x,f,side='right')-1,0,len(x)-2); h=(x[i+1]-x[i])[:,None]; u=np.clip((f-x[i])[:,None]/h,0,1)
    r=(2*u**3-3*u**2+1)*y[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*y[i+1]+(u**3-u**2)*h*m[i+1]; return r[:,0] if r.shape[1]==1 else r
def wob(f,seed,amp=1.,rate=1.):
    """smooth pseudo-random signal of time, 3 channels"""
    r=np.random.RandomState(seed); f=np.asarray(f,float)/30*rate; return amp*np.stack([sum(np.sin(TAU*(r.uniform(.25,.5)*(1.7**k))*f+r.rand()*TAU)/1.7**k for k in range(4)) for _ in range(3)],-1)/2
def shake(f):
    """ground shake after the shoe and the phone (mm)"""
    f=np.asarray(f,float); out=np.zeros((len(f),3)); r=np.random.RandomState(8)
    for f0,a in((IMPACT,1.),(IMPACT2,.28)):
        t=np.maximum(f-f0,0)/30; e=np.where(f>=f0,np.exp(-t*4.2),0)[:,None]*a
        out+=e*np.stack([np.sin(TAU*q*t+(0 if j==2 else 1.3*j))*g for j,(q,g) in enumerate(((7.1,.5),(8.3,.5),(9.7,1.1)))],-1)
    return out
