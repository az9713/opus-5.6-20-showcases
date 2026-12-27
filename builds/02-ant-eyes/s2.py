"""5-9 s: fast run up a soil tunnel to white daylight."""
from kit import *; import a_ant,a_nest as ne,a_stones as st,a_plants as pl
def build():
    f=frames('2'); n=len(f); f0=f[0]; t=(f-f0)/30.; haze((.05,.035,.022),(3.2,2.8,2.2),(0,1,.16),.0045,6.,0.); w=world((1.,.97,.90),strength=1.,back=9.); rs=np.random.RandomState(3); Y1=250.
    ax=lambda y:(5.5*np.sin(y/31.)*np.clip((Y1-y)/60,0,1)+2*np.sin(y/13.)*np.clip((Y1-y)/60,0,1),6+.16*np.maximum(y-60,0)+2.2*np.sin(y/23.)); R=lambda y:6.6+1.2*np.sin(y/11.)+.9*np.sin(y/5.1+1)+6*sm(y,215,262)
    _,fl=ne.tunnel('tun',ax,R,-22,Y1+8,st.soil_mat(1.),120,900,.60,6,(1.0,.6,.25),(10,4,1.6),stones=5200,ssz=(.22,1.7),rock=st.rock_mat('soilrock',soil=1.)); S=a_ant.surf_z(fl)
    for i in range(26):
        y=rs.uniform(5,235); c=ax(y); a=rs.uniform(.3,2.8); r=R(y); p0=np.array((c[0]+r*np.cos(a),y,c[1]+r*np.sin(a))); d=np.array((-np.cos(a)*rs.uniform(-.2,.5),rs.uniform(-.8,.8),-np.sin(a)*rs.uniform(.1,.6))); q=np.linspace(-.1,1,30)[:,None]; ne.root(f'r{i}',p0+d*q*rs.uniform(4,9)+np.sin(q*7+i)*.3,np.linspace(.20,.05,30),i,60,(.5,1.6),red=False)
    y=np.cumsum(np.interp(t,[0,.7,2.6,4.1],[34,66,74,46]))/30; y-=y[0]; X,Z=ax(y); z=fl(X,y); st_=np.sin(y*T.TAU/9.); cp=np.c_[X+.5*np.sin(y*T.TAU/18),y,np.convolve(np.pad(z,3,'edge'),np.ones(7)/7,'valid')+3.6+.35*np.abs(st_)]; yy=y+13; X2,Z2=ax(yy); tg=np.c_[X2,yy,Z2-1.2+.25*st_]; ya=y+17+10*sm(t,.3,3.2); Xa,_z=ax(ya); a=a_ant.Ant('run',np.c_[Xa,ya,0*ya],S,f0,seed=3,hq=1,stride=11.,head=(0,-46)); cam=camera(cp,tg,17,16.,.07,f0,roll=-.35*np.gradient(np.gradient(X))*30+.05*np.sin(y*T.TAU/18)); a_ant.pov(cam,f0,n,1.3,4,rate=2.6)
    l=point('own',(0,0,0),1,1.2,(1,.66,.36)); bake(l,'location',cp+np.array((0,2.,3.)),f0); bake(l.data,'energy',900*np.interp(t,[0,2.,3.5],[1,.8,0]),f0)
    area('day',(0,Y1+16,55),(0,150,24),(34,34),260000,(1,.95,.86))
    pl.dust('air',(-7,0,0),(7,260,50),2600,3,(.012,.05),glow=.8)
