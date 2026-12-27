"""Shot 6, CPU step: Lake Garda, Italy: land, trees, lights at the shore. -> cache/s6.npz"""
import numpy as np, land, timeline as T
from scipy.ndimage import gaussian_filter, distance_transform_edt as edt
def main():
    cx,cy=T.S6C; L=land.Land('lake',9.,7800.,-3300.,1200.,drops=350000,amp=1.5,smooth=1.2); lake=gaussian_filter((L.base(L.X.ravel(),L.Y.ravel()).reshape(L.H.shape)<66.5).astype('f4'),1.5)>.5
    X,Y=land.fan(cx,cy+300,T.S6H,35,500,150000,1200,1500,((1500,16000,1.8),)); x,y=X.ravel(),Y.ravel(); z=L.h(X,Y,None).ravel(); b=L.base(x,y); w=L.w(x,y); lk=np.where(w>.5,L.ras(lake.astype('f4'),x,y)>.5,b<66.5); d2=((x-cx)**2+(y-cy)**2)/(2*6371000*1.16); far=np.hypot(x-cx,y-cy)>45000; z=np.where(lk,64.-60,np.maximum(z,66.5)); z=z-d2
    sl=L.ras(L.slope,x,y)*w; gy=np.zeros_like(z); np.savez('cache/s6.npz',V=np.c_[x,y,z],shape=X.shape,slope=np.where(w>.02,sl,.2),hgt=z+d2,flow=L.ras(np.log1p(L.flow),x,y)*w)
    rs=np.random.RandomState(5); n=420000; r=900+rs.rand(n)**.8*9500; t=np.radians(T.S6H+(rs.rand(n)*2-1)*34); tx,ty=cx+r*np.sin(t),cy+r*np.cos(t); k=L.w(tx,ty)>.05; tx,ty,r=tx[k],ty[k],r[k]; tz=L.h(tx,ty,None); s=L.ras(L.slope,tx,ty); cl=land.fbm(tx,ty,420.,4,.6,8); k=(tz>75)&(tz<1500)&(s<1.35-.25*cl)&(cl+.45*rs.rand(len(tx))>-.12)&(L.ras(lake.astype('f4'),tx,ty)<.1); tx,ty,tz,r=tx[k],ty[k],tz[k],r[k]
    c=np.where(r>2500,30.,16.); key=np.floor(tx/c)*1e6+np.floor(ty/c); _,i=np.unique(key,return_index=True); P=np.c_[tx,ty,tz-((tx-cx)**2+(ty-cy)**2)/(2*6371000*1.16)-.5][i]
    n=600000; tx=rs.uniform(-11000,4000,n); ty=rs.uniform(-6500,8800,n); D=edt(~lake)*L.cell; q=L.ras(D,tx,ty); tz=L.h(tx,ty,None); tw=land.fbm(tx,ty,1500.,3,.6,77); s=L.ras(L.slope,tx,ty); k=(L.w(tx,ty)>.05)&(tz>66)&(tz<330)&(s<.5)&(q<900)&(rs.rand(n)<np.clip((tw-.02)*1.6,0,1)*np.exp(-q/320.)*.30+(q<60)*.012)
    G=np.c_[tx,ty,tz+7-((tx-cx)**2+(ty-cy)**2)/(2*6371000*1.16)][k]; np.savez('cache/s6_t.npz',P=P,G=G); print('trees',len(P),'lights',len(G))
main()
