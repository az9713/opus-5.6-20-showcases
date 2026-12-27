"""Grass blades, moss, dead leaf, dandelion (all shapes in code; the dead leaf has a scanned CC0 texture)"""
from kit import *
def blade_mat(name='blade',tr=.55):
    def b(nt,N):
        uv=N('UVMap').outputs[0]; s=N('SeparateXYZ'); nt.links.new(uv,s.inputs[0]); mp=N('Mapping'); nt.links.new(uv,mp.inputs[0]); mp.inputs['Scale'].default_value=(9,.05,1); n=N('TexNoise',i_Vector=mp.outputs[0],i_Scale=2.,i_Detail=4.); w=N('Math',operation='SINE',i_0=M_(N,'MULTIPLY',s.outputs[0],70.)); 
        st=M_(N,'ADD',M_(N,'MULTIPLY',w.outputs[0],.18),M_(N,'MULTIPLY',n.outputs[0],1.1)); ic=N('Attribute',attribute_type='INSTANCER',attribute_name='icol').outputs[0]; g=N('NewGeometry').outputs['Position']; n2=N('TexNoise',i_Vector=g,i_Scale=.35,i_Detail=5.); c=mixc(nt,N,1.,ic,ramp(N,st,(.25,(.55,.6,.45)),(.8,(1.25,1.2,1.1))),'MULTIPLY'); c=mixc(nt,N,1.,c,ramp(N,n2.outputs[0],(.30,(.6,.55,.42)),(.45,(1,1,1))),'MULTIPLY')
        bp=N('Bump',i_Strength=.5,i_Distance=.12,i_Height=w.outputs[0]); p=N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.42,i_Specular_IOR_Level=.5,i_Normal=bp.outputs[0]); t=N('BsdfTranslucent',i_Color=mixc(nt,N,1.,c,(2.3,2.0,1.1),'MULTIPLY')); sh=N('MixShader',i_0=M_(N,'MULTIPLY',N('LightPath').outputs['Is Shadow Ray'],.45),i_1=N('MixShader',i_0=tr,i_1=p.outputs[0],i_2=t.outputs[0]).outputs[0],i_2=N('BsdfTransparent',i_Color=(.80,.95,.45,1)).outputs[0]); return sh
    return mat(name,b,(.35,.55,.12))
def blade(name,L,w,bend,twist,seed,m,c,n=30,k=7,fold=.30):
    t=np.linspace(0,1,n); a=bend*t**1.7; dz,dx=np.cos(a),np.sin(a); z=np.r_[0,np.cumsum((dz[1:]+dz[:-1])/2)]*L/(n-1); x=np.r_[0,np.cumsum((dx[1:]+dx[:-1])/2)]*L/(n-1); W=w*np.minimum(1,.65+t*2.5)*np.clip((1-t)*1.35,0,1)**.62; u=np.linspace(-1,1,k); tw=twist*t**1.3; cx,sx=np.cos(tw),np.sin(tw); y=W[:,None]/2*u; d=np.abs(y)*fold*2*(1-.6*t[:,None])
    nx,nz_=-np.cos(a),np.sin(a); Y=y*cx[:,None]-d*sx[:,None]*.5; D=y*sx[:,None]+d*cx[:,None]; v=np.stack([x[:,None]+nx[:,None]*-D,Y,z[:,None]+nz_[:,None]*-D],-1).reshape(-1,3); I=np.arange(n*k).reshape(n,k); f=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    return mesh(name,v,f,c,m,uv=np.c_[np.tile(u,n),np.repeat(t*L,k)])
