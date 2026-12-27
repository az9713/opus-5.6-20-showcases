"""Invented hand with forearm (signed distance function -> mesh), offset spatula, and the person: white shirt, dark green apron.
Hand frame: the handle lies on the y axis, blade side at -y, palm above (+z)."""
from kit import *
def caps(p,a,b,ra,rb):
    a,b=np.array(a,np.float32),np.array(b,np.float32); ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-a-t[:,None]*ab,axis=1)-(ra+(rb-ra)*t)
FING={'index':[(-.5,7.4,2.35),(-.55,3.7,2.95),(-.3,1.5,2.25),(-.1,-.15,1.45)],'middle':[(1.4,7.8,2.55),(2.55,4.6,2.05),(2.15,3.3,.1),(.75,3.6,-1.15)],'ring':[(3.1,8.6,2.25),(4.1,5.7,1.35),(3.4,4.8,-.7),(1.9,5.3,-1.65)],'little':[(4.35,9.8,1.6),(5.1,7.3,.5),(4.4,6.5,-1.1),(3.0,6.9,-1.6)]}
RAD={'index':(.95,.84,.74,.62),'middle':(.98,.86,.76,.64),'ring':(.93,.82,.72,.61),'little':(.82,.70,.62,.53)}
THUMB=[(-1.9,12.2,1.1),(-2.75,8.6,.35),(-2.1,5.7,.05),(-1.45,3.4,.25)]; TR=(1.35,1.08,.92,.72)
WR,ELB=(1.1,16.6,2.7),(1.5,41.,9.5)
def hand_sdf(p):
    d=caps(p*np.array([1,1,1.22],np.float32),(1.1,16.2,2.9*1.22),(1.3,40.,9.6*1.22),2.35,3.9)
    palm=None
    for k,(j,r) in enumerate(zip(FING.values(),(1.2,1.25,1.2,1.05))):
        q=caps(p,(WR[0]+(k-1.5)*.75,15.2,2.55),j[0],1.55,r); palm=q if palm is None else smin(palm,q,.9)
    d=smin(d,palm,2.2); d=smin(d,caps(p,(-.4,14.6,1.7),THUMB[0],1.6,1.45),1.4)
    for k,(n,j) in enumerate(FING.items()):
        r=RAD[n]; f=caps(p,j[0],j[1],r[0],r[1]); f=smin(f,caps(p,j[1],j[2],r[1],r[2]),.22); f=smin(f,caps(p,j[2],j[3],r[2],r[3]),.18)
        for q,rr in((j[1],r[1]),(j[2],r[2])): f=smin(f,np.linalg.norm(p-np.array(q),axis=1)-rr*1.04,.2)
        d=smin(d,f,.42)
    r=TR; t=caps(p,THUMB[0],THUMB[1],r[0],r[1]); t=smin(t,caps(p,THUMB[1],THUMB[2],r[1],r[2]),.3); t=smin(t,caps(p,THUMB[2],THUMB[3],r[2],r[3]),.25); d=smin(d,t,.6)
    for j in FING.values(): d-=.10*np.exp(-((np.linalg.norm(p-np.array(j[0])-np.array([0,0,.5]),axis=1))/.75)**2)     # knuckles
    for a,b in((0,1),(1,2),(2,3)):                                                                                        # tendon grooves
        A,B=list(FING.values())[a][0],list(FING.values())[b][0]; m=(np.array(A)+np.array(B))/2; d+=.16*np.exp(-((p[:,0]-m[0])/.35)**2-((p[:,1]-m[1]-.9)/1.3)**2-((p[:,2]-m[2]-1.0)/.9)**2)
    return d+.02*fbm(p*.9,3,5)
