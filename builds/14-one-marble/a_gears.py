"""Asset: lacquered gears with gold hubs, a meshing gear train, and the red and gold rail."""
from kit import *
from a_marble import gear_mesh
MOD=.62
def gear(n,colr,th=.9,sp=5):
    """collection: one gear with n teeth, axis z"""
    r=MOD*n/2; c=coll(f'gear{n}{colr[0]:.2f}{colr[1]:.2f}',False); m=lacquer(colr,.24); g=gold(.14)
    def rim(name,ro,hole,h,mt): 
        o=gear_mesh(name,ro,n,h,c,mt,MOD*1.0,hole); b=o.modifiers.new('b','BEVEL'); b.width=.045; b.segments=2; b.limit_method='ANGLE'; smooth(o,35); return o
    rim('rim',r,r*.72,th,m); torus('in',r*.72,.09,c,g,72,10,loc=(0,0,th/2)); torus('in2',r*.72,.09,c,g,72,10,loc=(0,0,-th/2)); torus('ln',r*.86,.05,c,g,72,8,loc=(0,0,th/2))
    for i in range(sp):
        a=T.TAU*i/sp
        o=box('sp',(r*.60,.22*r**.5+.2,th*.55),c,m,.06,loc=(r*.45*math.cos(a),r*.45*math.sin(a),0),rot=(0,0,a))
        sphere('b',.16,c,g,16,8,loc=(r*.79*math.cos(a+.3),r*.79*math.sin(a+.3),th/2))
    cyl('hub',r*.2+.2,th*1.25,c,g,48,bevel=.06); cyl('hub2',r*.1+.12,th*1.6,c,m,40,bevel=.05); cyl('pin',r*.04+.08,th*1.9,c,g,24,bevel=.03)
    return c,r
def train(defs,phase0,speed,f,base):
    """defs: (teeth, colour, angle to the next centre). Meshing phases from the tooth counts. base: Matrix of the plane."""
    pos=np.zeros(2); phi=phase0+speed/(MOD*defs[0][0]/2)*(f/30); f0=int(f[0]); sgn=1; prev=None
    for i,(n,cl,beta) in enumerate(defs):
        c,r=gear(n,cl)
        if prev is not None:
            pn,pb,pr=prev; pos=pos+np.array([math.cos(pb),math.sin(pb)])*(pr+r); phi=pb+math.pi+math.pi/n-(phi-pb)*pn/n
        e=inst(c,f'g{i}'); L=base@Matrix.Translation((pos[0],pos[1],0)); e.location=L.translation; q0=L.to_quaternion(); e.rotation_mode='QUATERNION'
        Q=[];
        for p in phi:
            q=q0@Quaternion((0,0,1),p); 
            if Q and q.dot(Q[-1])<0:q.negate()
            Q.append(q)
        bake(e,'rotation_quaternion',np.array([list(q) for q in Q]),f0); prev=(n,beta,r)
def rail(P,c=None,posts=True,gap=.62,ground=0.,red=True):
    """two gold rods under the marble path P, red sleepers and spine"""
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; sd=np.cross(d,(0,0,1)); sd/=np.linalg.norm(sd,axis=1)[:,None]; up=np.cross(sd,d)
    rr=.13; dn=math.sqrt((1+rr)**2-gap**2); g=gold(.12); L=P+sd*gap-up*dn; R=P-sd*gap-up*dn
    tube('rail',[L,R],rr,c,g,12); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    if red:
        S=P-up*(dn+.42); tube('spine',S,.20,c,lacquer(RED,.2),12)
        ii=np.searchsorted(s,np.arange(.6,s[-1],1.25)); ii=ii[ii<len(P)]
        tube('ties',[np.array([L[i]-up[i]*.05,S[i],R[i]-up[i]*.05]) for i in ii],.075,c,lacquer(RED,.2),8)
    if posts:
        jj=np.searchsorted(s,np.arange(3.,s[-1],7.5)); 
        for i in jj:
            h=P[i,2]-dn-.5-ground; cyl('post',.14,h,c,g,20,loc=(P[i,0],P[i,1],ground+h/2)); cyl('foot',.55,.16,c,g,32,bevel=.04,loc=(P[i,0],P[i,1],ground+.08))
def build():
    for i,c in enumerate(FOUR): inst(gear(16+4*i,c)[0],'x',None,(i*11-16,0,0))
