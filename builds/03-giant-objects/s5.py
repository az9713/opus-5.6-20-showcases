"""Shot 5: a brass zipper opens a glacier; a green meadow is below."""
from kit import *
import a_zipper,a_trees,zipl as Z,json
def ice():
    def b(nt,N):
        p=pos(nt); cv=attr(nt,'cav'); se=attr(nt,'ser'); gl=attr(nt,'gl'); sl=attr(nt,'slope'); g=N('NewGeometry'); nz=V_(nt,'DOT_PRODUCT',g.outputs['Normal'],(0,0,1),out=1)
        n=noise(nt,p,.018,7,.62); f=noise(nt,p,.35,6,.7); st=M_(nt,'SUBTRACT',1.,nz)
        bl=M_(nt,'ADD',M_(nt,'MULTIPLY',cv,1.0),M_(nt,'MULTIPLY',se,M_(nt,'MULTIPLY',ramp(nt,st,(.12,0),(.75,1)),.75)),clamp=True); c=mixc(nt,ramp(nt,bl,(.0,0),(1.,1)),mixc(nt,n,(.78,.83,.88),(.90,.915,.93)),ramp(nt,f,(.3,(.16,.38,.50)),(.7,(.38,.62,.72)))); c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,cv,(.6,0),(1.,1)),.75),c,(.05,.20,.31))
        c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,noise(nt,V_(nt,'MULTIPLY',p,(1.,1.,3.)),.03,6,.7),(.6,0),(.75,1)),M_(nt,'MULTIPLY',se,.35)),c,(.33,.33,.33))
        rk=tex(nt,p,'dl/rock_face_03/rock_face_03_diff_2k.jpg',120.,proj='BOX'); rk=mixc(nt,1.,rk,(.95,.95,.95),'MULTIPLY'); bw=N('RGBToBW',i_0=rk).outputs[0]; rk=mixc(nt,.75,rk,N('CombineXYZ',i_0=bw,i_1=bw,i_2=bw).outputs[0]); sn=M_(nt,'ADD',M_(nt,'MULTIPLY',nz,1.),M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',noise(nt,p,.004,9,.7),.5),.75)); mt=mixc(nt,ramp(nt,sn,(.70,0),(.82,1)),rk,(.86,.89,.93)); c=mixc(nt,ramp(nt,gl,(.2,0),(.6,1)),mt,c)
        h=M_(nt,'ADD',M_(nt,'MULTIPLY',f,.8),M_(nt,'MULTIPLY',noise(nt,p,.09,5,.6),2.2))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=M_(nt,'SUBTRACT',.75,M_(nt,'MULTIPLY',bl,.4)),i_Specular_IOR_Level=.35,i_Normal=bump(nt,h,.55,1.3))
    return mat('ice',b,(.85,.9,.95,1))
def wallm():
    def b(nt,N):
        p=pos(nt); k=attr(nt,'k'); f=noise(nt,p,.12,7,.68); s=noise(nt,V_(nt,'MULTIPLY',p,(.35,.35,.05)),1.,6,.65); c=mixc(nt,ramp(nt,s,(.32,0),(.68,1)),(.13,.36,.48),(.58,.78,.86)); c=mixc(nt,ramp(nt,k,(0,1),(.16,0)),c,(.88,.91,.94)); c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,k,(.75,0),(1,1)),.6),c,(.10,.16,.16))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.28,i_Subsurface_Weight=.0,i_Normal=bump(nt,M_(nt,'ADD',M_(nt,'MULTIPLY',f,2.),M_(nt,'MULTIPLY',s,2.)),.8,2.))
    return mat('wall',b,(.4,.65,.75,1))
def meadow():
    def b(nt,N):
        p=pos(nt); st=attr(nt,'st'); t=tex(nt,p,'dl/aerial_grass_rock/aerial_grass_rock_diff_2k.jpg',42.); n=noise(nt,p,.03,6,.65); c=mixc(nt,ramp(nt,n,(.3,0),(.7,1)),(.24,.44,.075),(.50,.60,.16)); c=mixc(nt,.7,c,mixc(nt,1.,t,(3.,2.6,3.2),'MULTIPLY'),'MULTIPLY'); c=mixc(nt,ramp(nt,noise(nt,p,.055,7,.7),(.42,0),(.62,.85)),c,(.10,.15,.04)); fl=noise(nt,p,1.4,3,.8); fm=ramp(nt,noise(nt,p,.035,4,.6),(.5,0),(.6,1)); c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,fl,(.56,0),(.62,1)),fm),c,(.70,.20,.42)); fm2=ramp(nt,noise(nt,V_(nt,'ADD',p,(90,40,0)),.03,4,.6),(.52,0),(.62,1)); c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,fl,(.38,1),(.43,0)),fm2),c,(.80,.66,.12))
        w=ramp(nt,M_(nt,'DIVIDE',st,3.),(.30,1),(.42,0)); c=mixc(nt,ramp(nt,M_(nt,'DIVIDE',st,3.),(.42,1),(.66,0)),c,(.33,.32,.29)); c=mixc(nt,w,c,mixc(nt,ramp(nt,noise(nt,p,.5,5,.7),(.48,0),(.62,1)),(.10,.20,.23),(.62,.70,.73)))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=M_(nt,'SUBTRACT',.9,M_(nt,'MULTIPLY',w,.75)),i_Specular_IOR_Level=.25,i_Normal=bump(nt,noise(nt,p,.8,5,.7),.7,.7))
    return mat('meadow',b,(.15,.3,.05,1))
