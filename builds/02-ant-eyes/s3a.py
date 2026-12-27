"""9-14 s: the grass forest at ant scale. The camera follows one ant towards the low sun."""
from kit import *; import a_ant,a_plants as pl,a_stones as st
SD=(.16,1,.36)
def build():
    f=frames('3a'); n=len(f); f0=f[0]; t=(f-f0)/30.; haze((.36,.40,.24),(2.8,2.1,1.05),SD,.0011,12.,.15); world(hdri='evening_meadow',strength=1.5,rotz=math.radians(-126+9),clampv=6,back=1.25); sun(SD,11.,(1,.82,.56),1.2)
    h0=st.field(3,(.5,.35,1.6),(9,4.5,60)); h=lambda x,y:h0(x,y)+.0035*np.minimum(np.abs(x),30)**2; S=a_ant.surf_z(h); st.ground('g',h,-120,120,-30,420,260,st.soil_mat(.8)); rs=np.random.RandomState(1)
    pth=lambda y:2.2*np.sin(y/17.)+.8*np.sin(y/7.3+1)
    xy=np.c_[rs.normal(0,16,5200),rs.uniform(-6,120,5200)]; sz=rs.lognormal(-.55,.50,5200).clip(.25,1.8); keep=(np.abs(xy[:,0]-pth(xy[:,1]))>sz*1.0+1.2)|(sz<.42); xy,sz=xy[keep],sz[keep]; st.scatter_stones('gr',h,xy,sz,st.rock_mat('soilrock',soil=1.),range(28),st.EARTH,2)
    xy=np.c_[rs.normal(0,9,5000),rs.uniform(-6,60,5000)]; st.scatter_stones('gr2',h,xy,rs.uniform(.10,.30,5000),st.rock_mat('soilrock',soil=1.),range(28),st.EARTH,3)
    k=lambda w:lambda x,y:abs(x-pth(y))>w+.045*max(y,0)*0; a=pl.tufts(rs,270,(-52,52,14,125),k(13.5)); b=pl.tufts(rs,640,(-170,170,95,440),k(10.)); c=np.concatenate([a,b]); yaw=np.where(rs.rand(len(c))<.6,np.where(c[:,0]>0,math.pi,0)+rs.normal(0,.7,len(c)),rs.rand(len(c))*6.28); pl.grass('grass',c,h,4,.16,yaw=yaw)
    pl.moss('moss',16.5,33,8.5,9,5.,h); pl.moss('moss2',-15,60,6,6,4.,h,500,3); pl.leaf('leaf',(-13.5,20.,5.2),(.35,-.62,1.25),56,1.,(.05,.45,.28,.46),.45)
    y=-2+t*10.5+.4*np.sin(t*2.1); P=np.c_[pth(y),y,0*y]; cz=h(P[:,0],P[:,1]); step=np.sin(y*T.TAU/2.5); cp=np.c_[P[:,0]*.8,y,cz+3.3+.10*step]+wob(f,5,.10,1.6); ya=y+15.2+1.2*np.sin(t*1.3); Pa=np.c_[pth(ya),ya,0*ya]
    ant=a_ant.Ant('lead',Pa,S,f0,seed=4,head=(8*np.sin(t*2),-48),mand=.1); ya2=95-t*8; a_ant.Ant('far',np.c_[pth(ya2)+3.4,ya2,0*ya2],S,f0,seed=9,hq=0)
    tg=np.c_[pth(y+14)*.6+.6*np.sin(t*.9),y+14,cz+4.1+.25*np.sin(t*1.7)]; cam=camera(cp,tg,20,ant.O,.055,f0,roll=.03*np.sin(t*2.3)); a_ant.pov(cam,f0,n,fill=260)
    pl.dust('air',(-14,-4,0),(14,70,22),900,3,(.012,.05),glow=1.2)
