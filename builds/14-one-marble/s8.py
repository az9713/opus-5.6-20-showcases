"""Shot 8 (37-42 s): the camera leaves the marble. All mechanisms were inside it from the start. Last frame = frame 0."""
from kit import *
import a_marble,s1
def build():
    s1.stage(); f=frames(8); P0=T.s1_path([0])[0]; a_marble.hero(np.tile(P0,(len(f),1)),np.tile(T.Q0,(len(f),1)),1110); s1.a_caustic.decal(np.tile(P0,(len(f),1)),s1.SUN,1110,.55)
    c0,t0,l0=s1.CAM0; D=np.linalg.norm(c0-P0); up=np.array(Quaternion(T.Q0)@Vector((-.312,.700,.643))); up/=np.linalg.norm(up); dr=(c0-P0)/D
    k=T.smooth(f,1110,1244); d=np.exp(np.log(.50)*(1-k)+np.log(D)*k); w=T.smooth(f,1112,1200)[:,None]; di=up*(1-w)+dr*w; di/=np.linalg.norm(di,axis=1)[:,None]; tk=T.smooth(f,1160,1246)[:,None]; tg=P0*(1-tk)+t0*tk
    camera(P0+di*d[:,None],tg,T.keys(f,[(1110,28),(1240,l0)]),d,np.minimum(.10,.012*d),1110)
