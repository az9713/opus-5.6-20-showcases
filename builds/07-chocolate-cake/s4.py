"""Shot 4, 9-12 s: wide shot on the black wire rack, glaze puddles on the tray below, a person out of focus behind."""
from kit import *
import a_cake as C, a_glaze as G, a_room as Rm, a_hand as Hd
from s2 import drips
F0=T.SHOTS[4][0]; ZT=-3.0
rs=np.random.RandomState(8)
PH=np.r_[-1.25,-.98,-.72,-.47,-.28,-.05,.16,.40,.66,.93,1.2]; RP=11.0+rs.uniform(-.1,2.2,11); PX=np.c_[np.sin(PH)*RP,-np.cos(PH)*RP]; PR=rs.uniform(1.7,3.1,11); PT=rs.uniform(.2,2.7,11)   # puddle centres, sizes, time of the next drop
def puddle(f):
    """height field of the glaze on the tray"""
    t=(f-F0)/30; X,Y=GX,GY; d=np.full(X.shape,-9.)
    for (x,y),r,td in zip(PX,PR,PT):
        g=r*(.86+.055*t+.05*ss(t,td,td+.35)); q=np.hypot(X-x,(Y-y+.3)*1.15); d=smax(d,(g-q)*.9,1.1)
    d=d+.16*perlin(np.stack([X*.7,Y*.7,X*0],-1),7)+.06*perlin(np.stack([X*2,Y*2,X*0],-1),8); h=.26*np.sqrt(np.clip(1-(1-np.clip(d/.55,0,1))**2,0,1))
    for (x,y),td in zip(PX,PT):
        e=t-td-.02; q=np.hypot(X-x,Y-y)
        if 0<e<1.6: h=h+(.10*np.cos(9*(q-1.6*e))*np.exp(-((q-1.6*e)/.35)**2)+.10*np.exp(-(q/.3)**2-e*6))*np.exp(-e*2.6)*ss(d,0,.3)*ss(e,0,.06)
    return np.stack([X,Y,ZT+np.where(d>0,h,np.maximum(d*2,-.2))],-1).reshape(-1,3),{'thin':np.clip(h/.25,0,1).ravel().astype(np.float32)}
GX,GY=np.meshgrid(np.linspace(-15,15,430),np.linspace(-15.5,-1.5,200),indexing='ij')
def build():
    f=T.frames(4); FR0[0]=F0; Rm.world(); C.build((-180,179.9),.045,3000,350); u=((f-F0)/90.)[:,None]
    nuts=G.make_nuts(520,(-3.14,3.14),(-9,3.4),33,(.14,.31),(-1.,.9))
    D=drips(7,44,2.4,6.45,(.17,.29),-7.); front=lambda a,t:2.1+1.5*ss(np.sin(a*.21+2.6),-.1,.9)+.55*np.sin(a*.73+1)+.35*np.sin(a*1.7)+.05*t
    g=G.Glaze((-100,100),.03,D,front,nuts,film=.22,k=.9,t_of=lambda f:(f-F0)/30,top=lambda P,t:.06*perlin(P*[.9,.9,0]+4,46)+.03*perlin(P*[2.1,2.1,0]+4,47),slide=lambda t:.05*t,seed=20,riv=.085,sag=lambda a,s,t:.09*perlin(np.stack([a*1.1,s*.8-.15*t,a*0],-1),44)+.08*.5*perlin(np.stack([a*2.7,s*1.7-.2*t,a*0],-1),45))
    Surf('puddle',grid_faces(*GX.shape),puddle,G.m_glaze())
    Rm.rack(44,36,1.45,rot=.10,r=.062); Rm.tray(ZT,(60,44),bright=True); Rm.table(ZT-.35)
    # glaze that hangs on the wires, drops that fall into the puddles
    hid=coll('hidd',False); o=sphere('dropm',1,hid,G.m_glaze('glaze_s','4C2015','4C2015'),24,16); n=len(PX); g0=981.
    def drops(ff):
        t=(ff-F0)/30; P=[];S=[]
        for i in range(n):
            e=t-(PT[i]-math.sqrt(2*2.3/g0)*3.0); hang=ss(t,PT[i]-1.0,PT[i]-.2); 
            if e<0: P.append((PX[i,0],PX[i,1],-.36-.12*hang)); S.append((.17+.05*hang,.17+.05*hang,.20+.16*hang))
            else: z=-.48-.5*g0*(e/3.0)**2; ok=z>ZT+.1; P.append((PX[i,0],PX[i,1],z if ok else -9)); S.append((.15,.15,.22) if ok else (.001,)*3)
        return np.array(P),None,np.array(S)
    Points('drops',o,drops)
    q=np.r_[PH,PH+rs.uniform(.05,.12,11)]; r2=np.r_[RP,rs.uniform(9.9,10.5,11)]; B=np.c_[np.sin(q)*r2,-np.cos(q)*r2,np.full(len(q),-.16)]; bs=rs.uniform(.16,.34,len(q)); Points('blobs',o,lambda ff:(B,None,np.c_[bs*1.5,bs*1.1,bs*.5]),static=True)
    Hd.person(51,-14.,-4.,vox=.6)
    def pose(ff): v=(ff-F0)/90; return (-5.-4.5*v*v,8.5+1.5*v,T.H+2.1+2.4*v*v+.1*math.sin(v*7)),-1.9-.1*v,.10,.10
    Hd.rig('rig',F0,f,pose)
    Rm.window((-56,40,46),size=(60,54),power=66000); Rm.backdrop(110,.8); area('fill',(38,-60,30),(0,0,2),(50,36),9500,(1,.99,.95)); area('left',(-66,-34,24),(0,-4,3),(30,34),9000,(1,.99,.97)); Rm.card('dark1',(18,-60,2),(0,-6,3),(34,26))
    tg=np.array([[0.,-1.5,3.2]]); d=np.array([.05,-1.,.40]); d/=np.linalg.norm(d); P=tg+d*(137-7*u)+np.array([[2.5,0,0]])*u+T.hand_held(f,7,.18); Tg=tg+np.array([[.2,0,1.3]])+T.hand_held(f,8,.06)
    camera(P,Tg,100,np.repeat([[0,-9.6,3.4]],len(f),0),1.786)
