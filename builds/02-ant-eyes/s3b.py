"""14-18 s: climb of a dandelion stem to the white seed head in front of the sky."""
from kit import *; import a_ant,a_plants as pl,a_stones as st
SD=(-.30,1,.62)
def build():
    f=frames('3b'); n=len(f); f0=f[0]; t=(f-f0)/30.; haze((.40,.46,.34),(1.8,1.45,.85),SD,.0016,10.,.0); world(hdri='evening_meadow',strength=1.,rotz=math.radians(-126-17),clampv=6,back=1.1); sun(SD,8.,(1,.86,.64),1.2); rs=np.random.RandomState(2)
    h=st.field(3,(.5,.35,1.6),(9,4.5,60)); st.ground('g',h,-300,300,-300,300,120,st.soil_mat(.8)); P,C_=pl.dandelion(0,0,118.); a=pl.tufts(rs,1300,(-190,190,-190,190),lambda x,y:x*x+y*y>19**2 and not(abs(x)<16 and -60<y<0)); pl.grass('grass',a,h,4,.12,.55,.95)
    ax=lambda z:np.stack([np.interp(z,P[:,2],P[:,i]) for i in range(3)],1); R=1.62
    def S(p): c=ax(p[:,2]); d=p-c; d[:,2]=0; d=nz(d); return c+d*R,d
    z=38+52*sm(t,-.8,4.6); th=-1.62+.10*np.sin(t*1.1); o=np.c_[np.cos(th),np.sin(th),0*th]; cp=ax(z)+o*(R+3.2+.10*np.sin(z*2.4)[:,None])+wob(f,8,.10,1.5); za=z+13.5-5*sm(t,2.4,4.1); ta=-1.45+.22*np.sin(t*1.4); a_ant.Ant('climb',ax(za)+np.c_[np.cos(ta),np.sin(ta),0*ta]*R,S,f0,seed=5,H=(0,0,1),head=(6*np.sin(t*2.3),-30),stride=4.5) 
    e=sm(t,1.0,3.9)[:,None]; tg=(ax(z+17)+o*1.6)*(1-e)+(C_+np.array((0,0,1.)))*e; fo=ax(za)+np.c_[np.cos(ta),np.sin(ta),0*ta]*3; fo=fo*(1-e)+(C_+np.array((0,-9,0)))*e; cam=camera(cp,tg,21,fo,.065,f0,roll=.05*np.sin(t*1.6)); a_ant.pov(cam,f0,n,1.1,8,fill=300)
    w=mat('pappus',None); q=[(C_+np.array(p),nz(np.array(d,float))) for p,d in(((13,-9,9),(.4,-.2,1)),((21,4,15),(.3,.1,1)),((-17,-6,17),(-.3,.2,1)))]
    for i,(p,d) in enumerate(q): 
        s=[(np.zeros(3),d)]; pl.parachutes(f'fly{i}',s,w,i+9); dr=np.array((3.2+i,.5,1.4))*t[:,None]
        for nm in(f'fly{i}',f'fly{i}a'): bake_xf(bpy.data.objects[nm],p+dr+wob(f,30+i,1.,.7),m2q(rot('z',.5*t)@rot('x',.25*np.sin(t+i))),f0)
    pl.dust('air',(-30,-20,30),(30,60,150),500,3,(.02,.07),glow=1.)
