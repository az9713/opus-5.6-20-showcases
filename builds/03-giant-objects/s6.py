"""Shot 6: a match lights the sun, which is a gas burner on the horizon. Night becomes morning."""
from kit import *
import a_burner,a_trees
from kit import _set as _kset
def landm():
    def b(nt,N):
        p=pos(nt); sl=attr(nt,'slope'); h=attr(nt,'hgt'); n=noise(nt,p,.004,8,.65); f=noise(nt,p,.05,6,.7); fo=mixc(nt,f,(.035,.075,.022),(.085,.14,.04)); me=mixc(nt,n,(.14,.19,.05),(.23,.24,.09)); c=mixc(nt,ramp(nt,noise(nt,p,.0016,7,.65),(.47,0),(.55,1)),fo,me); rk=mixc(nt,1.,tex(nt,p,'dl/rock_face_03/rock_face_03_diff_2k.jpg',170.,proj='BOX'),(1.,1.1,1.25),'MULTIPLY'); c=mixc(nt,ramp(nt,M_(nt,'ADD',sl,M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',f,.5),.5)),(.85,0),(1.15,1)),c,rk); c=mixc(nt,ramp(nt,M_(nt,'ADD',M_(nt,'DIVIDE',h,2400.),M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',n,.5),.35)),(.66,0),(.74,1)),c,(.62,.64,.68))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.9,i_Specular_IOR_Level=.2,i_Normal=bump(nt,f,.9,9.))
    return mat('land6',b,(.1,.15,.06,1))
def waterm():
    def b(nt,N):
        p=pos(nt); d=N('CameraData').outputs['View Distance']; w=M_(nt,'ADD',noise(nt,V_(nt,'MULTIPLY',p,(1.,.6,1.)),.035,5,.6),M_(nt,'MULTIPLY',noise(nt,p,.16,4,.6),.35)); calm=ramp(nt,noise(nt,V_(nt,'MULTIPLY',p,(1.,.45,1.)),.0011,4,.6),(.42,.4),(.6,1.)); return N('BsdfPrincipled',i_Base_Color=(.006,.016,.022,1),i_Roughness=M_(nt,'ADD',.06,M_(nt,'MULTIPLY',ramp(nt,M_(nt,'DIVIDE',d,20000.),(.05,0),(1,1)),.16)),i_IOR=1.333,i_Normal=bump(nt,M_(nt,'MULTIPLY',w,calm),.42,5.))
    return mat('water6',b,(.02,.05,.08,1))
