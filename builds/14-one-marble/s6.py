"""Shot 6 (25-30 s): the marble falls into the sphere. Ink of four colours mixes in the water."""
from kit import *
import a_marble,a_vessel
def build():
    f=frames(6); t=f/30; world(.72); floor(300,z=-8.2); a_vessel.build(); P=np.c_[0*t,0*t,T.s6_z(t)]; Q=np.array([T.qmul(T.aa((1,.4,.2),1.5*x),T.Q0) for x in t-25]); a_marble.hero(P,Q,750)
    area('key',(-16,12,24),(0,0,0),(14,14),7500,(1,.96,.9)); area('back',(6,26,6),(0,0,0),(26,16),5200,(1,.95,.86)); area('front',(8,-30,12),(0,0,0),(14,8),2200,(1,.97,.93)); bpy.data.objects['front'].visible_glossy=bpy.data.objects['front'].visible_transmission=False; spot('sun',(-20,16,34),(0,0,0),42000,.5,40)
    r=T.keys(f,[(750,25),(790,24),(850,20.5),(901,18.5)]); a=np.radians(T.keys(f,[(750,-104),(901,-62)])); z=T.keys(f,[(750,8.5),(785,5.2),(901,1.2)]); tg=T.keys(f,[(750,(0,0,2.4)),(790,(0,0,-.2)),(850,(0,0,-.9)),(901,(0,0,-1.2))])
    camera(np.c_[r*np.cos(a),r*np.sin(a),z],tg,42,r-1.5,.09,750)
