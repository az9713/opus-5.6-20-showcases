"""Steam iron, about 150 m long, and the red fishing boat (24 m). Iron: origin = middle of the sole plate at the water line, point to +X."""
from kit import *
NAME='HALVORN'
def plan(L,W,N=180,back=.92):
    """outline of the sole: point at +x, round heel at -x. L = half length, W = half width"""
    t=np.linspace(0,T.TAU,N,endpoint=False); x=np.cos(t); s=np.sin(t); u=(1-x)/2; w=np.clip(u,1e-6,1)**.62*1.04*(1-np.clip((u-.80)/.2,0,1)**2.6*.999)**.5; return np.c_[L*x,W*np.sign(s)*w*np.where(np.abs(s)<1e-9,0,1)]
def build():
    c=coll('iron',False); S=60.
    ch=worn('i_chrome',(.80,.81,.83),.075,1.,S,.9,.10,bmp=.3); ch2=worn('i_chrome2',(.70,.71,.73),.16,1.,S,1.,.22); bk=worn('i_black',(.018,.018,.02),.26,0.,S,.8,.22,dirtc=(.11,.105,.095)); al=worn('i_sole',(.50,.50,.51),.24,1.,S,1.2,.35)
    ring=lambda L,W,z,dx=0.,tilt=0.:np.c_[plan(L,W)+np.array([dx,0]),np.full(180,z)+tilt*plan(L,W)[:,0]]
    loft('soleplate',[ring(74,30,-7),ring(75,31,-5),ring(75,31,1.5),ring(74.4,30.4,2.4)],c,al,True,28)
    pr=[(74.0,29.8,2.2),(76.2,31.6,3.2),(76.6,32,4.4),(76.6,32,10.5),(76.2,31.6,11.4),(75.2,30.8,11.8),(75.2,30.8,12.6),(76.2,31.6,13.1),(76.4,31.8,14.2),(76.2,31.6,15.2),(75.2,30.8,15.7),(75.2,30.8,16.4),(76,31.5,17.),(76.,31.5,21),(75.3,30.9,23.6),(73.6,29.6,26.4),(70.8,27.5,28.8),(66.5,24.6,30.9),(60,20.6,32.6),(50,15.6,33.8),(38,10,34.4)]
    loft('body',[ring(L,W,z,-(76-L)*.32) for L,W,z in pr],c,ch,True,24)
    # handle base, handle with finger waves
    loft('hbase',[np.c_[superell(a,b,3.4,120)+np.array([-22,0]),np.full(120,z)] for a,b,z in((47,13.5,32.5),(48.5,14.6,33.5),(48.5,14.6,38.4),(47.6,13.8,39.6),(44,11,40.2))],c,bk)
    K_=np.array([(-60,36,6.6,6.4),(-61.5,45,5.8,5.4),(-61.5,56,5.6,5.0),(-56,66,6.2,5.4),(-46,71,6.8,5.6),(-30,73.2,6.9,5.6),(-12,73.6,6.9,5.6),(4,71.8,7.,5.8),(13.5,65,6.9,6.2),(17.5,55,6.,5.8),(17,45,5.8,5.6),(13,36,7.,6.4)]); u=np.linspace(0,1,130); Q=T.hermite(u,np.c_[np.linspace(0,1,len(K_)),K_]); P=Q[:,:2]; t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); R=[]
    for i in range(len(u)):
        n=np.array([-t[i,1],t[i,0]]); o=superell(1,1,2.7,44); wave=1.05*max(0,math.sin((P[i,0]+46)/50*4*T.TAU/1.0))**1. if -44<P[i,0]<4 and P[i,1]>62 else 0
        a=o[:,1]*Q[i,3]; a=np.where(a<0,a*(1-.20*wave),a); R.append(np.c_[P[i,0]+n[0]*a,o[:,0]*Q[i,2],P[i,1]+n[1]*a])
    loft('handle',R,c,bk,True,50)
    for x,z in((-61.5,43.5),(17,45.5)):
        for sd in(-1,1): o=lathe(f'riv{x}{sd}',[(3.3,0),(3.4,.8),(2.9,1.5),(1.8,2.0),(.1,2.2)],c,ch,40); align(o,(x,sd*5.5,z),(0,sd,0))
    # lamp, dial
    lathe('lampring',[(3.9,0),(4.1,.6),(4.1,1.4),(3.2,1.9)],c,ch,48,loc=(1,-4.4,40)); sphere('lamp',2.9,c,mat('lamp',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.75,.02,.01,1),i_Roughness=.12,i_Coat_Weight=1.,i_Emission_Color=(1,.05,.01,1),i_Emission_Strength=1.6),(.8,.05,.03,1)),40,20,loc=(1,-4.4,41.1),scale=(1,1,.62))
    dx=41; lathe('dialbase',[(12.5,27.5),(12.6,31),(12,33),(10.6,33.6)],c,ch,96,loc=(dx,0,0)); a=np.linspace(0,T.TAU,240,endpoint=False); g=1-.05*(np.arange(240)%10<4); loft('dial',[np.c_[8.4*g*np.cos(a),8.4*g*np.sin(a),np.full(240,z)] for z in(33.4,39.2)]+[np.c_[7.6*np.cos(a),7.6*np.sin(a),np.full(240,39.9)]],c,bk,True,30,loc=(dx,0,0)); box('dialmark',(6,1.1,.5),c,simple('red',(.6,.02,.015),.4),.1,loc=(dx-2.5,-2,40.),rot=(0,0,.6)); torus('dialrim',12.55,.35,c,ch,96,8,loc=(dx,0,30.2))
    # back: cord entry, spring, braided cord
    box('heel',(6,18,12),c,bk,1.6,loc=(-73,0,22)); f0=np.array([-66.,0,49.]); K2=np.array([(-62,0,47),(-68,0,53),(-76,0,62),(-88,2,77),(-103,5,100),(-122,10,134),(-148,18,182),(-182,30,250)],float); Q=T.hermite(np.linspace(0,1,700),np.c_[np.linspace(0,1,len(K2)),K2]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    tg=np.gradient(Q,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); A=np.cross(tg,[0,1,0]); A/=np.linalg.norm(A,axis=1,keepdims=True); B=np.cross(tg,A)
    n=48; q=np.arange(n)*T.TAU/n; r=3.1; V=(Q[:,None]+r*(A[:,None]*np.cos(q)[None,:,None]+B[:,None]*np.sin(q)[None,:,None])).reshape(-1,3); i=np.arange(699)[:,None]*n; j=np.arange(n)[None]; F=np.stack([i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j],-1).reshape(-1,4)
    def cord(nt,N):
        s=attr(nt,'cs'); th=attr(nt,'ct'); a1=M_(nt,'FRACT',M_(nt,'ADD',M_(nt,'DIVIDE',s,13.),th)); a2=M_(nt,'FRACT',M_(nt,'SUBTRACT',M_(nt,'DIVIDE',s,13.),th)); f=M_(nt,'MULTIPLY',M_(nt,'LESS_THAN',a1,.5),M_(nt,'LESS_THAN',a2,.5)); tw=M_(nt,'MULTIPLY',M_(nt,'SINE',M_(nt,'MULTIPLY',M_(nt,'ADD',M_(nt,'DIVIDE',s,13.),th),T.TAU*12)),M_(nt,'SINE',M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',M_(nt,'DIVIDE',s,13.),th),T.TAU*12)))
        return N('BsdfPrincipled',i_Base_Color=mixc(nt,f,(.02,.02,.022),(.46,.40,.29)),i_Roughness=.85,i_Sheen_Weight=.3,i_Normal=bump(nt,tw,.8,.25))
    npmesh('cord',V,F,mat('cord',cord),c,{'cs':np.repeat(L,n),'ct':np.minimum(np.tile(q/T.TAU,700),1)}); 
    k=L<34; u=L[k]; h=[]; m=int(u[-1]*14); us=np.linspace(0,u[-1],m); ip=lambda X:np.stack([np.interp(us,L,X[:,z]) for z in range(3)],1); th=us/2.35*T.TAU; h=ip(Q)+ (ip(A)*np.cos(th)[:,None]+ip(B)*np.sin(th)[:,None])*(4.2-.6*us[:,None]/34); tube('spring',h,.78,c,ch2,10); o=lathe('entry',[(5.4,-3),(5.8,-1),(5.8,3),(5,4)],c,ch2,48); align(o,Q[6],tg[6])
    # name plate on both sides, follows the body (made flat, then bent by a lattice of points)
    def sidey(x,z): 
        P=plan(75.6,31.2); m=P[:,1]>0; X=P[m]; X=X[np.argsort(X[:,0])]; return np.interp(x,X[:,0],X[:,1])
    for sd in(-1,1):
        nx=60; X=np.linspace(-51,3,nx); Z=(17.8,18.3,25.2,25.7); V=[]; lean=lambda z:-(max(z-21,0)/5.)**2*1.5
        rows=[(17.6,.1),(18.0,1.1),(25.4,1.1),(25.8,.1)]
        for z,o in rows:
            for x in X: V.append((x,sd*(sidey(x,z)+o+lean(z)+.25),z))
        F=[(i*nx+j,i*nx+j+1,i*nx+nx+j+1,i*nx+nx+j) for i in range(3) for j in range(nx-1)]; F=[f[::-1] for f in F] if sd<0 else F
        ob=mesh(f'plate{sd}',V,F,c,worn('i_plate',(.035,.034,.033),.32,.6,S,1.1,.35,dirtc=(.18,.16,.13)),40); 
        for x in(-48.6,.6): s=lathe(f'ps{x}{sd}',[(.95,0),(.95,.35),(.6,.6),(.05,.65)],c,ch,24); align(s,(x,sd*(sidey(x,21.7)+1.3),21.7),(0,sd,0))
        cu=bpy.data.curves.new('txt','FONT'); cu.body=NAME; cu.size=7.6; cu.extrude=.28; cu.bevel_depth=.08; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.space_character=1.22; to=bpy.data.objects.new('txt',cu); bpy.context.scene.collection.objects.link(to); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(to.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(to)
        co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); x=-24+(co[:,0]*1.05)*(1 if sd<0 else -1); z=21.75+co[:,1]*.98; y=np.array([sidey(a,b)+lean(b) for a,b in zip(x,z)])+1.35+co[:,2]; me.vertices.foreach_set('co',np.c_[x,sd*y,z].ravel()); me.update(); put(bpy.data.objects.new(f'name{sd}',me),c,worn('i_letters',(.74,.70,.62),.25,1.,S,.8,.25))
    return c
def boat():
    c=coll('boat',False); hu=clad=simple('hull',(.36,.018,.014),.35); wh=simple('bwhite',(.62,.61,.57),.5); dk=simple('deck',(.20,.15,.10),.8); bl=simple('bblack',(.02,.02,.02),.5); gl=simple('bglass',(.02,.03,.035),.08); st=simple('bsteel',(.35,.34,.33),.5); ye=simple('byellow',(.6,.36,.05),.5)
    xs=np.linspace(-12,12.6,26); R=[]
    for x in xs:
        u=(x+12)/24.6; b=3.5*(1-np.clip((u-.52)/.48,0,1)**2.4)*(.80+.2*np.clip(u/.2,0,1)); sh=2.1+2.4*np.clip((u-.45)/.55,0,1)**2+.5*np.clip((.2-u)/.2,0,1); b=max(b,.05); k=-1.7+1.2*np.clip((u-.85)/.15,0,1); R.append([(x+.9*np.clip((u-.8)/.2,0,1)*(z-k)/4,y,z) for y,z in((0,k),(b*.55,k+.35),(b*.9,.3),(b,sh-.45),(b*1.02,sh),(b*.94,sh),(b*.94,sh-.7),(-b*.94,sh-.7),(-b*.94,sh),(-b*1.02,sh),(-b,sh-.45),(-b*.9,.3),(-b*.55,k+.35))])
    o=loft('hull',R,c,[hu,wh,dk,bl],True,35); I=np.zeros(len(o.data.polygons),np.int32)
    for q in range(25*13): j=q%13; I[q]={3:1,4:1,5:1,6:2,7:1,8:1,9:1}.get(j,3 if j in(0,12) else 0)
    o.data.polygons.foreach_set('material_index',I)
    box('house',(6,4.4,3.),c,wh,.15,loc=(-4.5,0,3)); box('bridge',(3.6,3.8,2.4),c,wh,.15,loc=(-3.9,0,5.6)); box('win',(3.7,3.5,.9),c,gl,.05,loc=(-3.88,0,6.)); box('win2',(3.2,3.9,.8),c,gl,.05,loc=(-3.9,0,6.)); box('roof',(4.4,4.4,.25),c,wh,.08,loc=(-3.8,0,6.95)); cyl('fun',.5,2.2,c,ye,20).location=(-6.6,0,5.5)
    for x,h in((-4.4,13),(4.6,11.5)): cyl(f'm{x}',.16,h,c,ye,10).location=(x,0,h/2+1)
    tube('rig',[np.array(p,float) for p in([(12.6,0,4.6),(4.6,0,12)],[(4.6,0,12),(-4.4,0,13.8)],[(-4.4,0,13.8),(-11.6,0,2.8)],[(4.6,0,7),(10.4,0,9.8)],[(10.4,0,9.8),(4.6,0,12)],[(-4.4,0,8),(-10.8,0,11)],[(-10.8,0,11),(-4.4,0,13.6)],[(4.6,0,12),(3.4,3.2,2.2)],[(4.6,0,12),(3.4,-3.2,2.2)],[(-4.4,0,13.8),(-8,3.,2.4)],[(-4.4,0,13.8),(-8,-3.,2.4)])],.07,c,st,6)
    for i,(x,y) in enumerate(((1,1),(2.4,-1.2),(6,.8),(7.2,-.6),(-9.5,.9))): box(f'cr{i}',(1.6,1.2,.9),c,[ye,hu,st,wh,st][i],.08,loc=(x,y,2.2+.35*(x>5)))
    cyl('winch',.7,2.4,c,st,20,rot=(math.pi/2,0,0),loc=(3.,0,2.7)); return c
