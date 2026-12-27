"""The chocolate glaze: a film thickness over the cake surface, a pure function of time.
Coordinates: a = arc length on the side (cm), s = path from the top (s<0), over the round edge, down the side.
The outline is a signed distance in (a,s): film front, growing drips, one drop that separates; joined with smooth maxima (this makes the arches).
Thickness from the distance: round rim (surface tension), bulb at each tip, film. Fixed topology, so motion blur is true."""
from kit import *
import a_cake as C
R,H,RF=T.R,T.H,C.RF; SF=RF*math.pi/2; SB=SF+H-RF          # s at the end of the round edge, s at the cake base
def surface(phi,s):
    """base point and normal of the clean cake"""
    z=np.where(s<0,H,np.where(s<SF,H-RF+RF*np.cos(np.clip(s,0,SF)/RF),H-RF-(s-SF))); r=np.where(s<0,R-RF+s,np.where(s<SF,R-RF+RF*np.sin(np.clip(s,0,SF)/RF),R)); q=np.clip(s,0,SF)/RF
    k=ss(s,0,SF); r=r+C.low(phi,z)*k; S,Cc=np.sin(phi),-np.cos(phi); P=np.stack([S*r,Cc*r,z],-1); N=np.stack([S*np.sin(q),Cc*np.sin(q),np.cos(q)],-1); return P,N
