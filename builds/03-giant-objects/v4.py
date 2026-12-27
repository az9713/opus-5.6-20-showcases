"""Shot 4, CPU step: fog that the nozzle takes away. -> cache/vol/fog4_*.npz"""
import numpy as np, numba as nb, sys, timeline as T, puff
from puff import f3
Hz=np.load('cache/s4_h.npz'); GH=Hz['H']; GX,GY,GC=float(Hz['x0']),float(Hz['y0']),float(Hz['c'])
VX=(7.,8.,5.); N=(330,610,40); O=(-1650.,-900.,236.)
@nb.njit(parallel=True,cache=True)
def fog(G,gx,gy,gc,ox,oy,oz,vx,vy,vz,nx,ny,nz,Nx,Ny,Nz,t):
    D=np.zeros((nx,ny,nz),np.float32)
    for i in nb.prange(nx):
        X=ox+i*vx
        for j in range(ny):
            Y=oy+j*vy; a=(Y-gy)/gc; b=(X-gx)/gc; ia=min(max(int(a),0),G.shape[0]-2); ib=min(max(int(b),0),G.shape[1]-2); u=a-ia; v=b-ib; gz=(G[ia,ib]*(1-v)+G[ia,ib+1]*v)*(1-u)+(G[ia+1,ib]*(1-v)+G[ia+1,ib+1]*v)*u
            if gz>392: continue
            # front: a line behind the mouth, bent around it, with lobes
            dx=X-Nx; dy=Y-Ny; lob=f3(X/240.,Y/240.,t*.10,4,3); lo2=f3(X/80.+5,Y/80.,t*.22,3,9); front=Ny+300.+.00055*min(dx*dx,9e5)*(1. if dx<0 else 1.2)+170*lob+60*lo2; w=(Y-front)/110.
            if w<0: continue
            rho=np.sqrt(dx*dx+dy*dy)+1.; ramp=min(w,1.); ramp=ramp*ramp*(3-2*ramp); wave=f3(X/330.,Y/330.+t*.04,t*.05+3,3,21)
            lift=38*np.exp(-(rho/330.)**2)                      # fog rises toward the mouth
            top=332+(Y-300)*.004+34*wave+22*lob+lift; thick=max(top-gz,0.)*(.35+.65*ramp)+4*ramp
            if thick<6: continue
            s=1.-.35*np.exp(-(rho/420.)**2)                     # noise is stretched along the flow to the mouth
            for k in range(nz):
                Z=oz+k*vz; h=(Z-gz)/thick
                if h>1.25 or Z<gz-12: continue
                q=(1.-h)*thick/26.; c=f3((Nx+dx*s)/62.,(Ny+dy*s)/62.,Z/44.-t*.12,4,5,.6); c2=1-abs(f3((Nx+dx*s)/105.,(Ny+dy*s)/105.,Z/80.-t*.07,2,14))*2.2
                e=q+1.7*c+1.5*c2-1.5
                if e>0: D[i,j,k]=min(e*1.1,1.)*min(w*3,1.)
    return D
def wisps():
    rs=np.random.RandomState(5); n=1500; b=rs.rand(n)*200-45+450; th=(rs.rand(n)-.5)*2.6; return b,th,rs.rand(n),rs.rand(n),rs.rand(n)
W=wisps()
def frame(f):
    p,_=T.nozzle(f); D=fog(GH,GX,GY,GC,*O,*VX,*N,*p,float(T.lt(f,4))); puff.save('fog4',f,D,O,VX,1.)
    b,th,u,v,w=W; a=(f-b)/30.; life=1.1+.7*u; k=(a>0)&(a<life); a=a[k]/life[k]; e=a**1.9                       # streams: start at the front, accelerate into the mouth
    r0=240+160*u[k]; s=np.c_[p[0]+(v[k]-.5)*520+np.sin(th[k])*r0*.55,p[1]+130+np.cos(th[k])*r0,np.zeros(len(a))]; ii=((s[:,1]-GY)/GC).astype(int); jj=((s[:,0]-GX)/GC).astype(int); s[:,2]=GH[ii,jj]+25+70*w[k]
    m=np.c_[p[0]+(v[k]-.5)*500,np.full(len(a),p[1]+18),np.full(len(a),p[2]-34)]; q=s*(1-e)[:,None]+m*e[:,None]; q[:,2]-=np.sin(np.pi*e)*34*(1-w[k]); R=(48*(1-e)+13)*(.7+.6*u[k]); A=np.minimum(a*5,1)*np.minimum((1-a)*8,1)*.75
    if len(R): lo,nn=puff.grid_for(q,R,4.5,230); puff.save('wisp4',f,puff.splat(q,R,A,u[k],*nn,*lo,4.5,.9,2.6),lo,4.5,2.)
if __name__=='__main__':
    fs=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(*T.SHOTS[4])
    for f in fs: frame(f)
