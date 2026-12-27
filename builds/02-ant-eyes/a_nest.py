"""The nest: soil tunnel, straw fibres, roots with root hairs, cocoons, larvae"""
from kit import *; import a_stones as st
def n3(seed,amps,scales):
    rs=np.random.RandomState(seed); W=[]
    for a,s in zip(amps,scales):
        for _ in range(8): k=nz(rs.randn(3))*T.TAU/s*rs.uniform(.7,1.4); W.append((a/2.8,k,rs.rand()*T.TAU))
    return lambda p:sum(a*np.sin(p@k+q) for a,k,q in W)
def tunnel(name,axis,R,y0,y1,m,nu=130,nv=260,flat=.62,seed=1,amp=(.9,.5,.22),sc=(9,3.6,1.5),stones=900,ssz=(.25,1.3),rock=None):
    """tube around the curve axis(y)->(x,z); returns wall(y,a)->points and the floor height function"""
    nf=n3(seed,amp,sc)
    def wall(y,a):
        y,a=np.broadcast_arrays(np.asarray(y,float),np.asarray(a,float)); ax=axis(y); r=R(y) if callable(R) else R+0*y; ca,sa=np.cos(a),np.sin(a); d=np.stack([ca,0*ca,sa],-1); lo=np.where(sa<-flat,-flat/np.minimum(sa,-1e-3),1.); base=np.stack([ax[0]+0*ca,y,ax[1]+0*ca],-1); p=base+d*(r*lo)[...,None]; return p+d*(nf(p)*np.where(sa<-.4,.45,1.))[...,None]
    y=np.linspace(y0,y1,nv); a=np.linspace(0,T.TAU,nu,endpoint=False); A,Y=np.meshgrid(a,y,indexing='ij'); v=wall(Y,A); I=np.arange(nu*nv).reshape(nu,nv); B=np.roll(I,-1,0); f=np.stack([I[:,:-1],I[:,1:],B[:,1:],B[:,:-1]],-1).reshape(-1,4); mesh(name,v.reshape(-1,3),f,None,m)
    rs=np.random.RandomState(seed); yy,aa=rs.uniform(y0,y1,stones),rs.rand(stones)*T.TAU; p=wall(yy,aa); c=_D.get('shnest') or st.shapes(rock,range(40)); _D['shnest']=c; s=rs.lognormal(math.log((ssz[0]*ssz[1])**.5),.5,stones).clip(*ssz)
    Points(name+'st',c,(p,rs.uniform(-3,3,(stones,3)),s[:,None]*rs.uniform(.75,1.1,(stones,3))),idx=rs.randint(40,size=stones),col=st.EARTH[rs.randint(6,size=stones)]*rs.uniform(.6,1.4,(stones,1)))
    def floor(x,y):
        x,y=np.asarray(x,float),np.asarray(y,float); ax=axis(y); r=R(y) if callable(R) else R+0*y; a=np.arctan2(-flat*r,x-ax[0]); 
        for _ in range(3): q=wall(y,a); a=np.arctan2(q[...,2]-ax[1],x-ax[0])
        return wall(y,a)[...,2]
    return wall,floor
def straw(): 
    def b(nt,N):
        uv=N('UVMap').outputs[0]; mp=N('Mapping'); nt.links.new(uv,mp.inputs[0]); mp.inputs['Scale'].default_value=(14,.5,1); n=N('TexNoise',i_Vector=mp.outputs[0],i_Scale=1.5,i_Detail=5.); c=ramp(N,n.outputs[0],(.28,(.20,.105,.05)),(.5,(.52,.35,.18)),(.72,(.78,.62,.38))); return N('MixShader',i_0=.35,i_1=N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.45,i_Normal=N('Bump',i_Strength=.7,i_Distance=.05,i_Height=n.outputs[0]).outputs[0]).outputs[0],i_2=N('BsdfTranslucent',i_Color=c).outputs[0])
    return mat('straw',b,(.7,.45,.2))
