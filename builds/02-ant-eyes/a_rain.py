"""Rain in slow motion: falling drops, crown splashes (thin wall with jets, ballistic droplets), beads on the ground"""
from kit import *; from a_plants import _ball
G=95.          # mm/s2 in film time: the ant sees time slowly (about 1/10 of true speed)
def water(name='water',col=(.96,.98,1,1),hz=False): return mat(name,lambda nt,N:N('MixShader',i_0=N('LightPath').outputs['Is Shadow Ray'],i_1=N('BsdfGlass',i_Color=col,i_Roughness=.0,i_IOR=1.33).outputs[0],i_2=N('BsdfTransparent',i_Color=(.90,.92,.94,1)).outputs[0]),(.6,.75,.85),hazed=hz)
def crown(): return mat('crownw',lambda nt,N:N('MixShader',i_0=N('LightPath').outputs['Is Shadow Ray'],i_1=N('MixShader',i_0=.08,i_1=N('MixShader',i_0=.82,i_1=N('BsdfGlass',i_Color=(.98,.99,1,1),i_Roughness=.0,i_IOR=1.22).outputs[0],i_2=N('MixShader',i_0=N('LayerWeight',i_Blend=.35).outputs['Fresnel'],i_1=N('BsdfTransparent',i_Color=(.93,.95,.97,1)).outputs[0],i_2=N('BsdfGlossy',i_Roughness=.06).outputs[0]).outputs[0]).outputs[0],i_2=N('BsdfTranslucent',i_Color=(.9,.95,1,1)).outputs[0]).outputs[0],i_2=N('BsdfTransparent',i_Color=(.93,.95,.97,1)).outputs[0]),(.7,.8,.9),hazed=False)
class Splash:
    """one crown at (x,y), time ts (frame), size s"""
    def __init__(s,i,x,y,z,ts,size,m,nu=240,nv=14):
        rs=np.random.RandomState(i+50); s.p=(x,y,z); s.ts,s.s=ts,size; s.nu=nu; a=np.linspace(0,T.TAU,nu,endpoint=False); k=rs.randint(17,24); s.a=a; s.jet=np.clip(np.cos(k*a+.8*np.sin(2*a+i)+.6*np.sin(3*a)),0,1)**3*(.6+.4*np.sin(5*a+i)); s.wv=.10*np.sin(3*a+i)+.06*np.sin(5*a+2*i); s.v=np.r_[np.linspace(0,1,nv),np.linspace(1,0,nv)]; s.side=np.r_[np.ones(nv),-np.ones(nv)]
        I=np.arange(nu*2*nv).reshape(nu,2*nv); A,B=I,np.roll(I,-1,0); f=np.stack([A,B,np.roll(B,-1,1),np.roll(A,-1,1)],-1).reshape(-1,4); s.d=Deform(f'crown{i}',s.pos(0),f,s.pos,crown())
        n=34; b=rs.rand(n)*T.TAU; sp=rs.uniform(9,24,n)*size**.5; el=rs.uniform(.55,1.25,n); s.dv=np.c_[np.cos(b)*np.cos(el),np.sin(b)*np.cos(el),np.sin(el)]*sp[:,None]; s.dr=rs.lognormal(-1.45,.45,n)*size**.5; s.d0=rs.uniform(0,.12,n); s.b=b; ob=_D.get('dropob') or mesh('dropob',*_ball(1.,n=14),coll('dropc',False),m); _D['dropob']=ob; Points(f'spray{i}',ob,s.spray)
    def pos(s,f):
        t=(f-s.ts)/30.; u=np.clip(t/.95,0,1); on=1. if 0<t<.95 else 0.; R=s.s*(.35+1.35*max(u,0)**.45); H=s.s*1.9*(u*(1-u)*4)**.8*(1-.25*u); v=s.v[None]; A=s.a[:,None]; j=s.jet[:,None]; hh=H*v*(1+.10*s.wv[:,None]*8*v)+H*.20*j*v**4; r=R*(1+s.wv[:,None]*v)*(1+.62*v**2+.06*j*v**6); th=s.s*(.030+.09*np.exp(-v*5)+.050*np.exp(-((v-.95)/.07)**2)*(1+1.2*j))*(1-.5*u); r=r+th*s.side[None]; z=hh+th*.3*(s.side[None]*0+v)
        if on==0: r,z=r*0+.001,z*0-3
        return np.stack([s.p[0]+r*np.cos(A),s.p[1]+r*np.sin(A),s.p[2]+z-.05*s.s*(v<.01)],-1).reshape(-1,3)
    def spray(s,f):
        t=(f-s.ts)/30.-.05-s.d0; on=t>0; t=np.maximum(t,0); p=np.array(s.p)+np.c_[np.cos(s.b),np.sin(s.b),0*s.b]*s.s*1.3+(0,0,s.s*.9)+s.dv*t[:,None]; p[:,2]-=G/2*t*t; land=p[:,2]<s.p[2]; p[:,2]=np.maximum(p[:,2],s.p[2]); r=s.dr*on*(1-.75*land); return p,None,np.c_[r,r,r*np.where(land,.4,1.12)]
def falling(name,hits,m,v=150.,tail=1.):
    """drops that end at the hits (x,y,z,frame,size)"""
    H=np.array(hits,float); ob=mesh('fall'+name,*_ball(1.,(1,1,1.12),18),coll('fc'+name,False),m)
    def fn(f): t=(H[:,3]-f)/30.; z=H[:,2]+np.maximum(t,0)*v; on=(t>0)&(t<2.2); return np.c_[H[:,0]-.03*(z-H[:,2]),H[:,1],z+H[:,4]*.5],None,H[:,4]*on
    return Points('falling'+name,ob,fn)
def streaks(name,n,lo,hi,seed,m,v=170.,r=(.18,.5)):
    rs=np.random.RandomState(seed); lo,hi=np.array(lo,float),np.array(hi,float); p=rs.uniform(lo,hi,(n,3)); s=rs.uniform(*r,n); ob=mesh('str'+name,*_ball(1.,(1,1,1.6),7),coll('sc'+name,False),m); vv=v*rs.uniform(.85,1.15,n)
    def fn(f): q=p.copy(); z=(q[:,2]-lo[2]-vv*f/30.)%(hi[2]-lo[2]); q[:,2]=lo[2]+z; q[:,0]+=.03*z; return q,None,s
    return Points('streaks'+name,ob,fn)
def beads(name,xy,h,s,ts,m):
    """flat drops on the ground; bead i appears at frame ts[i]"""
    xy=np.array(xy,float); s=np.asarray(s,float); ob=mesh('bead',*_ball(1.,(1,1,.62),18),coll('bdc',False),m); z=h(xy[:,0],xy[:,1])
    def fn(f): g=np.clip((f-ts)/5.,0,1); g=g*(1+.25*np.exp(-np.maximum(f-ts,0)/7.)*np.sin(np.maximum(f-ts,0)*1.1)); return np.c_[xy,z+s*.22],None,np.c_[s*g,s*g,s*g*(1-.12*(g-1))]
    return Points(name,ob,fn)
HITS=[(5.5,24.,1204,3.0),(-8.5,21.,1220,2.6),(12,34,1229,3.2),(-14,33,1241,2.9),(5.8,23.5,1254,2.6),(-5,40,1262,3.1),(17,31,1274,2.7),(-9.5,29,1285,3.0),(9,28,1297,2.8),(-20,45,1304,3.3),(-6.5,36,1315,2.9),(-10.5,28,1328,2.6),(12,36,1336,3.0),(7,45,1345,3.2),(-13,34,1354,2.9),(7.6,33,1362,2.8)]
