"""The ant (1 unit = 1 mm, body 10 mm). `python a_ant.py` makes the meshes and hair curves; Blender imports the rig.
Body axes: +X forward, +Y left, +Z up. Head axes: +X = face normal, +Z = top of the head, mandibles towards -Z."""
import numpy as np, os
try: import bpy; from kit import *
except ImportError: from sdf import *          # system Python: geometry only
HERE=os.path.dirname(os.path.abspath(__file__))
RED=(.30,.030,.011); DRED=(.13,.014,.008); BLACK=(.014,.009,.008); TAN=(.50,.20,.08)
COXA=[(.95,.42,-.38),(.10,.46,-.44),(-.72,.40,-.40)]; HIP=[(1.25,.86,-.72),(.12,1.02,-.80),(-1.05,.88,-.78)]     # left side; right side: -y
FEM,TIB,TAR=(1.95,2.05,2.5),(1.75,1.85,2.4),(1.7,1.85,2.3); REST=[(3.05,2.55),(.15,3.15),(-3.15,2.75)]; HB=1.75     # HB = height of the thorax above the ground
NECK=np.array((1.62,0,.16)); HEADC=np.array((.55,0,-.02)); ANT_S=np.array((.86,.47,-.10)); PET=np.array((-1.45,0,-.12)); GAS=np.array((-2.15,0,.02))
SCAPE,FUN=2.3,3.2
def gen():
    out={}
    def save(k,v,f,c,**h): out[k+'_v'],out[k+'_f'],out[k+'_c']=v.astype(np.float32),f.astype(np.int32),np.clip(c,0,1).astype(np.float32); [out.__setitem__(k+'_'+a,b) for a,b in h.items()]; print(k,len(v),{a:len(b) for a,b in h.items()})
    mixc=lambda a,b,t: np.float32(a)*(1-t[:,None])+np.float32(b)*t[:,None]
    H=np.float32((-1.2,-1.75,-1.75)); h=.024; p=grid(H,(1.35,1.75,1.9),h); x,y,z=p[...,0],p[...,1],p[...,2]; ay=np.abs(y); q=np.stack([x,ay,z],-1)
    # ------------------------------------------------------------ head
    d=ell(p,(-.05,0,.42),(.86,1.20,1.16)); d=su(d,rbox(p,(.10,0,-.62),(.60,.93,.72),.42),.55); d=su(d,ell(q,(.05,.62,-.35),(.72,.52,.95)),.3)      # skull, cheeks
    d=su(d,ell(p,(.62,0,-.92),(.24,.60,.44)),.16); d=su(d,ell(p,(.60,0,-.28),(.26,.30,.52)),.22)                                     # clypeus, frontal triangle
    d=su(d,rbox(p,(.60,0,-1.30),(.16,.52,.10),.07),.10)                                                                         # labrum
    d=su(d,cap(q,(.72,.27,.10),(.80,.33,-.42),.07,.05),.10)                                                                     # frontal carinae
    so=np.float32((.80,.47,-.10)); r=L((q-so)*np.float32((.7,1,1))); d=su(d,np.sqrt((r-.17)**2+(x-.76)**2)-.045,.08); d=ss(d,L(q-np.float32((.90,.47,-.10)))-.145,.05)     # socket ring and pit
    d=ss(d,cap(p,(.98,0,.62),(.90,0,.0),.035),.07); d=ss(d,cap(q,(.86,.66,-.62),(.62,.92,-.30),.03),.08); d=ss(d,chain(q,[(.92,.0,-.56),(.88,.35,-.60),(.76,.62,-.80),(.68,.72,-1.15)],[.03]*4),.07)
    d=ss(d,ell(q,(.10,1.24,.42),(.46,.12,.52)),.08); d=ss(d,cap(q,(.50,.70,-1.45),(.10,.80,-1.45),.12),.1)                        # eye seat, mandible joint
    d=d+.012*noise(p,2.2,1)+.004*noise(p,7,2)
    v,f,_=mc(d,H,h); v=smooth_mesh(v,f,2); n=vnormals(v,f); m=np.abs(v[:,1])
    t=st(.05,.42,v[:,2]+.10*noise(v,1.6,3,3)+.25*(.75-v[:,0]).clip(0,1)-.12*(m<.12)); c=mixc(RED,BLACK,t); sl=st(.35,.62,noise(v*np.float32((1,3.2,.75)),1.5,5,2))*st(.1,.4,v[:,2])*st(1.0,.4,v[:,2])*st(.2,.6,v[:,0]); c=mixc((1,1,1),(1,1,1),sl)*c+sl[:,None]*np.float32((.25,.07,.02))*.55
    c*=(1+.25*noise(v,3,4,3))[:,None]; pit=st(.20,.10,L(np.stack([v[:,0],m,v[:,2]],-1)-np.float32((.86,.47,-.10)))); c*=(1-.92*pit)[:,None]; c*=(1-.55*st(-1.2,-1.5,v[:,2]))[:,None]
    ey=(((np.stack([v[:,0],m,v[:,2]],-1)-np.float32((.10,1.2,.42)))/np.float32((.44,.3,.5)))**2).sum(1)<1.15
    def hr(n,seed,w,ln,lean,curl=.3,**k):
        P,N=scatter(v,f,n,seed,w); return hairs(P,N,ln(P) if callable(ln) else np.full(n,ln),lean(P) if callable(lean) else np.tile(np.float32(lean),(n,1)),seed,curl=curl,**k)
    W=(~ey)*(1-pit); front=st(.1,.6,v[:,0])
    down=lambda P:np.stack([.35+0*P[:,0],-.25*np.sign(P[:,1]),-1.0+0*P[:,0]],1)
    fine=hr(3200,1,W,.075,down,.2); crown=hr(330,2,W*st(1.0,1.45,v[:,2]),.62,(.25,0,.55),.1,jit=.16); low=hr(150,3,W*st(-.3,-1.1,v[:,2])*st(-.2,.3,v[:,0])*(1+2*st(.4,.8,m)),lambda P:.38+.25*st(-.6,-1.3,P[:,2]),down,.45); mid=hr(130,4,W*st(-1.,.2,v[:,2])*front,.34,(.4,0,.4),.3)
    save('head',v,f,c,fine=fine,stiff=np.concatenate([crown,low,mid]))
    # ------------------------------------------------------------ compound eye: domes on a hexagonal pattern
    import itertools
    def eye(nf,nd,name):
        i=np.arange(nf)+.5; ph=np.arccos(1-2*i/nf); th=np.pi*(1+5**.5)*i; C=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
        from scipy.spatial import cKDTree
        C=C[C[:,1]>-.25]
        for _ in range(60):                                          # relax to a hexagonal pattern
            dd,j=cKDTree(C).query(C,7); g=C[:,None]-C[j[:,1:]]; F=(g/ (dd[:,1:,None]**3+1e-9)).sum(1)*(.30*np.median(dd[:,1])**3); C=C+np.clip(F,-.02,.02); C/=L(C)[:,None]; C=C[C[:,1]>-.35]
        N=nd; u=np.linspace(0,2*np.pi,2*N,endpoint=False); w=np.linspace(0,.60*np.pi,N); U,Wd=np.meshgrid(u,w,indexing='ij'); V=np.stack([np.cos(U)*np.sin(Wd),np.cos(Wd),np.sin(U)*np.sin(Wd)],-1).reshape(-1,3)
        dd,j=cKDTree(C).query(V,2); s=np.median(cKDTree(C).query(C,2)[0][:,1]); e=(dd[:,1]-dd[:,0])/s; R=1+.030*np.sqrt(np.clip(1-(dd[:,0]/(s*.66))**2,0,1))-.012*st(.16,.0,e); I=np.arange(2*N*N).reshape(2*N,N)
        a,b=I,np.roll(I,-1,0); F=np.stack([a[:,:-1],b[:,:-1],b[:,1:],a[:,1:]],-1).reshape(-1,4); V=(V*R[:,None])*np.float32((.42,.30,.50)); rs=np.random.RandomState(4); c=(.55+.45*rs.rand(len(C)))[j[:,0]]*(1-.8*st(.14,.0,e)); c=c[:,None]*np.float32((1,1,1)); save(name,V,F,c)
        return C,s
    eye(900,96,'eyel'); C,s=eye(1500,640,'eyeh')
    P=C[C[:,1]>.05][::9]; nn=P/np.float32((.42,.30,.50)); nn/=L(nn)[:,None]; out['eyeh_hair']=hairs(P*np.float32((.42,.30,.50))*1.01,nn,np.full(len(P),.045),np.float32((0,0,.3)),3,jit=.1)
    # ------------------------------------------------------------ mandible (left), pivot = joint at (.42,.72,-1.40) of the head
    lo=np.float32((-.55,-1.0,-1.75)); h=.016; p=grid(lo,(.65,.45,.3),h)
    d=chain(p,[(0,0,.05),(.05,.10,-.35),(.10,.02,-.80),(.14,-.30,-1.20),(.16,-.56,-1.46)],[.30,.30,.24,.15,.05],.12); d=su(d,chain(p,[(.02,-.12,-.25),(.06,-.24,-.62),(.12,-.36,-1.0)],[.22,.18,.12],.1),.22)
    d=np.maximum(d,np.abs(p[...,0]-.08-.05*p[...,2]*-1)-.21); 
    for a,b,r in(((.10,-.40,-1.10),(.11,-.66,-1.18),.085),((.09,-.36,-.93),(.10,-.60,-.96),.075),((.08,-.32,-.76),(.08,-.54,-.76),.07),((.07,-.28,-.60),(.07,-.46,-.57),.06),((.06,-.25,-.45),(.06,-.40,-.41),.05)): d=su(d,cap(p,a,b,r,.012),.05)
    d=ss(d,cap(p,(.32,.12,-.2),(.36,-.10,-1.0),.03),.08)+.006*noise(p,3,1)+.003*noise(p*np.float32((1,4,1)),4,2); v,f,_=mc(d,lo,h); v=smooth_mesh(v,f,1); n=vnormals(v,f)
    t=np.maximum(st(-.26,-.46,v[:,1]+.0*v[:,2])*st(-.2,-.5,v[:,2]),st(-1.05,-1.38,v[:,2]+.08*noise(v,3,3))); c=mixc((.32,.032,.011),BLACK,t)*(1+.3*noise(v,3.5,4,3))[:,None]
    w=st(-.30,-.1,v[:,1])*st(-1.35,-1.0,v[:,2]); P,N=scatter(v,f,80,5,w*(1+st(.1,.25,v[:,0]))); s1=hairs(P,N,.32-.10*st(-.5,-1.2,P[:,2]),np.tile(np.float32((.15,-.25,-1.0)),(len(P),1)),5,curl=.45); P,N=scatter(v,f,600,6,w); s2=hairs(P,N,np.full(600,.075),np.tile(np.float32((.1,-.1,-1.)),(600,1)),6)
    save('mand',v,f,c,stiff=s1,fine=s2)
    # ------------------------------------------------------------ mesosoma + petiole, gaster
    lo=np.float32((-1.9,-1.05,-1.05)); h=.028; p=grid(lo,(1.85,1.05,1.0),h); q=np.stack([p[...,0],np.abs(p[...,1]),p[...,2]],-1)
    d=ell(p,(.82,0,.08),(.80,.66,.62)); d=su(d,ell(p,(.10,0,.12),(.55,.50,.52)),.14); d=su(d,ell(p,(-.78,0,-.02),(.72,.50,.55)),.16); d=su(d,cap(p,(1.35,0,.06),(1.72,0,.14),.30,.20),.2); d=su(d,ell(q,(.1,.28,-.32),(1.0,.28,.24)),.2)
    for a,b in(((.45,.0,.75),(.35,.62,-.2)),((-.22,0,.68),(-.30,.52,-.25)),((-.42,.50,.1),(-1.1,.45,.2))): d=ss(d,cap(q,a,b,.035),.08)
    d=su(d,cap(p,(-1.25,0,-.18),(-1.78,0,-.12),.15,.13),.12); d=su(d,ell(p,(-1.55,0,.22),(.15,.30,.42)),.10)
    for i in range(3): d=su(d,cap(q,COXA[i],HIP[i],.27,.15),.10)
    d=d+.012*noise(p,2,1)+.005*noise(p*np.float32((1,1,3)),5,2); v,f,_=mc(d,lo,h); v=smooth_mesh(v,f,2); c=mixc(RED,DRED,st(-.1,.5,noise(v,1.2,6,3)))*(1+.25*noise(v,4,7,2))[:,None]
    P,N=scatter(v,f,1700,7); a=hairs(P,N,np.full(1700,.08),np.tile(np.float32((-1.3,0,-.2)),(1700,1)),7); P,N=scatter(v,f,120,8,st(-.1,.4,v[:,2])); b=hairs(P,N,np.full(120,.36),np.tile(np.float32((-.2,0,.3)),(120,1)),8); save('thor',v,f,c,fine=a,stiff=b)
    lo=np.float32((-4.0,-1.55,-1.5)); h=.042; p=grid(lo,(.2,1.55,1.55),h); x=p[...,0]; d=ell(p,(-1.72,0,.05),(1.78,1.34,1.28)); d=su(d,cap(p,(.06,0,-.05),(-.35,0,0),.13,.3),.2); d=su(d,cap(p,(-3.0,0,-.02),(-3.62,0,-.12),.50,.10),.35)
    e=0
    for x0 in(-1.05,-1.95,-2.70,-3.2): e=e+.045*st(x0+.05,x0-.0,x)*np.exp(-np.maximum(x0-x,0)*1.6)        # the plates overlap: a step at each rear edge
    d=d+e+.010*noise(p,1.6,1); v,f,_=mc(d,lo,h); v=smooth_mesh(v,f,1); x=v[:,0]; edge=sum(np.exp(-((x-x0-.05)/.05)**2) for x0 in(-1.05,-1.95,-2.70,-3.2)); c=mixc((.030,.016,.011),(.16,.07,.03),np.clip(edge,0,1)*.8); c=mixc(DRED,c,st(.05,-.5,x)) if 0 else np.float32(DRED)*(1-st(.05,-.5,x))[:,None]+c*st(.05,-.5,x)[:,None]
    P,N=scatter(v,f,4200,9); a=hairs(P,N,np.full(4200,.10),np.tile(np.float32((-2.2,0,-.1)),(4200,1)),9); P,N=scatter(v,f,170,10,1+4*edge); b=hairs(P,N,np.full(170,.42),np.tile(np.float32((-.8,0,.1)),(170,1)),10); save('gast',v,f,c,fine=a,stiff=b)
    # ------------------------------------------------------------ legs and antennae: tubes along +X with true joints
    def tube(name,X,R,col,nf,ns,seg=(),nk=40,bend=0.,fl=.055):
        x=np.linspace(0,X[-1],220); r=np.interp(x,X,R)
        for s in seg: r=r*(1-.34*np.exp(-((x-s)/(.028*max(1,X[-1]/2)))**2))
        r=r*np.sqrt(np.clip(np.minimum(x,X[-1]-x)/(.6*max(R)),0,1)+.0005); a=np.linspace(0,2*np.pi,nk,endpoint=False); v=np.stack([np.repeat(x,nk),(r[:,None]*np.cos(a)).ravel(),(r[:,None]*np.sin(a)).ravel()-bend*np.repeat(np.sin(np.pi*x/X[-1]),nk)],1)
        v+= (.010*max(R)/.1*noise(v,3,1)[:,None])*np.c_[np.zeros(len(v)),np.tile(np.cos(a),220),np.tile(np.sin(a),220)]; I=np.arange(220*nk).reshape(220,nk); A,B=I[:-1],I[1:]; F=np.stack([A,np.roll(A,-1,1),np.roll(B,-1,1),B],-1).reshape(-1,4); T=np.concatenate([F[:,:3],F[:,[0,2,3]]])
        cc=mixc(col[0],col[1],np.repeat(x/X[-1],nk))*(1+.3*noise(v,3,5,3))[:,None]
        for s in seg: cc*=(1-.5*np.exp(-((v[:,0]-s)/.03)**2))[:,None]
        P,N=scatter(v,T,nf,11); fi=hairs(P,N,np.full(nf,fl),np.tile(np.float32((.9,0,0)),(nf,1)),11,curl=.15); P,N=scatter(v,T,max(ns,1),12); stf=hairs(P,N,np.full(max(ns,1),fl*3.2),np.tile(np.float32((.6,0,0)),(max(ns,1),1)),12); save(name,v,F,cc,fine=fi,stiff=stf)
    for i in range(3):
        tube(f'fem{i}',(0,.12,FEM[i]*.35,FEM[i]*.8,FEM[i]),(.09,.12,.21,.13,.10),(RED,DRED),700,60); tube(f'tib{i}',(0,.1,TIB[i]*.6,TIB[i]),(.075,.085,.115,.10),(DRED,(.26,.05,.02)),800,110)
        T=TAR[i]; tube(f'tar{i}',(0,.05,T*.5,T*.9,T),(.07,.075,.062,.055,.03),((.26,.05,.02),TAN),600,60,[T*k for k in(.46,.62,.75,.86)],bend=.10)
    tube('scape',(0,.12,.3,SCAPE*.9,SCAPE),(.085,.07,.085,.125,.10),(RED,(.36,.05,.02)),2600,50,[.14],fl=.05)
    sg=[.36]+list(.36+np.cumsum(np.linspace(.25,.27,9))); tube('fun',(0,.1,.4,2.4,FUN-.2,FUN),(.06,.08,.085,.115,.12,.05),((.34,.05,.02),(.46,.16,.07)),4200,60,sg,fl=.045); tube('palp',(0,.1,.5,.8),(.03,.04,.035,.02),(TAN,TAN),40,6,[.2,.4,.6])
    np.savez_compressed(os.path.join(HERE,'cache/ant.npz'),**out)
