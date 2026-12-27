"""27-32 s: a human walks near, the shoe comes down, the ground shakes."""
from a_street import *; import a_shoe
FI=T.IMPACT
def build():
    f=frames('5a'); n=len(f); f0=f[0]; t=(f-f0)/30.; w,s,b=street(k=.0001,clear=lambda x,y,s:(np.abs(x+6)<s+1.)&(s>.7)&(y<34)|((np.abs(x+68)<52)&(y>28)&(s>.8)),x0=-14); on_bear(b,f,[((-14,2,30),(0,.2,1),0),((-9,-12,12),(.3,0,1),0),((13,-8,31),(-1,0,-.3),1),((-13,-9,13),(1,0,.2),1)],1,3)
    g=np.array([0,40,58,70,75,76.5,400]); fr=f-f0; L=np.array((-66.,178.,0.))
    k=lambda v:keys(f,[(FI-75,v[0]),(FI-48,v[1]),(FI-20,v[2]),(FI-6,v[3]),(FI,v[4]),(960,v[5])]); X,Y,Z=k((-40,-52,-64,-66,-66,-66)),k((640,470,240,184,178,178)),k((210,235,120,26,0,0)); pit=np.radians(k((34,10,24,17,0,0))); e=a_shoe.shoe(); R=rot('z',np.full(n,-1.50))@rot('y',-pit); sh=T.shake(f)
    bake_xf(e,np.c_[X,Y,Z+np.maximum(sh[:,2],0)*.15],m2q(R),f0); e2=a_shoe.shoe(); Y2=keys(f,[(810,820),(826,640),(960,640)]); Z2=keys(f,[(810,60),(826,0),(960,0)]); bake_xf(e2,np.c_[0*t+95,Y2,Z2],m2q(rot('z',np.full(n,-1.6))@rot('y',-np.radians(keys(f,[(810,18),(826,0),(960,0)])))),f0)
    d=np.where(f>=FI,np.exp(-(f-FI)/14.),0); a=walker('front',f,(3.5,15.5),(-2.4,.9),5,2,2); walker('w2',f,(-19,33),(3.2,-1.),8,None,1)
    m=puffs('puff',lambda q:_puff(q),46,(.62,.52,.42),.62,5); bake_val(m.node_tree,'a',.95*np.where(f>=FI-1,1,0)*np.exp(-np.maximum(f-FI,0)/70.)*sm(f,FI-1,FI+3),f0); jumpers('jump',900,-30,40,FI,st.rock_mat('rock'),3); hz_=bpy.data.node_groups['haze']; bake_val(hz_,'k',0.00022+.0016*sm(f,FI,FI+45),f0)
    y=-4+3*sm(t,0,3)-1.6*np.where(f>=FI,1-np.exp(-(f-FI)/7.),0); cp=np.c_[-5+.5*np.sin(t),y,3.3+0*t]+wob(f,3,.10,1.5)+sh*.8; e_=keys(f,[(810,0),(855,1),(880,.55),(FI+8,.30),(960,.22)]); tg=np.c_[-13-9*e_,y+34,8.0+24*e_]+sh*(1.2,0,1.5)*2; cam=camera(cp,tg,19,keys(f,[(810,30),(850,44),(960,40)]),.06,f0,roll=.03*np.sin(t*1.7)+sh[:,0]*.03); a_ant.pov(cam,f0,n,1.2,3,rate=2.,fill=330)
    pl.dust('air',(-40,-8,0),(16,60,34),700,3,(.015,.07),glow=1.)
_r=np.random.RandomState(6); _a=_r.uniform(-.3,3.4,46); _v=_r.uniform(20,75,46); _x0=np.c_[-66+44*np.cos(_a)*-1,_r.uniform(26,95,46)]; _u=_r.uniform(.4,1.4,46); _s=_r.uniform(9,24,46)
def _puff(q):
    t=max((q-FI)/30.,0); r=(1-math.exp(-t*2.2))/2.2; side=np.sign(_x0[:,0]+66); return np.c_[_x0[:,0]+side*_v*r*.9,_x0[:,1]-_v*r*.35,1.5+_u*16*r+_s*.25],_s*(.25+1.5*(1-math.exp(-t*1.6)))