class Glaze:
    def __init__(g,win=(-75,75),pitch=.022,drips=(),front=lambda a,t:1.3+0*a,nuts=None,film=.19,top=None,k=.8,smax_=SB+.55,top_pitch=.09,t_of=lambda f:f/30,slide=lambda t:0*t,m=None,top_h=.22,seed=0,sag=None,static=False,expose=1.,riv=.03):
        g.riv=riv
        g.expose=expose; g.phi=C.columns(win,pitch); g.t_of=t_of; g.drips=drips; g.front=front; g.film=film; g.topfn=top; g.k=k; g.slide=slide; g.top_h=top_h; g.sag=sag
        rt=np.r_[.02,np.arange(.4,R-RF-1.2,top_pitch*1.6),np.arange(R-RF-1.2,R-RF,top_pitch*.6)]-(R-RF); g.s=np.r_[rt,np.linspace(0,SF,26,endpoint=False),np.arange(SF,smax_,pitch)]; g.n,g.m=len(g.phi),len(g.s)
        A,S=np.meshgrid(g.phi,g.s,indexing='ij'); g.A,g.S=(A+math.pi)%T.TAU-math.pi,S; g.P,g.N=surface(g.A,S); g.a=g.A*R
        q=np.stack([g.a,S,S*0],-1); g.w1=perlin(q*[.55,.9,1]+3,81+seed); g.w2=perlin(q*[1.7,.5,1]+7,82+seed); g.edge=perlin(np.stack([np.sin(A)*5,np.cos(A)*5,S*.6],-1),83+seed); xy=g.P*1.; g.tw=.6*perlin(xy*[.35,.35,0]+5,84)+.4*perlin(xy*[1.1,1.1,0]+5,85)
        g.near=[np.nonzero(np.abs(g.a[:,0]-p.a)<2.2)[0] for p in drips]; g.nuts=nuts; F=grid_faces(g.n,g.m,True); g.surf=Surf('glaze',F,g.at,m or m_glaze(),None,static); g.o=g.surf.o
    # ---------------------------------------------------------- outline
    def dist(g,t):
        a,s=g.a,g.S; d=(g.front(a,t)-s)*.92; bulb=np.zeros_like(d)
        for p,I in zip(g.drips,g.near):
            L,w,tipw,wob,sep=p.state(t)
            if L is None or not len(I): continue
            sI=s[I]; ax=p.a+wob*np.sin(sI*1.3+p.a*3)*ss(sI,1.2,3.); da=a[I]-ax; dI=d[I]
            wd=w*(1.12-.22*ss(sI,1.,L-.6)); e=.05+.40*ss(g.front(a[I],t)-sI,-.6,.9); q=np.sqrt(da**2+e*e)-e*.35; dr=np.maximum(wd-np.where(sI>L,9,q),tipw-np.hypot(da,(sI-L)*np.where(sI<L,.55,1.)))
            dI=smax(dI,dr,g.k*p.k); bI=.055*(tipw/.25)*np.exp(-(da**2+((sI-L)*.7)**2)/.055)
            bI=bI+g.riv*np.exp(-(da/.30)**2)*ss(sI,.5,1.7)*ss(L-sI,0,.8)
            if sep:
                sc,ln,wd2,nk=sep; e=np.clip(sI,sc-ln,sc); rr=wd2*(.45+.55*ss(sI,sc-ln,sc)); dd=rr-np.hypot(da,sI-e)
                if nk>0: e2=np.clip(sI,L,sc-ln*.5); dd=smax(dd,nk-np.hypot(da,sI-e2),.12)
                dI=smax(dI,dd,.10); bI=bI+.05*np.exp(-(da**2+(sI-sc)**2)/.05)
            d[I]=dI; bulb[I]+=bI
        return d,bulb
    def height(g,t):
        d,bulb=g.dist(t); s=g.S; Rh=.27; u=np.clip(d/Rh,0,1); prof=np.sqrt(np.maximum(1-(1-u)**2,0)); side=ss(s,-.2,SF+.3)
        hs=g.film*(1+.22*g.w1+.10*g.w2)+.045*np.exp(-((d-.20)/.13)**2)+bulb+(g.sag(g.a,s,t) if g.sag else 0)
        ht=g.top_h*(1+.10*g.tw)+(g.topfn(g.P,t) if g.topfn else 0); full=ht*(1-side)+hs*side+.05*g.edge*np.exp(-((s-.45)/.5)**2)
        h=np.where(d>0,full*prof,np.maximum(d*5.,-.5)); return h,d
    # ---------------------------------------------------------- nuts
    def nut_pos(g,t):
        n=g.nuts; s=n['s']+g.slide(t)*n['v']*ss(n['s'],-4,.5); P,N=surface(n['phi'],s); return P,N,s
    def nut_vis(g,t,s):
        d=g.front(n_a:=g.nuts['phi']*R,t)-s; return ss(d,.05,.55)
    def at(g,f):
        t=g.t_of(f); h,d=g.height(t); nt=np.zeros_like(h)
        if g.nuts is not None:
            P,N,s=g.nut_pos(t); n=g.nuts; vis=g.nut_vis(t,s)
            for j in range(len(s)):
                r=n['r'][j]*vis[j]
                if r<.03: continue
                reach=r*2.1; j0,j1=np.searchsorted(g.s,(s[j]-reach,s[j]+reach)); rad=max(.6,R-RF+min(s[j],0)); da=np.abs((g.A[:,0]-n['phi'][j]+math.pi)%T.TAU-math.pi); I=np.nonzero(da*rad<reach)[0]
                if j1<=j0 or not len(I): continue
                sl=np.ix_(I,np.arange(j0,j1)); rv=np.where(g.s[j0:j1]<0,R-RF+g.s[j0:j1],R-RF+(RF)*np.sin(np.clip(g.s[j0:j1],0,SF)/RF)); qa=((g.A[I,0]-n['phi'][j]+math.pi)%T.TAU-math.pi)[:,None]*rv; qs=np.broadcast_to(g.s[j0:j1]-s[j],qa.shape); ca,sa=math.cos(n['x'][j]),math.sin(n['x'][j]); e=n['e'][j]; ln=qa*ca+qs*sa; cr=qs*ca-qa*sa; dd=np.sqrt((ln/e)**2+(cr*e)**2+1e-6)/r
                ang=np.arctan2(cr,ln); fc=n['fc'][j]; dd=dd*np.max(np.cos(ang[...,None]-fc[:,0])*fc[:,1],-1).clip(.82,1.25)          # polygon outline
                hp=n['h'][j]*vis[j]; tl=n['tilt'][j]; dome=hp*np.clip(1.30-dd**2.2,0,None)**.75/1.22*(1+(tl[0]*ln+tl[1]*cr)/r*.3); old=h[sl]; new=np.where(old>.02,smax(old,dome,.17*min(1,hp/.2)),old); h[sl]=new
                nt[sl]=np.maximum(nt[sl],ss(dome-old,-.06,.05)*ss(1.12-dd,0,.3)*n['up'][j])
        V=g.P+g.N*h[...,None]; return V.reshape(-1,3),{'thin':np.clip(h/.25,0,1).ravel().astype(np.float32),'nut':(nt*g.expose).ravel().astype(np.float32)}
