"""One marble - time, events, motion. Pure numpy: used by the shots, the domino bake and the sound.
1 unit = 2.45 cm (marble diameter 4.9 cm). g = 400 units/s2 = 9.8 m/s2."""
import numpy as np
FPS, NF, G = 30, 1260, 400.0
SHOTS = {1:(0,120),2:(120,270),3:(270,480),4:(480,630),5:(630,750),6:(750,900),7:(900,1020),9:(1020,1110),8:(1110,1260)}   # 9 = second part of step 7
TAU = 2*np.pi

def smooth(x, a=0., b=1.):
    x = np.clip((np.asarray(x,float)-a)/(b-a),0,1); return x*x*x*(x*(x*6-15)+10)
def keys(f, ks):
    """Hermite curve through (frame, value) keys with flat ends and limited slopes (no overshoot)."""
    f = np.asarray(f,float); x = np.array([k[0] for k in ks],float)
    y = np.array([np.atleast_1d(k[1]) for k in ks],float)
    d = np.diff(y,axis=0)/np.diff(x)[:,None]; m = np.zeros_like(y)
    if len(x)>2:
        a,b = d[:-1],d[1:]; m[1:-1] = np.where(a*b>0, 2*a*b/np.where(a*b>0,a+b,1), 0)
    i = np.clip(np.searchsorted(x,f,side='right')-1,0,len(x)-2)
    h = (x[i+1]-x[i])[:,None]; u = np.clip((f-x[i])[:,None]/h,0,1)
    r = (2*u**3-3*u**2+1)*y[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*y[i+1]+(u**3-u**2)*h*m[i+1]
    return r[:,0] if r.shape[1]==1 else r
def spline(P, n=4000):
    """Catmull-Rom through P, resampled to equal arc length. Returns points and lengths."""
    P = np.asarray(P,float); Q = np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    t = np.linspace(0,len(P)-1-1e-9,n); i = t.astype(int); u=(t-i)[:,None]
    a,b,c,d = Q[i],Q[i+1],Q[i+2],Q[i+3]
    X = .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
    L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]
    s = np.linspace(0,L[-1],n); return np.stack([np.interp(s,L,X[:,k]) for k in range(3)],1), s
def qmul(a,b):
    w,x,y,z=a; W,X,Y,Z=b
    return np.array([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W])
def aa(ax,an):
    ax=np.asarray(ax,float); ax=ax/max(np.linalg.norm(ax),1e-9); return np.r_[np.cos(an/2),np.sin(an/2)*ax]
Q0 = qmul(aa((0,0,1),.5),aa((1,0,0),1.02))   # attitude of the marble in frame 0 and in the last frame
def roll(P, q0=Q0, up=(0,0,1), r=1.0):
    """Rolling without slip along P (one row for each frame)."""
    q=[np.array(q0,float)]
    for a,b in zip(P[:-1],P[1:]):
        d=b-a; n=np.linalg.norm(d); ax=np.cross(up,d)
        q.append(qmul(aa(ax,n/r),q[-1]) if n>1e-9 else q[-1])
    q=np.array(q)
    for i in range(1,len(q)):
        if q[i]@q[i-1]<0: q[i]*=-1
    return q

# ---- shot 1: the marble rests, then rolls across the title ------------------------------------
S1_P,S1_S = spline([(0,3.0,1),(-1.6,3.25,1),(-3.9,3.1,1),(-6.0,2.35,1),(-6.7,1.25,1),(-5.4,.5,1),(-3.2,.38,1),(0,.40,1),(3.2,.42,1),(6.2,.38,1),(8.6,.2,1),(11.5,-.3,1)])
_i=int(np.argmin(S1_P[:,0])); S1_A,S1_B=S1_S[_i],np.interp(6.4,S1_P[_i:,0],S1_S[_i:])
def s1_path(f):
    s=keys(f,[(0,0),(6,0),(43,S1_A),(106,S1_B),(121,S1_S[-1])]); return np.stack([np.interp(s,S1_S,S1_P[:,k]) for k in range(3)],1)

# ---- shot 2: rail, speed from energy conservation ---------------------------------------------
_x=np.linspace(-42,48,61)
RAIL,RAIL_S = spline(np.stack([_x,3.0*np.sin(_x*.19),4.2-.011*(_x+27)+.13*np.cos(_x*.42)],1),6000)
def _rail_time():
    v=np.sqrt(np.maximum(9.2**2+(10/7)*G*.62*(4.2+.13-RAIL[:,2])*.55,9)); return np.r_[0,np.cumsum(np.diff(RAIL_S)/v[1:])],v
