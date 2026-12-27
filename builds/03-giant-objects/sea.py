"""Shot 1: wind sea from a wave spectrum (JONSWAP, inverse FFT, Tessendorf). numpy only, used by the CPU step and by Blender."""
import numpy as np, timeline as T
try:
    from scipy import fft as _f; IFFT=lambda q:_f.ifft2(q.astype("c8"),workers=8).real
except ImportError: IFFT=lambda q:np.fft.ifft2(q).real
G=9.81; TI=((1013.,512,.31),(331.,512,-.52),(83.,512,1.1))        # tile size m, cells, turn of the tile axes
KB=(0.,2*np.pi/24,2*np.pi/6.,1e9); CHOP=1.25; WIND=np.array([-.55,-.84]); HS=5.8; LP=60.
def spectrum(i):
    L,n,a=TI[i]; k=np.fft.fftfreq(n,1/n)*2*np.pi/L; KX,KY=np.meshgrid(k,k,indexing='ij'); K=np.hypot(KX,KY); K[0,0]=1e-9; w=np.sqrt(G*K); wp=np.sqrt(G*2*np.pi/LP); s=np.where(w<wp,.07,.09)
    J=G*G*w**-5*np.exp(-1.25*(wp/w)**4)*2.2**np.exp(-(w-wp)**2/(2*s*s*wp*wp)); J/= .0081**-1; c,q=np.cos(a),np.sin(a); d=np.array([c*WIND[0]+q*WIND[1],-q*WIND[0]+c*WIND[1]]); cs=(KX*d[0]+KY*d[1])/K; D=np.where(cs>0,cs**4,0.01*cs**2)*8/3/np.pi
    E=J*D*(.5*np.sqrt(G/K))/K*(2*np.pi/L)**2; E[(K<KB[i])|(K>=KB[i+1])]=0; E[0,0]=0; r=np.random.RandomState(20+i); return KX,KY,K,w,np.sqrt(E/2)*(r.randn(n,n)+1j*r.randn(n,n))
class Sea:
    def __init__(s):
        s.S=[spectrum(i) for i in range(3)]; s.amp=1.; s.amp=HS/4/np.sqrt(sum(s.tile(i,0.)[2].var() for i in range(3)))
    def tile(s,i,t,jac=False):
        """dx, dy, height on the tile; jac: only the Jacobian determinant (small = the surface folds)"""
        KX,KY,K,w,h0=s.S[i]; n=len(K); r=np.roll(h0[::-1,::-1],1,(0,1)); h=(h0*np.exp(1j*w*t)+np.conj(r)*np.exp(-1j*w*t))*s.amp/2**.5; f=lambda q:IFFT(q)*n*n
        if jac: jx=f(-KX*KX/K*h)*CHOP; jy=f(-KY*KY/K*h)*CHOP; jc=f(-KX*KY/K*h)*CHOP; return (1+jx)*(1+jy)-jc*jc
        return f(1j*KX/K*h)*CHOP,f(1j*KY/K*h)*CHOP,f(h)
    @staticmethod
    def look(A,i,x,y):
        """bilinear sample of tile arrays (list) at world points"""
        L,n,a=TI[i]; c,q=np.cos(a),np.sin(a); u=(c*x+q*y)/L*n; v=(-q*x+c*y)/L*n; i0=np.floor(u); j0=np.floor(v); fu=(u-i0).astype('f4'); fv=(v-j0).astype('f4'); i0=i0.astype(int)%n; j0=j0.astype(int)%n; i1=(i0+1)%n; j1=(j0+1)%n
        return [(B[i0,j0]*(1-fv)+B[i0,j1]*fv)*(1-fu)+(B[i1,j0]*(1-fv)+B[i1,j1]*fv)*fu for B in A]
    def at(s,x,y,t,tiles=None):
        """displacement at points: returns dx,dy,z"""
        o=[0,0,0]
        for i in range(3):
            d=(tiles[i] if tiles else s.tile(i,t))[:3]; r=s.look(d,i,x,y); a=TI[i][2]; c,q=np.cos(a),np.sin(a); o[0]=o[0]+c*r[0]-q*r[1]; o[1]=o[1]+q*r[0]+c*r[1]; o[2]=o[2]+r[2]
        return o
def flat(x,y,f,SD):
    """contact of the iron: amplitude factor of the waves, signed distance to the sole outline (m, + = outside), wake coordinate (m behind the heel, across)"""
    p=T.iron(f); X=x-p[0]; Y=y-p[1]; R,c,x0,y0=SD; u=(X-x0)/c; v=(Y-y0)/c; k=(u>0)&(v>0)&(u<R.shape[0]-2)&(v<R.shape[1]-2); d=np.full(X.shape,400.,'f4'); i=u[k].astype(int); j=v[k].astype(int); fu=u[k]-i; fv=v[k]-j; d[k]=(R[i,j]*(1-fv)+R[i,j+1]*fv)*(1-fu)+(R[i+1,j]*(1-fv)+R[i+1,j+1]*fv)*fu
    b=-(X+18); half=31+np.maximum(b,0)*.012; side=np.abs(Y)-half; back=T.ss(0,40,b)*T.ss(9,-5,side); near=T.ss(26,1,d); m=1-np.maximum(back*(1-.35*T.ss(350,1600,b)),near*.93); return m,d,b,side
