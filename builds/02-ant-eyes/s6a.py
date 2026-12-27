"""36-40 s: dust. The wind takes the light and the colour."""
from a_street import *; import a_rain as ra
def build():
    f=frames('6a'); n=len(f); f0=f[0]; t=(f-f0)/30.; w,s,b=street(k=.004,hz=(.40,.34,.27),hs=(.75,.52,.30),clear=lambda x,y,s:(np.abs(x)<s+1.2)&(s>.7)&(y<34)); g=sm(t,.2,2.6); bake_val(bpy.data.node_groups['haze'],'k',.002+.013*g+.003*wob(f,4,1.,1.)[:,0]*g,f0); bake_val(w.node_tree,'haze',.10+.88*sm(t,0,1.8),f0); bake(s.data,'energy',7*(1-.93*sm(t,.6,3.4)),f0); bake_val(w.node_tree,'s',1.-.45*sm(t,.6,3.6),f0)
    on_bear(b,f,[((-9,-12,12),(.3,0,1),1),((12,-9,30),(-1,0,-.3),1)],0,3); wi=sm(t,.3,1.5)
    a=a_ant.Ant('front',np.c_[-2.6-1.3*sm(t,0,1.)+.12*np.sin(t*9)*wi,15.5+1.4*sm(t,0,1.),0*t],S0,f0,H=(-.55,.85,0),seed=5,hq=2,head=(-14*wi,-60),still=False,hb=1.75-.0*t.mean(),feel=1+1.2*wi,mand=.5); a_ant.carry(a,be.chunk(2,be.gummy('gpiece',.05,.16)),(.62,0,-2.7),1.25); walker('w2',f,(14,27),(-2.,-.7),8,None,1)
    m=puffs('puff',lambda q:_puff(q),40,(.50,.40,.30),.6,5); bake_val(m.node_tree,'a',.62*sm(t,-.4,.9)*(1-.35*sm(t,2.6,4)),f0)
    wd=lambda q:np.array((1.,-.10,.05))*(34*((q-f0)/30.)+0.); pl.dust('grain',(-30,2,0),(30,60,26),3400,4,(.03,.20),glow=.02,col=(.60,.47,.33),wind=wd); pl.dust('near',(-7,3,0),(7,14,9),260,5,(.012,.05),glow=.10,col=(.75,.6,.42),wind=wd)
    m2=ra.water('water6a',hz=True); H_=[(3.6,15.5,float(H(3.6,15.5)),1203,2.8),(-7,24,float(H(-7,24)),1206,2.6),(1.5,33,float(H(1.5,33)),1201,3.)]; ra.falling('first',H_,m2);
    cp=np.c_[.4*np.sin(t),1+2.2*sm(t,0,4),3.3+0*t]+wob(f,3,.10+.0,1.5)+wob(f,31,1.,4.)*(.10*wi)[:,None]; tg=np.c_[.6+0*t,36+0*t,7.5-2.*sm(t,1.6,3.6)]+wob(f,9,.5,.8); cam=camera(cp,tg,20,keys(f,[(1080,15),(1150,14.5),(1200,14)]),.055,f0,roll=.05*wi*np.sin(t*3.1)); a_ant.pov(cam,f0,n,1.5,3,rate=2.4,fill=385)
_r=np.random.RandomState(9); _p=np.c_[_r.uniform(-60,60,40),_r.uniform(12,95,40),_r.uniform(0,20,40)]; _s=_r.uniform(7,22,40)*(.5+_p[:,1]/70)
def _puff(q): t=(q-1080)/30.; x=(_p[:,0]+60+(13+_s*.5)*t)%130-65; e=np.clip((65-np.abs(x))/14,0,1); return np.c_[x,_p[:,1],_p[:,2]+_s*.2],_s*e+1e-3