RAIL_T,RAIL_V=_rail_time(); RAIL_0=np.interp(-26.5,RAIL[:,0],RAIL_T)     # the shot starts here
def s2_path(t):   # t = seconds since the start of shot 2
    s=np.interp(np.asarray(t,float)+RAIL_0,RAIL_T,RAIL_S); return np.stack([np.interp(s,RAIL_S,RAIL[:,k]) for k in range(3)],1)

# ---- shot 3: the domino wave. Leaning-train model: energy conservation between hits,
#      angular momentum at each hit. The result is the steady fall profile and the wave speed. ----
DH,DW,DD,DS = 2.0,.92,.30,.95      # height, width, thickness, pitch
def domino_wave():
    I=(DH**2+DD**2)/3; lean=lambda th: th+np.arcsin(np.clip((DS*np.cos(th)-DD)/DH,-1,1))
    thc=np.arcsin((DS-DD)/DH); grid=np.linspace(0,thc,60); M=26
    chain=[grid]
    for _ in range(M): chain.append(lean(chain[-1]))
    C=np.array(chain); D=np.gradient(C,grid,axis=1); J=(D**2).sum(0)
    U=(G*(DH/2*np.cos(C)+DD/2*np.sin(C))).sum(0)
    w0=3.
    for _ in range(80):
        E=.5*I*J*w0**2+(U[0]-U); w=np.sqrt(np.maximum(2*E/(I*J),1e-6)); w0n=w[-1]*J[-1]/(1+J[-1])*.985
        if abs(w0n-w0)<1e-6: break
        w0=w0n
    t=np.r_[0,np.cumsum(np.diff(grid)*2/(w[1:]+w[:-1]))]; T=t[-1]
    tt=np.concatenate([t+k*T for k in range(M)]); th=np.concatenate([C[k] for k in range(M)])
    return tt,th,DS/T
DT,DTH,WAVE=domino_wave()
def fall(tau): return np.interp(tau,DT,DTH,left=0.)
R_IN,R_OUT,NRING=11.2,36.0,26
HIT=9.5                            # s: the marble strikes the first domino
RINGS=np.linspace(R_IN,R_OUT,NRING)
A0=np.radians(-62)                  # azimuth of the start spoke
def dominoes():
    """x,y,yaw,time of hit,ring index(-1 spoke in,-2 spoke out),radius,phi"""
    out=[]
    pad=1.25                       # half width of the sector with the two spokes
    for k,r in enumerate(RINGS):
        t0=HIT+(R_OUT-r)/WAVE; a=np.arange(pad/r*1.75,TAU-pad/r*1.75,DS/r)
        out+= [(r*np.cos(A0+p),r*np.sin(A0+p),A0+p,t0+r*p/WAVE,k,r,A0+p) for p in a]
    for kind,off,t0 in((-1,1.0,HIT),(-2,-1.0,HIT+TAU*R_OUT/WAVE)):
        for r in np.arange(R_OUT+.2,R_IN-1.9,-DS):
            c,s=np.cos(A0),np.sin(A0)
            out.append((r*c-off*s,r*s+off*c,A0+np.pi/2,t0+(R_OUT-r)/WAVE,kind,r,A0+off/r))
    return np.array(out)
LAST=HIT+TAU*R_OUT/WAVE+(R_OUT-R_IN+1.5)/WAVE     # s: the last domino touches the prism lever
R_GUT=38.0
def s3_path(t):
    """Marble in the gold gutter beside the wave front, then down the spoke to the cup."""
    t=np.asarray(t,float); om=WAVE/R_OUT; a=A0+om*(t-HIT)-.012
    end=A0+TAU-.075; ta=HIT+(end-A0+.012)/om
    P=np.stack([R_GUT*np.cos(a),R_GUT*np.sin(a),np.full_like(a,1.0)],1)
    u=smooth(t,ta,ta+.95)[:,None]; q0=np.array([R_GUT*np.cos(end),R_GUT*np.sin(end),1.]); 
    d=np.array([np.cos(A0),np.sin(A0)]); n=np.array([-d[1],d[0]])
    q1=np.r_[d*CUP_R-n*.0,1.62]
    side=np.r_[d*30-n*3.1,4.6]
    B=(1-u)**2*q0+2*u*(1-u)*side+u*u*q1
    return np.where((t>ta)[:,None],B,P)
