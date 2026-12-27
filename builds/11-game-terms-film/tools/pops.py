# Finds pops: second difference of consecutive draft frames in 16x9 blocks. python tools/pops.py draft
import sys,glob,numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
if __name__=='__main__':
    fs=sorted(glob.glob(sys.argv[1]+'/f_*.png')); step=int(len(Image.open(fs[0]).size) and Image.open(fs[0]).size[0]//160)
    ld=lambda f: np.asarray(Image.open(f).convert('RGB').resize((160,90),Image.BOX),np.float32)
    with ThreadPoolExecutor(8) as ex: A=np.stack(list(ex.map(ld,fs)))
    d=np.abs(A[1:]-A[:-1]).mean(3).reshape(len(A)-1,9,10,16,10).mean((2,4)); m=np.median(np.stack([d[max(0,0):len(d)] ]),0)
    k=np.stack([np.roll(d,s,0) for s in (-3,-2,2,3)]).mean(0); r=(d-k); r[:4]=0; r[-4:]=0; w=r.reshape(len(r),-1); o=np.argsort(-w.max(1))[:24]
    for i in sorted(o): j=int(w[i].argmax()); print('frame %d t=%.2f u=%.2f jump %.1f block x%d y%d'%(i+1,(i+1)/30,(i+1)/30/4.5714,w[i,j],j%16,j//16))