def strawhair(): return mat('strawhair',lambda nt,N:N('MixShader',i_0=.5,i_1=N('BsdfPrincipled',i_Base_Color=(.74,.56,.36,1),i_Roughness=.4).outputs[0],i_2=N('BsdfTranslucent',i_Color=(.86,.66,.42,1)).outputs[0]),(.8,.6,.3))
def bundle(name,a,b,w,seed,frays=70):
    """a dry fibre from a to b (its tip b is split into fine threads)"""
    rs=np.random.RandomState(seed); a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); t=np.linspace(0,1,40)[:,None]; side=nz(np.cross(b-a,(.2,.3,1))); up=nz(np.cross(side,b-a)); P=a+(b-a)*t+side*np.sin(t*3+seed)*L*.05+up*np.sin(t*2.2+seed*2)*L*.06; u=np.linspace(-1,1,9); W=w*np.clip((1-t)*2.2,.0,1)**.5*(1+.15*np.sin(t*23+seed)); v=P[:,None]+side[None,None]*(W*u)[...,None]+up[None,None]*(W*(.35*u*u+.10*np.sin(u*9+t*6)))[...,None]; I=np.arange(360).reshape(40,9); f=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    mesh(name,v.reshape(-1,3),f,None,straw(),uv=np.c_[np.tile(u,40),np.repeat(t[:,0]*L,9)]); n=frays; i=rs.beta(4,1.6,n); q=(i*39).astype(int); r=P[q]+side*(W[q]*rs.uniform(-1,1,(n,1))); d=nz(b-a)+side*rs.normal(0,.35,(n,1))+up*rs.normal(0,.35,(n,1)); k=np.linspace(0,1,7)[None,:,None]; ln=L*rs.uniform(.12,.42,(n,1,1)); hair(name+'h',r[:,None]+ln*(d[:,None]*k+(side*rs.normal(0,.35,(n,1))+up*rs.normal(-.1,.35,(n,1)))[:,None]*k*k),rs.uniform(.010,.034,n),strawhair(),r1=.35)
def threads(name,lo,hi,n,seed,L=(6,22),r=(.008,.03)):
    rs=np.random.RandomState(seed); p=rs.uniform(lo,hi,(n,3)); d=nz(rs.randn(n,3)*(1,.6,.5)); c=rs.randn(n,3)*.5; k=np.linspace(-.5,.5,9)[None,:,None]; ln=rs.uniform(*L,(n,1,1)); hair(name,p[:,None]+ln*(d[:,None]*k+c[:,None]*(k*k)+.06*np.sin(k*14+rs.rand(n,1,3)*6)),rs.uniform(*r,n),strawhair(),r1=.5)