if __name__=='__main__': gen()
# ================================================================ Blender part
def _mats(style='red'):
    def cut(nt,N,rough=.36,gain=1.,sss=.14,coat=.12,bump=.45,sc=1.,own=None):
        a=N('Attribute',attribute_name='col'); tc=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=tc,i_Scale=26.*sc,i_Detail=3.); v=N('TexVoronoi',feature='DISTANCE_TO_EDGE',i_Vector=tc,i_Scale=17.*sc); h=M_(N,'ADD',M_(N,'MULTIPLY',M_(N,'MINIMUM',v.outputs[0],.12),4.),M_(N,'MULTIPLY',n.outputs[0],.8))
        c=mixc(nt,N,gain,(0,0,0),a.outputs[0]); c=mixc(nt,N,.62,c,mixc(nt,N,1.,own,ramp(N,n.outputs[0],(.3,(.45,.40,.40)),(.65,(1.15,1.1,1.05))),'MULTIPLY')) if own else c; r=M_(N,'ADD',rough-.12,M_(N,'MULTIPLY',n.outputs[0],.26)); b=N('Bump',i_Strength=bump,i_Distance=.02,i_Height=h)
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=r,i_Subsurface_Weight=sss,i_Subsurface_Radius=(1.,.16,.06),i_Subsurface_Scale=.35,i_Coat_Weight=coat,i_Coat_Roughness=.2,i_Specular_IOR_Level=.55,i_Normal=b.outputs[0])
    def hr(c,tr=.55):
        def b(nt,N): return N('MixShader',i_0=tr,i_1=N('BsdfPrincipled',i_Base_Color=(*c,1),i_Roughness=.35,i_Specular_IOR_Level=.6).outputs[0],i_2=N('BsdfTranslucent',i_Color=(*c,1)).outputs[0])
        return b
    def eye(nt,N): a=N('Attribute',attribute_name='col'); return N('BsdfPrincipled',i_Base_Color=mixc(nt,N,1.,a.outputs[0],(.030,.017,.012),'MULTIPLY'),i_Roughness=.16,i_Coat_Weight=1.,i_Coat_Roughness=.03,i_Specular_IOR_Level=.8)
    return dict(body=mat('ant_body',cut,(.45,.10,.05)),leg=mat('ant_leg',lambda nt,N:cut(nt,N,.42,1.05,.35,.05,.3),(.4,.12,.06)),gast=mat('ant_gast',lambda nt,N:cut(nt,N,.27,1.,0.,.35,.22,.7),(.05,.04,.04)),eye=mat('ant_eye',eye,(.02,.02,.02)),
        stiff=mat('ant_stiff',hr((.88,.72,.48)),(.9,.7,.3)),fine=mat('ant_fine',hr((.72,.50,.28),.5),(.8,.6,.3)),pov=mat('ant_pov',lambda nt,N:cut(nt,N,.62,1.,.22,0.,.8,.8,(.21,.050,.032)),(.6,.35,.28)),fuzz=mat('ant_fuzz',hr((.74,.60,.48),.6),(.9,.8,.6)))
