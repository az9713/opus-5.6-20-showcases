"""Presser foot and needle of a sewing machine. Unit = metre before the scale FS. Origin = needle hole on the lower face of the sole, toes point to +Y."""
from kit import *
def sole(c,m):
    """two toes with a slot; the front bends up. Skin over a grid in (x,y), thickness 9"""
    ys=np.concatenate([np.linspace(-190,-60,14),np.linspace(-52,235,44)]); out=[]
    def zc(y): return np.where(y>120,((y-120)/115.)**2*46,0)
    for sg in(-1,1):
        R=[]
        for y in ys:
            wo=100-(np.clip((y-150)/85,0,1)**2.2*46)-np.clip((-150-y)/40,0,1)**2*22; wi=16 if y>-40 else 0; wi=wi+np.clip((y-170)/65,0,1)**2*20; th=11 if y<100 else 11-3*(y-100)/135
            e=1.6; p=[(wi,0),(wi+e,-e*.0),(wo-e,0),(wo,e),(wo,th-e),(wo-e,th),(wi+e,th),(wi,th-e)]; dz=zc(y); R.append([(sg*a,y,b+dz) for a,b in p])
        R=np.array(R); R=R if sg>0 else R[:,::-1]; out.append(loft(f'toe{sg}',R[::1],c,m,True,30))
    return out
def build():
    c=coll('sewing',False); S=90.
    st=worn('s_steel',(.60,.61,.63),.2,1.,S,.9,.16); br=worn('s_brushed',(.50,.51,.53),.27,1.,S,1.1,.2,aniso=.7); dk=worn('s_dark',(.30,.31,.33),.33,1.,S,.8,.35); nd=worn('s_needle',(.68,.69,.71),.12,1.,S,.6,.08)
    sole(c,st); box('bridge',(62,46,9),c,st,2.5,off=(0,-62,15)); 
    for x in(-1,1): box(f'ear{x}',(8,40,52),c,st,3,loc=(x*30,-62,40)); screw(f'es{x}',9,c,dk,(x*34,-62,52),(x,0,0))
    p=cyl('pin',6,78,c,dk,32,bevel=1); p.location=(0,-62,52); p.rotation_euler=(0,math.pi/2,0)
    # ankle: bent plate from the pin up to the block
    R=[]; 
    for y,z,w,t in((-62,36,24,9),(-62,62,24,9),(-66,82,26,9),(-78,104,30,10),(-88,124,36,14),(-90,150,38,20)): R.append([(a,y+b,z) for a,b in((-w,-t),(w,-t),(w,t),(-w,t))])
    o=loft('ankle',R,c,st,True,60); b=o.modifiers.new('b','BEVEL'); b.width=2.5; b.segments=3; b.limit_method='ANGLE'
    box('block',(92,84,128),c,st,7,off=(0,-90,205)); lathe('blockring',[(38,268),(41,270),(41,276),(36,279)],c,dk,64,loc=(0,-90,0))
    lathe('bar',[(32,270),(32,1700)],c,br,96,loc=(0,-90,0))
    # knurled screw, side +X
    a=np.linspace(0,T.TAU,288,endpoint=False); kn=lambda r,k:np.c_[(r-1.6*(np.arange(288)%4<2)*k)*np.cos(a),(r-1.6*(np.arange(288)%4<2)*k)*np.sin(a)]
    o=loft('knurl',[np.c_[kn(r,k),np.full(288,z)] for r,k,z in((30,0,0),(33,0,3),(35,1,5),(35,1,27),(33,0,30),(24,0,31),(23,0,29))],c,br,True,30); align(o,(46,-90,205),(1,0,0)); q=box('knslot',(50,7,6),c,simple('slotdark',(.01,.01,.01),.6),0,(0,0,28)); align(q,(46,-90,205),(1,0,0)); q.rotation_quaternion=q.rotation_quaternion@Quaternion((0,0,1),.7)
    o=cyl('thumb',6.5,92,c,st,32,bevel=1.5); o.location=(-72,-104,92); o.rotation_euler=(0,math.pi/2,.25); o=lathe('thumbh',[(12,0),(14,2),(14,14),(11,17)],c,dk,48); align(o,(-112,-114,92),(-1,-.25,0))
    # needle, moves alone: own collection, origin = tip
    n=coll('needle',False); lathe('nd',[(.3,0),(2.6,12),(5.6,34),(6.6,60),(7,90),(7,270),(8,280),(12,300),(12,420)],n,nd,48)
    ey=box('eye',(5.2,30,17),n,simple('eyeblack',(.004,.004,.004),.9),2.4,(0,0,52)); box('groove',(3,3,215),n,dk,1,off=(0,6.2,165))
    lathe('nclamp',[(25,395),(27,398),(27,470),(24,474)],n,st,64); lathe('nbar',[(20,470),(22,474),(22,1900)],n,br,96); o=lathe('nscrew',[(7,0),(7,22),(13,22),(14,24),(14,40),(12,42)],n,dk,48); align(o,(24,0,434),(1,.15,0)); o=torus('nguide',9,2,n,st,48,10); align(o,(0,32,404),(0,0,1))
    r=coll('all_sewing',False); inst(c,'f',into=r); inst(n,'n',loc=(0,0,-10),into=r); build.parts=(c,n); return r
def rope(P,r,turn=34.,nseg=8,ph=0.):
    """3 twisted strands around the path P (k,3). returns V (3*k*nseg,3), F"""
    k=len(P); t=np.gradient(P,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-6); up=np.array([.13,.21,.97]); a=np.cross(t,up); a/=np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-6); b=np.cross(t,a); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    V=[]; q=np.arange(nseg)*T.TAU/nseg
    for s in range(3):
        th=l/turn*T.TAU+s*T.TAU/3+ph; c=P+(a*np.cos(th)[:,None]+b*np.sin(th)[:,None])*r*.52; rr=r*.58; V.append((c[:,None]+rr*(a[:,None]*np.cos(q)[None,:,None]+b[:,None]*np.sin(q)[None,:,None])).reshape(-1,3))
    F=[]; i=np.arange(k-1)[:,None]*nseg; j=np.arange(nseg)[None]; f=np.stack([i+j,i+(j+1)%nseg,i+nseg+(j+1)%nseg,i+nseg+j],-1).reshape(-1,4); return np.concatenate(V),np.concatenate([f+s*k*nseg for s in range(3)])
def threadmat():
    def b(nt,N):
        p=pos(nt); n=noise(nt,p,.6,5,.7); w=N('TexWave',i_0=p,i_Scale=.5,i_Distortion=2.); return N('BsdfPrincipled',i_Base_Color=mixc(nt,n,(.30,.008,.006),(.62,.03,.02)),i_Roughness=.75,i_Sheen_Weight=.35,i_Normal=bump(nt,M_(nt,'ADD',n,M_(nt,'MULTIPLY',w.outputs[1],.6)),.5,1.2))
    return mat('thread',b,(.6,.03,.02,1))
