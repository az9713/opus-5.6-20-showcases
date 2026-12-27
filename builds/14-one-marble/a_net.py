"""Asset: net of coloured beads on gold threads. The motion is the calculated wave (timeline.net_sim)."""
from kit import *
import json
XX,YY=np.meshgrid((np.arange(T.NX)-T.NX//2)*T.NS,(np.arange(T.NY)-T.NY//2)*T.NS)
def sim():
    k=os.path.join(HERE,'cache','net.npz')
    if not os.path.exists(k): Z,M,h=T.net_sim(); np.savez(k,Z=Z,M=M,h=h)
    d=np.load(k); return d['Z'],d['M'],d['h']
def colours():
    x,y=XX.ravel(),YY.ravel(); r=np.hypot(x,y); a=np.arctan2(y,x); q=((x>0).astype(int)+2*(y>0)); c=np.array(FOUR)[q]
    k=np.round(r/T.NS).astype(int); c[(np.abs(x)<.1)|(np.abs(y)<.1)]=srgb('EDBE57'); c[np.isin(k,(5,11,17,23))]=WHITE; c[np.isin(k,(8,14,20,26))]=srgb('EDBE57'); return c
def build(amp=1.):
    Z,M,h=sim(); n=T.NX*T.NY; hid=coll('net_src'); hid.hide_render=True; b=sphere('bead',.215,hid,inst_lacquer(.16,.6,.04),24,14); g=lambda f:np.c_[XX.ravel(),YY.ravel(),Z[int(np.clip(f-1020,0,91))].ravel()*amp]
    Points('net',b,lambda f:(g(f),None,None),colours()); idx=np.arange(n).reshape(T.NY,T.NX); E=np.vstack([np.c_[idx[:,:-1].ravel(),idx[:,1:].ravel()],np.c_[idx[:-1].ravel(),idx[1:].ravel()]])
    Deform('netth',g(1020),[],g,gold(.14),None,.035,E); w,d=XX.max()+.6,YY.max()+.6
    for s in(-1,1): box('fr',(2*w+.8,.45,.45),None,gold(.14),.08,loc=(0,s*d,0)); box('fr',(.45,2*d+.8,.45),None,gold(.14),.08,loc=(s*w,0,0))
    return M,h
