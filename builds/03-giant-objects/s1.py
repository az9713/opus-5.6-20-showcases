"""Shot 1: an iron as large as a ship makes a storm sea flat."""
from kit import *
import a_iron,sea,json
def water():
    def b(nt,N):
        p=pos(nt); q=N('CombineXYZ',i_0=attr(nt,'ux'),i_1=attr(nt,'uy')).outputs[0]; fo=attr(nt,'foam'); fl=attr(nt,'flat'); wk=attr(nt,'wake'); hh=attr(nt,'hgt'); ct=attr(nt,'edge')
        # lace: thin web + bubbles, eaten away where there is little foam
        warp=V_(nt,'ADD',q,V_(nt,'SCALE',N('TexNoise',i_0=q,i_Scale=.16,i_Detail=4.).outputs[1],s=5.)); v1=N('TexVoronoi',i_0=warp,i_Scale=.42,feature='DISTANCE_TO_EDGE').outputs[0]; v2=N('TexVoronoi',i_0=warp,i_Scale=1.5,feature='DISTANCE_TO_EDGE').outputs[0]; web=M_(nt,'SUBTRACT',1.,M_(nt,'ADD',M_(nt,'MULTIPLY',ramp(nt,v1,(0,0),(.32,1)),.62),M_(nt,'MULTIPLY',ramp(nt,v2,(0,0),(.35,1)),.38)))
        n1=noise(nt,V_(nt,'MULTIPLY',q,(1.,.55,1.)),.55,7,.68); tx=M_(nt,'ADD',M_(nt,'MULTIPLY',web,.55),M_(nt,'MULTIPLY',n1,.6))
        vr=N('VectorRotate',i_0=q); vr.inputs['Angle'].default_value=math.atan2(.84,.55); wq=V_(nt,'MULTIPLY',vr.outputs[0],(.4,1.,1.)); rdg=lambda s,e,d:M_(nt,'POWER',M_(nt,'SUBTRACT',1.,M_(nt,'ABSOLUTE',M_(nt,'SUBTRACT',M_(nt,'MULTIPLY',noise(nt,wq,s,d,.6,dist=.6),2.),1.))),e); fil=M_(nt,'ADD',M_(nt,'MULTIPLY',rdg(.075,14.,5),.75),M_(nt,'MULTIPLY',rdg(.26,9.,5),.55)); a=M_(nt,'ADD',M_(nt,'MULTIPLY',fo,.62),M_(nt,'ADD',M_(nt,'MULTIPLY',fil,.85),M_(nt,'SUBTRACT',M_(nt,'MULTIPLY',tx,.8),M_(nt,'ADD',1.13,M_(nt,'MULTIPLY',ramp(nt,M_(nt,'DIVIDE',N('CameraData').outputs['View Distance'],3000.),(.10,0),(.7,1)),.24))))); f=ramp(nt,a,(.0,0),(.16,.45),(.5,1))
        f2=ramp(nt,M_(nt,'ADD',M_(nt,'MULTIPLY',ct,1.25),M_(nt,'SUBTRACT',noise(nt,p,.9,6,.7),.95)),(0,0),(.35,1)); f=M_(nt,'MAXIMUM',f,f2)
        # wake: long soft streaks along the way of the iron
        st=noise(nt,V_(nt,'MULTIPLY',p,(.012,.22,1.)),1.,6,.62); str_=M_(nt,'MULTIPLY',ramp(nt,st,(.48,0),(.75,1)),M_(nt,'MULTIPLY',wk,.5)); f=M_(nt,'MAXIMUM',f,str_)
        deep=mixc(nt,ramp(nt,M_(nt,'ADD',M_(nt,'MULTIPLY',hh,.11),.45),(.35,0),(1.,1)),(.010,.022,.031),(.030,.078,.088)); deep=mixc(nt,M_(nt,'MULTIPLY',fo,.35),deep,(.05,.16,.155)); deep=mixc(nt,M_(nt,'MULTIPLY',wk,.55),deep,(.055,.075,.08))
        cd=N('CameraData').outputs['View Distance']; rough=M_(nt,'ADD',.07,M_(nt,'MULTIPLY',ramp(nt,M_(nt,'DIVIDE',cd,5000.),(.03,0),(1,1)),.28))
        rip=M_(nt,'ADD',noise(nt,q,1.1,5,.62),M_(nt,'MULTIPLY',noise(nt,q,.33,3,.6),1.6)); nr=bump(nt,rip,.55,.55); n0=N('NewGeometry').outputs['Normal']; nm=N('Mix',data_type='VECTOR'); nt.links.new(M_(nt,'SUBTRACT',1.,M_(nt,'MULTIPLY',fl,.93)),nm.inputs[0]); nt.links.new(n0,nm.inputs[4]); nt.links.new(nr,nm.inputs[5]); nz=V_(nt,'NORMALIZE',nm.outputs[1])
        w=N('BsdfPrincipled',i_Base_Color=deep,i_Roughness=rough,i_IOR=1.333,i_Normal=nz); fm=N('BsdfDiffuse',i_Color=(.70,.74,.76,1),i_Normal=bump(nt,tx,.9,.6)); return N('MixShader',i_0=f,i_1=w.outputs[0],i_2=fm.outputs[0])
    return mat('water',b,(.05,.12,.14,1))
