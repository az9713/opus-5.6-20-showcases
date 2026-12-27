"""Shot 5 props: meringue peaks, piping bag with steel tip, waffle cone, chocolate balls with rose petals, wooden stick."""
from kit import *
H=T.H
# ------------------------------------------------------------ meringue: r(z, angle) with a leaning axis
NZ,NA=110,72
def meringue(Rb,top,rt,body=1.45,seed=0,lean=(0,0),curl=0.,q=1.7):
    """Rb base radius, top height, rt radius of the thread at the top. Returns NZ*NA vertices around the origin"""
    u=np.linspace(0,1,NZ); u=np.where(u<.5,u*1.0,u); z=top*(u**.9); hb=body*Rb/1.7; zc=hb*.46
    rb=Rb*np.sqrt(np.clip(1-np.abs((z-zc)/(hb-zc+.25))**2.,0,1)); rb=np.where(z<zc,Rb*(1-.30*np.abs((zc-z)/zc)**2.),rb); rc=rt+(.95*Rb-rt)*np.clip(1-z/top,0,1)**q
    r=smax(rb,rc,np.clip(.8*rc,.02,.5*Rb/1.7)); end=np.sqrt(np.clip(1-((z-(top-max(rt,.03)))/max(rt,.03)).clip(0,1)**2,0,1)); r=r*end; r[-1]=0
    a=np.linspace(0,T.TAU,NA,endpoint=False); Z,A=np.meshgrid(z,a,indexing='ij'); R_=np.broadcast_to(r[:,None],Z.shape); c=np.stack([np.cos(A)*1.1,np.sin(A)*1.1,Z*.75+seed*7],-1); w=np.clip(R_/.5,0,1)
    R_=R_*(1+.10*perlin(c,30)*w)+w*(.055*np.sin(Z*5.2+A*1.0+seed+2.*perlin(c*.8,31))*ss(Z,hb*1.25,hb*.3))+.012*w*perlin(c*[3.5,3.5,6],32)
    k=(Z/max(top,.1))**2.2; X=np.cos(A)*R_+lean[0]*k*top+curl*ss(Z/top,.86,1.)**2*.25; Y=np.sin(A)*R_+lean[1]*k*top; return np.stack([X,Y,Z-curl*.10*ss(Z/top,.9,1.)],-1).reshape(-1,3)
def ring_faces(n,m): I,J=np.meshgrid(np.arange(n-1),np.arange(m),indexing='ij'); J2=(J+1)%m; return np.stack([I*m+J,I*m+J2,(I+1)*m+J2,(I+1)*m+J],-1).reshape(-1,4)
def m_mer():
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=6.,i_Detail=5.,i_Roughness=.6).outputs[0]; bp=N('Bump',i_Strength=.16,i_Distance=.03,i_Height=n)
        return N('BsdfPrincipled',i_Base_Color=srgb('F7F4EC'),i_Roughness=.42,i_Normal=bp.outputs[0],i_Subsurface_Weight=.55,i_Subsurface_Radius=(1.,.85,.7),i_Subsurface_Scale=.28,i_Specular_IOR_Level=.4)
    return mat('meringue',b,srgb('F7F4EC'))
# ------------------------------------------------------------ piping bag; origin = opening of the tip
def bag_shape(sq,L=15.):
    n,m=70,96; z=np.linspace(3.3,L,n); a=np.linspace(0,T.TAU,m,endpoint=False); Z,A=np.meshgrid(z,a,indexing='ij'); r=1.16+(Z-3.3)*.182; c=np.stack([np.cos(A)*1.2,np.sin(A)*1.2,Z*.22],-1)
    r=r*(1+.10*perlin(c+[0,0,sq*.15],50)*ss(Z,3.6,7))+.05*np.sin(A*5+2*perlin(c,51)*3)*ss(Z,5,11)-.16*sq*np.exp(-((Z-9.5)/2.2)**2)*(1+.5*np.cos(A*2)); r+=.05*np.exp(-((Z-3.45)/.12)**2)
    return np.stack([np.cos(A)*r,np.sin(A)*r,Z],-1).reshape(-1,3),n,m
