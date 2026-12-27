"""Shot 4: a vacuum cleaner head takes the fog out of an autumn valley."""
from kit import *
import a_trees,a_village,a_vacuum
def ground():
    def b(nt,N):
        p=pos(nt); fl=attr(nt,'floor'); rd=attr(nt,'road'); rv=attr(nt,'river'); idn=attr(nt,'field'); ed=attr(nt,'edge'); sl=attr(nt,'slope')
        gr=tex(nt,p,'dl/aerial_grass_rock/aerial_grass_rock_diff_2k.jpg',46.); g2=tex(nt,V_(nt,'ADD',p,(17,31,0)),'dl/aerial_grass_rock/aerial_grass_rock_diff_2k.jpg',190.)
        fld=ramp(nt,idn,(0,(.17,.19,.055)),(.3,(.24,.22,.075)),(.55,(.13,.17,.045)),(.75,(.32,.26,.11)),(1,(.19,.21,.06))); fld=mixc(nt,.75,fld,mixc(nt,1.,gr,(2.6,2.6,2.2),'MULTIPLY'),'MULTIPLY'); fld=mixc(nt,.5,fld,ramp(nt,noise(nt,p,.011,6,.6),(.3,(.55,.55,.5)),(.7,(1.35,1.3,1.1))),'MULTIPLY')
        # mowing lines
        r=N('VectorRotate',i_0=p); r.inputs['Axis'].default_value=(0,0,1); nt.links.new(M_(nt,'MULTIPLY',idn,9.),r.inputs['Angle']); w=N('TexWave',i_0=V_(nt,'SCALE',r.outputs[0],s=.16),i_Scale=.32,i_Distortion=.6); fld=mixc(nt,M_(nt,'MULTIPLY',.13,w.outputs[1]),fld,(.36,.34,.16))
        lit=mixc(nt,ramp(nt,noise(nt,p,.02,6,.7),(.35,0),(.65,1)),(.10,.052,.018),(.17,.085,.02)); rock=mixc(nt,1.,tex(nt,p,'dl/aerial_rocks_02/aerial_rocks_02_diff_2k.jpg',60.,proj='BOX'),(.9,.85,.8),'MULTIPLY'); lit=mixc(nt,ramp(nt,sl,(.75,0),(1.1,1)),lit,rock)
        c=mixc(nt,ramp(nt,fl,(.35,0),(.65,1)),lit,fld)
        wob=M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',noise(nt,p,.03,3),.5),9.)
        c=mixc(nt,ramp(nt,M_(nt,'DIVIDE',M_(nt,'ADD',rv,wob),30.),(.38,1),(.62,0)),c,(.30,.26,.20)); c=mixc(nt,ramp(nt,M_(nt,'DIVIDE',rd,10.),(.36,1),(.5,0)),c,(.23,.21,.19))
        wat=ramp(nt,M_(nt,'DIVIDE',M_(nt,'ADD',rv,M_(nt,'MULTIPLY',wob,.5)),30.),(.25,1),(.31,0)); c=mixc(nt,wat,c,(.015,.022,.02))
        rg=M_(nt,'SUBTRACT',.92,M_(nt,'MULTIPLY',wat,.86)); sp=M_(nt,'ADD',.15,M_(nt,'MULTIPLY',wat,.35))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=rg,i_Specular_IOR_Level=sp,i_Normal=bump(nt,M_(nt,'MULTIPLY',noise(nt,p,.35,5,.7),M_(nt,'SUBTRACT',1.,wat)),.5,1.2))
    return mat('ground4',b,(.3,.3,.1,1))
def land(D):
    sh=D['shape']; return npmesh('land',D['V'],gridfaces(*sh)[:,::-1],ground(),None,{k:D[k] for k in('floor','road','river','field','edge','slope')})
def sky(nt,d,az,el):
    return ramp(nt,M_(nt,'DIVIDE',el,1.2),(0,(.62,.66,.70)),(.12,(.42,.55,.74)),(1,(.10,.22,.52)))
def camera4():
    f=np.arange(151); t=f/150.; P=np.c_[430-80*t,-1980+130*t,800-35*t]; Tg=np.c_[95+10*t,-400+70*t,290+5*t]; return camera(P,Tg,42,f0=T.SHOTS[4][0])
def build():
    HZ.update(beta=9e-5,H=900.,col=(.50,.58,.70),sun=sundir(48,17),glow=(1.0,.86,.62),k=.9,p=4.)
    D=np.load('cache/s4.npz'); land(D); world(1.5,grad=sky); sunlamp(48,21,10.5,(1,.84,.62),.7)
    t=D['tr']; big=D['tbig']; con=D['tcon']; r=D['trot']; s=D['tsc']; c=D['tcol'].astype(np.float32); rs=np.random.RandomState(1); x_,y_=t[:,0],t[:,1]; k=np.clip(.45+.55*np.sin(x_/310+1.4*np.sin(y_/230)+2.)*np.cos(y_/420+.9*np.sin(x_/170)),0,1)*.8+.35*(rs.rand(len(t))-.5); k=np.clip(k,0,.85)[:,None]; c[:,:3]=c[:,:3]*(1-k)+np.array([.050,.066,.020])*k
    for nm,sel,kind,n,k,q in(('tb',~big&~con,'autumn',1,5,1.),('tc',~big&con,'fir',1,3,.8),('gb',big&~con,'autumn',5,4,.45),('gc',big&con,'fir',7,3,.35)):
        o=a_trees.build(kind,n,k,q); scatter(nm,o,t[sel],r[sel],s[sel],rs.randint(0,k,sel.sum()),col=c[sel])
    H=a_village.build(); h=D['hs']; scatter('house',H,h[:,[0,1,4]],h[:,2],np.full(len(h),1.15),h[:,3].astype(int)); ch=D['church']; put(H[5].copy(),loc=tuple(ch),rot=(0,0,.35),scale=1.45)
    camera4()
    volfile('fog4',smoke('fog',.055,(.99,.99,.992),.25,emit=.045,ecol=(.80,.85,.95))); volfile('wisp4',smoke('wisp',.045,(.99,.99,.992),.25,emit=.05,ecol=(.80,.85,.95)))
    f=np.arange(450,602); p,r=T.nozzle(f); v=inst(a_vacuum.build(),'nozzle'); q=[Matrix.Rotation(a,3,'Z')@Matrix.Rotation(.05*math.sin(i/40.),3,'Y') for i,a in enumerate(r)]; bake_xf(v,p,np.array([list(m.to_quaternion()) for m in q]),450)
    # birds: they rise from the fields near the church and go to the left, away from the mouth
    rs=np.random.RandomState(9); n=170; t0=rs.rand(n)*2.6-1.2; b0=np.c_[110+rs.randn(n)*130,-330+rs.randn(n)*150,np.full(n,262.)]; dr=np.c_[-34+rs.randn(n)*13,30+rs.randn(n)*16,17+rs.rand(n)*13]; ph=rs.rand(n)
    def bf(k):
        def fn(f):
            a=np.maximum(T.lt(f,4)-t0,0.); q=b0+dr*(a+.25*np.sin(a*1.3+ph*6))[:,None]+3*np.sin(a[:,None]*2.+ph[:,None]*9+np.arange(3)); pose=(((T.lt(f,4)*2.6+ph)*4).astype(int)%4); pose=np.where(pose==3,1,pose); e=np.c_[np.zeros((n,2)),np.arctan2(-dr[:,0],dr[:,1])]; return q,e,np.where((a>0)&(pose==k),2.1,.0001)
        return fn
    for k,o in enumerate(a_vacuum.bird()): Points(f'birds{k}',o,bf(k))