def clouds(nt,d,az,el):
    s=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(d,s.inputs[0]); z=M_(nt,'ADD',M_(nt,'MAXIMUM',s.outputs[2],0.),.055); c=nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M_(nt,'DIVIDE',s.outputs[0],z),c.inputs[0]); nt.links.new(M_(nt,'DIVIDE',s.outputs[1],z),c.inputs[1]); q=c.outputs[0]
    n=noise(nt,q,.42,9,.56,dist=.5); n2=noise(nt,V_(nt,'ADD',q,(.12,-.16,0)),.42,9,.56,dist=.5); lit=M_(nt,'ADD',M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',n,n2),2.6),.42,clamp=True); k=mixc(nt,ramp(nt,n,(.36,0),(.66,1)),(.34,.32,.31),(.006,.008,.011)); k=mixc(nt,M_(nt,'MULTIPLY',lit,.55),k,(.27,.265,.265)); w=glowf(nt,d); return mixc(nt,M_(nt,'MULTIPLY',w,.55),k,mixc(nt,1.,k,(2.1,1.55,1.2),'MULTIPLY'))
def cam1(): t=np.arange(151)/150.; return np.c_[2+34*t,-345+10*t,112-5*t],np.c_[-30+40*t,6+0*t,33+1*t]
def build():
    HZ.update(beta=1.0e-4,H=300.,col=(.30,.305,.315),sun=sundir(-26,4),glow=(.62,.47,.37),k=1.,p=9.)
    sk=json.load(open('cache/sky.json'))['overcast_soil_puresky']; world(.55,'cache/overcast_soil_puresky_light.hdr',clouds,rot=-18.,bstr=1.); sunlamp(-38,24,.9,(1,.86,.70),6.).visible_glossy=False
    P,Tg=cam1(); camera(P,Tg,35,f0=0)
    # sea on a camera fan
    import land_np as LN
    X,Y=LN.fan(20,-420,0,34,115,42000,1300,1500,((160,900,2.0),)); sh=X.shape; x=X.ravel(); y=Y.ravel(); r=np.hypot(x-20,y+420); fade=[1/(1+(r/9000)**2),1/(1+(r/3500)**4),1/(1+(r/900)**4)]; drop=r*r/(2*6371000*1.16)
    S=sea.Sea(); fo=np.load('cache/s1_foam.npy',mmap_mode='r'); q=np.load('cache/s1_sd.npz'); SD=(q['R'],float(q['c']),float(q['x0']),float(q['y0'])); cache={}
    def state(f):
        if f in cache: return cache[f]
        t=f/30.; dx=np.zeros(len(x),'f4'); dy=dx.copy(); z=dx.copy(); F=dx.copy()
        for i in range(3):
            A=S.tile(i,t); g=S.look([*A,fo[min(f,151)][i].astype('f4')/255],i,x,y); a=sea.TI[i][2]; c,s_=math.cos(a),math.sin(a); dx+=(c*g[0]-s_*g[1])*fade[i]; dy+=(s_*g[0]+c*g[1])*fade[i]; z+=g[2]*fade[i]; F=np.maximum(F,g[3]*(1.,.6,.5)[i])
        F*=.25+.95*T.ss(-1.2,2.0,z); m,d,b,side=sea.flat(x,y,f,SD); p=T.iron(f); k=m
        near=np.exp(-np.maximum(d,0)/5.)*(d>-3); bow=near*T.ss(-10,62,x-p[0]); z=z*k+near*1.1*k+2.6*bow; z=np.where(d<-1.5,-6.,z)
        eg=np.exp(-(side/5.5)**2)*T.ss(10,45,b)*np.exp(-np.maximum(b,0)/520.); edge=np.clip(np.maximum(np.exp(-np.maximum(d,0)/3.6)*(.62+.35*bow)*(d<60),eg*.72),0,1); F=F*np.clip(k*1.15,0,1); wake=np.clip(1-m,0,1)*T.ss(-6,20,b); cache.clear() if len(cache)>2 else None
        cache[f]=(np.c_[x+dx*k,y+dy*k,z-drop],dict(foam=F,flat=1-m,wake=wake,hgt=z,edge=edge,ux=x,uy=y)); return cache[f]
    V,at=state(0); o=npmesh('sea',V,gridfaces(*sh)[:,::-1],water(),None,at)
    def hook(f): V,at=state(f); at={k:v for k,v in at.items() if k not in('ux','uy')}; setv(o,V,at)
    HOOKS.append(hook)
    f=np.arange(0,152); e=inst(a_iron.build(),'iron'); p=T.iron(f); bake_xf(e,p+np.array([0,0,1.2]),np.array([list(Matrix.Rotation(.006*math.sin(i/22.)-.004,3,'Y').to_quaternion()) for i in f]),0)
    # boat: floats on the mean of the sea below it
    bt=inst(a_iron.boat(),'boat'); q=np.load('cache/s1_boat.npz'); P_=q['P']; Q_=[]
    for n in q['n']: n=Vector(n).normalized(); fx=Vector((1,-.14,0)); fx=(fx-n*fx.dot(n)).normalized(); Q_.append(list(Matrix((fx,n.cross(fx),n)).transposed().to_quaternion()))
    bake_xf(bt,P_,np.array(Q_),0)
    volfile('steam1',smoke('steam',.085,(.985,.985,.99),.35,emit=.22,ecol=(.80,.78,.77)))
