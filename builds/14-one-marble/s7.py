"""Shot 7a (30-34 s): pendulum wave over a field of magnets."""
from kit import *
import a_marble,a_pendulum as A
def build():
    f=frames(7); world(.62); floor(300); A.balls(f,A.hero_ball()); A.field()
    area('key',(-16,-10,30),(0,0,0),(20,14),9500,(1,.96,.9)); area('rim',(26,14,16),(0,0,2),(6,22),3800,(1,.9,.78)); area('front',(0,-34,12),(0,0,2),(40,5),2400,(1,.97,.93)); spot('sun',(-20,16,40),(0,0,0),60000,.5,60)
    hp=np.array([A.state(x/30)[0][A.MAR] for x in f]); C=T.keys(f,[(900,(-19.5,-9.5,7.5)),(955,(-14,-15,8.2)),(1021,(3.0,-11.5,5.6))]); tg=T.keys(f,[(900,(-7,0,1.9)),(955,(-1.5,0,1.7)),(1021,(.2,0,2.4))])
    camera(C,tg,T.keys(f,[(900,36),(955,34),(1021,38)]),np.linalg.norm(C-np.c_[X_at(f),0*f,0*f+2.2],axis=1),.13,900)
def X_at(f): return T.keys(f,[(900,-12),(955,-5),(1021,0)])
