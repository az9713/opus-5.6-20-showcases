"""Grade: bloom, colour over time, edge colour error, vignette, grain. Stills: python post.py dir -> dir/g/*.png. Film: python post.py dir out.mp4 [size of frames as they are]"""
import sys,os,glob,subprocess,numpy as np,cv2
import timeline as T
from multiprocessing import Pool
sat=lambda f:float(T.keys([f],[(0,1.10),(1080,1.10),(1185,.42),(1204,.40),(1379,.36),(1380,1.12),(1650,1.12)])[0]) if f!=1380 else 1.12
def flash(f): return .95*np.exp(-max(f-270,0)/5.) if 270<=f<300 else .95*float(T.sm(f,246,270)) if f<270 else 0.
def grade(f,I):
    h,w=I.shape[:2]; x=(I.astype(np.float32)/255)[...,::-1]; L=x@np.float32((.3,.59,.11)); s=w/1280
    b=x*np.clip((L-.62)/.38,0,1)[...,None]**1.5; g=cv2.GaussianBlur(b,(0,0),7*s)*.30+cv2.resize(cv2.GaussianBlur(cv2.resize(b,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),11*s),(w,h))*.38*np.float32((1.08,.98,.86)); x=1-(1-x)*(1-np.clip(g,0,1))
    fl=flash(f); x=1-(1-x)*(1-fl*np.float32((1.,.975,.92)))
    c=np.linspace(-1,1,w)[None]; r=np.linspace(-1,1,h)[:,None]; R2=c*c+(r*.56)**2; k=.0011; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); m=lambda q:(np.float32(w/2+(xx-w/2)*(1+q*R2)),np.float32(h/2+(yy-h/2)*(1+q*R2)))
    x[...,0]=cv2.remap(x[...,0],*m(k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); x[...,2]=cv2.remap(x[...,2],*m(-k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    L=(x@np.float32((.3,.59,.11)))[...,None]; x=L+(x-L)*sat(f); x=np.clip(x,0,1); x=x+.03*(x-.5)*(1-np.abs(2*x-1))*1.2; sh=(1-L)**2; x=x+sh*np.float32((-.004,.0,.007))+L*np.float32((.010,.002,-.010))*(sat(f)>.6)
    x*=(1-.19*np.clip(R2,0,1.4)**1.3)[...,None]; a=min(1,(f+1)/10.)*min(1,max(0,(1649-f)/20.)) if f<10 or f>1625 else 1.; x*=a
    rs=np.random.RandomState(f); n=cv2.GaussianBlur(rs.randn(h,w).astype(np.float32),(0,0),.6*max(s,.8)); x+=(n*.011*(1-.55*L[...,0]))[...,None]; return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def one(p): return grade(int(os.path.basename(p)[:4]),cv2.imread(p))
if __name__=='__main__':
    d=sys.argv[1]; fs=sorted(p for p in glob.glob(d+'/*.png') if 'tmp' not in p and os.path.basename(p)[:4].isdigit())
    with Pool(6) as P:
        if len(sys.argv)<3:
            os.makedirs(d+'/g',exist_ok=True)
            for p,o in zip(fs,P.imap(one,fs)): cv2.imwrite(d+'/g/'+os.path.basename(p),o[...,::-1])
        else:
            h,w=cv2.imread(fs[0]).shape[:2]; rate=30 if len(fs)>1000 else round(30*len(fs)/1650,3); a=['-i','cache/sound.wav','-map','0:v','-map','1:a','-c:a','aac','-b:a','256k'] if os.path.exists('cache/sound.wav') else []
            ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(rate),'-i','-',*a,'-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-t','55','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
            for o in P.imap(one,fs,8): ff.stdin.write(o.tobytes())
            ff.stdin.close(); ff.wait(); print('frames',len(fs),'->',sys.argv[2])
