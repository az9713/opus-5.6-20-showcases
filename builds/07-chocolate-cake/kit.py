"""Chocolate cake - shared Blender helpers: scene, materials, baked motion, instances, lights, camera."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix, Vector, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import timeline as T
HOOKS=[]          # functions(frame) that write per-frame arrays before each render
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
# ---------------------------------------------------------------- scene
def reset(res=100, samples=64, engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); HOOKS.clear(); _M.clear(); _D.clear()
    s=bpy.context.scene; s.frame_start,s.frame_end=0,T.NF-1; r=s.render; r.fps=30
    r.resolution_x,r.resolution_y,r.resolution_percentage=RES[0],RES[1],res
    r.image_settings.file_format='PNG'; r.image_settings.color_depth='8'; r.image_settings.compression=30
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position='START'; r.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=1.2
    r.engine=engine
    if engine=='CYCLES':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
        for d in p.devices: d.use=d.type=='OPTIX'
        c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=16
        c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
        c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=4; c.transparent_max_bounces=8; c.volume_bounces=0
        c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.8; c.sample_clamp_indirect=4; c.use_animated_seed=True
        c.use_auto_tile=False
    else:
        s.display.shading.light='STUDIO'; s.display.shading.color_type='OBJECT'; s.display.shading.show_cavity=True
        s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    return s
RES=(1280,720); SENSOR=24.9      # Super 35 film width in mm; 1 unit = 1 cm
def coll(name, link=True):
    c=bpy.data.collections.new(name)
    if link: bpy.context.scene.collection.children.link(c)
    return c
def put(o, c=None, mat=None, loc=None, rot=None, scale=None):
    (c or bpy.context.scene.collection).objects.link(o)
    if mat is not None:
        for m in(mat if isinstance(mat,(list,tuple)) else[mat]): o.data.materials.append(m)
        o.color=(mat[-1] if isinstance(mat,(list,tuple)) else mat).diffuse_color
    if loc is not None:o.location=loc
    if rot is not None:o.rotation_euler=rot
    if scale is not None:o.scale=scale if hasattr(scale,'__len__') else(scale,)*3
    return o
def inst(c, name, parent=None, loc=(0,0,0), rot=(0,0,0), scale=1, into=None):
    e=bpy.data.objects.new(name,None); e.instance_type='COLLECTION'; e.instance_collection=c
    (into or bpy.context.scene.collection).objects.link(e); e.location=loc; e.rotation_euler=rot; e.scale=(scale,)*3 if not hasattr(scale,'__len__') else scale
    if parent:e.parent=parent
    return e

# ---------------------------------------------------------------- materials
_M={}
def mat(name, build, diff=(.8,.8,.8,1)):
    if name in _M: return _M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); m.diffuse_color=diff
    out=nt.nodes.new('ShaderNodeOutputMaterial'); sh=build(nt,lambda t,**k:node(nt,t,**k)); nt.links.new(sh.outputs[0],out.inputs[0]); _M[name]=m; return m
def node(nt,t,**k):
    n=nt.nodes.new(t if t.startswith(('Geometry','Function','Node')) else 'ShaderNode'+t)
    for a,v in k.items():
        if a.startswith('i_'):
            key=a[2:].replace('_',' '); 
            sock=n.inputs[int(key)] if key.isdigit() else n.inputs[key]
            if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,sock)
            else: sock.default_value=v
        else: setattr(n,a,v)
    return n
def glass(c=(1,1,1,1), ior=1.46, rough=0., name=None):
    return mat(name or f'glass{c[0]:.2f}{c[1]:.2f}{c[2]:.2f}{ior}{rough}',lambda nt,N:N('BsdfGlass',i_Color=c,i_IOR=ior,i_Roughness=rough),(c[0],c[1],c[2],.35))
def emit(c,s,name=None,add=False):
    def b(nt,N):
        e=N('Emission',i_Color=c,i_Strength=s)
        return N('AddShader',i_0=e.outputs[0],i_1=N('BsdfTransparent').outputs[0]) if add else e
    return mat(name or f'emit{c}{s}{add}',b,c)
def smooth(o,ang=40):
    o.data.shade_smooth()
    if ang<180:
        m=o.modifiers.new('n','NODES'); m.node_group=_smooth_group(ang)
    return o
_D={}
def _smooth_group(ang):
    k=f'smooth{ang}'
    if k in _D: return _D[k]
    g=bpy.data.node_groups.new(k,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    i,o=g.nodes.new('NodeGroupInput'),g.nodes.new('NodeGroupOutput'); e=g.nodes.new('GeometryNodeInputMeshEdgeAngle'); c=g.nodes.new('FunctionNodeCompare'); c.operation='LESS_THAN'
    c.inputs[1].default_value=math.radians(ang); s=g.nodes.new('GeometryNodeSetShadeSmooth'); s.domain='EDGE'
    g.links.new(e.outputs[0],c.inputs[0]); g.links.new(i.outputs[0],s.inputs[0]); g.links.new(c.outputs[0],s.inputs['Shade Smooth']); g.links.new(s.outputs[0],o.inputs[0]); _D[k]=g; return g

# ---------------------------------------------------------------- geometry
def mesh(name,v,f,c=None,m=None,sm=None,**k):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],[tuple(int(j) for j in x) for x in f]); me.update()
    o=put(bpy.data.objects.new(name,me),c,m,**k)
    if sm: smooth(o,sm)
    return o
def bm_obj(name,fn,c=None,m=None,sm=None,bevel=0,seg=2,**k):
    import bmesh
    bm=bmesh.new(); fn(bmesh,bm); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=put(bpy.data.objects.new(name,me),c,m,**k)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'
    if sm: smooth(o,sm)
    return o
def sphere(name,r=1,c=None,m=None,u=64,v=32,**k):
    return bm_obj(name,lambda b,bm:b.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=r),c,m,180,**k)
def cyl(name,r,h,c=None,m=None,n=48,r2=None,bevel=0,**k):
    return bm_obj(name,lambda b,bm:b.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h),c,m,35,bevel,**k)
def torus(name,R,r,c=None,m=None,n=96,k=14,**kw):
    a=np.linspace(0,T.TAU,n,endpoint=False); b=np.linspace(0,T.TAU,k,endpoint=False); A,B=np.meshgrid(a,b,indexing='ij')
    v=np.stack([(R+r*np.cos(B))*np.cos(A),(R+r*np.cos(B))*np.sin(A),r*np.sin(B)],-1).reshape(-1,3)
    f=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]
    return mesh(name,v,f,c,m,180,**kw)
def tube(name,P,r,c=None,m=None,k=10,cyclic=False,**kw):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=max(1,k//4); cu.use_fill_caps=True
    for Q in(P if isinstance(P,list) else[P]):
        s=cu.splines.new('POLY'); s.points.add(len(Q)-1); s.points.foreach_set('co',np.c_[Q,np.ones(len(Q))].ravel()); s.use_cyclic_u=cyclic; s.use_smooth=True
    return put(bpy.data.objects.new(name,cu),c,m,**kw)
def box(name,s,c=None,m=None,bevel=.03,off=(0,0,0),**k):
    def f(b,bm):
        b.ops.create_cube(bm,size=1); b.ops.scale(bm,vec=s,verts=bm.verts); b.ops.translate(bm,vec=off,verts=bm.verts)
    return bm_obj(name,f,c,m,35,bevel,**k)

# ---------------------------------------------------------------- baked motion (real keyframes)
def bake(o,path,arr,f0=0):
    arr=np.asarray(arr,float); arr=arr[:,None] if arr.ndim==1 else arr
    ad=o.animation_data or o.animation_data_create()
    if not ad.action:
        act=bpy.data.actions.new(o.name); sl=act.slots.new(id_type=o.id_type,name=o.name[:60]); ad.action=act; ad.action_slot=sl
        act.layers.new('L').strips.new(type='KEYFRAME')
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot,ensure=True)
    vec=not path.endswith(']') and hasattr(o.path_resolve(path),'__len__')
    for i in range(arr.shape[1]):
        fc=bag.fcurves.new(path,index=i) if (vec or arr.shape[1]>1) else bag.fcurves.new(path)
        n=len(arr); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.c_[np.arange(n)+f0,arr[:,i]].ravel())
        fc.keyframe_points.foreach_set('interpolation',np.ones(n,dtype=np.int32)); fc.update()
def bake_xf(o,P,Q=None,f0=0):
    bake(o,'location',P,f0)
    if Q is not None: o.rotation_mode='QUATERNION'; bake(o,'rotation_quaternion',Q,f0)
def frames(s): a,b=T.SHOTS[s]; return np.arange(a,b+2)
def camera(P,Tg,lens,focus=None,blur=.0,f0=0,roll=None,name='cam',up=None):
    """blur = aperture radius in cm; 100 mm at f/2.8 = 1.786"""
    n=len(P); cd=bpy.data.cameras.new(name); o=put(bpy.data.objects.new(name,cd)); bpy.context.scene.camera=o
    cd.clip_start=.5; cd.clip_end=2000; cd.sensor_width=SENSOR
    Q=[]
    for i in range(n):
        d=Vector(Tg[i])-Vector(P[i])
        if up is None: q=d.to_track_quat('-Z','Y')
        else:                                              # fixed up vector, for a view along the world Z axis
            z=-d.normalized(); x=Vector(up).cross(z).normalized(); q=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
        if roll is not None: q=q@Quaternion((0,0,1),roll[i])
        if Q and q.dot(Q[-1])<0:q.negate()
        Q.append(q)
    bake_xf(o,P,np.array([list(q) for q in Q]),f0)
    lens=np.broadcast_to(np.asarray(lens,float),(n,)); bake(cd,'lens',lens,f0)
    if focus is not None:
        cd.dof.use_dof=True; fd=np.linalg.norm(np.asarray(focus)-P,axis=1) if np.ndim(focus)>1 else np.asarray(focus); bl=np.broadcast_to(np.asarray(blur,float),(n,))
        bake(cd,'dof.focus_distance',fd,f0); bake(cd,'dof.aperture_fstop',lens*1e-3/(2*np.maximum(bl,1e-5)),f0); cd.dof.aperture_blades=0
    return o

# ---------------------------------------------------------------- arrays -> instances, with true motion blur:
# the points hold the state of frame f (a) and of frame f+1 (b); the node tree mixes them by the sub-frame.
def _set(me,name,typ,dom,arr):
    a=me.attributes.get(name) or me.attributes.new(name,typ,dom)
    a.data.foreach_set({'FLOAT_VECTOR':'vector','FLOAT_COLOR':'color','FLOAT':'value'}[typ],np.asarray(arr,np.float32).ravel())
def _tree(name):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    N=lambda t,**k:node(g,t,**k); return g,N,N('NodeGroupInput'),N('NodeGroupOutput')
def _mix(g,N,name):
    a=N('GeometryNodeInputNamedAttribute',data_type='FLOAT_VECTOR'); a.inputs[0].default_value=name+'a'
    b=N('GeometryNodeInputNamedAttribute',data_type='FLOAT_VECTOR'); b.inputs[0].default_value=name+'b'
    t=N('GeometryNodeInputSceneTime'); fr=g.nodes.new('ShaderNodeMath'); fr.operation='FRACT'; g.links.new(t.outputs['Frame'],fr.inputs[0])
    m=g.nodes.new('ShaderNodeMix'); m.data_type='VECTOR'; g.links.new(fr.outputs[0],m.inputs[0]); g.links.new(a.outputs[0],m.inputs[4]); g.links.new(b.outputs[0],m.inputs[5]); return m.outputs[1]
class Points:
    """n instances of `obj` (or of a collection list by index). fn(frame)->(pos,euler or None,scale or None)"""
    def __init__(s,name,obj,fn,col=None,c=None,static=False):
        p,e,sc=fn(0); n=len(p); me=bpy.data.meshes.new(name); me.vertices.add(n); s.me,s.fn,s.n=me,fn,n
        s.o=put(bpy.data.objects.new(name,me),c)
        if col is not None:_set(me,'col','FLOAT_COLOR','POINT',col)
        g,N,i,o=_tree(name); sp=N('GeometryNodeSetPosition'); g.links.new(i.outputs[0],sp.inputs[0]); g.links.new(_mix(g,N,'p'),sp.inputs['Position'])
        oi=N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=obj; oi.inputs['As Instance'].default_value=True
        iop=N('GeometryNodeInstanceOnPoints'); g.links.new(sp.outputs[0],iop.inputs['Points']); g.links.new(oi.outputs['Geometry'],iop.inputs['Instance'])
        er=N('FunctionNodeEulerToRotation'); g.links.new(_mix(g,N,'r'),er.inputs[0]); g.links.new(er.outputs[0],iop.inputs['Rotation']); g.links.new(_mix(g,N,'s'),iop.inputs['Scale'])
        g.links.new(iop.outputs[0],o.inputs[0]); s.o.modifiers.new('g','NODES').node_group=g
        s.last=None; s.hook(0); 
        if not static: HOOKS.append(s.hook)
    def hook(s,f):
        for k,ff in(('a',f),('b',f+1)):
            p,e,sc=s.fn(ff); e=np.zeros((s.n,3)) if e is None else e; sc=np.ones((s.n,3)) if sc is None else(np.repeat(np.asarray(sc)[:,None],3,1) if np.ndim(sc)==1 else sc)
            if k=='a': e0=e
            else: e=e0+np.mod(np.asarray(e)-e0+math.pi,T.TAU)-math.pi
            if k=='a': s.me.vertices.foreach_set('co',np.asarray(p,np.float32).ravel())
            for nm,v in zip('prs',(p,e,sc)): _set(s.me,nm+k,'FLOAT_VECTOR','POINT',v)
        s.me.update()
class Deform:
    """mesh whose vertices follow fn(frame)->positions; optional radius: the edges become tubes"""
    def __init__(s,name,verts,faces,fn,m,c=None,tube_r=None,edges=()):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[tuple(e) for e in edges],[tuple(f) for f in faces]); s.me,s.fn=me,fn; s.o=put(bpy.data.objects.new(name,me),c,m)
        g,N,i,o=_tree(name); sp=N('GeometryNodeSetPosition'); g.links.new(i.outputs[0],sp.inputs[0]); g.links.new(_mix(g,N,'p'),sp.inputs['Position']); last=sp.outputs[0]
        if tube_r:
            mc=N('GeometryNodeMeshToCurve'); cc=N('GeometryNodeCurvePrimitiveCircle'); cc.inputs['Resolution'].default_value=5; cc.inputs['Radius'].default_value=tube_r; cm=N('GeometryNodeCurveToMesh')
            g.links.new(last,mc.inputs[0]); g.links.new(mc.outputs[0],cm.inputs[0]); g.links.new(cc.outputs[0],cm.inputs[1]); last=cm.outputs[0]
        ss=N('GeometryNodeSetShadeSmooth'); g.links.new(last,ss.inputs[0]); sm=N('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value=m; g.links.new(ss.outputs[0],sm.inputs[0]); g.links.new(sm.outputs[0],o.inputs[0])
        s.o.modifiers.new('g','NODES').node_group=g; s.hook(0); HOOKS.append(s.hook)
    def hook(s,f):
        a,b=s.fn(f),s.fn(f+1); s.me.vertices.foreach_set('co',np.asarray(a,np.float32).ravel()); _set(s.me,'pa','FLOAT_VECTOR','POINT',a); _set(s.me,'pb','FLOAT_VECTOR','POINT',b); s.me.update()

# ---------------------------------------------------------------- light
def area(name,loc,to,size,power,col=(1,.95,.88),caustic=False,cam=False,shape='RECTANGLE'):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.shape=shape; l.size=size[0]; l.size_y=size[1] if len(size)>1 else size[0]
    o=put(bpy.data.objects.new(name,l),loc=loc); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.visible_camera=cam
    if caustic: l.cycles.is_caustics_light=True
    return o
def spot(name,loc,to,power,radius=.3,angle=40,col=(1,.93,.84),caustic=True,blend=.6):
    l=bpy.data.lights.new(name,'SPOT'); l.energy=power; l.color=col; l.shadow_soft_size=radius; l.spot_size=math.radians(angle); l.spot_blend=blend
    o=put(bpy.data.objects.new(name,l),loc=loc); o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y')
    l.cycles.is_caustics_light=caustic; return o

# ---------------------------------------------------------------- noise (Perlin 1985/2002, numpy)
_P={}
def _perm(seed):
    if seed not in _P:
        r=np.random.RandomState(seed); p=r.permutation(256); g=r.normal(size=(256,3)); g/=np.linalg.norm(g,axis=1)[:,None]; _P[seed]=(np.r_[p,p,p].astype(np.int32),g.astype(np.float32))
    return _P[seed]
def perlin(p,seed=0):
    """p (...,3) -> about -0.7..0.7"""
    p=np.asarray(p,np.float32); P,G=_perm(seed); i=np.floor(p).astype(np.int32); f=p-i; i&=255; u=f*f*f*(f*(f*6-15)+10); out=0
    for a in(0,1):
        wa=u[...,0] if a else 1-u[...,0]; A=P[i[...,0]+a]
        for b in(0,1):
            wb=u[...,1] if b else 1-u[...,1]; B=P[A+i[...,1]+b]
            for c in(0,1):
                g=G[P[B+i[...,2]+c]]; wc=u[...,2] if c else 1-u[...,2]
                out=out+wa*wb*wc*(g[...,0]*(f[...,0]-a)+g[...,1]*(f[...,1]-b)+g[...,2]*(f[...,2]-c))
    return out
def fbm(p,oct=4,seed=0,gain=.5,lac=2.03,ridge=False):
    p=np.asarray(p,np.float32); s=0; a=1.; n=0
    for o in range(oct):
        v=perlin(p,seed+o); s=s+a*((.35-np.abs(v))*2 if ridge else v); n+=a; p=p*lac; a*=gain
    return s/n
def cells(p,seed=0):
    """Worley F1 distance (Worley 1996); p (n,3)"""
    p=np.asarray(p,np.float32); P,G=_perm(seed); i=np.floor(p).astype(np.int32); f=p-i; best=np.full(p.shape[:-1],9.,np.float32)
    for a in(-1,0,1):
        for b in(-1,0,1):
            for c in(-1,0,1):
                h=P[P[P[(i[...,0]+a)&255]+((i[...,1]+b)&255)]+((i[...,2]+c)&255)]; q=G[h]*.45+.5+np.array([a,b,c],np.float32)-f; best=np.minimum(best,(q*q).sum(-1))
    return np.sqrt(best)
def smax(a,b,k):
    """smooth maximum (polynomial, I. Quilez)"""
    h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
def smin(a,b,k): return -smax(-a,-b,k)
def ss(x,a=0.,b=1.):
    x=np.clip((np.asarray(x)-a)/(b-a),0,1); return x*x*(3-2*x)
def grid_faces(n,m,wrap=False):
    """quads of an n (columns) x m (rows) vertex grid, index = i*m+j; normal = d/di x d/dj"""
    I=np.arange(n if wrap else n-1); J=np.arange(m-1); I,J=np.meshgrid(I,J,indexing='ij'); I2=(I+1)%n
    return np.stack([I*m+J,I2*m+J,I2*m+J+1,I*m+J+1],-1).reshape(-1,4)
def fast_mesh(name,V,F,c=None,m=None,sm=True,cols=None):
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); k=F.shape[1]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.update(calc_edges=True)
    if sm: me.shade_smooth()
    for n,v in(cols or {}).items(): _set(me,n,'FLOAT' if np.ndim(v)==1 else 'FLOAT_COLOR','POINT',v)
    return put(bpy.data.objects.new(name,me),c,m)
class Surf:
    """fixed-topology surface with vertex motion blur: fn(frame)->(positions, {attribute: values})"""
    def __init__(s,name,F,fn,m,c=None,static=False):
        s.fn=fn; a,at=fn(FR0[0]); s.o=fast_mesh(name,a,F,c,m,True,at)
        if static: return
        s.memo=(None,); s.me=s.o.data; s.last=(FR0[0],a,at); b,_=fn(FR0[0]+1); _set(s.me,'pa','FLOAT_VECTOR','POINT',a); _set(s.me,'pb','FLOAT_VECTOR','POINT',b)
        g,N,i,o=_tree(name); sp=N('GeometryNodeSetPosition'); g.links.new(i.outputs[0],sp.inputs[0]); g.links.new(_mix(g,N,'p'),sp.inputs['Position']); g.links.new(sp.outputs[0],o.inputs[0])
        s.o.modifiers.new('g','NODES').node_group=g; HOOKS.append(s.hook)
    def hook(s,f):
        a,at=s.memo[1] if s.memo[0]==f else s.fn(f); nx=s.fn(f+1); s.memo=(f+1,nx); b=nx[0]; s.me.vertices.foreach_set('co',np.asarray(a,np.float32).ravel()); _set(s.me,'pa','FLOAT_VECTOR','POINT',a); _set(s.me,'pb','FLOAT_VECTOR','POINT',b)
        for n,v in at.items(): _set(s.me,n,'FLOAT' if np.ndim(v)==1 else 'FLOAT_COLOR','POINT',v)
        s.me.update()
FR0=[0]           # first frame that is evaluated when a shot is built
def attr(N,name,out='Color'): return N('Attribute',attribute_type='GEOMETRY',attribute_name=name).outputs[out]
def math_(N,op,a,b=0.,clamp=False): return N('Math',operation=op,i_0=a,i_1=b,use_clamp=clamp).outputs[0]
def mixc(N,f,a,b,mode='MIX'):
    m=N('Mix',data_type='RGBA',blend_type=mode); nt=m.id_data
    for k,v in((0,f),(6,a),(7,b)):
        if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,m.inputs[k])
        else: m.inputs[k].default_value=v if k==0 or len(v)==4 else tuple(v)+(1,)
    return m.outputs[2]
def ramp(N,f,*st):
    r=N('ValToRGB',i_0=f); e=r.color_ramp.elements; e[0].position,e[0].color=st[0][0],st[0][1]; e[1].position,e[1].color=st[-1][0],st[-1][1]
    for p,c in st[1:-1]: x=e.new(p); x.color=c
    return r.outputs[0]
def G3(v): return (v,v,v,1)
def sdf_mesh(name,fn,lo,hi,vox,c=None,m=None,smooth_it=0,cols=None):
    """mesh of a signed distance function (negative inside) with OpenVDB (inside Blender)"""
    import openvdb
    ax=[np.arange(l,h,vox,dtype=np.float32) for l,h in zip(lo,hi)]; X=np.stack(np.meshgrid(*ax,indexing='ij'),-1); D=np.concatenate([fn(x.reshape(-1,3)).reshape(x.shape[:-1]) for x in np.array_split(X,max(1,X.shape[0]//24))],0).astype(np.float32)
    g=openvdb.FloatGrid(background=float(vox*4)); g.copyFromArray(np.clip(D,-vox*4,vox*4)); p,t,q=g.convertToPolygons(isovalue=0.,adaptivity=0.); V=p*vox+np.array(lo)
    F=q[:,::-1]; o=fast_mesh(name,V,F,c,m,True,cols(V) if cols else None)
    if smooth_it: sm=o.modifiers.new('s','SMOOTH'); sm.factor=.5; sm.iterations=smooth_it
    return o
