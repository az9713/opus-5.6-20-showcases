"""Shot 3 (9-16 s): about 4,000 dominoes fall in a wave and show a flower."""
from kit import *
import a_marble,a_dominoes,a_prism,a_gears
def ring_track():
    a=np.linspace(0,T.TAU,240,endpoint=False); g=gold(.13); 
    for r in(T.R_GUT-.62,T.R_GUT+.62): torus(f'gut{r}',r,.13,None,g,240,10,loc=(0,0,.055))
    n=240; v=[(q*math.cos(x),q*math.sin(x),z) for q,z in((T.R_GUT-1.1,.02),(T.R_GUT-1.0,.05),(T.R_GUT+1.0,.05),(T.R_GUT+1.1,.02)) for x in a]
    mesh('gutbed',v,[(k*n+i,(k+1)*n+i,(k+1)*n+(i+1)%n,k*n+(i+1)%n) for k in range(3) for i in range(n)],None,lacquer(RED,.25),30)
def spoke_rail():
    ta=T.HIT+(T.TAU-.075+.012)/(T.WAVE/T.R_OUT); P=T.s3_path(np.linspace(ta+.02,ta+.95,240)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; q=np.linspace(0,s[-1],80); a_gears.rail(np.stack([np.interp(q,s,P[:,k]) for k in range(3)],1)[2:],posts=False,red=False)
def set_(f,static=False):
    floor(400); ring_track(); spoke_rail(); a_dominoes.build(static); a_prism.build(f)
def lights():
    return [area('key',(-30,34,58),(0,0,0),(40,24),60000,(1,.96,.9)),area('rim',(64,10,30),(0,0,0),(8,50),16000,(1,.9,.78)),area('front',(0,-80,34),(0,0,0),(70,8),11000,(1,.97,.93))]
def build():
    f=frames(3); world(.55); set_(f); lights(); P=T.s3_path(f/30); a_marble.hero(P,T.roll(P,T.qmul(T.aa((0,0,1),-1.2),T.Q0)),270)
    a=T.A0+T.WAVE/T.R_OUT*(f/30-T.HIT); u=np.c_[np.cos(a),np.sin(a),0*a]; tn=np.c_[-np.sin(a),np.cos(a),0*a]; z=np.array([0,0,1.])
    near=P-tn*6.2+u*2.4+z*3.1; ntg=P+tn*3.5-u*1.4+z*.2
    wide=T.keys(f,[(270,(30,-70,30)),(330,(24,-55,35)),(400,(4,-50,43)),(445,(-6,-36,37)),(481,(d0(0)*13.5+d0(1)*6.5).tolist()+[8.6])]); wtg=T.keys(f,[(270,(10,-10,0)),(330,(5,-6,0)),(400,(0,-1.5,0)),(445,(1,-6,0)),(481,(*d0(0)*2.0,1.2))])
    k=T.smooth(f,288,352)[:,None]
    camera(near*(1-k)+wide*k,ntg*(1-k)+wtg*k,T.keys(f,[(270,34),(350,36),(481,36)]),T.keys(f,[(270,6.8),(292,7.5),(345,60),(400,64),(445,51),(481,13)]),T.keys(f,[(270,.10),(300,.12),(350,.45),(445,.4),(481,.12)]),270)
def d0(i): d=a_prism.d0; return d if i==0 else np.array([-d[1],d[0]])