def build():
    SA,SE=Z.HEAD-68,23.
    HZ.update(beta=2.6e-5,H=3200.,col=(.56,.68,.84),sun=sundir(SA,SE),glow=(.95,.92,.86),k=.5,p=3.)
    sk=json.load(open('cache/sky.json'))['table_mountain_1_puresky']; world(1.25,'cache/table_mountain_1_puresky_light.hdr',dict(path='cache/table_mountain_1_puresky_back.hdr',**sk['crop']),rot=Z.HEAD-15,bstr=1.55); sunlamp(SA,SE,4.2,(1,.93,.82),.6)
    D=np.load('cache/s5.npz'); R=Z.Ras(D); mid=int(D['mid']); a=np.radians(Z.HEAD); ex=np.array([np.cos(a),-np.sin(a)]); ez=np.array([np.sin(a),np.cos(a)]); m=ice()
    # two halves of the glacier; the vertices near the line move away from it
    for sg,sl_ in((-1,slice(0,mid+1)),(1,slice(mid,None))):
        g=lambda k:D[k][:,sl_]; sh=g('X').shape; u,v=g('u').ravel(),g('v').ravel(); av=np.abs(v); V0=np.c_[g('X').ravel(),g('Y').ravel(),g('H').ravel()]; F=gridfaces(*sh)[:,::-1]; at={k:g(k).ravel() for k in('cav','ser','gl','slope')}; dy=(av<900)&(u>-330)&(u<Z.LEN+160); fd=dy[F].any(1)
        for nm,FF in((f'far{sg}',F[~fd]),(f'near{sg}',F[fd])):
            q,i=np.unique(FF,return_inverse=True); o=npmesh(nm,V0[q],i.reshape(-1,4),m,None,{k:x[q] for k,x in at.items()})
            if nm[0]=='n':
                def hook(f,o=o,q=q,u=u[q],av=av[q],V=V0[q].copy(),mv=dy[q],sg=sg):
                    w=Z.half(u,f)*np.exp(-av/330.)*mv; P=V.copy(); P[:,:2]+=ex*(sg*w)[:,None]; P[:,2]-=1.6*np.exp(-(av/40.)**2); setv(o,P)
                hook(600); HOOKS.append(hook)
    # tape, seam stitches, teeth
    us=np.arange(-400,Z.LEN+70,3.); vs=np.linspace(0,Z.TAPE,12); lift=.6+1.6*np.sin(np.linspace(0,1,12)*np.pi)**.5; lift[-1]=-.6; U,Vv=np.meshgrid(us,vs,indexing='ij')
    def on(u,av,sg,f,h):
        """point on the ice that was at distance av from the line, h above the ice"""
        w=Z.half(u,f)+av; x,y=Z.world(u,sg*w); return np.stack([x,y,R(u,sg*av*0+0*u)*.6+R(u,sg*np.maximum(av,4))*.4+h],-1)
    dn=a_zipper.denim(); br=a_zipper.brass(); th=simple('stitch',(.30,.15,.035),.8)
    for sg in(-1,1):
        lf=np.broadcast_to(lift,U.shape); F=gridfaces(*U.shape); F=F if sg<0 else F[:,::-1]; o=npmesh(f'tape{sg}',on(U,Vv,sg,600,lf).reshape(-1,3),F,dn,None,dict(tu=U.ravel(),tv=(Vv*sg).ravel()))
        def hk(f,o=o,sg=sg,lf=lf): setv(o,on(U,Vv,sg,f,lf).reshape(-1,3))
        HOOKS.append(hk)
    t=a_zipper.tooth(); ti=np.arange(-390,Z.LEN,Z.PITCH)
    for sg in(-1,1):
        tu=ti+(Z.PITCH/2 if sg>0 else 0)
        def tf(f,tu=tu,sg=sg):
            p=on(tu,np.zeros_like(tu),sg,f,3.4); q=on(tu+4,np.zeros_like(tu),sg,f,3.4); d=q-p; an=np.arctan2(d[:,1],d[:,0]); e=np.c_[np.zeros(len(tu)),-np.arcsin(np.clip(d[:,2]/np.linalg.norm(d,axis=1),-1,1))*0,an-np.pi/2+(0 if sg>0 else np.pi)]; return p,e,np.full(len(tu),1.32)
        Points(f'teeth{sg}',t,tf)
    sb=bm_obj('stp',lambda b,bm:b.ops.create_uvsphere(bm,u_segments=10,v_segments=6,radius=1),coll('src_stp',False),th,180); sb.data.transform(Matrix.Diagonal((1.25,3.4,1.0,1)))
    for sg in(-1,1):
        for k,av in enumerate((36.,40.5)):
            su=np.arange(-390,Z.LEN+50,8.6)+k*2.
            def sf(f,su=su,sg=sg,av=av): p=on(su,np.full_like(su,av),sg,f,2.0); q=on(su+4,np.full_like(su,av),sg,f,2.0); d=q-p; return p,np.c_[np.zeros((len(su),2)),np.arctan2(d[:,1],d[:,0])-np.pi/2],None
            Points(f'st{sg}{k}',sb,sf)
    # top stop
    # ice wall below each tooth line
    wu=np.arange(-20,Z.LEN+66,2.2); kk=np.linspace(0,1,34); WU,WK=np.meshgrid(wu,kk,indexing='ij')
    for sg in(-1,1):
        n1=6*np.sin(WU/9.+3*np.sin(WU/31.)+sg)*np.sin(WK*5+WU/17.)+4.*np.sin(WU/3.7+WK*9+2*np.sin(WU/11.)); n1=(n1*.45+3.5*np.abs(np.sin(WU/14.+1.5*np.sin(WU/23.+sg))))*np.clip(WK*6,0,1); F=gridfaces(*WU.shape); F=F if sg>0 else F[:,::-1]
        def wp(f,sg=sg,n1=n1):
            w=Z.half(WU,f); x,y=Z.world(WU,sg*np.maximum(w-np.minimum(n1+WK**2*9,w*.9)+1.,0)); z=R(WU,0*WU)-WK*(Z.DEEP+4)-1.; return np.stack([x,y,z],-1).reshape(-1,3)
        o=npmesh(f'wall{sg}',wp(600),F,wallm(),None,dict(k=WK.ravel())); HOOKS.append(lambda f,o=o,wp=wp:setv(o,wp(f)))
    M=np.load('cache/s5_m.npz'); x,y=Z.world(M['U'],M['V']); npmesh('meadow',np.stack([x,y,M['Z']],-1).reshape(-1,3),gridfaces(*x.shape),meadow(),None,dict(st=M['st'].ravel()))
    rs=np.random.RandomState(3); n=5200; i=rs.randint(0,x.shape[0],n); j=rs.randint(0,x.shape[1],n); ok=(M['st'][i,j]>2.6)&(np.sin(x[i,j]/27)+np.sin(y[i,j]/19+1)+rs.randn(n)*.5>.4); i,j=i[ok],j[ok]; P=np.c_[x[i,j],y[i,j],M['Z'][i,j]]; n=len(P); br_=a_trees.build('summer',1,3,.22); c=np.c_[np.array([.07,.13,.025])*(.7+.7*rs.rand(n,1)),np.ones(n)].astype('f4'); scatter('shrub',br_,P,rs.rand(n)*6,.10+.16*rs.rand(n)**2,rs.randint(0,3,n),col=c); fr=a_trees.build('fir',1,2,.4); k=rs.rand(n)<.035; scatter('firm',fr,P[k],rs.rand(n)[k]*6,(.45+.4*rs.rand(n))[k],rs.randint(0,2,n)[k],col=c[k])
    # slider
    f=np.arange(600,752); su=Z.slider(f); q=[]; p=[]
    for s_ in su: a0,b0=on(np.array([s_-20.]),np.array([0.]),1,600,0)[0],on(np.array([s_+20.]),np.array([0.]),1,600,0)[0]; X,Y=Z.world(s_,0.); p.append((X,Y,(a0[2]+b0[2])/2+2.2)); q.append(list(Quaternion((0,0,1),-a)@Quaternion((1,0,0),math.atan2(b0[2]-a0[2],40))))
    e=inst(a_zipper.build(),'slider'); bake_xf(e,np.array(p),np.array(q),600); bake(a_zipper.build.tab,'rotation_euler',np.c_[.115+.035*np.sin(np.arange(152)/14.),0*f,.05*np.sin(np.arange(152)/19.)],600)
    # camp
    T1,Pn,Ct=a_zipper.tents(); tv=np.array([(26,-158),(14,-150),(31,-141),(8,-137),(20,-128),(-46,136),(-58,147)],float); col=np.array([(.80,.10,.015,1),(.75,.26,.02,1),(.80,.12,.02,1),(.75,.30,.02,1),(.62,.02,.02,1),(.78,.06,.02,1),(.80,.20,.02,1)],np.float32)
    def pl(tv,h=0.):
        def fn(f): sg=np.sign(tv[:,1]); av=np.abs(tv[:,1]); w=Z.half(tv[:,0],f)*np.exp(-av/330.)+av; X,Y=Z.world(tv[:,0],sg*w); return np.c_[X,Y,R(tv[:,0],tv[:,1])+h],np.c_[0*av,0*av,av*1.7],np.full(len(av),1.15)
        return fn
    Points('tents',T1,pl(tv),col); pv=np.r_[tv[[0,1,3,4,4,5,6]]+np.array([[6,3],[-5,6],[-6,2],[7,5],[-6,-4],[-6,3],[5,-6]]),[[-20,-142],[-23,-143.5],[-30,-139]]]; Points('people',Pn,pl(pv),np.array([(.6,.08,.02,1),(.05,.12,.3,1),(.5,.3,.03,1)]*4,np.float32)[:len(pv)]); Points('cat',bm_join(Ct),pl(np.array([[-52.,-118.]])))
    # powder and blocks
    volfile('snow5',smoke('powder',.075,(.96,.97,.99),.3,emit=.14,ecol=(.75,.84,1.))); E=np.load('cache/s5_em.npz'); nb=len(E['b']); r1=rs.randn(nb,3)*1.4; g0=M['Z']
    def bl(f):
        t_=(f-E['b'])/30.; k=(t_>0); t_=np.where(k,t_,0); fl=np.sqrt(np.maximum(2*(Z.DEEP-7)/9.81,0)); vz=E['v'][:,2]; tl=(vz+np.sqrt(vz**2+2*9.81*(Z.DEEP-6)))/9.81; th_=np.minimum(t_,tl); p=E['p']+E['v']*th_[:,None]; p[:,2]-=4.905*th_**2; return p,r1*th_[:,None],np.where(k,E['s'],1e-4)
    im=mat('block',lambda nt,N:N('BsdfPrincipled',i_Base_Color=mixc(nt,noise(nt,pos(nt),.3,4),(.55,.76,.84),(.92,.95,.97)),i_Roughness=.35),(.8,.9,1,1)); bo=bm_obj('block',lambda b,m_:b.ops.create_icosphere(m_,subdivisions=1,radius=1.),coll('src_block',False),im,12,.06,1); co=np.zeros(36); bo.data.vertices.foreach_get('co',co); bo.data.vertices.foreach_set('co',co*(1+.38*np.sin(np.arange(36)*2.1))); Points('blocks',bo,bl)
    # crumbs of ice that lie along the tape
    n=2600; cu=rs.uniform(-330,Z.LEN,n); ca=np.where(rs.rand(n)<.7,Z.TAPE+rs.randn(n)*3.5,rs.uniform(6,46,n)); cs=rs.choice([-1,1],n); h=np.where(ca<44,1.8,.3)
    def cr(f): 
        w=Z.half(cu,f)+ca; X,Y=Z.world(cu,cs*w); return np.c_[X,Y,R(cu,0*cu)*.6+R(cu,cs*ca)*.4+h],None,cz
    cz=np.exp(rs.randn(n)*.6)*.75; Points('crumbs',bo,cr)
    t=np.arange(151)/150.; cu_=-375.-14*t; cv=46+5*t; X,Y=Z.world(cu_,cv); X2,Y2=Z.world(330-10*t,-4+0*t); camera(np.c_[X,Y,2505.5+186-3*t],np.c_[X2,Y2,2536+0*t],28,f0=600)
def bm_join(c):
    """one mesh from a collection"""
    dg=bpy.context.evaluated_depsgraph_get(); V,F,I,M=[],[],[],[]; o=0; tmp=coll('tmpj'); 
    for ob in c.objects: tmp.objects.link(ob)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    for ob in c.objects:
        me=ob.evaluated_get(dg).to_mesh(); V+=[tuple(ob.matrix_world@v.co) for v in me.vertices]; F+=[tuple(o+i for i in p.vertices) for p in me.polygons]; o=len(V); m=ob.data.materials[0]; M+=[m] if m not in M else []; I+=[M.index(m)]*len(me.polygons)
    bpy.context.scene.collection.children.unlink(tmp); r=mesh('joined',V,F,coll('src_join',False),M); r.data.polygons.foreach_set('material_index',np.array(I,np.int32)); return r
