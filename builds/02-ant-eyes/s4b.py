"""23-27 s: ants cut pieces from the bear."""
from a_street import *
def build():
    f=frames('4b'); n=len(f); f0=f[0]; t=(f-f0)/30.; w,s,b=street(clear=lambda x,y,s:(np.hypot(x+18,y-34)<13)&(s>.6)); on_bear(b,f,[((-14.8,-9.5,10.5),(.3,1,.15),1),((-13.5,-19.5,9.5),(.2,1,-.3),1),((-13.8,-5,19),(.1,-.2,-1),1),((-15,2,26),(0,-.4,-1),0),((-8,-22,8),(1,.1,.8),0)],2,30)
    walker('car',f,(-13.5,41.5),(-3.4,1.1),5,2,2); walker('w2',f,(-31,52),(2.6,-1.6),8,None,1)
    fall=np.maximum(t-1.55,0); z=np.maximum(10.2-.5*230*fall**2,0); u=np.minimum(fall,.29)
    c=be.chunk(5,be.gummy('gpiece',.05,.16),1.25); bz=np.where(fall>.30,1.3*np.abs(np.sin(np.minimum((fall-.30)/.22,1)*np.pi))*(fall<.52),0); bake_xf(c,np.c_[-16.8-8*u-1.5*np.minimum(np.maximum(fall-.3,0),.22),49.3-9*u,.95+z+bz],m2q(rot('x',6*u)@rot('y',3.*u)),f0); [be.chunk(k,be.gummy('gpiece',.05,.16),1.1,loc=(x,y,H(x,y)+.9),rot=(k,1,2*k)) for k,x,y in((0,-20,44),(3,-14.6,37),(4,-24,47))]
    cp=np.c_[-23.2+2.*sm(t,0,4.2),32.6+1.8*sm(t,0,4.2),4.3+1.6*sm(t,0,3)]+wob(f,3,.12,1.5); tg=np.c_[-14.2+0*t,51+0*t,9.2+1.2*sm(t,0,4)]+wob(f,9,.25,.8); cam=camera(cp,tg,24,np.array((-14.6,50,10.5)),.075,f0); a_ant.pov(cam,f0,n,1.1,6,fill=380)
    pl.dust('air',(-34,28,0),(0,60,30),300,3,(.012,.05),glow=1.)