class Drip:
    """a: position (cm), t0: start, L0->L1: end of the tip, dur: time constant. drop=(t of the separation, speed)"""
    def __init__(p,a,L1,t0=0.,dur=1.6,w=.19,L0=.9,k=1.,wob=.05,drop=None,tip=1.18): p.a,p.L1,p.t0,p.dur,p.w,p.L0,p.k,p.wob,p.drop,p.tip=a,L1,t0,dur,w,L0,k,wob,drop,tip
    def length(p,t):
        u=(t-p.t0)/p.dur
        if u<=0: return None
        return p.L0+(p.L1-p.L0)*(1-np.exp(-(u*u*1.6)/(1+.55*u)))
    def state(p,t):
        L=p.length(t)
        if L is None: return None,0,0,0,None
        g=ss(t-p.t0,0,.5); w=p.w*g; tw=p.w*p.tip*g; sep=None
        if p.drop:
            ts,v=p.drop; L_=p.length(ts-.30)
            if t>ts-.30:
                e=t-(ts-.30); L=L_+.0-.16*ss(t,ts-.02,ts+.25); sc=L_+.02+v*e+.55*v*e*e; ln=.18+.55*ss(e,.1,.9); nk=.17*(1-ss(t,ts-.28,ts))-.012; tw*=1-.16*ss(e,0,.3); sep=(sc,ln,p.w*1.12,nk)
        return L,w,tw,p.wob,sep
def make_nuts(n,phi,s,seed=0,size=(.10,.24),up=(-.2,1.),v=1.):
    """random nut pieces: phi range (rad), s range (cm)"""
    rs=np.random.RandomState(seed); lo,hi=s; ph=rs.uniform(*phi,n*6); q=rs.rand(n*6)
    if lo<-3: r=np.sqrt(rs.uniform(.04,1,n*6))*(R-RF+min(hi,0)); sv=r-(R-RF); top=rs.rand(n*6)<.72; sv=np.where(top,sv,rs.uniform(-.3,hi,n*6)) if hi>0 else sv
    else: sv=lo+(hi-lo)*q
    P,N=surface(ph,sv); r=rs.uniform(*size,n*6)*rs.uniform(.8,1.1,n*6); keep=[]
    for i in range(n*6):
        if len(keep)>=n: break
        if all(np.linalg.norm(P[i]-P[j])>(r[i]+r[j])*1.25 for j in keep): keep.append(i)
    k=np.array(keep); ph,sv,r,P,N=ph[k],sv[k],r[k],P[k],N[k]; m=len(k); rot=rs.uniform(0,6.28,(m,3)); x=rs.uniform(0,6.28,m)
    return dict(phi=ph,s=sv,r=r,h=r*rs.uniform(.6,.9,m)+.11,up=np.clip(rs.uniform(*up,m),0,1),fc=np.stack([np.sort(rs.uniform(0,6.28,(m,7)),1),rs.uniform(.85,1.35,(m,7))],-1),tilt=rs.uniform(-1,1,(m,2)),rot=rot,x=x,e=rs.uniform(1,1.3,m),v=rs.uniform(.6,1.2,m)*v)
def m_glaze(name='glaze',c1='4C2015',c2='74402E'):
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=.7,i_Detail=3.).outputs[0]; f=N('TexNoise',i_Vector=g,i_Scale=2.6,i_Detail=2.,i_Roughness=.45).outputs[0]
        v=N('TexVoronoi',i_Vector=g,i_Scale=2.3); rnd=N('SeparateColor'); nt.links.new(v.outputs['Color'],rnd.inputs[0]); bub=math_(N,'MULTIPLY',ramp(N,v.outputs[0],(.035,G3(1)),(.06,G3(0))),math_(N,'GREATER_THAN',rnd.outputs[0],.55))
        c=mixc(N,attr(N,'thin','Fac'),srgb(c2),srgb(c1)); c=mixc(N,math_(N,'MULTIPLY',n,.35),c,srgb(c2)); q=N('TexNoise',i_Vector=g,i_Scale=7.,i_Detail=3.).outputs[0]; k=attr(N,'nut','Fac'); k=math_(N,'MULTIPLY',k,ramp(N,q,(.30,G3(.25)),(.52,G3(1.)))); c=mixc(N,k,c,mixc(N,ramp(N,q,(.4,G3(0)),(.65,G3(1))),srgb('B37A45'),srgb('E3BC88'))); h=math_(N,'ADD',math_(N,'MULTIPLY',f,.14),math_(N,'MULTIPLY',bub,.35)); bp=N('Bump',i_Strength=.35,i_Distance=.05,i_Height=h)
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.22,i_IOR=1.45,i_Specular_IOR_Level=.5,i_Normal=bp.outputs[0],i_Coat_Weight=math_(N,'SUBTRACT',1.,math_(N,'MULTIPLY',k,.55)),i_Coat_Roughness=.035,i_Coat_IOR=1.45,i_Coat_Normal=bp.outputs[0],i_Subsurface_Weight=.12,i_Subsurface_Radius=(1.,.35,.15),i_Subsurface_Scale=.10)
    return mat(name,b,srgb('4A2216'))
