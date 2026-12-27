"""Shot 5 (21-25 s): the marble falls through the spiral of glass blades."""
from kit import *
import a_marble,a_blades
def build():
    f=frames(5); t=(f-630)/30; world(1.3,.9); a_blades.build(); z=T.s5_z(t); P=np.c_[.22*np.sin(2.1*t),.22*np.cos(1.7*t)-.22,z]; 
    Q=np.array([T.qmul(T.aa((.3,1,.2),2.3*x),T.Q0) for x in t]); a_marble.hero(P,Q,630)
    C=np.c_[0*z,0*z,z+T.keys(f,[(630,10),(665,7.6),(720,6.2),(751,3.6)])]; roll=T.keys(f,[(630,-.5),(690,.6),(751,2.1)])
    area('dn',(0,0,6),(0,0,-20),(10,10),2600)
    for i in range(6): area(f's{i}',(26*math.cos(i*1.05),26*math.sin(i*1.05),-12-18*i),(0,0,-16-18*i),(14,14),9000,(1,.97,.93))
    camera(C,P*np.array([.6,.6,1]),T.keys(f,[(630,30),(700,24),(751,24)]),P,.05,630,roll,up=(0,1,0))