def nail(p):
    out=np.zeros(len(p))
    for a,b,up in((FING['index'][2],FING['index'][3],(-.15,.3,1.)),(THUMB[2],THUMB[3],(-.75,.0,.7)),(FING['middle'][2],FING['middle'][3],(.4,-1,.2))):
        a,b=np.array(a),np.array(b); ax=(b-a)/np.linalg.norm(b-a); u=np.array(up); u=u-ax*(u@ax); u/=np.linalg.norm(u); s=np.cross(ax,u); q=p-(b+u*.5+ax*.12); out=np.maximum(out,(((q@ax)/.55)**2+((q@s)/.42)**2<1)&(q@u>-.35))
    return out.astype(np.float32)
def m_skin(name='skin',c='865F4F'):
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=.5,i_Detail=5.,i_Roughness=.6).outputs[0]; c1=mixc(N,ramp(N,n,(.35,G3(0)),(.7,G3(1))),srgb(c),[srgb(c)[0]*.72,srgb(c)[1]*.58,srgb(c)[2]*.54]); c1=mixc(N,math_(N,'MULTIPLY',attr(N,'red','Fac'),.35),c1,srgb('99574A')); c1=mixc(N,math_(N,'MULTIPLY',attr(N,'nail','Fac'),.75),c1,srgb('DDAA98'))
        w=N('TexWave',i_Vector=g,i_Scale=1.4,i_Distortion=6.,i_Detail=3.).outputs[1]; h=math_(N,'ADD',math_(N,'MULTIPLY',N('TexNoise',i_Vector=g,i_Scale=9.,i_Detail=3.).outputs[0],.6),math_(N,'MULTIPLY',w,.12)); bp=N('Bump',i_Strength=.35,i_Distance=.05,i_Height=h)
        return N('BsdfPrincipled',i_Base_Color=c1,i_Roughness=.47,i_Normal=bp.outputs[0],i_Subsurface_Weight=.25,i_Subsurface_Radius=(1.,.35,.2),i_Subsurface_Scale=.25)
    return mat(name,b,srgb(c))
def hand(c=None,vox=.16):
    J=np.array([j[k] for j in FING.values() for k in(0,1,2,3)]+THUMB[1:])
    def cols(V): return {'red':np.exp(-(np.min(np.linalg.norm(V[:,None]-J[None],axis=2),1)/1.05)**4).astype(np.float32),'nail':nail(V)}
    return sdf_mesh('hand',hand_sdf,(-6,-2,-4),(8,42,16),vox,c,m_skin(),3,cols)
def m_steel(rough=.16,name='steel'):
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; m=N('Mapping',i_Vector=g); m.inputs['Scale'].default_value=(.4,14,14); n=N('TexNoise',i_Vector=m.outputs[0],i_Scale=2.,i_Detail=4.).outputs[0]; bp=N('Bump',i_Strength=.05,i_Distance=.02,i_Height=n)
        return N('BsdfPrincipled',i_Base_Color=(.62,.64,.64,1),i_Metallic=1.,i_Roughness=rough,i_Normal=bp.outputs[0])
    return mat(name,b,(.7,.72,.72,1))
def m_blade():
    """steel with a smear of glaze along the edge that touches"""
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; x=N('SeparateXYZ',i_0=g); mp=N('Mapping',i_Vector=g); mp.inputs['Scale'].default_value=(1.6,.55,1); n=N('TexNoise',i_Vector=mp.outputs[0],i_Scale=.8,i_Detail=1.5).outputs[0]
        k=math_(N,'SUBTRACT',math_(N,'MULTIPLY_ADD',n,3.6),x.outputs[0]); k=ramp(N,k,(.47,G3(0)),(.56,G3(1))); bp=N('Bump',i_Strength=.3,i_Distance=.08,i_Height=k)
        nt.nodes[[q.name for q in nt.nodes if q.type=='MATH' and q.operation=='MULTIPLY_ADD'][0]].inputs[2].default_value=-.42
        return N('BsdfPrincipled',i_Base_Color=mixc(N,k,(.62,.64,.64,1),srgb('4C2015')),i_Metallic=math_(N,'SUBTRACT',1.,k),i_Roughness=math_(N,'SUBTRACT',.27,math_(N,'MULTIPLY',k,.10)),i_Coat_Weight=math_(N,'MULTIPLY',k,.5),i_Coat_Roughness=.05,i_Normal=bp.outputs[0],i_Coat_Normal=bp.outputs[0])
    return mat('blade',b,(.7,.72,.72,1))
