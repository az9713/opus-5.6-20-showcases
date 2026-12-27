"""frame-to-frame change: python jump.py dir step -> frames whose change is far above that of the neighbours (outside cuts)"""
import sys,glob,numpy as np; from PIL import Image
fs=sorted(f for f in glob.glob(sys.argv[1]+'/*.png') if 'tmp' not in f); A=[np.asarray(Image.open(f).convert('L').resize((160,90),Image.BOX),float) for f in fs]
d=np.array([np.abs(a-b).mean() for a,b in zip(A[:-1],A[1:])]); n=[int(f[-8:-4]) for f in fs]; cuts={120,270,480,630,750,900,1020,1110}; bad=[]
for i in range(len(d)):
    if n[i+1] in cuts: continue
    w=[d[j] for j in range(max(0,i-4),min(len(d),i+5)) if j!=i and n[j+1] not in cuts]; m=np.median(w)
    if d[i]>1.9*m+.8: bad.append((n[i+1],round(d[i],1),round(m,1)))
print('frames',len(fs),'pops',bad,'black',[k for k,a in zip(n,A) if a.mean()<4]); print('loop: last frame against first frame, mean change',np.abs(A[0]-A[-1]).mean().round(3))