def grub_mat(): return mat('grub',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.80,.62,.40,1),i_Subsurface_Weight=1.,i_Subsurface_Radius=(1.,.55,.3),i_Subsurface_Scale=.9,i_Roughness=.32,i_Coat_Weight=.35,i_Coat_Roughness=.15,i_Normal=N('Bump',i_Strength=.25,i_Distance=.05,i_Height=N('TexNoise',i_Vector=N('TexCoord').outputs['Object'],i_Scale=6.,i_Detail=4.).outputs[0]).outputs[0]),(.85,.7,.5))
def grub(name,loc,rot_,s,f=None,f0=0,seed=0,bend=2.6,hairy=True):
    """larva: curled body with 12 segments; it moves slowly when f is given"""
    n,k=90,30; t=.5-.5*np.cos(np.linspace(0,1,n)*np.pi); R=(.002+.62*np.sin(np.pi*np.clip(t,0,1))**.5*(1-.35*t))*(1+.075*np.abs(np.sin(t*12*np.pi)))
    def pos(fr): 
        b=bend+(.22*np.sin(fr/30*2.1+seed)+.10*np.sin(fr/30*4.7+seed*2) if f is not None else 0); a=b*(t-.5)+.25*np.sin(3*t+(fr/30*1.7 if f is not None else 0)+seed); d=np.stack([np.cos(a),0*a,np.sin(a)],1)*4.2*np.gradient(t)[:,None]; P=np.cumsum(d,0); P-=P.mean(0); return tubemesh(P,R,k)
    v,fa,uv=pos(f0); m=grub_mat()
    if f is None: o=mesh(name,v,fa,None,m,loc=loc,rot=rot_,scale=s)
    else: o=Deform(name,v,fa,lambda fr:pos(fr)[0],m).o; o.location=loc; o.rotation_euler=rot_; o.scale=(s,)*3
    if hairy:
        rs=np.random.RandomState(seed); i=rs.randint(k*4,len(v)-k*4,260); c=v.reshape(n,k,3).mean(1)[i//k]; d=nz(v[i]-c); hair('grubh%d'%seed+name,v[i][:,None]+np.linspace(0,1,4)[None,:,None]*(d*rs.uniform(.12,.3,(260,1)))[:,None],.006,mat('grubhair',lambda nt,N:N('BsdfTranslucent',i_Color=(.95,.85,.7,1)),(.9,.8,.7)),parent=o)
    return o
def cocoon(name,loc,rot_,s,seed=0,L=1.55):
    """silk cocoon with loose threads"""
    from a_plants import _ball
    m=mat('cocoon',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.62,.44,.25,1),i_Subsurface_Weight=.7,i_Subsurface_Radius=(1.,.5,.25),i_Subsurface_Scale=.8,i_Roughness=.7,i_Normal=N('Bump',i_Strength=.7,i_Distance=.10,i_Height=N('TexNoise',i_Vector=N('TexCoord').outputs['Object'],i_Scale=7.,i_Detail=6.,i_Distortion=1.5).outputs[0]).outputs[0]),(.75,.6,.4))
    o=mesh('cocoon',*_ball(1.,(1,1,L),40),None,m,loc=loc,rot=rot_,scale=s); 
    if bpy.data.hair_curves.get('cocoonh') is None:
        rs=np.random.RandomState(5); q=[]
        for i in range(1100): a,b=nz(rs.randn(2,3)); k=np.linspace(0,1,9)[:,None]; w=rs.uniform(.25,.9); p=nz(a*np.cos(k*w)+nz(b-a*(a@b))*np.sin(k*w)); q.append(p*(1.0+.035*rs.rand()+.10*rs.rand()**3*np.sin(k*np.pi))*(1,1,L))
        q=np.array(q)
    else: q=None
    hair('cocoonh',q,.0085,mat('silk',lambda nt,N:N('MixShader',i_0=.55,i_1=N('BsdfPrincipled',i_Base_Color=(.80,.62,.40,1),i_Roughness=.45).outputs[0],i_2=N('BsdfTranslucent',i_Color=(.9,.72,.5,1)).outputs[0]),(.9,.75,.5)),r1=1.,parent=o); return o
def root(name,P,r,seed=0,hairs_=500,hl=(1.2,3.2),red=True):
    rs=np.random.RandomState(seed); v,f,uv=tubemesh(P,r,12); mesh(name,v,f,None,mat('root%d'%red,lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.30,.045,.022,1) if red else (.50,.36,.22,1),i_Roughness=.45,i_Subsurface_Weight=.4,i_Subsurface_Radius=(1,.2,.1),i_Subsurface_Scale=.4,i_Normal=N('Bump',i_Strength=.6,i_Distance=.06,i_Height=N('TexNoise',i_Vector=N('TexCoord').outputs['Object'],i_Scale=5.,i_Detail=4.).outputs[0]).outputs[0]),(.4,.08,.05)),uv=uv)
    if hairs_: i=rs.randint(0,len(v),hairs_); d=nz(v[i]-np.repeat(P,12,0)[i])+rs.randn(hairs_,3)*.25; k=np.linspace(0,1,7)[None,:,None]; ln=rs.uniform(*hl,(hairs_,1,1)); hair(name+'h',v[i][:,None]+ln*(d[:,None]*k+(rs.randn(hairs_,3)*.25+(0,0,-.25))[:,None]*k*k),.011,mat('roothair',lambda nt,N:N('MixShader',i_0=.6,i_1=N('BsdfPrincipled',i_Base_Color=(.80,.84,.92,1),i_Roughness=.35).outputs[0],i_2=N('BsdfTranslucent',i_Color=(.85,.9,1.,1)).outputs[0]),(.85,.88,.95)),r1=.3)
def demo(): grub('g',(-3,0,1.3),(1.57,0,0),1.); cocoon('c',(1.5,0,1.7),(0,.4,.3),1.6); bundle('b',(-7,3,1),(6,4,3),.8,2); root('r',np.stack([np.linspace(5,7,30),np.linspace(-3,3,30),np.linspace(0,7,30)],1),.18); return 0,0,2,19,.25
