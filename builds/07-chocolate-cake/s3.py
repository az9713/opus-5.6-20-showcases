"""Shot 3, 6-9 s: side close-up, slow camera move, chopped nuts in the glaze."""
from kit import *
import a_cake as C, a_glaze as G, a_room as Rm
F0=T.SHOTS[3][0]
def build():
    f=T.frames(3); FR0[0]=F0; D=G.Drip; Rm.world(); C.build((-75,75)); u=((f-F0)/90.)[:,None]
    dr=[D(a,L,t0,dur,w,k=k) for a,L,t0,dur,w,k in((-10.6,6.4,-3,2,.21,.9),(-9.1,6.4,-3,2,.24,.9),(-7.2,6.4,-3,2,.22,1.),(-5.6,6.4,-3,2,.20,1.),(-3.7,5.6,-1.3,2.6,.185,1.05),(-.9,6.4,-2.6,1.9,.23,1.05),(1.6,6.4,-2.2,1.9,.20,1.),(3.15,6.4,-1.9,2.,.20,.8),(5.6,4.9,-.9,2.6,.19,1.),(7.6,6.4,-2.5,2.,.21,1.),(9.4,6.,-2,2,.2,1.))]
    front=lambda a,t:1.75+.95*ss(a,1.8,-2.2)+.18*np.sin(a*.8+2)+.12*np.sin(a*1.9)+.10*t/3
    nuts=G.make_nuts(230,(-1.5,1.5),(-9.0,2.5),21,(.15,.29),(.1,1.2)); sag=lambda a,s,t:.03*np.exp(-((s-1.2-.25*t)/.35)**2)*(1+np.sin(a*2.1))
    G.Glaze((-75,75),.022,dr,front,nuts,film=.18,k=1.05,slide=lambda t:.16*t,t_of=lambda f:(f-F0)/30,sag=sag); Rm.rack(rot=-.22); Rm.tray(); Rm.table()
    Rm.window(); Rm.backdrop(75,.45); area('fill',(34,-50,26),(0,0,2),(46,34),7500,(1,.99,.95)); area('left',(-60,-28,22),(0,-4,3),(30,34),8500,(1,.99,.97)); Rm.card('dark1',(16,-50,2),(0,-6,3),(30,22))
    tg=np.array([[-2.6,-9.3,3.25]])+u*np.array([[2.7,0,0.]]); d=np.array([.10,-1.,.19]); d/=np.linalg.norm(d); P=tg+d*(56-2*u)+np.array([[-2.,0,0]])*u+T.hand_held(f,5,.10); Tg=tg+T.hand_held(f,6,.03)
    q=(-.12+.20*u[:,0]); fc=np.c_[np.sin(q)*10.1,-np.cos(q)*10.1,np.full(len(f),3.2)]; camera(P,Tg,100,fc,1.786)
