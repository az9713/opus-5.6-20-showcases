"""Shot 3: a sewing machine closes a canyon with red rope."""
from kit import *
import a_sewing,canyon as K
from kit import _set
def rock():
    def b(nt,N):
        p=pos(nt); st=attr(nt,'strat'); sl=attr(nt,'slope'); fl=attr(nt,'flow'); rv=attr(nt,'river'); rd=attr(nt,'road')
        big=noise(nt,p,.0011,6,.62); mid=noise(nt,p,.008,7,.65); fine=noise(nt,p,.07,6,.7)
        h=M_(nt,'ADD',M_(nt,'DIVIDE',st,34.),M_(nt,'MULTIPLY',mid,1.3)); lay=N('TexNoise',noise_dimensions='1D',i_W=h,i_Scale=1.,i_Detail=7.,i_Roughness=.75).outputs[0]
        cl=ramp(nt,lay,(.28,(.20,.095,.065)),(.42,(.36,.185,.125)),(.52,(.47,.31,.225)),(.60,(.30,.135,.09)),(.74,(.55,.42,.32)))
        tc=tex(nt,p,'dl/cliff_side/cliff_side_diff_2k.jpg',70.,proj='BOX'); tr=tex(nt,p,'dl/rock_face_03/rock_face_03_diff_2k.jpg',95.,proj='BOX'); ta=tex(nt,p,'dl/aerial_ground_rock/aerial_ground_rock_diff_2k.jpg',85.); td=tex(nt,p,'dl/dirt_aerial_03/dirt_aerial_03_diff_2k.jpg',330.)
        cl=mixc(nt,.75,cl,mixc(nt,.5,mixc(nt,1.,tc,(3.6,4.6,5.6),'MULTIPLY'),mixc(nt,1.,tr,(3.2,3.9,4.6),'MULTIPLY')),'MULTIPLY')
        so=ramp(nt,M_(nt,'ADD',M_(nt,'MULTIPLY',big,.75),M_(nt,'MULTIPLY',mid,.25)),(.36,(.42,.30,.21)),(.43,(.37,.21,.135)),(.505,(.32,.135,.085)),(.56,(.30,.115,.075)),(.64,(.39,.23,.15)),(.74,(.45,.34,.25))); so=mixc(nt,.8,so,mixc(nt,.45,mixc(nt,1.,ta,(3.3,3.9,4.7),'MULTIPLY'),mixc(nt,1.,td,(2.8,3.4,4.1),'MULTIPLY')),'MULTIPLY')
        so=mixc(nt,ramp(nt,noise(nt,p,.0032,6,.6),(.55,0),(.7,.45)),so,(.25,.235,.15)); so=mixc(nt,ramp(nt,fl,(.25,0),(.8,.45)),so,(.52,.42,.32))
        so=mixc(nt,1.,so,(.88,.72,.66),'MULTIPLY'); bu=N('TexVoronoi',i_0=p,i_Scale=.085); bs=M_(nt,'MULTIPLY',ramp(nt,bu.outputs['Distance'],(.17,1),(.27,0)),ramp(nt,mid,(.43,0),(.6,.8))); so=mixc(nt,bs,so,(.085,.085,.04))
        c=mixc(nt,ramp(nt,M_(nt,'ADD',sl,M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',fine,.5),.35)),(.33,0),(.56,1)),so,cl)
        c=mixc(nt,ramp(nt,M_(nt,'DIVIDE',M_(nt,'ADD',rd,M_(nt,'MULTIPLY',fine,3.)),10.),(.75,.85),(.95,0)),c,(.30,.255,.225))
        wt=ramp(nt,M_(nt,'DIVIDE',M_(nt,'ADD',rv,M_(nt,'MULTIPLY',mid,8.)),20.),(.52,1),(.62,0)); c=mixc(nt,wt,c,mixc(nt,mid,(.022,.085,.062),(.05,.13,.085)))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=M_(nt,'SUBTRACT',.9,M_(nt,'MULTIPLY',wt,.8)),i_Specular_IOR_Level=.25,i_Normal=bump(nt,M_(nt,'MULTIPLY',M_(nt,'ADD',M_(nt,'MULTIPLY',fine,1.),M_(nt,'MULTIPLY',mid,2.5)),M_(nt,'SUBTRACT',1.,wt)),.65,5.))
    return mat('canyon',b,(.5,.25,.15,1))
def sky(nt,d,az,el): return ramp(nt,M_(nt,'DIVIDE',el,1.4),(0,(.60,.68,.75)),(.07,(.42,.56,.76)),(1,(.10,.23,.56)))
SUN=(108,27)
def build():
    HZ.update(beta=2.1e-5,H=2600.,col=(.60,.66,.74),sun=sundir(*SUN),glow=(.95,.88,.78),k=.5,p=3.)
    D=np.load('cache/s3.npz'); C={k:D[k] for k in 'SPN'}; V=D['V']; world(.85,grad=sky); sunlamp(*SUN,6.0,(1,.88,.72),.55)
    F=gridfaces(*D['shape'])[:,::-1]; at={k:D[k] for k in('strat','slope','flow','river','road')}; dy=D['dyn']; fd=dy[F].any(1); m=rock()
    def sub(name,FF):
        u,i=np.unique(FF,return_inverse=True); return u,npmesh(name,V[u],i.reshape(-1,4),m,None,{k:a[u] for k,a in at.items()})
    sub('land',F[~fd]); ui,od=sub('seam',F[fd]); a=[V[ui,0],V[ui,1],V[ui,2],D['s'][ui],D['d'][ui],D['w'][ui]]; mv=dy[ui]
    def hook(f):
        x,y,z=K.warp(*a,C,float(K.feed(f))); w=np.c_[x,y,z]; w[~mv]=V[ui][~mv]; setv(od,w)
    hook(300); HOOKS.append(hook)
    # foot and needle
    pq=np.load('cache/s3_pose.npz'); fs=pq['f']; o=pq['o']; i0=int(np.where(fs==300)[0][0]); o=o[i0:]; P=o[:,:3]; ang=np.arctan2(-o[:,4]*0+o[:,4],o[:,3]); qz=np.array([list(Quaternion((0,0,1),a_)) for a_ in ang])
    a_sewing.build(); cf,cn=a_sewing.build.parts; e=inst(cf,'foot',scale=K.FS); bake_xf(e,P,qz,300); fr=np.arange(300,300+len(P)); nz=K.needle(fr); Pn=P.copy(); Pn[:,2]+=nz; e2=inst(cn,'needle',scale=K.FS); bake_xf(e2,Pn,qz,300)
    # red rope: finished stitches (zigzag between holes) and the thread that comes from above
    tm=a_sewing.threadmat(); n0=int(np.floor((K.S0-420)/K.STEP)); ks=np.arange(-6,6); H=np.load('cache/s3_g.npz'); G={k:H[k] for k in H.files}; from mathutils import kdtree
    gx,gy,gz,ga,gb,gw=[G[k].ravel() for k in('X','Y','Z','A','B','W')]
    def hole(k,f):
        """hole k: side changes for each stitch. Material point = rim + HOLE"""
        s=K.S0+k*K.STEP; sg=1. if k%2==0 else -1.; w=np.interp(s,C['S'],D['Wp' if sg>0 else 'Wm']); d=sg*(w+K.HOLE); x=np.interp(s,C['S'],C['P'][:,0])+np.interp(s,C['S'],C['N'][:,0])*d; y=np.interp(s,C['S'],C['P'][:,1])+np.interp(s,C['S'],C['N'][:,1])*d
        j=np.argmin((ga-s)**2+(gb-d)**2); r=K.warp(*[np.array([q]) for q in(x,y,gz[j],s,d,w)],C,float(K.feed(f))); return np.array([q[0] for q in r])
    n=70
    def stitches(f):
        out=[]; last=math.floor((f-300)/K.PER-.02)
        for k in ks:
            if k+1>last+1: out.append(np.c_[np.zeros((n,2)),np.full(n,-9e3)-np.arange(n)*.01]); continue
            A=hole(k,f); u=np.linspace(0,1,n)[:,None]
            if k+1<=last: B=hole(k+1,f)
            else: j=int(min(max(f-300,0),len(P)-1)); fq=(f-300)/K.PER-last; B=P[j]+np.array([0,0,max(nz[j]+52*K.FS,18*K.FS)]) if nz[j]+52*K.FS>0 else P[j]
            q=A*(1-u)+B*u; q[:,2]+=(np.sin(np.pi*u[:,0])**.45)*13-9*(1-np.sin(np.pi*np.clip(u[:,0],0,1))**.3); out.append(q)
        return out
    V0,F0=a_sewing.rope(stitches(300)[0],8.); nv=len(V0); FF=np.concatenate([F0+i*nv for i in range(len(ks))]); rp=npmesh('stitches',np.concatenate([a_sewing.rope(q,8.)[0] for q in stitches(300)]),FF,tm)
    def thr(f):
        j=int(min(max(f-300,0),len(P)-1)); n_=o[j,3:]; t=np.array([-n_[1],n_[0]]); b=P[j]+np.r_[t*8,nz[j]+52*K.FS]; g=P[j]+np.r_[t*34*K.FS,nz[j]+404*K.FS]; top=P[j]+np.r_[n_*150+t*120,1500*K.FS+.3*nz[j]]; u=np.linspace(0,1,60)[:,None]; w=np.linspace(0,1,130)[1:,None]
        a1=b*(1-u)+g*u+np.r_[t*10,0]*np.sin(np.pi*u); a2=g*(1-w)+top*w; a2[:,:2]+=(n_*42)[None]*np.sin(np.pi*w); return np.concatenate([a1,a2])
    V1,F1=a_sewing.rope(thr(300),7.); tp=npmesh('thread',V1,F1,tm)
    def hook2(f): setv(rp,np.concatenate([a_sewing.rope(q,8.)[0] for q in stitches(f)])); setv(tp,a_sewing.rope(thr(f),7.)[0])
    HOOKS.append(hook2)
    # bridge
    bx,by,nx,ny,wm,wp,zb=D['bridge']; L=wm+wp+24; st=simple('bridge',(.34,.30,.27),.6); a0=math.atan2(ny,nx); B=coll('bridge'); M=lambda x,z:(bx+nx*(x+(wp-wm)/2),by+ny*(x+(wp-wm)/2),z)
    box('deck',(L,13,2.4),B,st,0,loc=M(0,zb+1.5),rot=(0,0,a0)); u=np.linspace(-1,1,17)
    for sd in(-4.5,4.5):
        A=np.array([M(v*L*.46,zb-3-46*v*v) for v in u])+np.array([-ny,nx,0])*sd; tube(f'arch{sd}',A,1.4,B,st)
        for p in A[1:-1]: tube('post',np.array([p,(p[0],p[1],zb+1)]),.7,B,st)
    # dust and rocks
    volfile('dust3',smoke('dust',.055,(.86,.70,.57),.25,emit=.07,ecol=(.75,.55,.42))); q=np.load('cache/s3_em.npz'); rs=np.random.RandomState(4); nr=len(q['rb']); r0=q['rr']; sp=rs.randn(nr,3)*2.
    def rk(f):
        a_=(f-q['rb'])/30.; k=(a_>0)&(a_<6.5); a_=np.where(k,a_,0)[:,None]; p=q['rp']+q['rv']*a_; p[:,2]-=4.9*a_[:,0]**2; return p,sp*a_,np.where(k,r0,1e-4)
    bm=bm_obj('rock',lambda b,m:b.ops.create_icosphere(m,subdivisions=2,radius=1.5),coll('src_rock',False),m); co=np.zeros(len(bm.data.vertices)*3); bm.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)*(1+.28*np.sin(np.arange(len(co)//3)*2.4))[:,None]*[1.25,.9,.75]; bm.data.vertices.foreach_set('co',co.ravel())
    for k_,v_ in dict(river=99.,road=99.,slope=.6,strat=1180.).items(): _set(bm.data,k_,'FLOAT','POINT',np.full(len(co),v_,np.float32))   # without these the rock gets the colour of the river
    Points('rocks',bm,rk)
    t=np.arange(151)/150.; camera(np.c_[-300-20*t,-2560+210*t,1945-25*t],np.c_[-440+30*t,-640+210*t,1240-25*t],27,f0=300)