def lerp(a,b,t): return tuple(x*(1-t)+y*t for x,y in zip(a,b))
SUNP=None
def build():
    global SUNP
    cx,cy=T.S6C; a=math.radians(T.S6H); fw=np.array([math.sin(a),math.cos(a),0]); rt=np.array([math.cos(a),-math.sin(a),0]); up=np.array([0,0,1.]); drop=T.S6D**2/(2*6371000*1.16); SUNP=np.array([cx,cy,0])+fw*T.S6D+up*(64-drop+T.S6R*.42); el=math.degrees(math.atan2(SUNP[2]-900,T.S6D)); sd=sundir(T.S6H,el)
    HZ.update(beta=2.4e-5,H=1500.,col=(.02,.03,.06),sun=sd,glow=(.05,.06,.1),k=1.,p=7.)
    V={}
    def grad(nt,d,az,e):
        s=N_(nt,'VectorMath'); s.operation='DOT_PRODUCT'; nt.links.new(d,s.inputs[0]); s.inputs[1].default_value=sd; sa=M_(nt,'MAXIMUM',s.outputs[1],0.); u=M_(nt,'DIVIDE',M_(nt,'MAXIMUM',e,0.),1.5)
        low=nt.nodes.new('ShaderNodeRGB'); mid=nt.nodes.new('ShaderNodeRGB'); top=nt.nodes.new('ShaderNodeRGB'); gl=nt.nodes.new('ShaderNodeRGB'); V.update(low=low,mid=mid,top=top,gl=gl)
        c=mixc(nt,ramp(nt,u,(0,0),(.13,1)),low.outputs[0],mid.outputs[0]); c=mixc(nt,ramp(nt,u,(.08,0),(.6,1)),c,top.outputs[0]); c=mixc(nt,1.,c,V_(nt,'SCALE',gl.outputs[0],s=M_(nt,'POWER',sa,38.)),'ADD')
        # thin high clouds, lit from below
        q=nt.nodes.new('ShaderNodeCombineXYZ'); z=M_(nt,'ADD',M_(nt,'MAXIMUM',e,0.),.06); nt.links.new(M_(nt,'DIVIDE',M_(nt,'MULTIPLY',az,1.),z),q.inputs[0]); nt.links.new(M_(nt,'DIVIDE',1.,z),q.inputs[1]); n=noise(nt,V_(nt,'MULTIPLY',q.outputs[0],(.55,.85,1.)),1.,7,.62,dist=.5); cm=M_(nt,'MULTIPLY',ramp(nt,n,(.47,0),(.68,1)),ramp(nt,u,(.025,0),(.09,1),(.35,.8),(.7,0))); cl=nt.nodes.new('ShaderNodeRGB'); V['cl']=cl; c=mixc(nt,M_(nt,'MULTIPLY',cm,.75),c,mixc(nt,1.,cl.outputs[0],V_(nt,'SCALE',gl.outputs[0],s=M_(nt,'MULTIPLY',M_(nt,'POWER',sa,9.),.8)),'ADD'))
        st=nt.nodes.new('ShaderNodeTexVoronoi'); nt.links.new(d,st.inputs[0]); st.inputs['Scale'].default_value=210.; sv=nt.nodes.new('ShaderNodeValue'); V['st']=sv; w=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(st.outputs['Color'],w.inputs[0]); s2=M_(nt,'MULTIPLY',M_(nt,'MULTIPLY',ramp(nt,st.outputs['Distance'],(.03,1),(.10,0)),M_(nt,'POWER',w.outputs[0],9.)),sv.outputs[0]); k=nt.nodes.new('ShaderNodeCombineXYZ'); [nt.links.new(M_(nt,'MULTIPLY',s2,ramp(nt,u,(.03,0),(.2,1))),k.inputs[i]) for i in range(3)]; return mixc(nt,1.,c,k.outputs[0],'ADD')
    N_=lambda nt,t:nt.nodes.new('ShaderNode'+t)
    world(1.,grad=grad); D=np.load('cache/s6.npz'); npmesh('land',D['V'],gridfaces(*D['shape'])[:,::-1],landm(),None,{k:D[k] for k in('slope','hgt','flow')})
    import land_np as LN; X,Y=LN.fan(cx,cy+300,T.S6H,36,300,90000,260,420); d2=((X-cx)**2+(Y-cy)**2)/(2*6371000*1.16); npmesh('lake',np.c_[X.ravel(),Y.ravel(),(65-d2).ravel()],gridfaces(*X.shape)[:,::-1],waterm())
    t=np.load('cache/s6_t.npz'); P=t['P']; n=len(P); rs=np.random.RandomState(2); r=np.hypot(P[:,0]-cx,P[:,1]-cy); o=a_trees.build('fir',1,2,.6)+a_trees.build('fir',9,2,.28)+a_trees.build('summer',7,2,.3); b=r>2500; idx=np.where(b,2+rs.randint(0,4,n),rs.randint(0,2,n)); col=np.c_[np.where((idx>3)[:,None],np.array([[.055,.085,.022]]),np.array([[.024,.042,.018]]))*(.7+.6*rs.rand(n,1)),np.ones(n)].astype('f4'); scatter('tr',o,P,rs.rand(n)*6,np.where(b,1.05,1.)*(.8+.5*rs.rand(n)),idx,col=col)
    lm=emit('town',(1,.62,.28),1.); lo=sphere('lamp',1.,coll('src_lamp',False),lm,8,5); G=t['G']; scatter('town',[lo],G,np.zeros(len(G)),3.2*np.exp(rs.randn(len(G))*.35),np.zeros(len(G),int))
    # burner on the horizon
    M=Matrix((rt,up,np.cross(rt,up))).transposed(); q=M.to_quaternion(); Rr=T.S6R; e=inst(a_burner.build(),'burner',loc=SUNP,scale=Rr); e.rotation_mode='QUATERNION'; e.rotation_quaternion=q; su=a_burner.sun(); so=su.copy(); bpy.context.scene.collection.objects.link(so); so.location=SUNP; so.scale=(Rr,)*3; so.rotation_mode='QUATERNION'; so.rotation_quaternion=q; heat=su.data.materials[0].node_tree.nodes['heat'].outputs[0]
    ang=np.arange(a_burner.NP)*T.TAU/a_burner.NP; A0=math.radians(33.); ph=rs.rand(a_burner.NP)*50; Mx=np.array(M)
    fo=a_burner.teardrop('fout',1.,.115,coll('src_fo',False),a_burner.flamem('fblue',(.015,.10,1.),(.10,.06,1.),2.6,1.3)); fi=a_burner.teardrop('fin',1.,.10,coll('src_fi',False),a_burner.flamem('fcore',(.06,.42,1.),(.02,.16,1.),4.2,1.6)); ft=a_burner.teardrop('ftip',1.,.10,coll('src_ft',False),a_burner.flamem('ftip',(.10,.08,.9),(1.,.30,.06),.8,1.3))
    def fl(kind):
        L0,w0=dict(o=(.27,.30),i=(.13,.20),t=(.38,.24))[kind]
        def fn(f):
            t_=T.lt(f,6); on=T.ring_on(ang-A0,f); pop=1+.9*np.exp(-((t_-T.LIT-.95*np.abs((ang-A0+np.pi)%T.TAU-np.pi)/np.pi-.14)/.14)**2); fk=1+.10*np.sin(t_*13+ph)+.08*np.sin(t_*23+ph*1.7); l=L0*on*pop*fk+1e-4; dv=np.c_[np.cos(ang),np.sin(ang)+.10*l/L0,.10+0*ang]; dv/=np.linalg.norm(dv,axis=1,keepdims=True); W=dv@Mx.T; p=SUNP+(np.c_[np.cos(ang),np.sin(ang),0*ang-.08]*np.array([1.0,1.0,1.]))@Mx.T*Rr
            # rotation that turns +Z to W: angles around X and Y
            ex=np.arctan2(-W[:,1],W[:,2]); ey=np.arcsin(np.clip(W[:,0],-1,1)); ex=np.arccos(np.clip(W[:,2],-1,1)); ez=np.arctan2(W[:,1],W[:,0])+np.pi/2; return p,np.c_[ex,0*ex,ez],np.c_[w0*(.4+.6*on),w0*(.4+.6*on),l]*Rr
        return fn
    for k_,ob in(('o',fo),('i',fi),('t',ft)): x=Points('flames'+k_,ob,fl(k_)).o; x.visible_shadow=False
    # match
    sc=430.; con=SUNP+(rt*math.cos(A0)+up*math.sin(A0))*Rr*1.10-fw*300; f=np.arange(750,902); tt=T.lt(f,6); mv=T.hermite(tt,[(-1,5200,-900),(0,3000,-380),(.75,800,-60),(T.LIT,60,0),(1.75,330,40),(2.7,2500,-420),(3.6,7000,-1500),(5.5,15000,-3000)]); mp=con+rt*mv[:,:1]+up*mv[:,1:2]; tl=-.16+.05*np.sin(tt*1.1); mq=[list((Matrix((rt*math.cos(z)+up*math.sin(z),fw,np.cross(rt*math.cos(z)+up*math.sin(z),fw))).transposed()).to_quaternion()) for z in tl]; m_=inst(a_burner.match(),'match',scale=sc); bake_xf(m_,mp,np.array(mq),750)
    fa=[]; 
    for nm,L,w,c0,c1,st,pw in(('mf0',6.,1.6,(1.,.40,.05),(1.,.22,.01),1.5,1.2),('mf1',4.7,1.2,(1.,.55,.10),(1.,.38,.04),2.,1.5),('mf2',3.1,.75,(1.,.72,.25),(1.,.55,.12),3.5,1.7),('mfb',1.2,.92,(.08,.22,1.),(.2,.2,.9),2.6,.9)):
        ob=a_burner.teardrop(nm,L,w,None,a_burner.flamem(nm,c0,c1,st,pw,L),40,46,.55); ob.visible_shadow=False; V0=np.zeros(len(ob.data.vertices)*3); ob.data.vertices.foreach_get('co',V0); _kset(ob.data,'fz','FLOAT','POINT',V0[2::3]/L); fa.append((ob,V0.reshape(-1,3),L))
    ml=bpy.data.lights.new('ml','POINT'); ml.color=(1,.48,.15); ml.shadow_soft_size=900.; mo=put(bpy.data.objects.new('ml',ml)); s1=sunlamp(T.S6H,max(el,1.)+7.,0.,(1,.50,.20),1.6); s2=sunlamp(T.S6H,max(el,1.)+2.,0.,(.12,.32,1.),14.); moon=sunlamp(T.S6H+118,38,.055,(.55,.70,1.),1.); hz=_haze_nodes(); tw=[x for x in lm.node_tree.nodes if x.type=='EMISSION'][0]
    def hook(f):
        t_=float(T.lt(f,6)); i=min(max(f-750,0),151); d=float(T.dawn(f)); on=float(T.ring_on(ang-A0,f).mean()); fk=1+.12*math.sin(t_*11)+.08*math.sin(t_*19+1); 
        for ob,V0,L in fa:
            z=V0[:,2]/L; w=V0.copy(); wob=z**1.4; w[:,0]+=wob*(.55*math.sin(t_*5.1)+.30*np.sin(t_*9.-z*5.))-wob*np.clip(-mv_(tt,mv,i),-1.6,1.6); w[:,1]+=wob*.3*math.sin(t_*6.7+1); r=1+.13*np.sin(z*11-t_*15.); w[:,0]=w[:,0]*r; w[:,2]=V0[:,2]*(1+.10*math.sin(t_*8.3)+.07*math.sin(t_*15.1)); W=mp[i]+(rt*w[:,:1]+fw*w[:,1:2]+up*(w[:,2:]-.75))*sc; setv(ob,W)
        ml.energy=2.6e9*fk*(1-.9*float(T.ss(2.6,3.6,t_))); mo.location=mp[i]+up*sc*1.6-fw*sc*2.5
        h=float(T.ss(1.7,3.9,t_)); heat.default_value=.05+.35*on+8.*h**2.2; s1.data.energy=5.2*d**1.25; s1.data.color=lerp((1,.33,.10),(1,.70,.44),d); s2.data.energy=.42*on*(1-.7*d); moon.data.energy=.16*(1-d)+1.1*d; moon.data.color=lerp((.55,.70,1.),(.80,.88,1.),d)
        N0=dict(low=(.030,.045,.085),mid=(.014,.024,.058),top=(.004,.008,.024),gl=(.02,.03,.06),cl=(.022,.03,.055)); B0=(.04,.13,.42); N1=dict(low=(.88,.52,.32),mid=(.34,.42,.60),top=(.07,.15,.38),gl=(1.7,.72,.22),cl=(.78,.42,.34))
        for k,v in N0.items():
            c=lerp(v,N1[k],d); 
            if k in('gl','low','cl'): c=tuple(x+y*on*(1-d)*{'gl':1.1,'low':.14,'cl':.16}[k] for x,y in zip(c,B0))
            V[k].outputs[0].default_value=(*c,1)
        V['st'].outputs[0].default_value=2.2*(1-d)**3; hc=lerp((.012,.020,.045),(.30,.34,.44),d); hc=tuple(x+y*on*(1-d)*.10 for x,y in zip(hc,B0)); gc=lerp((.03,.035,.06),(.95,.52,.28),d); gc=tuple(x+y*on*(1-d)*.5 for x,y in zip(gc,B0)); hz(hc,gc); tw.inputs['Strength'].default_value=9.*(1-d)**1.5+.02
    HOOKS.append(hook); hook(750)
    t=np.arange(151)/150.; C=np.array([cx,cy,0])+fw*(-300+520*t)[:,None]-rt*(120*t)[:,None]; C[:,2]=905-25*t; Tg=np.array([cx,cy,0])+fw*20000-rt*0+rt*(1500-300*t)[:,None]; Tg[:,2]=560+130*t; camera(C,Tg,33,f0=750)
def mv_(tt,mv,i): return (mv[min(i+1,len(mv)-1),0]-mv[max(i-1,0),0])/2*30/3200.
def _haze_nodes():
    """the haze colours of all materials and of the world, so that a hook can change them"""
    L=[]
    for nt in[kit_D()['haze'],bpy.context.scene.world.node_tree]:
        for n in nt.nodes:
            if n.type=='MIX' and n.data_type=='RGBA' and not n.inputs[6].is_linked and not n.inputs[7].is_linked and tuple(round(x,4) for x in n.inputs[6].default_value[:3])==tuple(round(x,4) for x in HZ['col']): L.append(n)
    def f(a,b):
        for n in L: n.inputs[6].default_value=(*a,1); n.inputs[7].default_value=(*b,1)
    assert len(L)==2,len(L); return f
def kit_D():
    import kit; return kit._D
