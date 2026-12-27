# Finds single-frame outliers: frame i differs from both neighbours, but the neighbours agree. Cuts (from src/events.json) are not counted. python tools/pops.py draft
import sys,glob,json,os,numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
if __name__=='__main__':
    J=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../src/events.json'))); cuts={round(s*30) for s in J['shots']+J['ev']['pages']}
    fs=sorted(glob.glob(sys.argv[1]+'/f_*.png')); ld=lambda f: np.asarray(Image.open(f).convert('RGB').resize((160,90),Image.BOX),np.float32)
    with ThreadPoolExecutor(8) as ex: A=np.stack(list(ex.map(ld,fs)))
    B=lambda d: np.abs(d).mean(3).reshape(-1,9,10,16,10).mean((2,4)).reshape(len(d),-1)
    d1=B(A[1:]-A[:-1]); d2=B(A[2:]-A[:-2]); r=np.zeros((len(A),144)); r[1:-1]=np.minimum(d1[:-1],d1[1:])-d2
    for c in cuts:
        for k in (-1,0): 
            if 0<=c+k<len(r): r[c+k]=0
    print('largest single-frame outliers'); o=np.argsort(-r.max(1))[:int(sys.argv[2]) if len(sys.argv)>2 else 16]
    for i in sorted(o): j=int(r[i].argmax()); print('frame %d t=%.2f  %.1f of 255  block x%d y%d'%(i,i/30,r[i,j],j%16,j//16))