def part(k,m,mats,c=None,hq=2,name=None,**kw):
    """mesh part with its hairs as children. hq 0: no hairs, 1: stiff hairs, 2: all"""
    z=npz('ant'); o=mesh('ant_'+k,z[k+'_v'],z[k+'_f'],c,mats[m],col=z[k+'_c'],**kw); t=k[:3] in('fem','tib','tar'); 
    if hq>0 and k+'_stiff' in z: hair('ant_%s_stiff'%k,z[k+'_stiff'],{'head':.0085,'mand':.0085}.get(k,.0065 if t else .0075),mats['stiff'],c=c,parent=o)
    if hq>1 and k+'_fine' in z: hair('ant_%s_fine'%k,z[k+'_fine'],.0032,mats['fine'],c=c,parent=o)
    return o
def gait(P,N,H,S,stride=5.,duty=.58,reach=1.,lift=.8,still=False,seed=0):
    """P body ground points, N normals, H headings (n,3), S(points)->(points on the surface, normals). Returns feet (n,6,3), on-ground flags. Legs: L1 L2 L3 R1 R2 R3."""
    n=len(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; s=s+np.arange(n)*1e-9; H=nz(H-N*(H*N).sum(1)[:,None]); Lf=np.cross(N,H); rs=np.random.RandomState(seed); F=np.zeros((n,6,3)); G=np.ones((n,6),bool); off0=[0,.5,0,.5,0,.5]; ph0=rs.rand()
    def at(q): 
        ex=np.where(q<0,q,0)+np.where(q>s[-1],q-s[-1],0); I=lambda A:np.stack([np.interp(q,s,A[:,i]) for i in range(3)],1); h=nz(I(H)); return I(P)+h*ex[:,None],h,nz(I(Lf))
    for j in range(6):
        x,y=REST[j%3]; x*=1.22*reach; y*=1.30*reach*(1 if j<3 else -1); jit=rs.randn(2)*.25
        def plant(k):                                  # footprint of cycle k: where the foot stands during stance k
            q=(k+duty/2-off0[j]-ph0)*stride; p,h,l=at(q); r=np.sin(k*12.9898+j*78.2)*.22; return S(p+h*(x+jit[0]+r)[:,None]+l*(y+jit[1])*np.ones((len(q),1)))
        if still: F[:,j]=S(P[:1]+H[:1]*(x+jit[0]*2)+Lf[:1]*(y+jit[1]*2))[0]; continue
        c=s/stride+off0[j]+ph0; k=np.floor(c); u=c-k; a,na=plant(k); b,nb=plant(k+1); w=np.clip((u-duty)/(1-duty),0,1); e=w*w*(3-2*w); F[:,j]=a+(b-a)*e[:,None]+na*(lift*np.sin(np.pi*w)**1.0)[:,None]; G[:,j]=u<=duty
    return F,G
def surf_z(h): 
    """surface function of a height field h(x,y)"""
    def S(p): z=h(p[:,0],p[:,1]); e=.4; gx=(h(p[:,0]+e,p[:,1])-h(p[:,0]-e,p[:,1]))/(2*e); gy=(h(p[:,0],p[:,1]+e)-h(p[:,0],p[:,1]-e))/(2*e); return np.c_[p[:,:2],z],nz(np.c_[-gx,-gy,np.ones(len(p))])
    return S
class Ant:
    def __init__(s,name,P,S,f0,H=None,scale=1.,hq=2,head=(0.,-50.),mand=0.,feel=1.,seed=0,still=False,hero_eye=False,stride=5.,hb=HB,gpitch=0.,body=None,c=None,sdir=(.80,.72,.55),fdir=(.55,.05,-.95),reach=1.):
        """P: body points over the frames (projected on the surface S). head=(yaw,pitch) in degrees (scalars or arrays); mand: 0 closed .. 1 open"""
        n=len(P); P=np.asarray(P,float); mats=_mats(); Pg,N=S(P); N=nz(N); ker=np.ones(9)/9; pad=lambda A:np.stack([np.convolve(np.pad(A[:,i],4,'edge'),ker,'valid') for i in range(3)],1); N=nz(pad(N))
        if H is None: H=np.gradient(pad(Pg),axis=0)
        H=np.broadcast_to(np.asarray(H,float),(n,3)); R=frame(H-N*(H*N).sum(1)[:,None],N); t=np.arange(n)+f0; w=wob(t,seed+40,1.,1.6); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Pg,axis=0),axis=1))]/(stride*scale)
        F,s.G=gait(Pg,N,H,S,stride*scale,reach=scale*reach,lift=.8*scale,still=still,seed=seed); s.F=F
        bob=.06*np.sin(T.TAU*2*d)+.05*w[:,0]; R=R@rot('z',.05*np.sin(T.TAU*d)+.02*w[:,1])@rot('y',.03*np.sin(T.TAU*2*d+1)+.02*w[:,2])
        if body is not None: R=R@rot('y',np.broadcast_to(np.radians(body[1]),(n,)))@rot('z',np.broadcast_to(np.radians(body[0]),(n,)))
        O=Pg+N*((hb+bob)*scale)[:,None]; W=lambda p:O+(R@np.asarray(p,float))*scale; s.parts={}; s.O,s.R,s.N=O,R,N
        def add(k,m,p,Rm,nm=None,**kw): o=part(k,m,mats,c,hq,**kw); o.scale=(scale,)*3; bake_xf(o,p,m2q(Rm),f0); s.parts[nm or k]=o; return o
        add('thor','body',O,R); Rg=R@rot('y',np.radians(gpitch)+.05*w[:,1]-.05); add('gast','gast',W(GAS),Rg)
        yaw,pit=np.radians(np.broadcast_to(head[0],(n,))),np.radians(np.broadcast_to(head[1],(n,))); Rh=R@rot('z',yaw+.10*w[:,0]*feel)@rot('y',pit+.05*w[:,1]*feel); hp=W(NECK)+(Rh@HEADC)*scale; hd=add('head','body',hp,Rh); s.head,s.hp,s.Rh=hd,hp,Rh
        mo=np.broadcast_to(np.asarray(mand,float),(n,))
        for sg in(1,-1):
            z=npz('ant'); e='eyeh' if hero_eye else 'eyel'; q=mesh('ant_'+e,z[e+'_v'],z[e+'_f'],c,mats['eye'],col=z[e+'_c'],parent=hd,loc=(.10,sg*1.10,.42),scale=(1,sg,1))
            if hero_eye: hair('ant_eyeh_hair',z['eyeh_hair'],.0022,mats['stiff'],c=c,parent=q)
            m=part('mand','body',mats,c,hq,parent=hd,loc=(.42,sg*.72,-1.36),scale=(1,sg,1)); bake_xf(m,None,m2q(rot('x',sg*(.05+.55*mo))),f0); s.parts['mand%d'%sg]=m
            for i in range(2 if hq else 0): q=part('palp','leg',mats,c,1,parent=hd,loc=(.35,sg*(.14+.16*i),-1.40)); bake_xf(q,None,m2q(np.repeat(rot('y',1.25+.2*i),n,0)@rot('z',sg*(.15+.25*w[:,i]))),f0)
            wa=wob(t,seed+(7 if sg>0 else 21),1.,2.2)*np.reshape(feel,(-1,1)); sd,fd=np.broadcast_to(np.asarray(sdir,float),(n,3)),np.broadcast_to(np.asarray(fdir,float),(n,3)); dirs=np.stack([sd[:,0]+.16*wa[:,0],sg*(sd[:,1]+.16*wa[:,1]),sd[:,2]+.22*wa[:,2]],1)
            up=np.broadcast_to((0,0,1.),(n,3)); Rs=Rh@frame(dirs,up); sp=hp+(Rh@(ANT_S*np.array((1,sg,1))))*scale; o=add('scape','leg',sp,Rs,f'scape{sg}'); tip=sp+Rs[:,:,0]*SCAPE*scale
            d2=np.stack([fd[:,0]+.25*wa[:,2],sg*(fd[:,1]+.30*wa[:,0]),fd[:,2]+.35*wa[:,1]],1); add('fun','leg',tip-Rs[:,:,0]*.05*scale,Rh@frame(d2,(1,0,0)),f'fun{sg}')
        for j in range(6):
            i=j%3; sg=1 if j<3 else -1; hip=W(np.array(HIP[i])*(1,sg,1)); ft=F[:,j]; FL,TL,TA=FEM[i]*scale,TIB[i]*scale,TAR[i]*scale; out=ft-hip; out-=N*(out*N).sum(1)[:,None]; ho=np.linalg.norm(out,axis=1)[:,None]; out=nz(out)
            an=ft-out*TA*.90+N*TA*.42; an=ft+nz(an-ft)*TA*.985; v=an-hip; D=np.linalg.norm(v,axis=1); Dm=(FL+TL)*.985; k=np.minimum(1,Dm/D); an=hip+v*k[:,None]; D=np.minimum(D,Dm); v=nz(v); aa=(D*D+FL*FL-TL*TL)/(2*D); hh=np.sqrt(np.maximum(FL*FL-aa*aa,1e-6)); pu=nz(N-v*(N*v).sum(1)[:,None]); kn=hip+v*aa[:,None]+pu*hh[:,None]
            add(f'fem{i}','leg',hip,frame(kn-hip,N),f'fem{j}'); add(f'tib{i}','leg',kn,frame(an-kn,N),f'tib{j}'); add(f'tar{i}','leg',an,frame(ft-an,N),f'tar{j}')
        s.parts['head']=hd
