"""Trees, made of leaf cards. build(kind) -> hidden source objects. kinds: autumn, summer, fir, snowfir. Origin = foot of the trunk, unit = metres."""
from kit import *
def leafmat(name,c2=None,trans=.35,snow=0.):
    """colour from the instance attribute 'col'; leaf attribute 'v' (0..1) varies it"""
    def b(nt,N):
        a=N('Attribute',attribute_type='INSTANCER',attribute_name='col').outputs['Color']; v=attr(nt,'v'); h=attr(nt,'hh')
        c=mixc(nt,1.,a,ramp(nt,v,(0,.45),(1,1.35)),'MULTIPLY'); c=mixc(nt,1.,c,ramp(nt,h,(0,.45),(.7,1.)),'MULTIPLY')
        if snow:
            up=V_(nt,'DOT_PRODUCT',N('NewGeometry').outputs['True Normal'],(0,0,1),out=1); up=M_(nt,'ABSOLUTE',up); c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,M_(nt,'ADD',up,M_(nt,'MULTIPLY',v,.35)),(.55,0),(.8,1)),snow),c,(.86,.9,.96))
        d=N('BsdfDiffuse',i_Color=c); t=N('BsdfTranslucent',i_Color=mixc(nt,1.,c,(1.5,1.3,.6),'MULTIPLY')); return N('MixShader',i_0=trans,i_1=d.outputs[0],i_2=t.outputs[0])
    return mat(name,b,(.3,.3,.1,1))
def cards(P,Nn,S,rs):
    """one bent quad at each P, facing Nn, size S"""
    n=len(P); Nn=Nn/np.linalg.norm(Nn,axis=1,keepdims=True); r=rs.randn(n,3); U=np.cross(Nn,r); U/=np.linalg.norm(U,axis=1,keepdims=True); W=np.cross(Nn,U); S=S[:,None]
    a=.6+.5*rs.rand(n,4,1); q=[P-U*S*a[:,0]-W*S*.35*a[:,1],P+U*S*.3-W*S*a[:,1],P+U*S*a[:,2]+W*S*.35,P-U*S*.2+W*S*a[:,3]]; q[1]=q[1]-Nn*S*.35; q[3]=q[3]-Nn*S*.35
    return np.stack(q,1).reshape(-1,3),np.arange(4*n).reshape(-1,4)
def trunk(h,r):
    a=np.arange(5)*T.TAU/5; z=np.linspace(-1.5,h,4); V=np.concatenate([np.c_[np.cos(a)*r*(1-.8*max(q,0)/h),np.sin(a)*r*(1-.8*max(q,0)/h),np.full(5,q)] for q in z]); return V,np.array([(i*5+j,i*5+(j+1)%5,i*5+5+(j+1)%5,i*5+5+j) for i in range(3) for j in range(5)])
def broad(rs,n=1000,h=15):
    nb=rs.randint(7,11); C=np.c_[rs.randn(nb,2)*h*.16,h*(.42+.42*rs.rand(nb))]; R=h*(.15+.09*rs.rand(nb)); k=rs.randint(0,nb,n); d=rs.randn(n,3); d/=np.linalg.norm(d,axis=1,keepdims=True); d[:,2]=np.where(d[:,2]<-.35,-d[:,2],d[:,2])
    P=C[k]+d*(R[k]*(.75+.35*rs.rand(n)))[:,None]*np.array([1,1,.85]); return P,d+rs.randn(n,3)*.45,h*(.035+.028*rs.rand(n)),h,.02*h
def conif(rs,n=900,h=19):
    u=rs.rand(n)**.62; z=h*(.99-.88*u); t=rs.rand(n)*T.TAU; lay=.72+.28*np.abs(np.sin(z*1.7)); r=h*.19*u**.9*lay*(.55+.45*rs.rand(n)**.4); P=np.c_[np.cos(t)*r,np.sin(t)*r,z-r*.28]; N=np.c_[np.cos(t)*.55,np.sin(t)*.55,np.full(n,.9)]+rs.randn(n,3)*.25; return P,N,h*(.02+.032*u),h,.012*h
def tree(name,kind,seed,m,mt,n=1,sp=9.,q=1.):
    rs=np.random.RandomState(seed); VV,FF,A,B,mi=[],[],[],[],[]; o=0
    for i in range(n):
        off=np.r_[(rs.rand(2)-.5)*sp*np.sqrt(n)*1.15,0] if n>1 else np.zeros(3); sc=.75+.5*rs.rand() if n>1 else 1.
        P,N,S,h,r=(conif if kind=='c' else broad)(rs,int((900 if kind=='c' else 1000)*q)); V,F=cards(P,N,S*(1/np.sqrt(q)),rs); tv,tf=trunk(h*(.9 if kind=='c' else .55),r); tb=rs.rand()*.35
        for v,f,mm in((V,F,0),(tv,tf,1)): VV.append(v*sc+off); FF.append(f+o); o+=len(v); mi.append(np.full(len(f),mm)); B.append(np.clip(v[:,2]/h,0,1)); A.append(np.repeat(rs.rand(len(v)//4)*.75+tb,4) if mm==0 else np.zeros(len(v)))
    x=npmesh(name,np.concatenate(VV),np.concatenate(FF),m,coll('src_'+name,False),{'v':np.concatenate(A),'hh':np.concatenate(B)},False); x.data.materials.append(mt); x.data.polygons.foreach_set('material_index',np.concatenate(mi).astype(np.int32)); return x
def build(kind,n=1,k=4,q=1.,seed=0):
    bark=simple('bark',(.06,.045,.035),.9); m=leafmat('leaf_'+kind,snow={'snowfir':.95}.get(kind,0),trans=.15 if 'fir' in kind else .38)
    return [tree(f'{kind}{n}_{i}','c' if 'fir' in kind else 'b',seed+i*7+n*100+len(kind),m,bark,n,8. if 'fir' in kind else 11.,q) for i in range(k)]
