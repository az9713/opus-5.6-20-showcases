"""Shot 2 (4-9 s): the red and gold rail between turning gears."""
from kit import *
import a_marble,a_gears
def build():
    f=frames(2); t=(f-120)/30; world(.6); floor(300); P=T.s2_path(t); a_marble.hero(P,T.roll(P,T.qmul(T.aa((0,1,0),1.1),T.Q0)),120)
    a_gears.rail(T.RAIL[::25])
    X=lambda x,y,z:Matrix.Translation((x,y,z)); V=lambda x,y,z:X(x,y,z)@Matrix.Rotation(math.pi/2,4,'X')
    # flat gears at the height of the rail: the marble runs around each of them
    a_gears.train([(16,BLU,0)],0,5.,f,X(-24.8,-5.1,3.4)); a_gears.train([(16,YEL,0)],.2,-5.,f,X(-8.27,5.1,3.3)); a_gears.train([(16,GRN,0)],.1,5.,f,X(8.27,-5.1,3.1)); a_gears.train([(16,RED,0)],.4,-5.,f,X(24.8,5.1,2.9)); a_gears.train([(16,YEL,0)],.4,5.,f,X(41.3,-5.1,2.7))
    # lower flat train
    a_gears.train([(22,RED,.25),(14,GRN,-.45),(26,BLU,.32),(12,YEL,-.3),(20,GRN,.2),(16,BLU,-.3),(24,YEL,.3),(18,RED,.1),(22,GRN,0)],0,-3.2,f,X(-23,3,.9))
    # standing train behind
    a_gears.train([(30,GRN,.35),(18,RED,-.30),(36,YEL,.42),(16,BLU,-.5),(28,RED,.25),(22,GRN,-.2),(26,BLU,.2),(20,YEL,-.2),(30,GRN,0)],0,4.2,f,V(-34,13.5,7))
    a_gears.train([(40,BLU,.2),(24,YEL,-.4),(44,GRN,.3),(30,RED,-.3),(38,BLU,0)],.1,-3.,f,V(-24,19,14))
    area('key',(-14,-6,30),(4,2,0),(22,12),9500,(1,.96,.9)); area('rim',(30,16,22),(0,2,3),(6,24),4200,(1,.9,.78)); area('front',(0,-34,14),(0,4,4),(40,5),2600,(1,.97,.93)); spot('sun',(-24,-16,40),(4,2,0),60000,.5,70)
    off=T.keys(f,[(120,(6.5,-9.5,5.2)),(195,(-1.5,-12.8,6.8)),(271,(-9.5,-6.2,3.9))]); la=T.keys(f,[(120,(-1.2,1.2,-.3)),(195,(1.2,1.5,-.2)),(271,(3.5,.8,-.1))])
    camera(P+off,P+la,T.keys(f,[(120,38),(195,33),(271,35)]),P,.11,120)