def bag(squeeze,c=None):
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=1.1,i_Detail=4.).outputs[0]; w=N('TexNoise',i_Vector=g,i_Scale=24.,i_Detail=1.).outputs[0]; bp=N('Bump',i_Strength=.18,i_Distance=.04,i_Height=math_(N,'ADD',n,math_(N,'MULTIPLY',w,.12)))
        return N('BsdfPrincipled',i_Base_Color=srgb('F1EDE2'),i_Roughness=.38,i_Normal=bp.outputs[0],i_Subsurface_Weight=.4,i_Subsurface_Radius=(1.,.9,.7),i_Subsurface_Scale=.35,i_Coat_Weight=.25,i_Coat_Roughness=.2)
    V,n,m=bag_shape(0); s=Surf('bag',ring_faces(n,m),lambda f:(bag_shape(squeeze(f))[0],{}),mat('bag',b,srgb('F1EDE2')),c)
    k,q=40,96; z=np.linspace(0,3.7,k); a=np.linspace(0,T.TAU,q,endpoint=False); Z,A=np.meshgrid(z,a,indexing='ij'); r=.62+Z*.158; fl=.045*np.cos(A*12)*ss(Z,3.,.6)*ss(Z,-.1,.3); V=np.stack([np.cos(A)*(r+fl),np.sin(A)*(r+fl),Z],-1).reshape(-1,3)
    import a_hand; o=fast_mesh('tip',V,ring_faces(k,q),c,a_hand.m_steel(.20,'steel2')); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.06
    p=cyl('plug',.56,.3,c,m_mer(),32,loc=(0,0,.35)); return s
# ------------------------------------------------------------ waffle cone: axis +z from the point to the mouth
def cone(c=None,L=13.5,r0=.35,r1=3.1):
    n,m=520,560; z=np.linspace(0,L,n); a=np.linspace(0,T.TAU,m,endpoint=False); Z,A=np.meshgrid(z,a,indexing='ij'); r=r0+(r1-r0)*(Z/L); P=np.stack([np.cos(A)*r,np.sin(A)*r,Z],-1)
    sp=(A/T.TAU); wob=.10*perlin(P*.5,60); line=lambda x,w:np.exp(-((x-np.round(x))/w)**4); ring=line(Z/1.02+sp*.55+wob,.115); lon=line(A/T.TAU*18+.5*wob+Z*.02,.085*3.1/np.maximum(r,.9)*.62); rel=np.maximum(ring,lon); rel=rel*(1-.35*ss(perlin(P*1.4,61),.1,.4))
    seam=ss(np.abs((A/T.TAU-.30-Z*.012+.5)%1-.5),.05,.0); step=.20*ss(((A/T.TAU-.30-Z*.012)%1),.06,0.)
    rr=r+.085*rel+step+.03*fbm(P*1.1,4,62)+.010*fbm(P*7,3,63); rim=ss(Z,L-.02,L); Zz=Z+ss(Z,L-1.2,L)*(.16*fbm(P*[1.6,1.6,0],4,64)+.05*fbm(P*[7,7,0],2,65)); V=np.stack([np.cos(A)*rr,np.sin(A)*rr,Zz],-1)
    bake_=np.clip(.45+.9*fbm(P*[.35,.35,.35],3,66)+.25*ss(Z,L-1.5,L)+.18*fbm(P*3,3,67),0,1); out=V.reshape(-1,3); nin=60; zi=np.linspace(L,L-9,nin); Zi,Ai=np.meshgrid(zi,a,indexing='ij'); ri=r0+(r1-r0)*(Zi/L)-.24*ss(Zi,L+.02,L-.12)+0*Zi; ze=np.interp(zi,[L-1.2,L],[0,1])[:,None]*(V[-1,:,2]-L)[None]
    inn=np.stack([np.cos(Ai)*ri,np.sin(Ai)*ri,Zi+ze],-1).reshape(-1,3); W=np.r_[out,inn]
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; nn=N('TexNoise',i_Vector=g,i_Scale=6.,i_Detail=6.,i_Roughness=.7).outputs[0]; k=attr(N,'bake','Fac'); q=attr(N,'rel','Fac'); c=mixc(N,k,srgb('D9A469'),srgb('A8672F')); c=mixc(N,math_(N,'MULTIPLY',q,.55),c,srgb('E6BC86')); c=mixc(N,ramp(N,nn,(.55,G3(0)),(.75,G3(.5))),c,srgb('8A4F22'))
        pr=N('TexVoronoi',i_Vector=g,i_Scale=7.).outputs[0]; pit=ramp(N,pr,(.06,G3(1)),(.16,G3(0))); bp=N('Bump',i_Strength=.5,i_Distance=.04,i_Height=math_(N,'SUBTRACT',nn,math_(N,'MULTIPLY',pit,.7)))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.55,i_Normal=bp.outputs[0],i_Subsurface_Weight=.2,i_Subsurface_Radius=(1.,.5,.25),i_Subsurface_Scale=.15)
    return fast_mesh('cone',W,ring_faces(n+nin,m),c,mat('waffle',b,srgb('D9A469')),True,{'bake':np.r_[bake_.ravel(),np.full(len(inn),.75)].astype(np.float32),'rel':np.r_[rel.ravel(),np.zeros(len(inn))].astype(np.float32)})
