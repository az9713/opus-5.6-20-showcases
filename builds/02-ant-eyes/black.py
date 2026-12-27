"""python black.py dir [limit]: frames whose black area (all channels < 4) is above the median of the 8 neighbours by more than the limit (lost texture)"""
import sys,glob,cv2,numpy as np,timeline as T
from multiprocessing import Pool
def b(p): return int(p[-8:-4]),float((cv2.imread(p).max(2)<4).mean())
def shot(f): return next(k for k,(a,c) in T.SHOTS.items() if a<=f<c)
if __name__=='__main__':
    L=float(sys.argv[2]) if len(sys.argv)>2 else .002
    with Pool(6) as P: B=dict(P.map(b,sorted(glob.glob(sys.argv[1]+'/[01]*[0-9].png'))))
    out=[(f,round(v,4),round(m,4)) for f,v in B.items() for m in [np.median([B[g] for g in range(f-8,f+9) if g!=f and g in B and shot(g)==shot(f)] or [v])] if v-m>L]
    print('frames',len(B),'black area too large:',out); print('values 726-733',[round(B.get(f,-1),4) for f in range(726,734)]); print('max per shot',{k:round(max([B[f] for f in range(a,c) if f in B] or [0]),4) for k,(a,c) in T.SHOTS.items()})
