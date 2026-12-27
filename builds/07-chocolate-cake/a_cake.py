"""The cake without glaze: rough sponge layer, smooth frosted mousse layer, crumbs, frost beads. Front is -y. phi=0 is the front, phi<0 the left."""
from kit import *
R,H=T.R,T.H; RF=.55; ZJ=2.75
def low(phi,z):
    """slow radius change of the cake (not a perfect cylinder); used by the glaze too"""
    p=np.stack([np.sin(phi)*R*.16,np.cos(phi)*R*.16,np.asarray(z)*.22],-1); return .20*fbm(p,2,11)+.05*fbm(p*4.1,2,12)
def joint(phi):
    x=np.stack([np.sin(phi)*R,np.cos(phi)*R,phi*0],-1); return ZJ+.30*fbm(x*.14,2,21)+.07*fbm(x*.9,3,22)
def columns(win,pitch):
    """angles: fine inside the window (degrees), coarse outside"""
    a,b=np.radians(win); n=int((b-a)*R/pitch); fine=np.linspace(a,b,n,endpoint=False); m=max(24,int((T.TAU-(b-a))*R/.35)); return np.r_[fine,np.linspace(b,a+T.TAU,m,endpoint=False)] if b-a<T.TAU-.01 else fine
def layer(kind,phi,pitch):
    zj=joint(phi)[:,None]; x3=np.stack([np.sin(phi)*R,-np.cos(phi)*R],-1)
    if kind=='sponge':
        n=int(2.8/pitch); u=np.r_[np.zeros(4),np.linspace(0,1,n),np.ones(8)][None]; ins=np.r_[[4,2,.8,.25],np.zeros(n),[.05,.12,.25,.5,1,2,5,9.9]][None]
        z=u*(zj-.02); r=R-ins
    else:
        n=int(2.4/pitch); m=14; q=np.linspace(0,math.pi/2,m)
        u=np.r_[np.zeros(5),np.linspace(0,1,n),np.ones(m+3)][None]; ins=np.r_[[3,1,.4,.16,.05],np.zeros(n),RF*(1-np.cos(q)),[2.,6,9.9]][None]
        up=np.r_[np.zeros(5+n),RF*np.sin(q),[RF]*3][None]; z=zj+u*(H-RF-zj)+up; r=R-ins
    z=np.broadcast_to(z,(len(phi),u.shape[1])).copy(); r=np.broadcast_to(r,z.shape).copy(); ph=np.broadcast_to(phi[:,None],z.shape); side=np.exp(-(ins/.3)**2)
    P=np.stack([np.sin(ph)*R,-np.cos(ph)*R,z],-1); r+=low(ph,z)*side; stain=np.zeros(z.shape,np.float32); up=(z-0)/(zj)
    if kind=='sponge':
        rough=.16*fbm(P*[.7,.7,1.1],3,31)+.09*fbm(P*[1.5,1.5,3.2]+.5*perlin(P*.8,34)[...,None],3,32,.45)+.016*fbm(P*8,3,33,.55)
        c1=cells(P*[1.05,1.05,1.5]+.35*np.stack([perlin(P*2,41),perlin(P*2,42),perlin(P*2,43)],-1),144); gate=ss(perlin(P*.6,45),-.02,.25); hole=ss(.34-c1,0,.2)*gate
        c2=cells(P*4.2,46); hole2=ss(.27-c2,0,.14)*ss(perlin(P*1.1,47),.08,.3)
        chip=ss((perlin(P*[1.5,1.5,1.9],48)+.34*fbm(P*4.5,3,53)-.03),.12,.38)*ss(up,.86,1.)          # broken pieces under the joint
        edge=ss(up,.05,0)*(.12+.22*np.abs(fbm(P*5,3,49)))+ss(up,.965,1.)*(.05+.25*np.abs(fbm(P*4,3,50)))
        r+=(rough-.36*hole-.09*hole2-.45*chip-edge)*side-.01; z+=.05*fbm(P*4,3,51)*ss(up,.1,0)
        stain=np.clip(.85*ss(fbm(P*[.55,.55,1.5],4,52),.02,.30)+.55*hole+.5*hole2+.9*chip,0,1)
    else:
        lowedge=ss(z-zj,.16,0.); r+=(.022*fbm(P*[.8,.8,1.6],3,61)+.006*fbm(P*14,3,62)-lowedge*(.02+.24*np.abs(fbm(P*5.5,4,63))))*side; z+=lowedge*side*.10*fbm(P*6,3,64)
        chip=ss((perlin(P*[1.5,1.5,1.9],48)+.34*fbm(P*4.5,3,53)-.03),.16,.4)*ss(z-zj,.30,0); r-=.30*chip*side; stain=np.clip(chip+lowedge*.35*ss(perlin(P*3,65),0,.3),0,1)
    V=np.stack([np.sin(ph)*r,-np.cos(ph)*r,z],-1).reshape(-1,3); return V,grid_faces(len(phi),z.shape[1],True),stain.ravel()
