"""Asset: the hero marble. Clear glass, radius 1. Small copies of all mechanisms are inside from frame 0."""
from kit import *
W=T.TAU/42                      # one turn in the film: all motion inside is periodic, so the film can loop
def gear_mesh(name,r,n,h,c,m,tooth=.18,hole=.0,spokes=0):
    """gear with radius r (pitch circle), n teeth, thickness h"""
    prof=[]; 
    for i in range(n):
        for a,rr in((-.27,r-tooth*.5),(-.13,r+tooth*.5),(.13,r+tooth*.5),(.27,r-tooth*.5)): prof.append((rr*math.cos(T.TAU*(i+a)/n),rr*math.sin(T.TAU*(i+a)/n)))
    k=len(prof); v=[(x,y,-h/2) for x,y in prof]+[(x,y,h/2) for x,y in prof]
    if hole:
        v+=[(hole*math.cos(T.TAU*(i+.5)/k-.27*T.TAU/n),hole*math.sin(T.TAU*(i+.5)/k-.27*T.TAU/n),z) for z in(-h/2,h/2) for i in range(k)]
        f=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]+[(k+i,k+(i+1)%k,3*k+(i+1)%k,3*k+i) for i in range(k)]+[(i,2*k+i,2*k+(i+1)%k,(i+1)%k) for i in range(k)]+[(2*k+i,3*k+i,3*k+(i+1)%k,2*k+(i+1)%k) for i in range(k)]
    else: f=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    return mesh(name,v,f,c,m)
def net_pts():
    s=.056; g=[(x*s+(y%2)*s/2,y*s*.866) for x in range(-13,14) for y in range(-15,16)]
    return np.array([p for p in g if math.hypot(*p)<.62])
def net_col(p):
    q=((p[:,0]>0).astype(int)+2*(p[:,1]>0)); c=np.array(FOUR)[q]; r=np.hypot(p[:,0],p[:,1]); c[(r>.56)|(np.abs(p[:,0])<.02)]=srgb('F2C25A'); c[(r>.27)&(r<.31)]=WHITE; return c
def net_z(p,f):
    r=np.hypot(p[:,0],p[:,1]); th=np.arctan2(p[:,1],p[:,0]); t=f/30
    return (.085*np.sin(9*r-W*28*t)*(1-r*.7)+.05*np.sin(2*th+W*14*t)*r)
_cache={}
def hero(P,Q,f0,c=None):
    """the marble on its path: inner world (instance) + glass shell (own object: caustics need a direct object)"""
    e=inst(c or build(),'hero'); s=sphere('shell',1,None,glass((.995,.998,1,1),1.47),96,48); caster(s); bake_xf(e,P,Q,f0); bake_xf(s,P,Q,f0); return e
def build():
    hid=coll('marble_parts',True); hid.hide_render=True      # source objects for the instances
    c=coll('marble',False)
    lq=lambda e=.12:inst_lacquer(.22,.5,e)
    # net of beads (centre)
    p=net_pts(); bead=sphere('mbead',.0245,hid,lq(),16,10)
    Points('mnet',bead,lambda f:(np.c_[p,net_z(p,f)+.02],None,None),net_col(p),c)
    # ring of gears (equator)
    n=16; gs=[gear_mesh(f'mg{i}',.115,12,.035,hid,lacquer(FOUR[i]),.036,.05) for i in range(4)]
    for i,g in enumerate(gs):
        k=np.arange(i,n,4); a=T.TAU*k/n
        def fn(f,a=a,k=k):
            e=np.zeros((len(a),3)); e[:,2]=np.where(k%2,1,-1)*W*21*f/30+a; tl=np.c_[np.full(len(a),math.pi/2),np.zeros(len(a)),a+math.pi/2]
            return np.c_[.80*np.cos(a),.80*np.sin(a),0*a],np.c_[tl[:,0],e[:,2],tl[:,2]] if 0 else np.c_[e[:,0]+.0,e[:,1],e[:,2]],None
        Points(f'mgp{i}',g,fn,None,c)
    # gold orbit rings
    for i,(rx,ry) in enumerate([(0,0),(1.15,.35),(-1.0,.75)]): torus(f'mr{i}',[.70,.735,.735,.75][i],.0125,c,gold(.12),96,8,rot=(rx,ry,0))
    # coloured threads: a twisted ribbon of glass threads from pole to pole
    u=np.linspace(-1.32,1.32,90)
    for j in range(4):
        P=[]
        for k in range(3):
            a=u*1.5+j*T.TAU/4+k*.07; R=.665+.012*math.sin(k*2); P.append(np.stack([R*np.cos(u)*np.cos(a),R*np.cos(u)*np.sin(a),R*np.sin(u)],1))
        tube(f'mt{j}',P,.0085,c,lacquer(FOUR[j],.15),6)
    # disc of fallen dominoes with the flower (below the net)
    import a_dominoes
    a_dominoes.mini(c,hid,.0125,(0,0,-.30))
    # hanging balls (above the net) under a gold bar
    x=np.linspace(-.36,.36,9); hb=sphere('mball',.036,hid,lq(),20,12)
    def bx(f): return .10*np.sin(W*(28+2*np.arange(9))*f/30)
    Points('mballs',hb,lambda f:(np.c_[x,bx(f),.20+0*x],None,None),np.array([FOUR[i%4] for i in range(9)]),c)
    box('mbar',(.82,.022,.022),c,gold(.12),.005,loc=(0,0,.47))
    V=np.vstack([np.c_[x,0*x,0*x+.47],np.c_[x,0*x,0*x+.2]])
    Deform('mstr',V,[],lambda f:np.vstack([np.c_[x,0*x,0*x+.47],np.c_[x,bx(f),0*x+.2]]),gold(.12),c,.003,[(i,i+9) for i in range(9)])
    # spiral blades and a small sphere of ink (south pole)
    bl=[]; 
    for i in range(12):
        a=T.TAU*i/12; q=np.linspace(0,1,7); r=.07+.20*q; b=a+q*.9
        v=np.vstack([np.c_[r*np.cos(b),r*np.sin(b),0*q-.46],np.c_[r*np.cos(b+.35),r*np.sin(b+.35),0*q-.56]]); mesh(f'mbl{i}',v,[(j,j+1,j+8,j+7) for j in range(6)],c,thin_glass(FOUR[i%4],.35),180)
    # prism on top
    mesh('mprism',[(.09*math.cos(a),.09*math.sin(a),z) for z in(.52,.64) for a in(0,2.094,4.188)],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],c,thin_glass((.85,.95,1,1),.8,.4))
    for o in c.objects:
        o.visible_shadow=False       # the light goes through the threads: a true caustic of the glass sphere
    return c
def swirl(name,cols,seed=0):
    """background marble: glass with a twisted ribbon of threads"""
    c=coll(name,False); sphere(name+'s',1,c,glass((.99,.995,1,1),1.47),64,32); rs=np.random.RandomState(seed); u=np.linspace(-1.3,1.3,60)
    for j,cl in enumerate(cols):
        P=[]
        for k in range(9):
            a=u*(1.5+.1*seed)+j*T.TAU/len(cols)+k*.09; R=(.35+.05*k)*(1+.06*rs.rand()); P.append(np.stack([R*np.cos(u)*np.cos(a),R*np.cos(u)*np.sin(a),.78*np.sin(u)/math.sin(1.3)],1))
        tube(f'{name}{j}',P,.022,c,lacquer(cl,.15),6)
    return c