CUP_R=6.4                         # the gold cup between lamp and prism

# ---- shot 4 ---------------------------------------------------------------------------------
BEAM=16.75; NM=48
def mirror_time(i): return BEAM+.55+.045*i      # s: ray i arrives
# ---- shot 5: free fall with air drag -------------------------------------------------------------
def s5_z(t):  # t from the start of the shot
    vt=30.; return -(vt**2/90.)*np.log(np.cosh(90.*np.asarray(t,float)/vt))
RINGZ=np.arange(-8,-110,-8.)
# ---- shot 6 ---------------------------------------------------------------------------------
SPLASH=25.4; WL=2.1; SPH=7.0
def s6_z(t):
    t=np.asarray(t,float); d=t-SPLASH; zf=WL+1-34*d-.5*60*d*d
    v0,vt,k=30.,1.05,6.5; dd=np.maximum(d,0); zs=WL+1-(vt*dd+(v0-vt)/k*(1-np.exp(-k*dd)))
    return np.maximum(np.where(d<0,zf,zs),-3.4)
# ---- shot 7 ---------------------------------------------------------------------------------
NP=15; P_T=8/(6+.35*np.arange(NP))        # periods: ball i makes 6+0.35i swings in 8 s = pendulum wave
P_L=G*(P_T/TAU)**2                         # true thread lengths for g = 400 (17.9 to 5.4 units)
P_A=3.3                                    # the same sideways travel for each ball
RELEASE=30.0; FREE=34.0
def pend(t):
    """swing angle, balls start together at the end of the swing"""
    t=np.asarray(t,float)[...,None]; return P_A/P_L*np.cos(TAU*(t-RELEASE)/P_T)
# ---- net of beads: masses on a stretched net, hit by the marble (explicit integration) ----------
NX,NY,NS=61,39,.52; PUMP=42.
def net_sim():
    """returns z[frame,NY,NX], marble z[frame], contact times. Frames 1020..1111"""
    z=np.zeros((NY,NX)); v=z*0; c2=13.5**2/NS**2; sub=40; dt=1/FPS/sub; X,Y=np.meshgrid((np.arange(NX)-NX//2)*NS,(np.arange(NY)-NY//2)*NS); R=np.hypot(X,Y)
    M=26.; mz,mv=1.12+7.4,-6.; cap=np.where(R<1.05,np.sqrt(np.maximum(1.12**2-R**2,0)),0); Z=[];Mz=[];hit=[];touch=False; g=60.
    for f in range(92):
        Z.append(z.copy()); Mz.append(mz)
        for k in range(sub):
            pen=np.where(R<1.05,z-(mz-cap),0); pen=np.maximum(pen,0); F=5200*pen
            lap=np.zeros_like(z); lap[1:-1,1:-1]=z[:-2,1:-1]+z[2:,1:-1]+z[1:-1,:-2]+z[1:-1,2:]-4*z[1:-1,1:-1]
            tt=(f+k/sub)/30-.62; F=(F if tt<0 else 14*np.exp(-(R/1.2)**2))+PUMP*np.exp(-((R-6.)/1.6)**2)*np.sin(TAU*tt/.62)*min(max(tt,0)*3,1)   # the net is pumped after the hit (artistic)
            v+=dt*(c2*lap-.5*v-F); v[0]=v[-1]=0; v[:,0]=v[:,-1]=0; z+=dt*v
            if tt>0: mv=0.; mz=z[NY//2,NX//2]+1.12              # from here the marble rides on the net
            else: mv+=dt*(F.sum()/M-g); mz+=dt*mv
            on=pen.max()>0
            if on and not touch and(not hit or f/30+34-hit[-1]>.2): hit.append(34+(f+k/sub)/30)
            touch=on
    return np.array(Z),np.array(Mz),hit
if __name__=='__main__':
    D=dominoes(); print('dominoes',len(D),'wave',round(WAVE,2),'u/s =',round(WAVE*.0245,2),'m/s last',round(LAST,2))
    Z,M,h=net_sim(); print('net',Z.min(),Z.max(),'hits',np.round(h,2),'marble',M[::8].round(1))
