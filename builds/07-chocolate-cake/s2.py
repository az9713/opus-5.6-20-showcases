"""Shot 2, 3-6 s: a hand moves the spatula across the top; the ridges slowly become flat (simulated film, sim_top.py)."""
from kit import *
import a_cake as C, a_glaze as G, a_room as Rm, a_hand as Hd
F0=T.SHOTS[2][0]
def topfield():
    A=np.load(os.path.join(HERE,'cache','top.npy'),mmap_mode='r'); n=A.shape[1]; dx=21./n; memo={}
    def fn(P,t):
        i=int(round(t*30)); i=min(max(i,0),len(A)-1); h=np.asarray(A[i]); u=np.clip((P[...,0]+10.5)/dx-.5,0,n-1.01); v=np.clip((P[...,1]+10.5)/dx-.5,0,n-1.01); a,b=u.astype(int),v.astype(int); fu,fv=u-a,v-b
        return h[a,b]*(1-fu)*(1-fv)+h[a+1,b]*fu*(1-fv)+h[a,b+1]*(1-fu)*fv+h[a+1,b+1]*fu*fv
    return fn
def drips(seed,n,lo=2.6,hi=6.4,w=(.17,.25),t0=-6.):
    rs=np.random.RandomState(seed); a=np.linspace(-math.pi*T.R,math.pi*T.R,n,endpoint=False)+rs.uniform(-.55,.55,n); return [G.Drip(x,rs.uniform(lo,hi) if rs.rand()<.55 else hi,t0,rs.uniform(1.6,3.5),rs.uniform(*w),k=rs.uniform(.7,1.05),wob=.12) for x in a]
def build():
    f=T.frames(2); FR0[0]=F0; Rm.world(); C.build((-180,179.9),.05,2500,200); u=((f-F0)/90.)[:,None]
    nuts=G.make_nuts(330,(-3.14,3.14),(-9,2.2),14,(.11,.23),(-1.2,.8),v=.0); w=nuts['s']<-.4; nuts['h'][w]*=1.12
    G.Glaze((-180,179.9),.04,drips(3,34),lambda a,t:2.0+.5*np.sin(a*.8+1)+.4*np.sin(a*1.9),nuts,film=.21,top=topfield(),top_h=0.,top_pitch=.05,k=.95,t_of=lambda f:(f-F0)/30)
    def pose(ff): P,ax,nm,_=T.blade(ff-F0); return (P[0],P[1],T.H+.19),math.atan2(ax[1],ax[0])+math.pi/2,0.,0.
    Hd.rig('rig',F0,f,pose); Hd.person(46,3,-1.5,arm=True)
    Rm.rack(); Rm.tray(); Rm.table(); Rm.window((-52,38,44),power=60000); Rm.backdrop(95,.8); area('fill',(34,-50,26),(0,0,2),(46,34),7000,(1,.99,.95)); Rm.card('dark1',(16,-50,2),(0,-6,3),(30,22))
    tg=np.array([[-.6,-2.6,8.9]])+u*np.array([[1.0,0,0]]); d=np.array([-.10,-1.,.25]); d/=np.linalg.norm(d); P=tg+d*(89-3*u)+T.hand_held(f,3,.12); Tg=tg+T.hand_held(f,4,.04)
    b=np.array([T.blade(x-F0)[0]+T.blade(x-F0)[1]*5.5 for x in f]); fc=np.c_[b*[.6,1],np.full(len(f),6.)]; camera(P,Tg,100,fc,1.786)
