"""Shot 5, 12-16 s: the piping bag makes white peaks; waffle cone, dark chocolate balls with rose petals."""
from kit import *
import a_cake as C, a_glaze as G, a_room as Rm, a_hand as Hd, a_props as Pr
from s2 import drips
F0=T.SHOTS[5][0]; ZS=T.H+.22
A0,B0=np.array([-5.5,-4.6]),np.array([-1.0,-6.6])
tipz=lambda f:T.keys(f,[(0,1.0),(40,1.85),(47,1.95),(60,4.0),(68,5.2),(80,4.6),(92,.85),(120,1.8)])
def tipxy(f): k=T.keys(f,[(0,0),(56,0.02),(84,1.),(120,1.)])[:,None]; return A0*(1-k)+B0*k
grow=lambda f,a,b,g0:g0+(1-g0)*ss(np.asarray(f,float),a,b)**.8
def blobA(f):
    x=f-F0; Rb=1.78*grow(x,-8,44,.35)**.42; tz=float(tipz([x])[0]); H1=3.9
    if x<47: V=Pr.meringue(Rb,tz+.10,.56,body=1.95*Rb/1.78,seed=1)
    else:
        p=float(T.smooth(x,47,60)); rt=.56*(1-p)**1.6+.045; top=min(tz+.08,H1) if x<60 else H1-.16*float(ss(x,60,72)); V=Pr.meringue(Rb,top,rt,1.95-.35*p,1,lean=(.05*p,.0),curl=.35*float(ss(x,60,70)),q=1+.95*p)
    return V+[A0[0],A0[1],ZS-.06],{}
def blobB(f):
    x=f-F0; g=grow(x,91,128,.02) if x>91 else .02; Rb=1.7*g**.42; tz=float(tipz([x])[0]); on=x>91
    V=Pr.meringue(Rb if on else .02,(tz+.10) if on else .03,min(.56,Rb*.7) if on else .01,1.95*Rb/1.7,5); return V+[B0[0],B0[1],ZS-.06 if on else 2.],{}
def build():
    f=T.frames(5); FR0[0]=F0; x=f-F0; u=(x/120.)[:,None]; Rm.world(); C.build((-120,20),.05,500,60)
    nuts=G.make_nuts(420,(-3.14,3.14),(-9,2.6),41,(.12,.25),(-.6,.9)); P,_=G.surface(nuts['phi'],nuts['s'])
    ok=np.ones(len(P),bool)
    pk=[((-3.1,-1.9),1.75,4.0,2,(.03,.05)),((-2.4,-4.4),1.65,3.75,3,(-.06,0)),((1.2,-2.9),1.6,3.3,4,(0,0))]
    for c in[A0,B0]+[np.array(p[0]) for p in pk]: ok&=np.hypot(P[:,0]-c[0],P[:,1]-c[1])>1.9
    nuts={k:v[ok] for k,v in nuts.items()}
    G.Glaze((-130,30),.04,drips(9,40),lambda a,t:2.6+.5*np.sin(a*.8),nuts,film=.22,top_pitch=.07,k=.9,t_of=lambda f:0.,seed=30,static=True)
    F=Pr.ring_faces(Pr.NZ,Pr.NA); m=Pr.m_mer(); Surf('A',F,blobA,m); Surf('B',F,blobB,m)
    for (c,Rb,top,sd,ln) in pk: fast_mesh('peak',Pr.meringue(Rb,top,.05,1.6,sd,ln,.3)+[c[0],c[1],ZS-.06],F,None,m)
    c=coll('bagc',False); sq=lambda ff:float(ss(ff-F0,-5,8)*(1-ss(ff-F0,44,52))+ss(ff-F0,90,98))
    c=coll('bagc'); emp=bpy.data.objects.new('bagroot',None); put(emp,c); n0=set(bpy.data.objects); Pr.bag(sq,c)
    h=Hd.hand(c,.18); h.rotation_euler=(math.pi/2+.10,.0,2.1); h.location=(-1.5,.95,2.7)
    for o in c.objects:
        if o is not emp: o.parent=emp
    xy=tipxy(x); z=tipz(x)+ZS; sway=T.hand_held(f,12,.035); L=np.c_[xy,z]+sway; e=np.c_[.02*np.sin(x*.05),-.09+.03*np.sin(x*.043),np.zeros(len(x))]; from mathutils import Euler; bake_xf(emp,L,np.array([list(Euler(a).to_quaternion()) for a in e]),F0)
    cn=Pr.cone(); a=Vector((-3.6,2.6,ZS+3.7)); b=Vector((8.0,-.6,ZS+1.6)); cn.location=a; cn.rotation_mode='QUATERNION'; cn.rotation_quaternion=(b-a).to_track_quat('Z','Y')@Quaternion((0,0,1),2.2)
    for i,(p,r) in enumerate((((4.3,-11.6,ZS+1.1),1.95),((7.7,-10.4,ZS+1.3),2.0))): o=Pr.ball(r,i); o.location=p; 
    for ob in [o for o in bpy.data.objects if o.name.startswith('p0') or o.name.startswith('p1')]: ob.location+=Vector((4.3,-11.6,ZS+1.1) if ob.name.startswith('p0') else (7.7,-10.4,ZS+1.3))
    st=Pr.stick(L=7.); st.location=(.9,-11.2,ZS+.25); st.rotation_euler=(.05,-.05,.16)
    Hd.person(44,-12,-2.,arm=False); Rm.rack(); Rm.tray(); Rm.table(); Rm.window((-50,30,44),size=(56,52),power=52000); Rm.backdrop(95,.8,'A9B0A6'); area('fill',(36,-50,32),(0,0,8),(46,34),7000,(1,.99,.95)); Rm.card('dark1',(20,-50,4),(0,-6,8),(30,22))
    tg=np.array([[-.9,-4.6,ZS+2.5]])+u*np.array([[.5,0,.05]]); d=np.array([-.05,-1.,.15]); d/=np.linalg.norm(d); P=tg+d*(72-3.5*u)+T.hand_held(f,9,.11); Tg=tg+T.hand_held(f,10,.035)
    k=T.keys(x,[(0,0),(62,0),(90,1),(120,1)])[:,None]; fc=np.c_[A0*(1-k)+(B0)*k,np.full(len(x),ZS+1.6)]-np.array([0,1.1,0]); camera(P,Tg,100,fc,1.786)
