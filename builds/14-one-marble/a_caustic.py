"""Asset: caustic of the hero marble. Cycles cannot make a shadow caustic through a glass sphere with objects inside
(tested: it appears only when the inside is hidden). So the light is traced here: 6 million rays through a sphere with
IOR 1.47, coloured by the bead net, collected on the paper, and shown as a light map that follows the marble."""
from kit import *
N=320; X0,X1,Y0,Y1=-1.2,3.4,-1.9,1.9
def _refr(d,n,e):
    c=-(d*n).sum(1); k=1-e*e*(1-c*c); return np.where((k>0)[:,None],e*d+(e*c-np.sqrt(np.maximum(k,0)))[:,None]*n,np.nan)
def lightmap(el,ior=1.47,M=6000000):
    p=os.path.join(HERE,'cache','caustic.npy')
    if os.path.exists(p): return np.load(p)
    rs=np.random.RandomState(1); d0=np.array([math.cos(el),0,-math.sin(el)]); a=np.array([0,1.,0]); b=np.cross(d0,a); r=np.sqrt(rs.rand(M))*.995; t=rs.rand(M)*T.TAU; u=r*np.cos(t); v=r*np.sin(t)
    o=u[:,None]*a+v[:,None]*b-np.sqrt(1-r*r)[:,None]*d0; d=d0+rs.normal(0,.014,(M,3)); d/=np.linalg.norm(d,axis=1)[:,None]
    d1=_refr(d,o,1/ior); s=-2*(o*d1).sum(1); q=o+s[:,None]*d1; m=o+.5*s[:,None]*d1; d2=_refr(d1,-q,ior)
    c=np.ones((M,3)); R=np.array(Quaternion(T.Q0).to_matrix()); l=m@R; rr=np.hypot(l[:,0],l[:,1]); k=(l[:,0]>0).astype(int)+2*(l[:,1]>0); h=(rr<.62)&(rs.rand(M)<.9); F=np.array(FOUR)[:,:3]*.92+.08; c[h]=F[k[h]]
    z=-(q[:,2]+1)/d2[:,2]; ok=np.isfinite(z)&(d2[:,2]<-.02); P=q+z[:,None]*d2; ix=((P[:,0]-X0)/(X1-X0)*N); iy=((P[:,1]-Y0)/(Y1-Y0)*N); ok&=(ix>=0)&(ix<N)&(iy>=0)&(iy<N); idx=(iy[ok].astype(int)*N+ix[ok].astype(int))
    I=np.stack([np.bincount(idx,c[ok,j],N*N) for j in range(3)],1).reshape(N,N,3); cell=(X1-X0)*(Y1-Y0)/N/N; I*=math.pi/M/cell          # 1 = direct light without the marble
    for ax in(0,1): I=(np.roll(I,1,ax)+2*I+np.roll(I,-1,ax))/4
    np.save(p,I); return I
def decal(P,light,f0,strength):
    light=np.array(light); v=P[0]-light; I=np.minimum(lightmap(math.atan2(-v[2],math.hypot(v[0],v[1]))),4.5)
    im=bpy.data.images.new('caustic',N,N,float_buffer=True); im.pixels.foreach_set(np.concatenate([I,np.ones((N,N,1))],2).astype(np.float32).ravel()); im.pack()
    def b(nt,NN):
        t=NN('TexImage',extension='CLIP',interpolation='Cubic'); t.image=im; return NN('AddShader',i_0=NN('Emission',i_Color=t.outputs[0],i_Strength=strength).outputs[0],i_1=NN('BsdfTransparent').outputs[0])
    o=mesh('caustic',[(X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0)],[(0,1,2,3)],None,mat('caustic',b)); uv=o.data.uv_layers.new(); uv.data.foreach_set('uv',[0,0,1,0,1,1,0,1])
    w=P-light; an=np.unwrap(np.arctan2(w[:,1],w[:,0])); L=P.copy(); L[:,2]=.006; bake_xf(o,L,None,f0); bake(o,'rotation_euler',np.c_[0*an,0*an,an],f0); o.visible_diffuse=False; o.visible_shadow=False
def build():
    P=np.zeros((2,3)); P[:,2]=1; decal(P,(-13,14,24),0,.5)
