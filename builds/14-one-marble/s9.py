"""Shot 7b (34-37 s): the marble falls on a net of coloured beads. The net becomes a wave."""
from kit import *
import a_marble,a_net
def build():
    f=frames(9); world(.62); floor(300,z=-7); M,h=a_net.build(); P=np.c_[0*f,0*f,M[f-1020]]; Q=np.array([T.qmul(T.aa((.2,.4,1),.9*x),T.Q0) for x in (f-1020)/30]); a_marble.hero(P,Q,1020)
    area('key',(-20,16,22),(0,0,0),(16,16),9000,(1,.96,.9)); area('rim',(28,10,9),(0,0,0),(6,24),4200,(1,.9,.78)); area('front',(0,-36,16),(0,0,0),(40,6),2400,(1,.97,.93)); spot('sun',(-24,20,34),(0,0,0),50000,.5,60)
    C=T.keys(f,[(1020,(-9,-15.5,6.4)),(1070,(-3,-14.5,8.2)),(1111,(0,-7.5,10.5))]); tg=T.keys(f,[(1020,(0,1,1.6)),(1050,(0,.6,.4)),(1111,(0,.0,0))])
    mz=np.convolve(np.pad(np.minimum(M,3),4,'edge'),np.ones(9)/9,'valid')[f-1020]*T.smooth(f,1040,1056); C[:,2]+=.6*mz; tg[:,2]+=.7*mz
    camera(C,tg,T.keys(f,[(1020,32),(1111,36)]),P,.12,1020)
