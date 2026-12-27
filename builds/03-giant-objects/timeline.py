"""Frame numbers, times and object paths of the film. Used by the CPU steps (system Python) and by Blender. 1 unit = 1 metre."""
import numpy as np
FPS=30; NF=900; TAU=2*np.pi
SHOTS={k+1:(k*150,k*150+150) for k in range(6)}
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def lt(f,n): return (np.asarray(f,float)-SHOTS[n][0])/FPS          # seconds from the start of the shot
def hermite(t,ks):
    """smooth path through (time, value...) keys"""
    ks=np.asarray(ks,float); t=np.asarray(t,float); K=ks[:,0]; V=ks[:,1:]; m=np.gradient(V,K,axis=0); i=np.clip(np.searchsorted(K,t,'right')-1,0,len(K)-2); h=(K[i+1]-K[i]); u=np.clip((t-K[i])/h,0,1); h=h[...,None]; u=u[...,None]
    return (2*u**3-3*u**2+1)*V[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*V[i+1]+(u**3-u**2)*h*m[i+1]
# ---- shot 4: centre of the vacuum mouth, heading (turn around Z), roll
def nozzle(f): 
    p=hermite(lt(f,4),[(-.5,390,-640,398,-.10),(1.2,350,-420,388,-.05),(3.,285,-100,374,.03),(5.5,150,400,376,.12)]); return p[...,:3],p[...,3]
# ---- shot 1: iron (sole centre) and boat
def iron(f): t=lt(f,1); return np.stack([-34+9.*t,2*np.sin(t*.5),.35*np.sin(t*1.1)],-1)
def boat(f): t=lt(f,1); return np.stack([33+3.2*t,-79-1.2*t],-1)
# ---- shot 2: snow sheet. Local axes: a = to the right, b = up the valley (away from the camera), centre CX,CY
S2H=-19.; S2C=(230.,-480.); S2W,S2L=1500.,1350.
def s2w(a,b): h=np.radians(S2H); return S2C[0]+a*np.cos(h)+b*np.sin(h),S2C[1]-a*np.sin(h)+b*np.cos(h)
def s2l(x,y): h=np.radians(S2H); X,Y=x-S2C[0],y-S2C[1]; return X*np.cos(h)-Y*np.sin(h),X*np.sin(h)+Y*np.cos(h)
def peg(f):
    """jaws of the peg: a, b, height above the start point; the pull starts before the shot"""
    return hermite(lt(f,2),[(-3.2,-150,-655,6),(-2.4,-150,-640,60),(-1.2,-120,-470,150),(0,-85,-300,205),(1.5,-30,-90,240),(3.2,60,170,262),(5.2,190,450,300)])
# ---- shot 6: burner ring on the horizon, match. Times in seconds of the shot
S6C=(700.,6300.); S6H=212.5; S6D=36000.; S6R=5000.; LIT=1.25     # camera ground point, heading of the sun, distance, ring radius, contact time
def ring_on(ang,f):
    """0..1: flame at the angle (radians from the contact point) is lit; the fire runs both ways around the ring"""
    d=np.abs((np.asarray(ang)+np.pi)%TAU-np.pi); return ss(0,.16,lt(f,6)-LIT-.95*d/np.pi)
def dawn(f): return ss(1.9,4.7,lt(f,6))