def spatula(c=None,L=T.BLADE_L):
    """origin = inner end of the contact edge; blade along -y; the edge that touches is x=0, the blade leans to +x (motion direction)"""
    tilt=.30; W=2.7; n=60; m=11; y=np.linspace(1.6,-L-.15,n); u=np.linspace(0,1,m); V=[]
    for yy in y:
        e=max(0,(yy+L+.15)); w=W*math.sqrt(1-max(0,1-e/1.25)**2)*(1-.68*ss(yy,-.2,1.6)); c0=W/2*(1-ss(e,1.25,0))+W/2*ss(e,1.25,0); 
        for q in u: xx=c0+(q-.5)*w; lift=.55*ss(yy,.1,1.6); V.append((xx*math.cos(tilt),yy,xx*math.sin(tilt)+lift+.03))
    o=fast_mesh('blade',V,grid_faces(n,m),c,m_blade()); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.07; so.offset=0
    mid=W/2; q=np.linspace(0,1,24)[:,None]; A,B,D,E=[np.array(v,float) for v in((mid*.95,1.1,.95),(mid*.8,2.4,1.25),(mid*.6,3.4,2.7),(mid*.45,6.0,3.2))]; P=(1-q)**3*A+3*(1-q)**2*q*B+3*(1-q)*q*q*D+q**3*E
    X=np.array([1.,0,0]); V=[]; w=.42-.10*q[:,0]
    for i in range(24):
        t=P[min(i+1,23)]-P[max(i-1,0)]; t/=np.linalg.norm(t); nn=np.cross(X,t); V+=[tuple(P[i]+X*w[i]*a+nn*.09*b) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
    fast_mesh('neck',V,grid_faces(24,4),c,m_steel()); fast_mesh('neck2',[V[i*4+j] for i in range(24) for j in(3,0)],grid_faces(24,2),c,m_steel())
    ax=np.array([-.02,.96,.22]); ax/=np.linalg.norm(ax); H0=E-ax*.4; s=np.linspace(0,1,40); r=.55+.55*np.sin(np.pi*np.clip(s*1.02,0,1))**.45*(.9+.12*np.cos(s*9)); r[0]=.3; r[-1]=.1; a=np.linspace(0,T.TAU,28,endpoint=False); up=np.cross(X,ax); V=[H0+ax*12.5*si+(X*np.cos(aa)*1.0+up*np.sin(aa)*.78)*ri for si,ri in zip(s,r) for aa in a]
    F=[(i*28+j,i*28+(j+1)%28,(i+1)*28+(j+1)%28,(i+1)*28+j) for i in range(39) for j in range(28)]; fast_mesh('handle',V,F,c,mat('handle',lambda nt,N:N('BsdfPrincipled',i_Base_Color=srgb('15191A'),i_Roughness=.38),srgb('15191A')))
    return H0,ax
def rig(name,f0,frames,pose,scale=1.):
    """spatula + hand as one instance; pose(frame)->(location, yaw, pitch, roll)"""
    c=coll(name,False); H0,ax=spatula(c); h=hand(c); y=Vector((0,1,0)); q=y.rotation_difference(Vector(ax)); h.rotation_mode='QUATERNION'; h.rotation_quaternion=q; h.location=Vector(H0)+Vector(ax)*1.6+q@Vector((0,0,.15))
    e=inst(c,name+'i'); P,Q=[],[]
    for f in frames:
        p,yaw,pit,rol=pose(f); P.append(p); from mathutils import Euler; Q.append(list(Euler((pit,rol,yaw)).to_quaternion()))
    bake_xf(e,np.array(P,float),np.array(Q),f0); return e
def m_cloth(name,c,scale=1.):
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=9.,i_Detail=2.).outputs[0]; bp=N('Bump',i_Strength=.3,i_Distance=.05,i_Height=n)
        return N('BsdfPrincipled',i_Base_Color=srgb(c),i_Roughness=.85,i_Normal=bp.outputs[0],i_Sheen_Weight=.3,i_Specular_IOR_Level=.2)
    return mat(name,b,srgb(c))
