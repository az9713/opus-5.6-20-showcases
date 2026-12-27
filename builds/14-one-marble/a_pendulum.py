"""Asset: pendulum wave (true thread lengths) over a field of magnet needles that follow the balls."""
from kit import *
X=(np.arange(T.NP)-7)*2.35; ZB=2.3; MAR=7
def state(t):
    th=T.pend(t); return np.c_[X,T.P_L*np.sin(th),ZB+T.P_L*(1-np.cos(th))],th
def field(name='mag',nx=46,ny=24,s=1.05):
    hid=coll(name+'_src'); hid.hide_render=True; x,y=np.meshgrid((np.arange(nx)-(nx-1)/2)*s,(np.arange(ny)-(ny-1)/2)*s); p=np.c_[x.ravel(),y.ravel(),0*x.ravel()+.30]; n=len(p)
    def half(nm,sg,m): return mesh(nm,[(0,-.17,0),(sg*.50,0,0),(0,.17,0),(0,0,.09),(0,0,-.03)],[(0,1,3),(1,2,3),(1,0,4),(2,1,4)] if sg>0 else [(1,0,3),(2,1,3),(0,1,4),(1,2,4)],hid,m)
    lag=lambda f:_ang(p,f/30)
    e=lambda f:np.c_[np.zeros((n,2)),lag(f)]
    col=np.array(FOUR)[((np.arange(n)%nx)//3+(np.arange(n)//nx)//3)%4] if 0 else np.tile(np.array(RED),(n,1))
    Points(name+'r',half('ndr',1,lacquer(RED,.2)),lambda f:(p,e(f),None)); Points(name+'w',half('ndb',-1,lacquer(BLU,.2)),lambda f:(p,e(f),None))
    Points(name+'p',cyl('npin',.05,.34,hid,gold(.12),12),lambda f:(p*np.array([1,1,.62]),None,None),None,None,True); Points(name+'c',cyl('ncup',.52,.07,hid,gold(.22),32,bevel=.02),lambda f:(p*np.array([1,1,.12]),None,None),None,None,True); Points(name+'d',cyl('ndisc',.45,.03,hid,lacquer(srgb('FBF4E4'),.3),32),lambda f:(p*np.array([1,1,.26]),None,None),None,None,True)
def _ang(p,t):
    b,_=state(t-.05); d=b[None,:,:2]-p[:,None,:2]; r2=(d**2).sum(-1)+1.6; F=(d/r2[...,None]**1.5).sum(1); return np.arctan2(F[:,1],F[:,0])
def balls(f,hero=None):
    t=f/30; hid=[]; g=gold(.12)
    for i in range(T.NP):
        c=coll(f'pend{i}',False); L=T.P_L[i]
        if i==MAR: inst(hero,'hero',None,(0,0,-L),(.4,.2,1.1),1,c)
        else: sphere('b',.92,c,glass(tuple(.25+.75*x for x in FOUR[(i*3)%4][:3])+(1,),1.45) if i%2 else lacquer(FOUR[(i*3)%4],.12),64,32,loc=(0,0,-L))
        cyl('cap',.20,.26,c,g,24,loc=(0,0,-L+.98)); tube('th',np.array([(0,0,0),(0,0,-L+1.0)]),.022,c,g,8)
        e=inst(c,f'pe{i}',None,(X[i],0,ZB+L)); th=T.pend(t)[:,i]; bake(e,'rotation_euler',np.c_[th,0*th,0*th],int(f[0]))
def hero_ball():
    import a_marble
    m=a_marble.build(); sphere('shell',1,m,glass((.995,.998,1,1),1.47),96,48); return m
def build():
    f=np.arange(900,930); balls(f,hero_ball()); field()
