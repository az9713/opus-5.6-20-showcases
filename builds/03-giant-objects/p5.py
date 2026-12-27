"""Shot 5, CPU step: glacier (Great Aletsch, Switzerland), crevasses, meadow, powder and ice blocks. -> cache/s5.npz, cache/vol/snow5_*.npz"""
import numpy as np, land, sys, timeline as T, zipl as Z, puff
from scipy.ndimage import gaussian_filter
def local(x,y): a=np.radians(Z.HEAD); s,c=np.sin(a),np.cos(a); X,Y=x-Z.OX,y-Z.OY; return X*s+Y*c,X*c-Y*s
def detail(u,v,gl):
    """relief of the ice in metres and a cavity value (0..1 = deep, blue)"""
    sh=u.shape; u=u.ravel(); v=v.ravel(); gl=gl.ravel(); av=np.abs(v+30*np.sin(u/210.)); wob=land.fbm(u,v,260.,3,.5,4)*70
    ser=T.ss(175,330,av+wob)*gl; slab=T.ss(62,110,av+wob*.5)*(1-T.ss(230,330,av+wob))*gl; a,b,i=land.worley(u+13*land.fbm(u,v,40.,3,.5,1),v+13*land.fbm(u,v,40.,3,.5,2),31.,3); a2,b2,i2=land.worley(u,v,11.,9); w=land.fbm(u,v,130.,4,.55,12)
    tower=np.clip((b-a)*3.2,0,1)**.7*(7+25*i**1.5)*(1+.5*w)+np.clip((b2-a2)*3,0,1)*(1.5+5*i2)-9+5*land.fbm(u,v,9.,3,.6,8,True)
    s1,s2,_=land.worley(u*1.6+30*land.fbm(u,v,95.,4,.55,5),v+30*land.fbm(u,v,95.,4,.55,6),50.,17); crack=np.exp(-((s2-s1)/.05)**2)*T.ss(.02,.32,land.fbm(u,v,190.,3,.5,31))
    lines=land.fbm(u+.12*v,v*.16,62.,2,.4,41); tr=np.exp(-(lines/.028)**2)*T.ss(-.02,.2,land.fbm(u,v,240.,2,.5,43)+.1)
    soft=1.3*land.fbm(u,v,70.,4,.5,51)*gl*T.ss(20,70,av)+.4*land.fbm(u,v*.4,14.,3,.5,52)*gl*T.ss(12,40,av)
    h=ser*tower-slab*(crack*7+tr*13)+soft; cav=np.clip(ser*np.clip((6-tower)/12,0,1)*.9+slab*np.maximum(crack*.75,tr),0,1); return h.reshape(sh).astype('f4'),cav.reshape(sh).astype('f4'),ser.reshape(sh).astype('f4')
def prep():
    L=land.Land('glacier',6.,4200.,600.,-900.,drops=300000,amp=1.6,smooth=2.5); hs=gaussian_filter(L.base(L.X.ravel(),L.Y.ravel()).reshape(L.H.shape),14.); gy,gx=np.gradient(hs,L.cell); G=gaussian_filter((np.hypot(gx,gy)<.17).astype('f4'),9.); L.H=L.H*(1-G)+hs*G
    glm=lambda x,y:np.clip((L.ras(G,x,y)-.35)*2.2,0,1)*L.w(x,y)
    a=np.radians(Z.HEAD); ax,ay=Z.world(-420.,0.); X,Y=land.fan(ax,ay,Z.HEAD,40,150,60000,1301,1700,((260,1650,2.6),)); H=L.h(X,Y,(ax,ay)); u,v=local(X,Y); g=glm(X.ravel(),Y.ravel()).reshape(X.shape); d,cav,ser=detail(u,v,g); H=H+d; mid=650; v[:,mid]=0
    cg=4.; uu=np.arange(-560,1700,cg); vv=np.arange(-520,521,cg); U,V=np.meshgrid(uu,vv,indexing='ij'); x,y=Z.world(U,V); hb=L.h(x,y,(ax,ay)); dd,_,_=detail(U,V,np.ones_like(U,dtype='f4')); ZG=(hb+dd).astype('f4')
    sl=L.ras(L.slope,X.ravel(),Y.ravel()).reshape(X.shape)
    np.savez('cache/s5.npz',X=X,Y=Y,H=H,u=u,v=v,cav=cav,ser=ser,gl=g,slope=sl,mid=mid,ZG=ZG,u0=uu[0],v0=vv[0],cg=cg); R=Z.Ras(dict(ZG=ZG,u0=uu[0],v0=vv[0],cg=cg)); print('surface at the slider',R(0,0),'at 760',R(760,0),'camera zone',R(-230,0))
    # meadow 52 m below the ice
    mu=np.arange(-140,1370,2.); mv=np.arange(-200,201,1.7); U,V=np.meshgrid(mu,mv,indexing='ij'); base=R(U,V*0); m=base-Z.DEEP+5*land.fbm(U.ravel(),V.ravel(),110.,5,.5,61).reshape(U.shape)+(np.abs(V)/150)**2*9; st=np.full(U.shape,99.)
    for q,(amp,wl,ph,off) in enumerate(((26,190,0.,-8),(20,130,2.,32),(15,95,4.,-42))): c=off+amp*np.sin(U/wl*6.28*.6+ph)+9*np.sin(U/37.+ph); wd=5.2+2.2*np.sin(U/50.+q) if q==0 else 2.8; st=np.minimum(st,np.abs(V-c)/wd)
    m-=1.6*np.exp(-(st/1.3)**2); np.savez('cache/s5_m.npz',U=U,V=V,Z=m.astype('f4'),st=np.minimum(st,9).astype('f4'))