# ------------------------------------------------------------ chocolate ball + petals; stick
def m_choc():
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=1.3,i_Detail=5.).outputs[0]; bp=N('Bump',i_Strength=.22,i_Distance=.08,i_Height=n); fr=N('TexNoise',i_Vector=g,i_Scale=2.2,i_Detail=6.).outputs[0]
        return N('BsdfPrincipled',i_Base_Color=mixc(N,ramp(N,fr,(.45,G3(0)),(.75,G3(.45))),srgb('3A1F17'),srgb('5A372C')),i_Roughness=.44,i_Specular_IOR_Level=.4,i_IOR=1.45,i_Normal=bp.outputs[0],i_Coat_Weight=.12,i_Coat_Roughness=.2)
    return mat('dark',b,srgb('2A1512'))
def petal(name,seed,c,m):
    rs=np.random.RandomState(seed); n=18; u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,n),indexing='ij'); w=np.sin(np.pi*np.clip(v*.93+.05,0,1))**.55*(.6+.3*v); x=u*w*.55; y=v*1.1; z=.35*u*u*w+.35*np.sin(v*2.6+rs.rand()*2)*.5+.22*perlin(np.stack([u*1.8,v*2.4,u*0+seed*3.],-1),seed%40)
    return fast_mesh(name,np.stack([x,y-.5,z],-1).reshape(-1,3),grid_faces(n,n),c,m)
def ball(r=2.3,seed=0,c=None,petals=26):
    def f(b,bm):
        b.ops.create_uvsphere(bm,u_segments=96,v_segments=60,radius=r)
        q=np.array([v.co[:] for v in bm.verts]); q*=(1+.035*fbm(q*.35+seed,2,90)[:,None]); q[:,2]=np.where(q[:,2]<0,q[:,2]*.88,q[:,2]*.95)
        for v,x in zip(bm.verts,q): v.co=x
    o=bm_obj('ball',f,c,m_choc(),180); rs=np.random.RandomState(seed+9); hid=coll('hidp'+str(seed),False); cols=['8E1746','B02A5C','C4557C','6E1038','C98A3C','A8602A']
    for i in range(petals):
        k=rs.randint(0,4) if rs.rand()<.72 else rs.randint(4,6); m=mat(f'petal{k}',lambda nt,N,k=k:N('BsdfPrincipled',i_Base_Color=srgb(cols[k]),i_Roughness=.6,i_Transmission_Weight=.0,i_Subsurface_Weight=.3,i_Subsurface_Scale=.05),srgb(cols[k])); p=petal(f'p{seed}{i}',seed*50+i,c,m)
        th=abs(rs.normal(0,.42)); ph=rs.uniform(0,6.28); n=Vector((math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th))); p.location=n*(r*.96+.05+.16*rs.rand()); p.rotation_mode='QUATERNION'; p.rotation_quaternion=n.to_track_quat('Z','Y')@Quaternion((0,0,1),rs.uniform(0,6.28))@Quaternion((1,0,0),rs.uniform(-.5,.9)); s=rs.uniform(.6,1.15) if k<4 else rs.uniform(.25,.5); p.scale=(s*.8,s*.8,s*.8)
    return o
def stick(c=None,L=9.,w=.62,h=.13):
    a=np.linspace(-math.pi/2,math.pi/2,17); e=np.c_[L/2+w*np.cos(a)*1.,w*np.sin(a)]; P=np.r_[e,-e]; n=len(P)
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; mp=N('Mapping',i_Vector=g); mp.inputs['Scale'].default_value=(.5,7,7); q=N('TexNoise',i_Vector=mp.outputs[0],i_Scale=2.,i_Detail=5.).outputs[0]; bp=N('Bump',i_Strength=.2,i_Distance=.02,i_Height=q)
        return N('BsdfPrincipled',i_Base_Color=mixc(N,q,srgb('EBCDA2'),srgb('CFA274')),i_Roughness=.6,i_Normal=bp.outputs[0],i_Subsurface_Weight=.15,i_Subsurface_Scale=.1)
    return bm_obj('stick',lambda B,bm:(lambda f:B.ops.translate(bm,vec=(0,0,h*2),verts=[v for v in B.ops.extrude_face_region(bm,geom=[f])['geom'] if isinstance(v,B.types.BMVert)]))(bm.faces.new([bm.verts.new((x,y,-h)) for x,y in P])),c,mat('wood',b,srgb('EBCDA2')),35,.05,3)
def show(a):
    if a=='meringue':
        for i,(x,kw) in enumerate(((-6,dict(Rb=1.8,top=1.5,rt=.6)),(-1,dict(Rb=1.8,top=2.6,rt=.3)),(4,dict(Rb=1.8,top=4.,rt=.07,lean=(.08,0),curl=1.)))): fast_mesh('m',meringue(seed=i,**kw)+[x,0,0],ring_faces(NZ,NA),None,m_mer())
        return (0,0,2),45
    if a=='bag': bag(lambda f:.5); return (0,0,6),60
    if a=='cone': cone(); return (0,0,7),60
    if a=='ball': ball(); o=stick(); o.location=(-5,-2,-1.5); return (-1,0,0),42
