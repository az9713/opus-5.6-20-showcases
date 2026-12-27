"""The pavement set for shots 4a to 6b: park behind, sun low, gravel, bear. Also ants on the bear, dust puffs, jumping stones."""
from kit import *; import a_ant,a_bear as be,a_stones as st,a_plants as pl
SD=(-.50,.86,.50); BEAR=(0,60,0); H=st.field(12,(.10,.25),(7,40))
def street(wet=0.,k=.00022,hz=(.20,.25,.32),hs=(.50,.42,.30),sunp=8.,hdri='park_parking',strength=1.,rotz=None,sat=1.,near=4200,seed=1,clear=None,world_haze=.0,x0=0.,bear=True,g=8.,back=1.):
    haze(hz,hs,SD,k,g,world_haze); w=world(hdri=hdri,strength=strength,rotz=-math.radians(36)-math.atan2(SD[1],SD[0]) if rotz is None else rotz,clampv=8,sat=sat,back=back); s=sun(SD,sunp,(1,.88,.70),1.) if sunp else None
    st.ground('pave',H,-160+x0,160+x0,-40,420,260,st.pave_mat(wet)); mesh('pavefar',[(-9000,-3000,-.4),(9000,-3000,-.4),(9000,9000,-.4),(-9000,9000,-.4)],[(0,1,2,3)],None,st.pave_mat(wet)); rs=np.random.RandomState(seed); rk=st.rock_mat('rock',wet)
    xy=np.c_[x0+rs.normal(0,34,near),-20+rs.gamma(2.2,26,near)]; sz=rs.lognormal(-.75,.55,near).clip(.22,2.4)*(1+.004*np.maximum(xy[:,1],0)); kp=np.ones(near,bool) if clear is None else ~clear(xy[:,0],xy[:,1],sz)
    if bear: kp&=((xy[:,0]-BEAR[0])/18)**2+((xy[:,1]-BEAR[1]+5)/22)**2>1
    st.scatter_stones('gr',H,xy[kp],sz[kp],rk,range(28),st.GREY,seed+1); m=5200; xy=np.c_[x0+rs.normal(0,16,m),-12+rs.gamma(2.,14,m)]; st.scatter_stones('grit',H,xy,rs.uniform(.07,.24,m),rk,range(28),st.GREY*1.1,seed+2)
    xy=np.c_[rs.uniform(-260,260,1500),rs.uniform(110,520,1500)]; st.scatter_stones('grf',lambda x,y:0*x,xy,rs.lognormal(.5,.5,1500).clip(.8,7),rk,range(28),st.GREY,seed+3); b=be.bear(BEAR) if bear else None; return w,s,b
S0=a_ant.surf_z(H)
def on_bear(b,f,places,hq=1,seed=0,speed=1.2):
    """ants on the bear. places: (start point near the surface, direction, still?)"""
    S=a_ant.surf_mesh(b); f0=f[0]; t=(f-f0)/30.; out=[]
    for i,(p,d,still) in enumerate(places):
        p=np.array(p,float)+BEAR; q=[S(p[None])[0][0]]
        if still: P=np.repeat(np.array(q),len(f),0); out.append(a_ant.Ant(f'on{i}',P,S,f0,H=d,seed=seed+i,hq=hq,still=True,mand=.35+.35*np.sin(t*7+i),head=(9*np.sin(t*2.3+i),-28+7*np.sin(t*7+i)),reach=.8)); continue
        d=nz(np.array(d,float))
        for j in range(len(f)-1): s_,n_=S((q[-1]+d*speed*(1+.5*np.sin(j/17+i))/6.)[None]); q.append(s_[0]); d=nz(d-n_[0]*(d@n_[0])+.012*np.array((np.sin(j/19+i),np.cos(j/23+i),0)))
        out.append(a_ant.Ant(f'on{i}',np.array(q),S,f0,seed=seed+i,hq=hq,head=(0,-36),reach=.85))
    return out