def carry(ant,o,p=(.62,0,-2.75),scale=1.,rot_=(.3,.2,.5)):
    """put object o between the mandibles of an ant"""
    o.parent=ant.head; o.location=p; o.rotation_euler=rot_; o.scale=(scale,)*3; return o
def surf_mesh(o):
    """surface function: nearest point on a mesh object (loc and rotation without parent)"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update(); M=o.matrix_world; me=o.data; v=[M@x.co for x in me.vertices]; b=BVHTree.FromPolygons(v,[tuple(q.vertices) for q in me.polygons])
    def S(p): r=[b.find_nearest(Vector(q)) for q in np.asarray(p,float)]; return np.array([list(q[0]) for q in r]),np.array([list(q[1]) for q in r])
    return S
def pov(cam,f0,n,amp=1.,seed=3,gain=1.,hq=2,elbow=(1.66,.16,-2.6),base=(.50,-1.70,-1.85),tip=(1.26,-1.02,-4.1),rate=1.4,scale=1.02,fill=0.,fcol=(1,.93,.84)):
    """the two antennae of the viewer, children of the camera (camera axes: x right, y up, -z forward)"""
    if fill: l=area('camfill',(0,7,8),(0,-2,-8),(9,6),fill,fcol); l.parent=cam
    mats=dict(_mats()); mats['fine']=mats['fuzz']; mats['stiff']=mats['fuzz']; t=np.arange(n)+f0
    for sg in(1,-1):
        w=wob(t,seed+(5 if sg>0 else 11),1.,rate)*amp; w2=wob(t,seed+(6 if sg>0 else 17),1.,rate*1.3)*amp; S=np.array((sg,1,1)); E=np.array(elbow)*S+w*(.10,.14,.10); B=np.array(base)*S+w*(.02,.02,.02); Tp=np.array(tip)*S+w*(.10,.14,.1)+w2*(.32,.34,.3)
        for k,a,b,ln in(('scape',B,E,SCAPE),('fun',E,Tp,FUN)):
            z=npz('ant'); o=mesh('ant_'+k,z[k+'_v'],z[k+'_f'],None,mats['pov'],col=z[k+'_c'],parent=cam); new=bpy.data.meshes.get('pov_'+k) is None; o.data=bpy.data.meshes.get('pov_'+k) or o.data.copy(); o.data.name='pov_'+k; H=np.concatenate([z[k+'_fine'],z[k+'_stiff']]).astype(float); H=H[:,:1]+(H-H[:,:1])*1.25; bd=lambda x:(.16*np.sin(np.pi*x/ln)+.05*np.sin(2*np.pi*x/ln) if k=='fun' else -.05*np.sin(np.pi*x/ln)); H[...,2]+=bd(H[...,0])
            if new: V=z[k+'_v'].copy(); V[:,2]+=bd(V[:,0]); o.data.vertices.foreach_set('co',V.ravel()); o.data.materials.clear(); o.data.materials.append(mats['pov']); o.data.update()
            hair('pov_%s_h'%k,H,.0036,mats['fuzz'],parent=o)
            d=b-a; l=np.linalg.norm(d,axis=1); bake_xf(o,a,m2q(frame(d,(0,1,.2))),f0); bake(o,'scale',np.c_[l/ln,np.full(n,scale),np.full(n,scale)],f0)
