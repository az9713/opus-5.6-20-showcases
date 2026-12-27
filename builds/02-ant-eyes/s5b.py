"""32-36 s: a phone falls, leans on a stone, and shows the post."""
from a_street import *; import a_shoe
FI=T.IMPACT2
def build():
    f=frames('5b'); n=len(f); f0=f[0]; t=(f-f0)/30.; street(k=.00012,clear=lambda x,y,s:((np.abs(x-3)<s+4)&(s>.8)&(y<60))|((np.abs(x-6)<48)&(np.abs(y-118)<24)&(s>.7)),bear=False,strength=.8); z=npz('stones'); mesh('back',z['v9'],z['f'],None,st.rock_mat('rockb',gain=.55),loc=(18,147,18),scale=(30,22,27),rot=(.3,.2,.6))
    e=a_shoe.phone(1.5); tl=np.radians(17.); u=np.maximum(f-FI,0)/30.; fall=np.maximum(FI-f,0)/30.; amp=np.exp(-u*5)*(f>=FI); lean=np.where(f<FI,-.10+1.15*fall*2.,tl-(tl+.10)*np.exp(-u*7)+.10*np.sin(u*24)*np.exp(-u*7)); tw=np.where(f<FI,.9*fall*2,.0)+.10; rl=np.where(f<FI,.14+.5*fall,.14*np.exp(-u*9)*np.cos(u*20)); R=rot('z',-tw)@rot('x',-lean)@rot('y',rl); bot=np.array((6.,112.,0.)); zc=np.where(f<FI,430*fall+650*fall**2,5*np.abs(np.sin(u*17))*np.exp(-u*7)); half=74.8*np.cos(rl)+36*np.abs(np.sin(rl)); c=bot+np.c_[0*zc,0*zc,zc]+np.einsum('nij,j->ni',rot('z',-tw)@rot('x',-lean),np.array((0,0,1.)))*half[:,None]; bake_xf(e,c+np.array((0,0,.6)),m2q(R),f0)
    m=puffs('puff',lambda q:_puff(q),26,(.60,.52,.44),.5,5); bake_val(m.node_tree,'a',.9*sm(f,FI-1,FI+3)*np.exp(-np.maximum(f-FI,0)/22.),f0); jumpers('jump',500,6,90,FI,st.rock_mat('rock'),3,(25,60),60.)
    sh=a_shoe.shoe(); sh.location=(-150,300,0); sh.rotation_euler=(0,0,-1.2); walker('front',f,(-9.5,30.),(3.2,3.2),5,None,2); walker('w2',f,(24,50),(-3.,2.2),8,3,1)
    s_=T.shake(f); y=-8+40*sm(t,.6,4.3); cp=np.c_[0*t+1,y,3.3+0*t]+wob(f,3,.09,1.4)+s_*.8; tg=np.c_[4.5+0*t,y+60,30+7*sm(t,0,2)-2*sm(t,2,4)]+s_*2.; cam=camera(cp,tg,19.5,keys(f,[(960,60),(FI+4,112),(1080,80)]),.10,f0); a_ant.pov(cam,f0,n,1.1,9,elbow=(2.12,-.02,-2.6),base=(1.0,-1.70,-1.85),tip=(2.05,-1.25,-4.1),fill=330); pl.dust('air',(-40,-8,0),(40,80,60),800,3,(.015,.08),glow=.8)
_r=np.random.RandomState(7); _x=_r.uniform(-36,48,26); _v=_r.uniform(-30,30,26); _s=_r.uniform(5,14,26)
def _puff(q): t=max((q-FI)/30.,0); r=(1-math.exp(-t*2.5))/2.5; return np.c_[_x+_v*r,108-22*r+0*_x,2+_s*.3+14*r+0*_x],_s*(.25+1.6*(1-math.exp(-t*2)))
