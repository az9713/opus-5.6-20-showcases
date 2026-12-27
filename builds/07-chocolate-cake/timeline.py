"""Chocolate cake - time and shot list. 1 unit = 1 cm. 480 frames at 30 frames per second."""
import numpy as np
FPS,NF,TAU=30,480,2*np.pi
SHOTS={1:(0,90),2:(90,180),3:(180,270),4:(270,360),5:(360,480)}
CUTS=(90,180,270,360)
R,H=10.0,5.6            # cake radius and height
def frames(s): a,b=SHOTS[s]; return np.arange(a,b+2)
def sec(f,shot): return (np.asarray(f,float)-SHOTS[shot][0])/FPS
def smooth(x,a=0.,b=1.): x=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return x*x*x*(x*(x*6-15)+10)
def keys(f,ks):
    """Hermite curve through (frame, value) keys without overshoot, flat ends"""
    f=np.asarray(f,float); x=np.array([k[0] for k in ks],float); y=np.array([np.atleast_1d(k[1]) for k in ks],float)
    d=np.diff(y,axis=0)/np.diff(x)[:,None]; m=np.zeros_like(y)
    if len(x)>2: a,b=d[:-1],d[1:]; m[1:-1]=np.where(a*b>0,2*a*b/np.where(a*b>0,a+b,1),0)
    i=np.clip(np.searchsorted(x,f,side='right')-1,0,len(x)-2); h=(x[i+1]-x[i])[:,None]; u=np.clip((f-x[i])[:,None]/h,0,1)
    r=(2*u**3-3*u**2+1)*y[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*y[i+1]+(u**3-u**2)*h*m[i+1]
    return r[:,0] if r.shape[1]==1 else r
def hand_held(f,seed,amp):
    """small camera movement of a person: sums of sines from 0.4 to 2.3 Hz"""
    r=np.random.RandomState(seed); t=np.asarray(f,float)/FPS; return sum(amp*w*np.sin(TAU*q*t[:,None]+r.rand(3)*TAU) for q,w in((.43,.6),(.91,.3),(1.6,.14),(2.3,.07)))

# ------------------------------------------------------------ shot 2: the spatula (used by the simulation and by the 3D model)
MU=300.; BLADE_L=9.2           # viscosity in poise (30 Pa s, a cold thick glaze), blade length that touches
def blade(f):
    """f = frame of shot 2. Returns the inner end of the edge, the edge direction (to the tip), the motion direction, contact 0..1"""
    u=float(f)/90; x=float(np.interp(u,[-.4,0,1,1.4],[-7.6,-5.6,6.6,8.6])); x+=.35*np.sin(u*4.2); y=3.4-.5*np.sin(u*3.1); a=np.radians(-112+44*u+4*np.sin(u*5)); ax=np.array([np.cos(a),np.sin(a)]); nm=np.array([-ax[1],ax[0]])
    return np.array([x,y]),ax,nm,1.
