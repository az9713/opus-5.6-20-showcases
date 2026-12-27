"""46-51 s: home through the dark nest with a glowing piece, to the larvae."""
from kit import *; import a_ant,a_nest as ne,a_stones as st,a_bear as be,a_plants as pl
def build():
    f=frames('7a'); n=len(f); f0=f[0]; t=(f-f0)/30.; haze((.006,.005,.011),(0,0,0),(0,1,0),.010,4.,0.); world((.016,.018,.036),strength=1.); rs=np.random.RandomState(3); ax=lambda y:(3.5*np.sin(y/19.)*np.exp(-((y-20)/40)**2),6.5+0*y); R=lambda y:(7.4+5.5*sm(y,34,62)+.8*np.sin(y/7.))*(1-.97*sm(y,74,90))
    wall,fl=ne.tunnel('nest',ax,R,-16,92,st.soil_mat(.8,wet=.4),150,420,.60,8,stones=3200,ssz=(.2,1.6),rock=st.rock_mat('soilrock',soil=1.,wet=.3)); S=a_ant.surf_z(fl)
    for i in range(15):
        y=[7,11,16,22,27,33,40,45,52,58,64,19,36,49,30][i]; sg=(-1)**i; c=ax(y); r=float(R(np.array(float(y)))); a0=1.57-sg*rs.uniform(.25,1.0); p0=np.array((c[0]+r*1.05*np.cos(a0),y,c[1]+r*1.05*np.sin(a0))); q=np.linspace(0,1,44)[:,None]; d=np.array((sg*rs.uniform(-.1,.35),rs.uniform(-.35,.35),-1.)); ln=rs.uniform(5,13); ne.root(f'r{i}',p0+d*q*ln+np.c_[np.sin(q*5+i),np.cos(q*4+i),0*q]*.6*q,np.linspace(.26,.06,44),i,360,(1.0,2.6))
    for i in range(9): y=6+i*6.; c=ax(y); r=float(R(np.array(y))); sg=(-1)**(i+1); q=np.linspace(-.9,.9,50); a=1.57-sg*(1.05+.35*np.sin(q*2+i)); P=np.stack([c[0]+r*.93*np.cos(a),y+q*7,c[1]+r*.93*np.sin(a)],1); ne.root(f'l{i}',P,.34,i+40,520,(1.2,3.2),red=i%2==0)
    for i,(x,y,z,s) in enumerate(((-5.6,24,8.,2.3),(5.2,30,9.5,2.1),(-7,38,3.2,2.4),(6.8,43,3.6,2.4),(8,50,7,2.7),(-8.8,52,6.5,2.7),(5.,58,2.9,2.5),(-3.6,64,3.2,2.6),(1.8,69,3.0,2.7),(-9,62,2.9,2.4),(9.4,62,3.2,2.5),(3.4,73,6.4,2.4),(-1.2,73,6.8,2.4))): ne.cocoon('co',(x+ax(float(y))[0],y,z),(rs.uniform(.6,2.2),rs.uniform(-.6,.6),rs.uniform(0,6)),s*.85)
    L=[(-2.8,55.5,1.5),(.6,57.5,1.4),(3.4,54.6,1.5),(-5.2,58.,1.6),(-1.,60.5,1.7),(2.7,61.5,1.6),(-4.4,52.4,1.3),(5.6,57.,1.6)]
    for i,(x,y,s) in enumerate(L): ne.grub(f'g{i}',(x,y,float(fl(np.array(x),np.array(y)))+.85*s),(1.45+.2*np.sin(i),.2*np.cos(i*3),i*2.1),s,f if i<5 else None,f0,i)
    a_ant.Ant('nurse',np.zeros((n,3))+(5.4,49.6,0),S,f0,H=(-.75,.8,0),seed=11,hq=1,still=True,head=(6*np.sin(t*2.1),-34+5*np.sin(t*3.3)),mand=.3)
    y=keys(f,[(f0,0),(f0+110,42.),(f0+150,46.5)]); X=ax(y)[0]; z=fl(X,y); z=np.convolve(np.pad(z,8,'edge'),np.ones(17)/17,'valid'); cp=np.c_[X,y,z+3.7+.12*np.sin(y*T.TAU/2.6)]+wob(f,3,.12,1.4); yy=y+12; e=sm(t,3.0,4.9); tg=np.c_[ax(yy)[0]*(1-e),yy,z+3.5-1.6*e]+wob(f,9,.35,.8); cam=camera(cp,tg,20,keys(f,[(f0,8.5),(f0+100,11),(f0+150,10.5)]),.055,f0,roll=.04*np.sin(t*1.5)); a_ant.pov(cam,f0,n,1.1,3,elbow=(1.9,.42,-2.55),base=(.85,-1.70,-1.85),tip=(1.55,-.95,-4.3))
    g=be.chunk(1,be.gummy('glow',.16,.15),.80,parent=cam); w=wob(f,51,1.,1.6); bake_xf(g,np.array((0.,-1.36,-3.3))+w*.05+np.c_[0*t,-.25*e,-.5*e],m2q(rot('x',.35+.05*w[:,0])@rot('y',.45+.05*w[:,1])@rot('z',.3+0*t)),f0); p=point('glowl',(0,-.55,-5.6),420,.55,(1,.035,.016)); p.parent=cam; bake(p.data,'energy',420+40*w[:,2]+160*e,f0); p2=point('fill',(0,1.2,-1.4),30,.6,(1,.12,.08)); p2.parent=cam
    mats=a_ant._mats()
    for sg in(1,-1): m=a_ant.part('mand','body',mats,None,2,parent=cam,scale=(1.05,1.05*sg,1.05)); bake_xf(m,np.array((sg*-.95,-1.62,-1.75))+0*w,m2q(np.repeat(rot('z',-1.57)@rot('y',-1.25)@rot('x',-sg*.0),n,0)),f0); bake(m,'scale',np.tile((1.05,1.05*sg,1.05),(n,1)),f0)
    for i,(x,y,z,pw) in enumerate(((-4,12,11.,230),(3,26,11.2,230),(5,40,13.5,200),(0,68,16.,800),(-7,56,13,200))): area(f'moon{i}',(x,y+6,z),(x*.3,y,2),(2.5,4.),pw,(.50,.62,1.))
    pl.dust('air',(-7,-4,0),(7,70,12),900,3,(.010,.035),glow=.10,col=(.8,.5,.55))