def m_sponge():
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=1.1,i_Detail=6.,i_Roughness=.62).outputs[0]; n2=N('TexNoise',i_Vector=g,i_Scale=9.,i_Detail=5.,i_Roughness=.7).outputs[0]; n3=N('TexNoise',i_Vector=g,i_Scale=34.,i_Detail=3.).outputs[0]
        st=attr(N,'stain','Fac'); c=mixc(N,ramp(N,n,(.42,G3(0)),(.66,G3(1))),srgb('FFF3DE'),srgb('F3CFB4')); c=mixc(N,math_(N,'MULTIPLY',st,.62),c,srgb('C89A74'))
        c=mixc(N,ramp(N,n2,(.66,G3(0)),(.78,G3(.45))),c,srgb('B98658')); v=N('TexVoronoi',i_Vector=g,i_Scale=3.1); c=mixc(N,ramp(N,v.outputs[0],(.04,G3(.6)),(.09,G3(0))),c,srgb('8A5A34'))
        h=math_(N,'ADD',math_(N,'MULTIPLY',n2,.7),math_(N,'MULTIPLY',n3,.35)); bp=N('Bump',i_Strength=.3,i_Distance=.03,i_Height=h)
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.62,i_Specular_IOR_Level=.35,i_Normal=bp.outputs[0],i_Subsurface_Weight=.5,i_Subsurface_Radius=(1.,.8,.6),i_Subsurface_Scale=.25)
    return mat('sponge',b,srgb('F1EADA'))
def m_mousse():
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=.8,i_Detail=5.,i_Roughness=.6).outputs[0]; n2=N('TexNoise',i_Vector=g,i_Scale=26.,i_Detail=5.,i_Roughness=.75).outputs[0]
        fr=N('TexVoronoi',i_Vector=g,i_Scale=17.).outputs[0]; pat=N('TexNoise',i_Vector=g,i_Scale=.9,i_Detail=3.).outputs[0]
        spots=math_(N,'MULTIPLY',ramp(N,fr,(.10,G3(1)),(.24,G3(0))),ramp(N,pat,(.44,G3(0)),(.60,G3(1))))
        c=mixc(N,ramp(N,n,(.35,G3(0)),(.7,G3(1))),srgb('DCC6B9'),srgb('CFB5A8')); c=mixc(N,math_(N,'MULTIPLY',spots,.55),c,srgb('EFE8E2')); c=mixc(N,math_(N,'MULTIPLY',attr(N,'stain','Fac'),.6),c,srgb('A87F62'))
        h=math_(N,'ADD',math_(N,'MULTIPLY',n2,.30),math_(N,'MULTIPLY',spots,.9)); bp=N('Bump',i_Strength=.5,i_Distance=.022,i_Height=h)
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.42,i_Specular_IOR_Level=.4,i_Normal=bp.outputs[0],i_Subsurface_Weight=.3,i_Subsurface_Radius=(1.,.6,.45),i_Subsurface_Scale=.12,i_Sheen_Weight=.12)
    return mat('mousse',b,srgb('CDB9AD'))
