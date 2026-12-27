"""Shot 1, 0-3 s: macro. The glaze goes over the edge and forms long drips; one drop separates."""
from kit import *
import a_cake as C, a_glaze as G, a_room as Rm
def glaze(win=(-100,40),pitch=.022):
    D=G.Drip; dr=[D(-13.6,6.2,-.8,1.5,.21,k=.9),D(-11.9,6.3,-.55,1.55,.20,k=1.),D(-9.9,6.4,-.75,1.5,.21,k=.95),D(-8.2,6.0,-.3,1.7,.20,k=.95),D(-5.4,6.4,-.5,1.6,.215,k=1.05),D(-3.1,5.3,-.15,1.5,.205,k=1.05,drop=(1.7,.62)),D(.6,3.4,.35,2.4,.19,k=1.1),D(3.4,5.,.1,2.2,.2,k=1.1)]
    def front(a,t):                              # the film is long at the left and only starts at the right
        lng=ss(a,-.8,-9.5); g=1-np.exp(-np.maximum(t+.55,0)/1.15); return .62+(.25+1.75*lng)*g+.12*np.sin(a*.9+1)*g+.10*np.sin(a*2.3)*g
    nuts=G.make_nuts(150,(-2.2,1.2),(-9.0,1.6),4,(.15,.29),(.1,1.2))
    return G.Glaze(win,pitch,dr,front,nuts,film=.175,k=1.05,slide=lambda t:.30*t,sag=None)
def build():
    f=T.frames(1) if hasattr(T,'frames') else np.arange(0,92); FR0[0]=0
    Rm.world(); C.build((-100,40)); glaze(); Rm.rack(); Rm.tray(); Rm.table(); room(); n=len(f); u=(f/90.)[:,None]
    tg=np.array([[-6.6,-7.6,3.2]])+u*np.array([[.7,0,-.35]]); dirv=np.array([-.12,-1.,.27]); dirv/=np.linalg.norm(dirv); P=tg+dirv*(62-3*u)+T.hand_held(f,1,.10); Tg=tg+T.hand_held(f,2,.035)
    fc=np.array([[-4.0,-9.2,3.4]])+u*np.array([[.6,-.1,-.7]]); camera(P,Tg,100,fc,1.786)
def room():
    Rm.window(); Rm.backdrop(75,.13); Rm.blob((-26,60,9),(9,3,5),'0A1210',.2); area('fill',(34,-50,26),(0,0,2),(46,34),7500,(1,.99,.95)); area('left',(-60,-28,22),(0,-4,3),(30,34),8500,(1,.99,.97))
    Rm.card('dark1',(16,-50,2),(0,-6,3),(30,22))