def emit():
    D=np.load('cache/s5.npz'); R=Z.Ras(D); rs=np.random.RandomState(5); B,P,V,S=[[] for _ in range(4)]; b,p,v,s=[[] for _ in range(4)]
    for f in range(560,752):
        u=np.linspace(Z.slider(f),Z.slider(f)+430,240); w=Z.half(u,f); dw=Z.half(u,f+1)-w                # contact line of the ice and the teeth; dw = speed of the break
        for sg in(-1,1):
            k=np.where(rs.rand(240)<np.clip(dw*.055,0,.30))[0]
            if len(k): m=len(k); x,y=Z.world(u[k],sg*(w[k]-3)); z=R(u[k],0*k)-rs.uniform(1,9,m); a=np.radians(Z.HEAD); ou=-sg*rs.uniform(2,12,m); x2,y2=np.cos(a),-np.sin(a); b.append(f+rs.rand(m)); p.append(np.c_[x,y,z]); v.append(np.c_[ou*x2,ou*y2,rs.uniform(0,9,m)]+rs.randn(m,3)*1.5); s.append(np.minimum(np.exp(rs.randn(m)*.75)*1.0,3.4))
            k=np.where(rs.rand(240)<np.clip(dw*.030,0,.2))[0]
            if len(k): m=len(k); x,y=Z.world(u[k],sg*w[k]); z=R(u[k],0*k)-2; B.append(f+rs.rand(m)); P.append(np.c_[x,y,z]); V.append(np.c_[rs.randn(m,2)*5,rs.uniform(1,8,m)]); S.append(rs.uniform(3,7,m))
        m=3; uu=Z.slider(f)+rs.uniform(-34,30,m); sg=rs.choice([-1,1],m); x,y=Z.world(uu,sg*rs.uniform(38,50,m)); B.append(f+rs.rand(m)); P.append(np.c_[x,y,R(uu,sg*44)+1]); V.append(np.c_[rs.randn(m,2)*5,rs.uniform(1,6,m)]); S.append(rs.uniform(3,7,m))
    c=np.concatenate; np.savez('cache/s5_em.npz',B=c(B),P=c(P),V=c(V),S=c(S),b=c(b),p=c(p),v=c(v),s=c(s)); print('puffs',len(c(B)),'blocks',len(c(b)))
def snow(f):
    q=np.load('cache/s5_em.npz'); n=len(q['B']); rs=np.random.RandomState(3); E=puff.Emit(q['B'],q['P'],q['V'],q['S'],7.5,rs.uniform(1.2,3.6,n),drag=1.2,rise=1.4,wind=(3.5,2.,0),seed=2,turb=2.); p,r,a,s=E.at(f); lo,nn=puff.grid_for(p,r,1.7,300); puff.save('snow5',f,puff.splat(p,r,a,s,*nn,*lo,1.7,1.05,2.5),lo,1.7,2.5)
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0]=='pre': prep(); emit(); a=a[1:] if a else [','.join(map(str,range(*T.SHOTS[5])))]
    for f in(a[0].split(',') if a else []): snow(int(f))