GREEN=np.array([(.16,.30,.035),(.21,.34,.045),(.12,.24,.030),(.28,.36,.06),(.24,.30,.05)]); STRAW=np.array([(.46,.34,.13),(.36,.22,.08),(.52,.42,.20)])
def grass(name,xy,h,seed=0,dry=.14,smin=.7,smax=1.25,yaw=None,key='blades'):
    rs=np.random.RandomState(seed); m=blade_mat(); c=_D.get(key)
    if c is None:
        c=_D[key]=coll(key,False); q=np.random.RandomState(5)
        for i in range(18): blade(f'bl{i:02d}',q.uniform(70,150),q.uniform(3.4,6.6) if i<13 else q.uniform(1.3,2.4),q.uniform(.35,2.5),q.uniform(-1.2,1.2),i,m,c)
    n=len(xy); isd=rs.rand(n)<dry; col=np.where(isd[:,None],STRAW[rs.randint(3,size=n)],GREEN[rs.randint(5,size=n)])*rs.uniform(.75,1.3,(n,1)); idx=np.where(isd,rs.randint(11,18,size=n),rs.randint(18,size=n)); s=rs.uniform(smin,smax,n); e=np.c_[rs.normal(0,.10,(n,2)),rs.rand(n)*T.TAU if yaw is None else yaw]
    return Points(name,c,(np.c_[xy,h(xy[:,0],xy[:,1])-1.5],e,np.c_[s,s,s*rs.uniform(.8,1.2,n)]),idx=idx,col=col)
def tufts(rs,n,box,keep,k=(5,12),r=5.):
    """positions in tufts; keep(x,y) -> bool"""
    out=[]
    while len(out)<n:
        x,y=rs.uniform(box[0],box[1]),rs.uniform(box[2],box[3])
        if keep(x,y): out+=[(x+a,y+b) for a,b in rs.normal(0,r/2,(rs.randint(*k),2)) if keep(x+a,y+b)]
    return np.array(out[:n])
def moss(name,cx,cy,rx,ry,hz_,h,n=900,seed=0):
    rs=np.random.RandomState(seed); m=mat('moss',lambda nt,N:N('MixShader',i_0=.5,i_1=N('BsdfPrincipled',i_Base_Color=mixc(nt,N,1.,N('Attribute',attribute_type='INSTANCER',attribute_name='icol').outputs[0],(1,1,1),'MULTIPLY'),i_Roughness=.5).outputs[0],i_2=N('BsdfTranslucent',i_Color=mixc(nt,N,1.,N('Attribute',attribute_type='INSTANCER',attribute_name='icol').outputs[0],(2.,2.,1.),'MULTIPLY')).outputs[0]),(.15,.35,.05)); c=_D.get('mossc')
    if c is None:
        c=_D['mossc']=coll('mossc',False)
        for k in range(4):
            q=np.random.RandomState(k); P=[]; 
            for i in range(46):
                t=i/45; b=np.array((.12*np.sin(3*t+k),.12*np.cos(2*t+k),t*3.2)); a=i*2.4; el=.35+.9*t; d=np.array((np.cos(a)*np.cos(el),np.sin(a)*np.cos(el),np.sin(el))); ln=.95*(1-.35*t)*q.uniform(.8,1.2); w=np.array((-np.sin(a),np.cos(a),0))*.13; P.append((np.stack([b-w*.6,b+w*.6,b+d*ln*.5+w,b+d*ln*.5-w,b+d*ln+(0,0,.12),b+d*ln*1.02+(0,0,.12)]),np.array([(0,1,2,3),(3,2,5,4)]),np.zeros((6,2))))
            v,f,_=join(P); mesh(f'ms{k}',v,f,c,m)
    r=np.sqrt(rs.rand(n)); a=rs.rand(n)*T.TAU; x,y=cx+rx*r*np.cos(a),cy+ry*r*np.sin(a); z=h(x,y)+hz_*(1-r**2.2)-1.; col=np.array((.10,.22,.02))*rs.uniform(.5,1.7,(n,1))*rs.uniform(.9,1.1,(n,3)); return Points(name,c,(np.c_[x,y,z],np.c_[-np.sin(a)*-1*r*.0+rs.normal(0,.22,n)+.7*r*-np.sin(a),rs.normal(0,.22,n)+.7*r*np.cos(a),rs.rand(n)*6.28],rs.uniform(.7,1.35,n)),idx=rs.randint(4,size=n),col=col)
