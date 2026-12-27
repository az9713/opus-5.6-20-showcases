"""Shot 2: a clothes peg pulls the snow away; the summer valley is below."""
from kit import *
import a_trees,a_village,a_peg,json
NB,NA=226,251
def ground():
    def b(nt,N):
        p=pos(nt); su=attr(nt,'sum'); st=attr(nt,'stream'); pa=attr(nt,'path'); sl=attr(nt,'slope'); fl=attr(nt,'flow'); n=noise(nt,p,.02,7,.65); f=noise(nt,p,.3,6,.7); nz=V_(nt,'DOT_PRODUCT',N('NewGeometry').outputs['Normal'],(0,0,1),out=1)
        t=tex(nt,p,'dl/aerial_grass_rock/aerial_grass_rock_diff_2k.jpg',55.); g=mixc(nt,ramp(nt,noise(nt,p,.009,6,.6),(.33,0),(.67,1)),(.085,.18,.026),(.21,.29,.06)); g=mixc(nt,.65,g,mixc(nt,1.,t,(3.2,2.7,3.4),'MULTIPLY'),'MULTIPLY'); fm=ramp(nt,noise(nt,p,.014,5,.6),(.52,0),(.62,1)); v=noise(nt,p,.8,3,.8); g=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,v,(.57,0),(.64,1)),fm),g,(.72,.55,.06)); g=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,v,(.36,1),(.43,0)),fm),g,(.55,.18,.42))
        g=mixc(nt,ramp(nt,M_(nt,'DIVIDE',pa,10.),(.22,.9),(.42,0)),g,(.36,.28,.19)); g=mixc(nt,ramp(nt,M_(nt,'DIVIDE',M_(nt,'ADD',st,M_(nt,'MULTIPLY',n,6.)),20.),(.45,1),(.7,0)),g,(.38,.36,.33)); w=ramp(nt,M_(nt,'DIVIDE',st,20.),(.25,1),(.36,0)); g=mixc(nt,w,g,mixc(nt,ramp(nt,noise(nt,p,.35,5,.7),(.56,0),(.74,1)),(.03,.10,.115),(.42,.52,.54)))
        rk=mixc(nt,1.,tex(nt,p,'dl/rock_face_03/rock_face_03_diff_2k.jpg',130.,proj='BOX'),(.95,.95,.95),'MULTIPLY'); rk=mixc(nt,.72,rk,N('RGBToBW',i_0=rk).outputs[0] if False else N('CombineXYZ',i_0=(g_:=N('RGBToBW',i_0=rk).outputs[0]),i_1=g_,i_2=g_).outputs[0]); sn=M_(nt,'ADD',nz,M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',noise(nt,p,.006,9,.7),.5),.6)); sc=mixc(nt,n,(.76,.80,.86),(.88,.90,.93)); wi=mixc(nt,ramp(nt,sn,(.66,0),(.77,1)),rk,sc)
        k=ramp(nt,M_(nt,'ADD',su,M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',noise(nt,p,.045,7,.7),.5),1.1)),(.46,0),(.54,1)); wi_=M_(nt,'MULTIPLY',w,k)
        return N('BsdfPrincipled',i_Base_Color=mixc(nt,k,wi,g),i_Roughness=M_(nt,'SUBTRACT',.85,M_(nt,'MULTIPLY',wi_,.72)),i_Specular_IOR_Level=.25,i_Normal=bump(nt,M_(nt,'ADD',f,M_(nt,'MULTIPLY',noise(nt,p,.06,5),2.)),.5,1.6))
    return mat('ground2',b,(.8,.85,.9,1))
def snowm():
    def b(nt,N):
        p=N('CombineXYZ',i_0=attr(nt,'ca'),i_1=attr(nt,'cb')).outputs[0]; n=noise(nt,p,.02,7,.65); f=noise(nt,p,.28,6,.7); m=noise(nt,p,.055,5,.6); t=tex(nt,p,'dl/snow_02/snow_02_diff_2k.jpg',60.); c=mixc(nt,.5,mixc(nt,n,(.76,.80,.86),(.89,.905,.93)),mixc(nt,1.,t,(1.25,1.25,1.25),'MULTIPLY'),'MULTIPLY'); bk=N('NewGeometry').outputs['Backfacing']
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.7,i_Specular_IOR_Level=.3,i_Sheen_Weight=.15,i_Normal=bump(nt,M_(nt,'ADD',f,M_(nt,'MULTIPLY',m,3.)),.6,2.2))
    return mat('snow',b,(.9,.92,.95,1))
def cam2():
    t=np.arange(151)/150.; x,y=T.s2w(270-70*t,-1590+110*t); tx,ty=T.s2w(-10+20*t,-60+90*t); return np.c_[x,y,3245-20*t],np.c_[tx,ty,2990+12*t]
def build():
    SA,SE=T.S2H-68,24.
    HZ.update(beta=3.2e-5,H=2200.,col=(.55,.66,.82),sun=sundir(SA,SE),glow=(1.,.9,.76),k=.6,p=3.)
    sk=json.load(open('cache/sky.json'))['kloofendal_48d_partly_cloudy_puresky']; world(.95,'cache/kloofendal_48d_partly_cloudy_puresky_light.hdr',dict(path='cache/kloofendal_48d_partly_cloudy_puresky_back.hdr',**sk['crop']),rot=T.S2H-15,bstr=1.); sunlamp(SA,SE,5.6,(1,.90,.76),.6)
    D=np.load('cache/s2.npz'); npmesh('land',D['V'],gridfaces(*D['shape'])[:,::-1],ground(),None,{k:D[k] for k in('sum','stream','path','slope','flow')})
    C=np.load('cache/s2_cloth.npy',mmap_mode='r'); cc=np.load('cache/s2_c.npz'); A,B=cc['A'],cc['B']; F=gridfaces(NB,NA)[:,::-1]
    # soft irregular rim of the sheet
    o=npmesh('sheet',C[1],F,snowm(),None,dict(ca=A.ravel(),cb=B.ravel())); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=6.5; s.offset=-.2; u=o.modifiers.new('u','SUBSURF'); u.levels=2; u.render_levels=2; u.subdivision_type='CATMULL_CLARK'
    HOOKS.append(lambda f:setv(o,C[f-149]))
    # peg: follows the grip
    f=np.arange(150,302); pg=T.peg(f); x,y=T.s2w(pg[:,0],pg[:,1]); g0=cc['g0']; h=np.radians(T.S2H); P=np.c_[x,y,g0[2]+pg[:,2]-13]; q=[list(Quaternion((0,0,1),-h+.62)@Quaternion((1,0,0),-.30+.03*math.sin(i/30.))@Quaternion((0,1,0),.20+.03*math.sin(i/37.))) for i in range(len(f))]; e=inst(a_peg.build(),'peg'); bake_xf(e,P,np.array(q),150); e.scale=(1.35,)*3
    # trees
    t=np.load('cache/s2_t.npz'); rs=np.random.RandomState(1); W=t['W']; n=len(W); fir=a_trees.build('snowfir',1,4,.8); cw=np.c_[np.array([.035,.052,.033])*(.7+.6*rs.rand(n,1)),np.ones(n)].astype('f4'); scatter('wt',fir,W,rs.rand(n)*6,.7+.6*rs.rand(n),rs.randint(0,4,n),col=cw)
    U=t['U']; n=len(U); free=np.load('cache/s2_free.npy'); kind=rs.rand(n)<.6; g1=a_trees.build('fir',1,2,.8,3); g2=a_trees.build('summer',1,2,.7,5); idx=np.where(kind,rs.randint(0,2,n),2+rs.randint(0,2,n)); cu=np.where(kind[:,None],np.array([[.030,.065,.022]]),np.array([[.085,.165,.028]]))*(.7+.6*rs.rand(n,1)); cu=np.c_[cu,np.ones(n)].astype('f4'); r=rs.rand(n)*6; s0=.7+.6*rs.rand(n)
    for j,ob in enumerate(g1+g2):
        k=np.where(idx==j)[0]
        def fn(f,k=k): gr=T.ss(0,12,f-free[k]); return U[k],np.c_[np.zeros((len(k),2)),r[k]],s0[k]*np.maximum(gr,1e-3)
        Points(f'st{j}',ob,fn,cu[k])
    # snowy trees that ride on the sheet
    ab=t['ab']; n=len(ab); ib=np.clip(((ab[:,1]+T.S2L/2)/6).round().astype(int),1,NB-2); ia=np.clip(((ab[:,0]+T.S2W/2)/6).round().astype(int),1,NA-2); near=(ib<14); keep=~near; ib,ia=ib[keep],ia[keep]; n=len(ib); r2=rs.rand(n)*6; s2=.6+.5*rs.rand(n); idx=rs.randint(0,4,n); co=cw[:n]
    for j,ob in enumerate(fir):
        k=np.where(idx==j)[0]
        def fn(f,k=k):
            X=C[min(f,301)-149].reshape(NB,NA,3); p=X[ib[k],ia[k]]; du=X[ib[k],ia[k]+1]-X[ib[k],ia[k]-1]; dv=X[ib[k]+1,ia[k]]-X[ib[k]-1,ia[k]]; nn=np.cross(du,dv); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; nn=nn*.8+np.array([0,0,.2]); nn/=np.linalg.norm(nn,axis=1,keepdims=True); ex=np.arctan2(-nn[:,1],nn[:,2]); ey=np.arcsin(np.clip(nn[:,0],-1,1)); return p+nn*1.5,np.c_[ex,ey,0*ex],s2[k]
        Points(f'rt{j}',ob,fn,co[k])
    cb=t['cab']; put(a_village.cabin(),loc=tuple(cb),rot=(0,0,-h+.35),scale=2.5)
    volfile('pow2',smoke('pow',.045,(.97,.975,.99),.3,emit=.10,ecol=(.75,.84,1.)))
    P,Tg=cam2(); camera(P,Tg,30,f0=150)
