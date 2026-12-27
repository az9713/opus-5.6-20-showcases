"""18-23 s: the gummy bear stands on the pavement like a tower."""
from a_street import *
def build():
    f=frames('4a'); n=len(f); f0=f[0]; t=(f-f0)/30.; w,s,b=street(clear=lambda x,y,s:(np.abs(x-2)<s+7.)&(s>.6)&(y<40)); on_bear(b,f,[((-14,2,30),(0,.2,1),0),((12,-3,17),(.2,.1,1),0),((-9,-12,12),(.3,0,1),0),((5,-10,40),(-.3,0,1),0),((13,-8,31),(-1,0,-.3),1),((-11,-2,40),(.5,0,1),1),((9,-20,12),(0,1,.4),1),((-13,-9,13),(1,0,.2),1),((2,-10,24),(.7,0,.8),0)],1,3)
    walker('front',f,(10.5,14.5),(-4.6,.8),5,2,2); walker('w2',f,(-19,33),(3.4,.6),8,None,1); walker('w3',f,(21,34),(-2.6,1.2),9,4,1); walker('w4',f,(-28,52),(2.,-1.8),12,1,1); walker('w5',f,(30,58),(-2,-2.4),14,None,0)
    for i,(x,y,k) in enumerate(((-7,31,0),(6.5,30,3),(13,36,5),(-15,40,2))): be.chunk(k,be.gummy('gpiece',.05,.16),1.3,loc=(x,y,H(x,y)+1.0),rot=(i,.3*i,i*2.))
    y=-9+23*sm(t,-1.2,6.2)+0*t; cp=np.c_[1.5+.6*np.sin(t*.8),y,3.2+.10*np.sin(y*T.TAU/2.5)]+wob(f,3,.10,1.5); e=sm(t,.3,4.6); tg=np.c_[1.+0*t,y+30,6.2+11.5*e]; fo=np.array(BEAR)+(0,-14,13); fd=np.linalg.norm(np.c_[fo[0]-cp[:,0],fo[1]-cp[:,1],0*y],axis=1); cam=camera(cp,tg,21,fd*.92,.065,f0,roll=.02*np.sin(t*1.7)); a_ant.pov(cam,f0,n,fill=330)
    pl.dust('air',(-20,-8,0),(20,60,34),420,3,(.015,.06),glow=1.)