def leaf(name,loc,rot_,L=62.,curl=1.,box=(.0,.5,.6,.9),aspect=.55,m=None):
    """dead leaf: curved sheet with scanned colour and opacity. box = u0,u1,v0,v1 in the atlas"""
    def b(nt,N):
        uv=N('UVMap').outputs[0]; c=tex(nt,N,'LeafSet012/LeafSet012_2K-JPG_Color.jpg'); a=tex(nt,N,'LeafSet012/LeafSet012_2K-JPG_Opacity.jpg',data=True); d=tex(nt,N,'LeafSet012/LeafSet012_2K-JPG_Displacement.jpg',data=True); vo=N('TexVoronoi',feature='DISTANCE_TO_EDGE',i_Scale=130.); nt.links.new(uv,vo.inputs['Vector'])
        for x in(c,a,d): nt.links.new(uv,x.node.inputs[0])
        c=mixc(nt,N,1.,c,(1.25,.92,.62),'MULTIPLY'); hh=M_(N,'ADD',M_(N,'MULTIPLY',d,1.),M_(N,'MULTIPLY',M_(N,'MINIMUM',vo.outputs[0],.10),1.6)); p=N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.6,i_Normal=N('Bump',i_Strength=.8,i_Distance=.5,i_Height=hh).outputs[0]); t=N('BsdfTranslucent',i_Color=mixc(nt,N,1.,c,(2.6,1.25,.45),'MULTIPLY')); s=N('MixShader',i_0=.45,i_1=p.outputs[0],i_2=t.outputs[0]); return N('MixShader',i_0=M_(N,'GREATER_THAN',a,.5),i_1=N('BsdfTransparent').outputs[0],i_2=s.outputs[0])
    u,v=np.meshgrid(np.linspace(0,1,70),np.linspace(0,1,40),indexing='ij'); x=(u-.5)*L; y=(v-.5)*L*aspect; z=curl*(L*.55*(v-.5)**2*1.3+L*.35*(u-.4)**2*np.cos(5*v)+1.5*np.sin(9*u+4*v)*np.abs(v-.5)*2-1.6*np.exp(-((v-.5)/.03)**2)+.5*np.sin(23*u)*(np.abs(v-.5)))
    I=np.arange(2800).reshape(70,40); f=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return mesh(name,np.stack([x,y,z],-1).reshape(-1,3),f,None,mat('leaf',b,(.6,.35,.15),hazed=False),uv=np.stack([box[0]+u*(box[1]-box[0]),box[2]+v*(box[3]-box[2])],-1).reshape(-1,2),loc=loc,rot=rot_)
def stem_curve(H=118.,x=0.,y=0.): t=np.linspace(-.02,1,60); return np.stack([x+7*np.sin(t*1.9)*t,y+3*np.sin(t*2.6),t*H],1)
def dandelion(x,y,H=118.,R=1.7,seed=0,nseed=170,head=True):
    """stem, receptacle, seeds with a parachute of hairs. Returns (stem points, centre of the head)"""
    rs=np.random.RandomState(seed); P=stem_curve(H,x,y); v,f,uv=tubemesh(P,R*np.linspace(1.15,.85,60),28); v+=.05*np.sin(uv[:,:1]*3.14159*9)*nz(v-np.repeat(P,28,0))
    def sb(nt,N): uv=N('UVMap').outputs[0]; mp=N('Mapping'); nt.links.new(uv,mp.inputs[0]); mp.inputs['Scale'].default_value=(12,.12,1); n=N('TexNoise',i_Vector=mp.outputs[0],i_Scale=1.6,i_Detail=5.); c=ramp(N,n.outputs[0],(.3,(.17,.20,.05)),(.55,(.33,.36,.10)),(.72,(.42,.22,.12))); return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.38,i_Subsurface_Weight=.6,i_Subsurface_Radius=(1.,.9,.25),i_Subsurface_Scale=1.2,i_Normal=N('Bump',i_Strength=.4,i_Distance=.08,i_Height=n.outputs[0]).outputs[0])
    st=mesh('stem',v,f,None,mat('stem',sb,(.45,.5,.2)),uv=uv); w=mat('pappus',lambda nt,N:N('MixShader',i_0=.6,i_1=N('BsdfPrincipled',i_Base_Color=(.93,.91,.86,1),i_Roughness=.4).outputs[0],i_2=N('BsdfTranslucent',i_Color=(.97,.95,.90,1)).outputs[0]),(.95,.95,.92))
    q=rs.uniform(0,58,900).astype(int); a=rs.rand(900)*T.TAU; d=np.c_[np.cos(a),np.sin(a),rs.uniform(.1,.7,900)]; hair('stemhair',(P[q]+np.c_[np.cos(a),np.sin(a),0*a]*R*.95)[:,None]+np.linspace(0,1,5)[None,:,None]*d[:,None]*rs.uniform(.5,1.8,900)[:,None,None],.022,w)
    C_=P[-1]+np.array((.4,0,2.6))
    if not head: return P,C_
    i=np.arange(nseed)+.5; ph=np.arccos(1-1.86*i/nseed); th=np.pi*(1+5**.5)*i; D=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1); s=mesh('recept',*_ball(2.8,(1,1,.75)),None,mat('recept',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.42,.34,.16,1),i_Roughness=.7)),loc=C_)
    seeds=[(C_+D[j]*2.4,D[j]) for j in range(nseed) if rs.rand()>.06]; parachutes('seeds',seeds,w,seed); return P,C_
