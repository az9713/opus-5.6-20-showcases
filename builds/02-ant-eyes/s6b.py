"""40-46 s: rain. Drops as large as the ant hit the ground. The colour is grey."""
from a_street import *; import a_rain as ra
def build():
    f=frames('6b'); n=len(f); f0=f[0]; t=(f-f0)/30.; w,s,b=street(.35,k=.0022,hz=(.34,.36,.38),hs=(.10,.10,.10),sunp=0,hdri='suburban_soccer_park',strength=1.05,rotz=.9,sat=.45,world_haze=.35,clear=lambda x,y,s:((np.abs(x)<s+1.2)&(s>.7)&(y<30))|(np.min([np.hypot(x-h[0],y-h[1])-h[3]*2.2 for h in ra.HITS],0)<s*.6)); 
    for m in('pave','rock'): bake_val(bpy.data.materials[m].node_tree,'wet',.35+.65*sm(t,0,3.6),f0)
    area('sky',(-10,70,70),(0,18,0),(70,40),26000,(.82,.90,1.)); m=ra.water(); bpy.context.scene.cycles.transmission_bounces=9; bpy.context.scene.cycles.max_bounces=9; hits=[(x,y,float(H(x,y)),ts,q) for x,y,ts,q in ra.HITS]; ra.falling('big',hits,m); [ra.Splash(i,x,y,z,ts,q,m) for i,(x,y,z,ts,q) in enumerate(hits)]; ra.streaks('far',800,(-70,24,0),(70,150,90),3,m,190,(.16,.42)); ra.streaks('mid',150,(-22,9,0),(22,30,28),4,m,150,(.10,.24))
    rs=np.random.RandomState(8); xy=np.c_[rs.normal(0,15,420),rs.uniform(5,55,420)]; ts=rs.uniform(1175,1345,420); ra.beads('beads',xy,H,rs.lognormal(-.75,.5,420).clip(.18,1.7),ts,m)
    y=17.5+3.4*t; P=np.c_[-1.+1.6*np.sin(t*.8),y,0*t]; a=a_ant.Ant('front',P,S0,f0,seed=5,hq=2,head=(6*np.sin(t*2.6),-60),mand=.55,feel=1.5,stride=4.6); a_ant.carry(a,be.chunk(2,be.gummy('gpiece',.05,.16)),(.62,0,-2.7),1.25); walker('w2',f,(19,42),(-2.4,-1.),8,None,1)
    on_bear(b,f,[((-9,-12,12),(.3,0,1),1)],0,3); hs=np.zeros((n,3))
    for x,yy,z,ti,q in hits: d=np.hypot(x,yy-6); u=np.maximum(f-ti,0)/30.; hs[:,2]+=np.where(f>=ti,np.exp(-u*7)*np.sin(u*45),0)*3.2/d; hs[:,0]+=np.where(f>=ti,np.exp(-u*7)*np.sin(u*38),0)*1.8/d
    cp=np.c_[.5*np.sin(t*.7),2+2.4*t,3.1+.1*np.sin(t*7)]+wob(f,3,.12,1.6)+hs*.5; tg=np.c_[.4+1.2*np.sin(t*.6),cp[:,1]+30,6.+0*t]+hs*2+wob(f,9,.5,.8); cam=camera(cp,tg,20,np.linalg.norm(a.O-cp,axis=1)*1.0,.065,f0,roll=.03*np.sin(t*1.7)); a_ant.pov(cam,f0,n,1.3,3,rate=1.8,fill=330,fcol=(.85,.92,1.))
