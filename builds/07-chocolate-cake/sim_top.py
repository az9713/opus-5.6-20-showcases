"""Shot 2: viscous film simulation of the glaze on the top (thin-film / lubrication equation), numpy + scipy FFT, CPU.
 dh/dt = div( h^3/(3 mu) grad( rho g h - sigma lap h ) )    Semi-implicit: constant-coefficient part implicit in Fourier space.
The spatula edge scrapes the film to its clearance c(l) (with notches -> ridges) and pushes the volume in front of it. Writes cache/top.npy (frames, n, n)."""
import os, numpy as np, timeline as T
from scipy import fft as F
n,Ld=512,21.; dx=Ld/n; x=(np.arange(n)+.5)*dx-Ld/2; Y,X=np.meshgrid(x,x,indexing='xy'); X,Y=Y.T*0+x[:,None],Y.T*0+x[None,:]      # h[ix,iy]
rho,g,sig,mu=1.3,981.,30.,float(os.environ.get('MU',T.MU)); rs=np.random.RandomState(4)
def nz1(l,seed,lam):
    r=np.random.RandomState(seed); return sum(np.sin(T.TAU*l/(lam*q)+r.rand()*6.28)*w for q,w in((1,.5),(1.62,.6),(2.7,.5),(.61,.28)))
k=T.TAU*np.fft.fftfreq(n,dx); kr=T.TAU*np.fft.rfftfreq(n,dx); K2=k[:,None]**2+kr[None]**2
q=rs.randn(n,n); lump=F.irfft2(F.rfft2(q)*np.exp(-K2/(2*3.2**2)),(n,n)); lump/=lump.std(); q=rs.randn(n,n); lump2=F.irfft2(F.rfft2(q)*np.exp(-K2/(2*1.1**2)),(n,n)); lump2/=lump2.std()
h=.27+.022*lump+.022*lump2; out=[]; SUB=10; dt=1/30/SUB; r=np.hypot(X,Y); rim=np.clip((r-9.1)/.6,0,1)
for f in range(-20,93):
    for j in range(SUB):
        t=f+j/SUB; P0,ax,nm,down=T.blade(t); P1,_,_,_=T.blade(t+1/SUB)
        ql=(X-P0[0])*ax[0]+(Y-P0[1])*ax[1]; qn=(X-P0[0])*nm[0]+(Y-P0[1])*nm[1]; v=max(np.dot(P1-P0,nm),0)          # l along the edge, qn in front of it
        L=T.BLADE_L; on=np.clip((ql+.1)/.3,0,1)*np.clip((L-ql)/.4,0,1)*(r<9.7)*down; c=.205+.055*nz1(ql,3,.95)+.012*nz1(ql+t*.004,8,.35)
        zone=(qn<=0)&(qn>-(v+2.2*dx)); target=np.where(zone&(h>c),h+(c-h)*on,h); ex=(h-target).sum(); h=target
        if ex>1e-9:
            w=np.exp(-((qn-.38)/.26)**2)*(qn>0)*on*(1+.5*nz1(ql,5,1.7)); w=np.maximum(w,0)+.8*np.exp(-((ql-L-.05)/.16)**2-((qn+.05)/.25)**2); h=h+w*ex*.93/w.sum()
        hh=F.rfft2(h,workers=4); p=rho*g*h-sig*F.irfft2(-K2*hh,(n,n),workers=4); M=np.clip(h,0,.55)**3/(3*mu); M0=M.max()*.6
        fx=.5*(M+np.roll(M,-1,0))*(np.roll(p,-1,0)-p)/dx; fy=.5*(M+np.roll(M,-1,1))*(np.roll(p,-1,1)-p)/dx; N=(fx-np.roll(fx,1,0)+fy-np.roll(fy,1,1))/dx
        A=M0*(rho*g*K2+sig*K2*K2); h=F.irfft2((hh+dt*(F.rfft2(N,workers=4)+A*hh))/(1+dt*A),(n,n),workers=4); h+=(.22-h)*rim*.05
    if f>=0: out.append(h.astype(np.float32)); 
    if f%30==0: print(f,'h min/max/std',h.min().round(3),h.max().round(3),h[r<8].std().round(4),flush=True)
np.save(os.environ.get('OUT','cache/top.npy'),np.array(out))
