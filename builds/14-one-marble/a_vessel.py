"""Asset: glass sphere with an open neck, water with a moving surface, ink particles from cache/ink.npy, drops of the splash."""
from kit import *
def lathe(name,prof,c,m,n=96,ang=180):
    k=len(prof); a=np.linspace(0,T.TAU,n,endpoint=False); v=[(r*math.cos(x),r*math.sin(x),z) for x in a for r,z in prof]
    return mesh(name,v,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)],c,m,ang)
def shell(c=None):
    R,r=T.SPH,T.SPH-.24; t=np.linspace(-math.pi/2+.001,1.08,46); out=np.c_[R*np.cos(t),R*np.sin(t)]; inn=np.c_[r*np.cos(t),r*np.sin(t)][::-1]
    e=out[-1]; lip=np.array([e+np.array([.10,.32]),e+np.array([.24,.62]),e+np.array([.22,.86]),e+np.array([.04,.95]),e+np.array([-.16,.84]),e+np.array([-.2,.55]),e+np.array([-.22,.25])])
    o=lathe('vessel',np.vstack([out,lip,inn]),c,glass((.985,.995,1,1),1.46),112); o.cycles.is_caustics_caster=True
    torus('lipg',e[0]+.10,.10,c,gold(.12),96,10,loc=(0,0,e[1]+.05))
    torus('standr',3.6,.20,c,gold(.14),96,12,loc=(0,0,-6.15)); 
    for i in range(3):
        a=i*T.TAU/3+.5; tube(f'leg{i}',np.array([(3.6*math.cos(a),3.6*math.sin(a),-6.15),(4.6*math.cos(a),4.6*math.sin(a),-6.9),(5.0*math.cos(a),5.0*math.sin(a),-8.0)]),.16,c,gold(.14),10); sphere('ft',.28,c,lacquer(FOUR[i]),24,12,loc=(5*math.cos(a),5*math.sin(a),-7.95))
def wave(r,t):
    d=t-T.SPLASH
    if d<=0: return 0*r
    env=np.clip((d*9-r)/1.2,0,1); return .42*math.exp(-1.15*d)*np.cos(2.6*r-15*d+.6)*env*np.exp(-.10*r)*(1-np.clip((r-5.6)/1.,0,1)*.6)+.9*math.exp(-9*d)*-np.exp(-(r/1.2)**2)
def water(c=None):
    R=T.SPH-.21; n=96; a=np.linspace(0,T.TAU,n,endpoint=False); t=np.linspace(-math.pi/2+.002,math.asin(T.WL/R),28); body=np.c_[R*np.cos(t),R*np.sin(t)]; rt=np.linspace(body[-1,0],.02,44)[1:]; prof=np.vstack([body,np.c_[rt,0*rt+T.WL]]); k=len(prof); nb=len(body)
    rr=np.tile(prof[:,0],n); zz=np.tile(prof[:,1],n); A=np.repeat(a,k); top=np.tile(np.arange(k)>=nb,n); xy=np.c_[rr*np.cos(A),rr*np.sin(A)]
    def fn(f): return np.c_[xy,zz+np.where(top,wave(rr,f/30),0)]
    F=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)]
    Deform('water',fn(750),F,fn,glass((.985,.995,1,1),1.33,name='water'),c)
def ink(c=None,rad=.0125,K=3):
    M=np.load('cache/ink.npy',mmap_mode='r'); col=np.load('cache/ink_col.npy'); n0=M.shape[1]; n=n0*K; col=np.tile(col,K); OF=np.random.RandomState(5).normal(0,.034,(n,3)).astype(np.float32); OF[:n0]=0; me=bpy.data.meshes.new('ink'); me.vertices.add(n); C=np.array(FOUR)[col].astype(np.float32); rs=np.random.RandomState(2); C[:,:3]*=(.75+.5*rs.rand(n))[:,None]; kit_set(me,'col','FLOAT_COLOR','POINT',C); kit_set(me,'rad','FLOAT','POINT',(rad*(.55+.8*rs.rand(n)**2)).astype(np.float32))
    o=put(bpy.data.objects.new('ink',me),c); g,N,i,ou=_tree('ink'); sp=N('GeometryNodeSetPosition'); g.links.new(i.outputs[0],sp.inputs[0]); g.links.new(_mix(g,N,'p'),sp.inputs['Position']); mp=N('GeometryNodeMeshToPoints'); g.links.new(sp.outputs[0],mp.inputs[0]); ra=N('GeometryNodeInputNamedAttribute',data_type='FLOAT'); ra.inputs[0].default_value='rad'; g.links.new(ra.outputs[0],mp.inputs['Radius'])
    m=mat('inkm',lambda nt,NN:NN('BsdfPrincipled',i_Base_Color=NN('Attribute',attribute_type='GEOMETRY',attribute_name='col').outputs['Color'],i_Roughness=.45,i_Emission_Color=NN('Attribute',attribute_type='GEOMETRY',attribute_name='col').outputs['Color'],i_Emission_Strength=.22)); sm=N('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value=m; g.links.new(mp.outputs[0],sm.inputs[0]); g.links.new(sm.outputs[0],ou.inputs[0]); o.modifiers.new('g','NODES').node_group=g
    def hook(f):
        k=int(np.clip(f-750,0,150)); a=M[k].astype(np.float32); b=M[k+1].astype(np.float32); dead=a[:,0]==32767; a/=4000; b/=4000; zm=float(T.s6_z(f/30)); dead|=(a[:,0]**2+a[:,1]**2+(a[:,2]-zm)**2)<1.34**2; a[dead]=b[dead]=(0,0,-200); a=np.tile(a,(K,1))+OF; b=np.tile(b,(K,1))+OF; me.vertices.foreach_set('co',a.ravel()); kit_set(me,'pa','FLOAT_VECTOR','POINT',a); kit_set(me,'pb','FLOAT_VECTOR','POINT',b); me.update()
    hook(760); HOOKS.append(hook)
def drops(c=None):
    rs=np.random.RandomState(7); n=70; a=rs.rand(n)*T.TAU; sp=2.0+3.4*rs.rand(n); vz=8+13*rs.rand(n); hid=coll('drop_src'); hid.hide_render=True; s=sphere('drop',.13,hid,glass((.985,.995,1,1),1.33,name='water'),16,10); r0=1.0; sz=.4+.9*rs.rand(n)
    def fn(f):
        d=f/30-T.SPLASH; z=T.WL+vz*max(d,0)-.5*50*max(d,0)**2; r=r0+sp*max(d,0); on=(d>0)&(z>T.WL-.1); return np.c_[r*np.cos(a),r*np.sin(a),z],None,np.where(on,sz,1e-4)
    Points('drops',s,fn,None,c)
from kit import _tree,_mix,_set as kit_set
def build(): shell(); water(); ink(); drops()