def parachute(rs,n=46,beak=9.5,r=7.2):
    """one seed in local axes (+Z out): list of 5-point curves with radii"""
    t=np.linspace(0,1,5); a=rs.rand(n)*T.TAU; el=rs.normal(.42,.13,n); dz,dr=np.sin(el),np.cos(el); ln=r*rs.uniform(.82,1.05,n); H=np.stack([ln[:,None]*dr[:,None]*np.cos(a)[:,None]*t,ln[:,None]*dr[:,None]*np.sin(a)[:,None]*t,3+beak+ln[:,None]*(dz[:,None]*t+.10*t*t)],-1)
    B=np.zeros((1,5,3)); B[0,:,2]=np.linspace(2.8,3+beak,5); A=np.zeros((1,5,3)); A[0,:,2]=np.linspace(0,3,5); return np.concatenate([H,B,A]),np.r_[np.full(n,.030),.075,.42]
def parachutes(name,seeds,w,seed=0,**k):
    rs=np.random.RandomState(seed+1); Ps,Rs=[],[]
    for p,d in seeds: c,r=parachute(rs); R=frame(np.cross((.3,.9,.1),d)[None],d)[0]; Ps.append(p+c@R.T); Rs.append(r)
    P,r=np.concatenate(Ps),np.concatenate(Rs); fat=r>.2; br=mat('achene',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.16,.09,.04,1),i_Roughness=.6)); hair(name,P[~fat],r[~fat],w,r1=.6,**k); hair(name+'a',P[fat],r[fat],br,r1=.5,**k)
def _ball(r,s=(1,1,1),n=20):
    a,b=np.meshgrid(np.linspace(0,T.TAU,2*n,endpoint=False),np.linspace(0,np.pi,n),indexing='ij'); v=np.stack([np.cos(a)*np.sin(b),np.sin(a)*np.sin(b),np.cos(b)],-1).reshape(-1,3)*r*np.array(s); I=np.arange(2*n*n).reshape(2*n,n); A,B=I,np.roll(I,-1,0); return v,np.stack([A[:,:-1],A[:,1:],B[:,1:],B[:,:-1]],-1).reshape(-1,4)
def dust(name,lo,hi,n,seed=0,r=(.012,.05),drift=(.15,.05,.05),glow=1.,col=(1,.85,.6),wind=None):
    """bright dust in the air (camera sees it as light spots)"""
    rs=np.random.RandomState(seed); p=rs.uniform(lo,hi,(n,3)); s=rs.uniform(0,1,n)**2.5*(r[1]-r[0])+r[0]; ph=rs.rand((n))*50; sp=np.asarray(hi,float)-np.asarray(lo,float); ob=mesh('dust1',*_ball(1.,n=5),coll('d'+name,False),mat('dust%.2f'%glow,lambda nt,N:N('AddShader',i_0=N('BsdfTranslucent',i_Color=(*col,1)).outputs[0],i_1=N('Emission',i_Color=(*col,1),i_Strength=glow).outputs[0]),(1,.9,.7)))
    def fn(f): t=f/30.; w=np.asarray(drift)*t if wind is None else wind(f); q=p+w+np.stack([np.sin(t*.9+ph),np.cos(t*.7+ph*1.3),np.sin(t*.6+ph*1.7)],1)*.35; return lo+np.mod(q-lo,sp),None,s
    return Points(name,ob,fn)
def demo(): h=lambda x,y:0*np.asarray(x,float); dandelion(0,0); grass('grass',np.random.RandomState(1).normal((-55,0),6,(14,2)),h); moss('moss',50,-30,14,14,10.,h); leaf('leaf',(40,30,12),(.35,-.3,.6)); return 0,0,60,290,.1
