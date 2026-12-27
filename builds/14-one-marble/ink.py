"""Ink in water: velocity grid (advection, buoyancy, FFT pressure) and dye particles. Run with system python. Writes cache/ink.npy (int16)."""
import numpy as np, time, os
from scipy.ndimage import map_coordinates as mc, gaussian_filter
import timeline as T
N=64; H=7.4; dx=2*H/N; SUB=3; dt=1/30/SUB; NP=520000; SC=4000.
ax=(np.arange(N)+.5)*dx-H; X,Y,Z=np.meshgrid(ax,ax,ax,indexing='ij'); R=np.sqrt(X*X+Y*Y+Z*Z); mask=1/(1+np.exp((R-6.45)/.12)); mask*=1/(1+np.exp((Z-T.WL)/.10))
k=np.fft.fftfreq(N,dx)*T.TAU; kz=np.fft.rfftfreq(N,dx)*T.TAU; KX,KY,KZ=np.meshgrid(k,k,kz,indexing='ij'); K2=KX**2+KY**2+KZ**2; K2[0,0,0]=1
rs=np.random.RandomState(4); V=np.zeros((3,N,N,N),np.float32)
# particles: birth time, birth place. 45% leave the marble as it sinks, 55% fall as drops of ink from the surface.
col=np.sort(np.arange(NP)%4); perm=rs.permutation(NP); col=col[perm]; own=rs.rand(NP)<.36; b=np.where(own,rs.rand(NP)**1.5*1.5,.05+rs.rand(NP)**1.5*1.9+.14*col); b=T.SPLASH-25+b
P=np.zeros((NP,3),np.float32); P[:]=99; born=np.zeros(NP,bool); out=np.lib.format.open_memmap('cache/ink.npy','w+',np.int16,(152,NP,3)); out2=np.save('cache/ink_col.npy',col.astype(np.int8))
smp=lambda A,p:mc(A,((p+H)/dx-.5).T,order=1,mode='nearest'); t0=time.time()
mpos=lambda t:np.array([.0,.0,T.s6_z(t)],float)
for f in range(152):
    q=np.where(born[:,None],P,99*0-0); out[f]=np.where(born[:,None],np.clip(P*SC,-32000,32000),32767).astype(np.int16)
    for s in range(SUB):
        t=f/30+s*dt; tm=25+t; m=mpos(tm); mv=(mpos(tm+dt)-m)/dt
        new=(~born)&(b<=t); i=np.where(new)[0]
        if len(i):
            o=own[i]; th=rs.rand(len(i))*T.TAU/4*.5+col[i]*T.TAU/4+.3+1.6*t; ph=rs.rand(len(i))*1.1+.35
            a=m+1.12*np.c_[np.cos(th)*np.cos(ph),np.sin(th)*np.cos(ph),np.sin(ph)]; aa=col[i]*T.TAU/4+.9; r=.55*np.sqrt(rs.rand(len(i))); c=rs.rand(len(i))*T.TAU; d=np.c_[2.9*np.cos(aa)+r*np.cos(c),2.9*np.sin(aa)+r*np.sin(c),T.WL-.12-.25*rs.rand(len(i))]
            P[i]=np.where(o[:,None],a,d); P[i,2]=np.minimum(P[i,2],T.WL-.1); born[i]=True
        live=np.where(born)[0]; g=((P[live]+H)/dx).astype(int).clip(0,N-1); den=gaussian_filter(np.bincount(g[:,0]*N*N+g[:,1]*N+g[:,2],minlength=N**3).reshape(N,N,N).astype(np.float32),.8)
        V[2]-=dt*np.minimum(den*.14,8.0)                         # ink is heavier than water
        w=np.stack([np.gradient(V[2],dx,axis=1)-np.gradient(V[1],dx,axis=2),np.gradient(V[0],dx,axis=2)-np.gradient(V[2],dx,axis=0),np.gradient(V[1],dx,axis=0)-np.gradient(V[0],dx,axis=1)]); W=np.sqrt((w**2).sum(0)); n=np.stack(np.gradient(W,dx)); n/=np.sqrt((n**2).sum(0))+1e-3
        V+=dt*4.0*dx*np.cross(n,w,axis=0)                        # keep the small eddies
        rm=np.sqrt(X**2+Y**2+(Z-m[2])**2); km=1/(1+np.exp((rm-1.05)/.10)); 
        for a_ in range(3): V[a_]=V[a_]*(1-km)+km*mv[a_]*(m[2]<T.WL+.8)
        s_=min(max(t-.7,0)/1.2,1)*5.0*dt; q_=np.exp(-((R-3.2)/2.0)**2); V[0]-=s_*q_*Y/3; V[1]+=s_*q_*X/3; V[2]+=s_*q_*.5*np.sin(2*np.arctan2(Y,X)+Z*.6)   # slow swirl, as from the wake
        V*=mask*(1-.35*dt)
        F=[np.fft.rfftn(v) for v in V]; dv=(KX*F[0]+KY*F[1]+KZ*F[2])/K2; V=np.stack([np.fft.irfftn(F[0]-KX*dv,(N,)*3),np.fft.irfftn(F[1]-KY*dv,(N,)*3),np.fft.irfftn(F[2]-KZ*dv,(N,)*3)]).astype(np.float32)
        p=np.stack([X,Y,Z]).reshape(3,-1).T; bk=p-dt*V.reshape(3,-1).T; V=np.stack([smp(v,bk).reshape(N,N,N) for v in V])
        pl=P[live]; v1=np.stack([smp(v,pl) for v in V],1); v2=np.stack([smp(v,pl+.5*dt*v1) for v in V],1); pl=pl+dt*v2+rs.normal(0,.0035,pl.shape)
        r=np.linalg.norm(pl,axis=1); pl*=np.minimum(1,6.62/np.maximum(r,1e-6))[:,None]; pl[:,2]=np.minimum(pl[:,2],T.WL-.06); dm=pl-m; rr=np.linalg.norm(dm,axis=1); pl=np.where((rr<1.05)[:,None],m+dm*(1.05/np.maximum(rr,1e-3))[:,None],pl); P[live]=pl
    if f%15==0: print(f,round(time.time()-t0,1),'vmax',float(np.abs(V).max()).__round__(2),flush=True)
