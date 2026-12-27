"""Shot 4, CPU step: autumn valley (Vermont). -> cache/s4.npz"""
import numpy as np, land, timeline as T
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
rs=np.random.RandomState(4)
AX,AY=.62e3,-3.0e3; HEAD=-14.; VC=np.array([-40.,-420.])          # fan apex, view direction, village centre
def main():
    L=land.Land('autumn',3.,3600.,-200.,300.,drops=500000,amp=.55,smooth=2.); g=lambda R,x,y:L.ras(R,x,y)
    X,Y=land.fan(AX,AY,HEAD,36,700,30000,1100,1500,((1400,4500,2.5),)); Z=L.h(X,Y,(AX,AY)); x,y=X.ravel(),Y.ravel()
    # valley floor = low and flat
    floor=gaussian_filter(((L.H<275+.004*np.maximum(L.Y-1500,0))&(gaussian_filter(L.slope,4)<.16)).astype('f4'),5)
    # river: lowest line of the valley, with meanders
    ry=np.arange(-3300,3900,15.); rx=np.empty_like(ry); px=350.
    H2=gaussian_filter(L.H,3)
    for i,q in enumerate(ry):
        c=np.arange(px-50,px+51,5.); h=g(H2,c,np.full_like(c,q)); px=c[np.argmin(h+.0004*(c-px)**2)]; rx[i]=px
    rx=gaussian_filter(rx,6)+28*np.sin(ry/170.)+14*np.sin(ry/71.+1); river=np.c_[rx,ry]
    road=np.c_[gaussian_filter(rx,14)+np.where(ry<900,170,-120)*0+165+30*np.sin(ry/420.),ry]
    # streets of the village
    main_=road[(ry>VC[1]-520)&(ry<VC[1]+620)]; cx=np.interp(VC[1],road[:,1],road[:,0]); st=[]
    for dy,l0,l1 in((-300,-150,170),(-170,-40,260),(-30,-60,300),(110,-170,250),(260,-20,230)):
        yy=VC[1]+dy; xx=np.interp(yy,road[:,1],road[:,0]); u=np.linspace(l0,l1,40); st.append(np.c_[xx+u,yy+.18*u+8*np.sin(u/50.)])
    u=np.linspace(-330,290,60); st.append(np.c_[np.interp(VC[1]+u,road[:,1],road[:,0])+135+10*np.sin(u/90.),VC[1]+u+20])
    lines=[road]+st; dense=lambda P:np.c_[np.interp(np.arange(0,1,.5/len(P)/8),np.linspace(0,1,len(P)),P[:,0]),np.interp(np.arange(0,1,.5/len(P)/8),np.linspace(0,1,len(P)),P[:,1])]
    RD=cKDTree(np.concatenate([dense(P) for P in lines])); RV=cKDTree(dense(river)); VT=cKDTree(np.concatenate([dense(P) for P in st]+[dense(main_)]))
    fl=np.clip(g(floor,x,y)*L.w(x,y),0,1); dr=np.minimum(RD.query(np.c_[x,y],distance_upper_bound=60)[0],60); dv=np.minimum(RV.query(np.c_[x,y],distance_upper_bound=60)[0],60)
    zf=Z.ravel(); zf=zf-3.5*np.exp(-(dv/11)**4)
    # fields: Worley parcels stretched along the valley
    a=np.radians(12); fx,fy=np.cos(a)*x-np.sin(a)*y,np.sin(a)*x+np.cos(a)*y; F1,F2,ID=land.worley(fx*1.0,fy*.62,170.,3); edge=(F2-F1)
    # houses along the streets
    hs=[]
    for P in st+[main_]:
        d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        for side in(-1,1):
            q=12+rs.rand()*15
            while q<s[-1]-8:
                p=np.array([np.interp(q,s,P[:,0]),np.interp(q,s,P[:,1])]); t=np.array([np.interp(q,s,d[:,0]),np.interp(q,s,d[:,1])]); n=np.array([-t[1],t[0]])*side; c=p+n*(17+7*rs.rand()); q+=20+16*rs.rand()
                if g(floor,c[:1],c[1:])[0]>.55 and all(np.hypot(*(c-e[:2]))>17 for e in hs) and RD.query(c)[0]>11 and RV.query(c)[0]>26: hs.append((*c,np.arctan2(t[1],t[0])+rs.randn()*.06+(np.pi/2 if rs.rand()<.4 else 0),rs.randint(0,4)))
    for q in range(26):                                        # farms outside the village
        i=rs.randint(len(road)); c=road[i]+np.array([rs.choice([-1,1])*(28+60*rs.rand()),0]); 
        if g(floor,c[:1],c[1:])[0]>.6 and all(np.hypot(*(c-e[:2]))>45 for e in hs) and RV.query(c)[0]>30: hs.append((*c,rs.rand()*3,4 if rs.rand()<.5 else rs.randint(0,3)))
    CH=np.array([np.interp(VC[1]+60,road[:,1],road[:,0])-62,VC[1]+60]); hs=[h for h in hs if np.hypot(h[0]-CH[0],h[1]-CH[1])>42]; hs=np.array(hs); HT=cKDTree(np.r_[hs[:,:2],CH[None]])
    # trees
    n=420000; r=np.sqrt(rs.rand(n)*(9000**2-600**2)+600**2); r=np.where(rs.rand(n)<.62,600+rs.rand(n)**.8*3600,r); t=np.radians(HEAD+(rs.rand(n)*2-1)*35); tx,ty=AX+r*np.sin(t),AY+r*np.cos(t); f=g(floor,tx,ty)*L.w(tx,ty); cl=land.fbm(tx,ty,160.,3,.5,8)
    gx=1-f; F1b,F2b,_=land.worley(np.cos(a)*tx-np.sin(a)*ty,(np.sin(a)*tx+np.cos(a)*ty)*.62,170.,3); hedge=(F2b-F1b<.055)&(land.fbm(tx,ty,90.,2,.5,31)>-.1); drv=RV.query(np.c_[tx,ty],distance_upper_bound=60)[0]; bank=(drv<30)&(drv>10)
    vill=np.hypot(tx-cx-50,(ty-VC[1])*.8)<330
    keep=np.where(f>.5,(hedge&(rs.rand(n)<.5)&~vill)|(bank&(rs.rand(n)<.45))|(vill&(rs.rand(n)<.045)),(gx>.5)&(cl>-.62))
    keep&=(RD.query(np.c_[tx,ty],distance_upper_bound=40)[0]>9)&(HT.query(np.c_[tx,ty])[0]>12)&(drv>10); tx,ty,r,f,cl=[q[keep] for q in(tx,ty,r,f,cl)]
    # thin out so that crowns touch but do not stack (cell of 7 m near, 26 m for groups)
    big=(r>3000)&(f<.3); cell=np.where(big,24.,7.5); key=np.floor(tx/cell).astype(np.int64)*100003+np.floor(ty/cell).astype(np.int64)*2+big; _,i=np.unique(key,return_index=True); i=i[rs.permutation(len(i))]; tx,ty,big,f,cl=[q[i] for q in(tx,ty,big,f,cl)]
    tz=L.h(tx,ty,(AX,AY))-.4; n=len(tx); con=(land.fbm(tx,ty,420.,4,.6,21)+.35*rs.randn(n)+.0011*(tz-420)) >.30; con&=(f<.5)|(rs.rand(n)<.1)
    pal=np.array([(.50,.105,.018),(.46,.20,.022),(.54,.30,.03),(.36,.045,.018),(.30,.21,.03),(.17,.16,.03),(.11,.13,.03)]); w=np.array([.15,.20,.17,.07,.18,.14,.09]); pk=(land.fbm(tx,ty,120.,3,.6,44)*.55+rs.rand(n)*.9); pk=np.clip((pk+.28)/1.5,0,.999); c=pal[np.searchsorted(np.cumsum(w)/w.sum(),pk)]; c=c*(.75+.5*rs.rand(n,1)); c[con]=np.array([.032,.055,.026])*(.7+.6*rs.rand(con.sum(),1))
    S=lambda x_,y_:L.ras(L.slope,x_,y_)
    np.savez('cache/s4.npz',V=np.c_[x,y,zf],shape=X.shape,floor=fl,road=dr,river=dv,field=ID,edge=edge,flow=L.ras(np.log1p(L.flow),x,y),slope=S(x,y),hs=np.c_[hs,L.h(hs[:,0],hs[:,1],(AX,AY))],church=np.r_[CH,L.h(CH[:1],CH[1:],(AX,AY))],tr=np.c_[tx,ty,tz],tbig=big,tcon=con,tcol=np.c_[c,np.ones(n)],tsc=(.65+.55*rs.rand(n))*np.where(f>.5,.85,1.),trot=rs.rand(n)*6.28,road_l=road,river_l=river)
    hx,hy=np.meshgrid(np.arange(-3000,2400,12.),np.arange(-2600,6400,12.)); np.savez('cache/s4_h.npz',H=L.h(hx,hy,(AX,AY)).astype('f4'),x0=-3000.,y0=-2600.,c=12.)
    print('trees',n,'groups',big.sum(),'houses',len(hs),'cx',cx,'church',CH,'zfloor',L.h(np.array([cx]),np.array([VC[1]])))
if __name__=='__main__': main()