def walker(name,f,p0,v,seed,ch=None,hq=1,scale=1.,wig=.8,cs=1.):
    """ant that walks on the pavement; ch = number of the piece that it carries"""
    t=(f-f[0])/30.; v=np.array(v,float); s=nz(np.array((-v[1],v[0]))); P=np.array(p0)[None]+v[None]*t[:,None]+s[None]*(wig*np.sin(t*1.7+seed))[:,None]; a=a_ant.Ant(name,np.c_[P,0*t],S0,f[0],seed=seed,hq=hq,scale=scale,mand=.55 if ch is not None else .12,head=(5*np.sin(t*2+seed),-62 if ch is not None else -48))
    if ch is not None: a_ant.carry(a,be.chunk(ch,be.gummy('gpiece',.05,.16)),(.62,0,-2.7),1.25*cs)
    return a
def puffs(name,fn,n,col=(.55,.46,.36),dens=1.,seed=0):
    """soft dust clouds: quads towards -Y, soft edge, noise. fn(f)->(pos,scale); alpha over time = animated node 'a'"""
    def b(nt,N):
        o=N('TexCoord').outputs['Object']; oi=N('ObjectInfo').outputs['Random']; r=N('VectorMath',operation='LENGTH'); nt.links.new(o,r.inputs[0]); v=N('VectorMath',operation='ADD'); nt.links.new(o,v.inputs[0]); c=N('CombineXYZ',i_1=M_(N,'MULTIPLY',oi,40.)); nt.links.new(c.outputs[0],v.inputs[1]); nz_=N('TexNoise',i_Vector=v.outputs[0],i_Scale=1.5,i_Detail=6.,i_Roughness=.6); a=N('Value'); a.name='a'
        e=N('MapRange',interpolation_type='SMOOTHSTEP',i_0=M_(N,'ADD',r.outputs['Value'],M_(N,'MULTIPLY',M_(N,'SUBTRACT',nz_.outputs[0],.5),1.5)),i_1=.95,i_2=.05); al=M_(N,'MULTIPLY',M_(N,'MULTIPLY',e.outputs[0],a.outputs[0]),dens); s=N('AddShader',i_0=N('BsdfTranslucent',i_Color=(*col,1)).outputs[0],i_1=N('BsdfDiffuse',i_Color=(*[x*.6 for x in col],1)).outputs[0]); return N('MixShader',i_0=al,i_1=N('BsdfTransparent').outputs[0],i_2=s.outputs[0])
    m=mat('puff'+name,b,col,hazed=False); q=mesh('quad'+name,[(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[(0,1,2,3)],coll('pq'+name,False),m); rs=np.random.RandomState(seed); e=np.c_[rs.normal(0,.12,n),rs.rand(n)*6.28,rs.normal(0,.2,n)]; bpy.context.scene.cycles.transparent_max_bounces=28
    Points(name,q,lambda f:(fn(f)[0],e,fn(f)[1])); return m
def jumpers(name,n,x,y,fi,m,seed=0,v=(30,75),r=90.):
    """stones that jump when the shoe hits (frame fi); the jump is lower with the distance to (x,y)"""
    rs=np.random.RandomState(seed); p=np.c_[x+rs.normal(0,38,n),np.maximum(y+rs.normal(0,30,n),19+rs.rand(n)*12)]; s=rs.lognormal(-.75,.5,n).clip(.2,1.7); z0=H(p[:,0],p[:,1])+s*.2; d=np.hypot(p[:,0]-x,p[:,1]-y); v0=rs.uniform(*v,n)*np.exp(-d/r); hv=(p-(x,y))/np.maximum(d,8)[:,None]*(v0*.28)[:,None]; G=260.; e0=rs.uniform(-3,3,(n,3)); w=rs.normal(0,5,(n,3)); T1=2*v0/G; T2=T1*.38; dl=d/900
    def fn(f):
        t=np.maximum((f-fi)/30.-dl,0); a=np.minimum(t,T1); b=np.clip(t-T1,0,T2); z=v0*a-G/2*a*a+(v0*.38*b-G/2*b*b); u=a+b*.6; return np.c_[p+hv*u[:,None],z0+np.maximum(z,0)],e0+w*u[:,None],s
    c=_D.get('sh'+m.name) or st.shapes(m); _D['sh'+m.name]=c; return Points(name,c,fn,idx=rs.randint(28,size=n),col=st.GREY[rs.randint(6,size=n)]*rs.uniform(.6,1.25,(n,1)))