def person(y=42.,x=2.,top=10.5,c=None,vox=.8,arm=True,z0=-34.):
    """standing behind the table: shirt, waist apron, one arm that hangs at the picture right"""
    def folds(p,k=1.): q=p.copy(); return k*(.9*fbm(q*np.array([.16,.16,.045]),3,7)+.35*fbm(q*np.array([.4,.4,.13]),3,9))
    def torso(p):
        q=(p-np.array([x,y,0])); w=17.5+.09*(p[:,2]-10)+2.*ss(p[:,2],-4,-22); dd=np.sqrt((q[:,0]/w)**2+(q[:,1]/(w*.62))**2); return (dd-1)*w*.72-1.3*folds(p)
    def shirt(p):
        d=torso(p); d=np.maximum(d,top-7-p[:,2]); s=caps(p,(x+17,y-1,40),(x+23,y-5,22),7.,5.6)-folds(p,.9); s2=caps(p,(x-17,y-1,40),(x-25,y-8,26),7.,5.6)-folds(p,.9); return smin(d,smin(s,s2,2.),3.)
    def apron(p):
        d=torso(p)-.9-.8*fbm(p*np.array([.33,.33,.05]),2,15); band=np.abs(p[:,2]-(top+1.0*np.sin(p[:,0]*.18)))-1.6; d2=torso(p)-1.7-.5*fbm(p*np.array([.2,.2,.5]),2,16); return np.minimum(np.maximum(d,p[:,2]-top-.8*np.sin(p[:,0]*.21)-1.2*fbm(p*np.array([.25,0,0]),2,17)),np.maximum(d2,band))
    sdf_mesh('shirt',shirt,(x-38,y-20,top-9),(x+38,y+16,52),vox,c,m_cloth('shirt','E9EBE8'),2); sdf_mesh('apron',apron,(x-26,y-18,z0),(x+26,y+16,top+4),vox,c,m_cloth('apron','123A31'),2)
    if arm:                                                           # arm at the picture right, wrist strap, resting fist
        def A(p):
            d=caps(p,(x+24.5,y-7,24),(x+27,y-13,9),4.6,4.0); d=smin(d,caps(p,(x+27,y-13,9),(x+25,y-24,1.5),4.0,2.7),1.5); d=smin(d,caps(p,(x+25,y-24.5,1.),(x+23.6,y-30,-.6),2.5,2.4),1.5)
            for i in range(4): f=caps(p,(x+21.4+i*1.65,y-30.,.2),(x+20.8+i*1.65,y-34.,-.4),.95,.9); f=smin(f,caps(p,(x+20.8+i*1.65,y-34,-.4),(x+21.+i*1.6,y-33.6,-2.4),.9,.72),.3); d=smin(d,f,.5)
            return d
        sdf_mesh('arm2',A,(x+16,y-37,-5),(x+34,y,28),.35,c,m_skin(),3,lambda V:{'red':np.zeros(len(V),np.float32),'nail':np.zeros(len(V),np.float32)})
        d=Vector((-2,-11,-7.5)).normalized(); o=torus('strap',2.85,.36,c,mat('strap',lambda nt,N:N('BsdfPrincipled',i_Base_Color=srgb('DDE0DC'),i_Roughness=.3),srgb('DDE0DC')),48,12,loc=(x+25.3,y-22.6,2.5)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); o.scale=(1,1,1.5)