def lump(name,r,seed,c,m,cuts=9,sub=3,rough=.12):
    """irregular chopped piece: sphere cut by random planes + noise"""
    rs=np.random.RandomState(seed)
    def f(b,bm):
        b.ops.create_icosphere(bm,subdivisions=sub,radius=1); q=np.array([v.co[:] for v in bm.verts]); n=rs.normal(size=(cuts,3)); n/=np.linalg.norm(n,axis=1)[:,None]; h=rs.uniform(.50,.92,cuts)
        for a,k in zip(n,h): d=q@a-k; q-=np.maximum(d,0)[:,None]*a
        q*=1+rough*fbm(q*2.2+seed,4,seed%50)[:,None]*2; q*=np.array([1.15,.9,.8])*r
        for v,x in zip(bm.verts,q): v.co=x
    return bm_obj(name,f,c,m,180)
def scatter(name,objs,P,Rt,S,c=None,seed=0):
    """static instances split over a list of objects"""
    k=np.random.RandomState(seed).randint(0,len(objs),len(P))
    for i,o in enumerate(objs):
        w=k==i
        if w.any(): Points(f'{name}{i}',o,lambda f,w=w:(P[w],Rt[w],S[w]),None,c,static=True)
def build(win=(-75,75),pitch=.02,frost=16000,crumbs=700):
    phi=columns(win,pitch); hid=coll('hid',False); out=[]
    for k,m in(('sponge',m_sponge()),('mousse',m_mousse())):
        V,F,st=layer(k,phi,pitch); out.append(fast_mesh(k,V,F,None,m,True,{'stain':st}))
    rs=np.random.RandomState(5); a,b=np.radians(win)
    if frost:                                       # ice beads on the mousse, 0.1 to 0.35 mm
        n=frost*3; ph=rs.uniform(a,b,n); z=rs.uniform(ZJ+.1,H-RF,n); keep=perlin(np.stack([ph*R*.7,z*.9,z*0],-1),71)+.35*perlin(np.stack([ph*R*4,z*4,z*0],-1),72)>rs.uniform(-.12,.38,n); ph,z=ph[keep][:frost],z[keep][:frost]
        sd=rs.lognormal(math.log(.0105),.45,len(ph)); r=R+low(ph,z)+.012*1; P=np.stack([np.sin(ph)*r,-np.cos(ph)*r,z],-1)
        ice=mat('ice',lambda nt,N:N('BsdfPrincipled',i_Base_Color=srgb('EDE4DC'),i_Roughness=.18,i_Subsurface_Weight=.0,i_Coat_Weight=.5)); o=sphere('bead',1,hid,ice,10,6); Points('frost',o,lambda f:(P,None,np.stack([sd,sd,sd],-1)),None,None,static=True)
    if crumbs:                                      # loose crumbs on the joint, in front of the base and on the sponge
        mc=mat('crumb',lambda nt,N:N('BsdfPrincipled',i_Base_Color=mixc(N,N('ObjectInfo').outputs['Random'],srgb('EADFC8'),srgb('C99B6B')),i_Roughness=.7,i_Subsurface_Weight=.2,i_Subsurface_Scale=.05)); L=[lump(f'cr{i}',1,100+i,hid,mc,6,2,.3) for i in range(4)]
        n=crumbs; ph=rs.uniform(a,b,n); w=rs.rand(n); zj=joint(ph); z=np.where(w<.45,zj+rs.normal(0,.03,n),np.where(w<.75,rs.uniform(.0,.06,n),rs.uniform(.1,1,n)*zj)); sd=rs.lognormal(math.log(.028),.5,n); r=R+low(ph,z)+np.where(w<.45,-.03,np.where(w<.75,rs.uniform(-.05,.25,n),.0))
        scatter('crumbs',L,np.stack([np.sin(ph)*r,-np.cos(ph)*r,z],-1),rs.uniform(0,6.28,(n,3)),np.repeat(sd[:,None],3,1),None,3)
    return out
