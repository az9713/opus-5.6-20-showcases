"""Giant objects - shared Blender helpers: scene, haze, materials, meshes, baked motion, instances, sky, camera, volumes. 1 unit = 1 metre."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix, Vector, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import timeline as T
HOOKS=[]          # functions(frame) that write per-frame arrays before each render
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
# ---------------------------------------------------------------- scene
def reset(res=100, samples=48, engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); HOOKS.clear(); _M.clear(); _D.clear(); _I.clear()
    s=bpy.context.scene; s.frame_start,s.frame_end=0,T.NF-1; r=s.render; r.fps=30
    r.resolution_x,r.resolution_y,r.resolution_percentage=RES[0],RES[1],res
    r.image_settings.file_format='PNG'; r.image_settings.color_depth='8'; r.image_settings.compression=30
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position='START'; r.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=0
    r.engine=engine
    if engine=='CYCLES':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
        for d in p.devices: d.use=d.type=='OPTIX'
        c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=12
        c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
        c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=2; c.transparent_max_bounces=24; c.volume_bounces=1
        c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.5; c.sample_clamp_indirect=6; c.use_animated_seed=True; c.use_auto_tile=False; c.use_light_tree=False
    else:
        s.display.shading.light='STUDIO'; s.display.shading.color_type='OBJECT'; s.display.shading.show_cavity=True; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    return s
RES=(1280,720)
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
HZ=dict(beta=0.,H=1500.,col=(.6,.7,.85),sun=(0,0,1),glow=(1,.9,.7),k=0.,p=6.)
def mat(name, build, diff=(.8,.8,.8,1), haze=True, disp=None):
    if name in _M: return _M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); m.diffuse_color=diff
    N=lambda t,**k:node(nt,t,**k); out=N('OutputMaterial'); sh=build(nt,N); so=sh if isinstance(sh,bpy.types.NodeSocket) else sh.outputs[0]
    if haze and HZ['beta']>0:
        g=nt.nodes.new('ShaderNodeGroup'); g.node_tree=haze_group(); nt.links.new(so,g.inputs[0]); so=g.outputs[0]
    nt.links.new(so,out.inputs[0]); m.cycles.emission_sampling='NONE'; _M[name]=m; return m      # the haze is an emission: it must not count as a light
def M_(nt,op,a,b=None,c=None,clamp=False):
    """math shortcut; a, b, c = socket or number"""
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    return n.outputs[0]
def V_(nt,op,a,b=None,s=None,out=0):
    n=nt.nodes.new('ShaderNodeVectorMath'); n.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    if s is not None:
        if isinstance(s,bpy.types.NodeSocket): nt.links.new(s,n.inputs['Scale'])
        else: n.inputs['Scale'].default_value=s
    return n.outputs[out]
def mixc(nt,f,a,b,mode='MIX'):
    n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode; n.clamp_factor=True
    for i,v in((0,f),(6,a),(7,b)):
        if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,n.inputs[i])
        else: n.inputs[i].default_value=v if i==0 else(tuple(v)+(1,))[:4]
    return n.outputs[2]
def ramp(nt,f,*st):
    n=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(f,n.inputs[0]); e=n.color_ramp.elements
    for i,(p,c) in enumerate(st):
        x=e[i] if i<2 else e.new(p); x.position=p; x.color=(tuple(c)+(1,))[:4] if hasattr(c,'__len__') else(c,c,c,1)
    return n.outputs[0]
def attr(nt,name,kind='GEOMETRY',out='Fac'):
    n=nt.nodes.new('ShaderNodeAttribute'); n.attribute_name=name; n.attribute_type=kind; return n.outputs[out]
def noise(nt,vec,scale,detail=4,rough=.55,typ=None,out=0,dist=0.):
    n=nt.nodes.new('ShaderNodeTexNoise'); nt.links.new(vec,n.inputs['Vector']); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist
    if typ:n.noise_type=typ
    return n.outputs[out]
def pos(nt): return nt.nodes.new('ShaderNodeNewGeometry').outputs['Position']
def bump(nt,h,strength,dist,normal=None):
    n=nt.nodes.new('ShaderNodeBump'); nt.links.new(h,n.inputs['Height']); n.inputs['Strength'].default_value=strength; n.inputs['Distance'].default_value=dist
    if normal: nt.links.new(normal,n.inputs['Normal'])
    return n.outputs[0]
_I={}
def image(path,cs='sRGB'):
    if path not in _I:
        i=bpy.data.images.load(os.path.join(HERE,path)); i.colorspace_settings.name=cs; _I[path]=i
    return _I[path]
def tex(nt,vec,path,scale,cs='sRGB',proj='FLAT',ext='REPEAT'):
    """scale = metres per tile"""
    n=nt.nodes.new('ShaderNodeTexImage'); n.image=image(path,cs); n.projection=proj; n.extension=ext
    if proj=='BOX': n.projection_blend=.3
    nt.links.new(V_(nt,'SCALE',vec,s=1/scale),n.inputs[0]); return n.outputs[0]
def glowf(nt,d):
    """forward-scatter factor for a view direction d (from the camera)"""
    return M_(nt,'MULTIPLY',M_(nt,'POWER',M_(nt,'MAXIMUM',V_(nt,'DOT_PRODUCT',d,HZ['sun'],out=1),0.),HZ['p']),HZ['k'],clamp=True)
def haze_group():
    """aerial perspective without a volume: exponential height fog along the ray, brighter toward the sun"""
    if 'haze' in _D: return _D['haze']
    g=bpy.data.node_groups.new('haze','ShaderNodeTree'); g.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    i,o=g.nodes.new('NodeGroupInput'),g.nodes.new('NodeGroupOutput'); geo=g.nodes.new('ShaderNodeNewGeometry'); lp=g.nodes.new('ShaderNodeLightPath'); L=lp.outputs['Ray Length']; H=HZ['H']
    z1=V_(g,'DOT_PRODUCT',geo.outputs['Position'],(0,0,1),out=1); up=V_(g,'DOT_PRODUCT',geo.outputs['Incoming'],(0,0,1),out=1); z0=M_(g,'ADD',z1,M_(g,'MULTIPLY',up,L))
    # mean density along the ray = exp(-z1/H) * (1-exp(-x))/x, x=(z0-z1)/H
    x=M_(g,'DIVIDE',M_(g,'SUBTRACT',z0,z1),H); x=M_(g,'ADD',x,1e-4); mean=M_(g,'MULTIPLY',M_(g,'EXPONENT',M_(g,'DIVIDE',z1,-H)),M_(g,'DIVIDE',M_(g,'SUBTRACT',1.,M_(g,'EXPONENT',M_(g,'MULTIPLY',x,-1.))),x))
    tau=M_(g,'MULTIPLY',M_(g,'MULTIPLY',L,HZ['beta']),mean); f=M_(g,'SUBTRACT',1.,M_(g,'EXPONENT',M_(g,'MULTIPLY',tau,-1.)),clamp=True)
    col=mixc(g,glowf(g,V_(g,'SCALE',geo.outputs['Incoming'],s=-1.)),HZ['col'],HZ['glow'])
    e=g.nodes.new('ShaderNodeEmission'); g.links.new(col,e.inputs[0]); m=g.nodes.new('ShaderNodeMixShader'); g.links.new(f,m.inputs[0]); g.links.new(i.outputs[0],m.inputs[1]); g.links.new(e.outputs[0],m.inputs[2]); g.links.new(m.outputs[0],o.inputs[0])
    _D['haze']=g; return g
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
def simple(name,c,rough=.5,metal=0.,**k):
    return mat(name,lambda nt,N:N('BsdfPrincipled',i_Base_Color=(tuple(c)+(1,))[:4],i_Roughness=rough,i_Metallic=metal,**k),(tuple(c)+(1,))[:4])
def emit(name,c,s): return mat(name,lambda nt,N:N('Emission',i_Color=(tuple(c)+(1,))[:4],i_Strength=s),(tuple(c)+(1,))[:4],haze=False)
def worn(name,c,rough=.22,metal=1.,scale=1.,scratch=.5,dirt=.3,aniso=0.,bmp=.4,dirtc=(.05,.045,.04)):
    """product metal or plastic: fine scratches, smudges in the roughness, dirt in patches. scale = object size in metres"""
    def b(nt,N):
        p=N('TexCoord').outputs['Object']; q=V_(nt,'SCALE',p,s=1/scale); sm=noise(nt,q,3.,6,.65); fine=noise(nt,V_(nt,'MULTIPLY',q,(160,9,14)),1.,3,.6); fin2=noise(nt,V_(nt,'MULTIPLY',q,(11,150,17)),1.,3,.6)
        sc=ramp(nt,M_(nt,'MAXIMUM',fine,fin2),(.62,0),(.74,1)); sc=M_(nt,'MULTIPLY',sc,ramp(nt,noise(nt,q,1.7,3),(.42,0),(.62,1)))
        r=M_(nt,'ADD',M_(nt,'ADD',rough*.6,M_(nt,'MULTIPLY',sm,rough*.9)),M_(nt,'MULTIPLY',sc,.18*scratch),clamp=True)
        d=M_(nt,'MULTIPLY',ramp(nt,noise(nt,q,4.5,8,.7),(.5,0),(.75,1)),dirt)
        h=M_(nt,'ADD',M_(nt,'MULTIPLY',sc,-.5*scratch),M_(nt,'MULTIPLY',noise(nt,q,40.,4),.25))
        return N('BsdfPrincipled',i_Base_Color=mixc(nt,d,c,dirtc),i_Metallic=M_(nt,'SUBTRACT',metal,M_(nt,'MULTIPLY',d,metal)),i_Roughness=M_(nt,'ADD',r,M_(nt,'MULTIPLY',d,.3),clamp=True),i_Anisotropic=aniso,i_Normal=bump(nt,h,bmp,scale*.002))
    return mat(name,b,(tuple(c)+(1,))[:4])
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
    """blur = aperture radius in units"""
    n=len(P); cd=bpy.data.cameras.new(name); o=put(bpy.data.objects.new(name,cd)); bpy.context.scene.camera=o
    cd.clip_start=1.; cd.clip_end=400000; cd.sensor_width=36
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
def sundir(az,el): a,e=math.radians(az),math.radians(el); return (math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))   # az: 0 = +Y (north), 90 = +X
def sunlamp(az,el,power,col=(1,.93,.82),ang=.6):
    l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.color=col; l.angle=math.radians(ang); o=put(bpy.data.objects.new('sun',l)); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(sundir(az,el)).to_track_quat('Z','Y'); return o
def world(strength=1., light=None, back=None, rot=0., grad=None, bstr=None, hz=True, extra=None):
    """light = small HDR (equirect, whole sphere); back = sharp crop dict(path,az0,az1,el0,el1) for camera rays, both turned by rot degrees; grad = colour function instead of images"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=lambda t,**k:node(nt,t,**k)
    d=N('TexCoord').outputs['Generated']; s=N('SeparateXYZ',i_0=d); az=M_(nt,'ARCTAN2',s.outputs[0],s.outputs[1]); el=M_(nt,'ARCSINE',s.outputs[2])
    if grad: col=grad(nt,d,az,el)
    else:
        a2=M_(nt,'FRACT',M_(nt,'ADD',M_(nt,'DIVIDE',az,T.TAU),.5-rot/360)); v=M_(nt,'ADD',M_(nt,'DIVIDE',el,math.pi),.5); c=N('CombineXYZ',i_0=a2,i_1=v)
        n=N('TexImage',i_0=c.outputs[0]); n.image=image(light,'Linear Rec.709'); n.extension='EXTEND'; col=n.outputs[0]
        if callable(back): col=mixc(nt,N('LightPath').outputs['Is Camera Ray'],col,back(nt,d,az,el)); back=None
        if back:
            u=M_(nt,'DIVIDE',M_(nt,'SUBTRACT',M_(nt,'MULTIPLY',a2,360.),back['az0']),back['az1']-back['az0']); vv=M_(nt,'DIVIDE',M_(nt,'SUBTRACT',M_(nt,'MULTIPLY',el,180/math.pi),back['el0']),back['el1']-back['el0'])
            n2=N('TexImage',i_0=N('CombineXYZ',i_0=u,i_1=vv).outputs[0]); n2.image=image(back['path'],'Linear Rec.709'); n2.extension='EXTEND'; col=mixc(nt,N('LightPath').outputs['Is Camera Ray'],col,n2.outputs[0])
    st=strength
    if bstr is not None: st=M_(nt,'ADD',strength,M_(nt,'MULTIPLY',N('LightPath').outputs['Is Camera Ray'],bstr-strength))
    if hz and HZ['beta']>0:
        col=V_(nt,'SCALE',col,s=st); up=M_(nt,'MAXIMUM',s.outputs[2],.0015); tau=M_(nt,'MINIMUM',M_(nt,'DIVIDE',HZ['beta']*HZ['H'],up),HZ['beta']*90000); f=M_(nt,'SUBTRACT',1.,M_(nt,'EXPONENT',M_(nt,'MULTIPLY',tau,-1.)),clamp=True)
        col=mixc(nt,f,col,mixc(nt,glowf(nt,d),HZ['col'],HZ['glow'])); st=1.
    b=N('Background',i_Color=col,i_Strength=st); o=N('OutputWorld',i_0=b.outputs[0]); w['bg']=b.name; w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024; return w
# ---------------------------------------------------------------- big numpy meshes and volumes
def npmesh(name,V,F,m=None,c=None,attrs={},smooth=True,uv=None,**k):
    """V (n,3), F (m,3 or 4) as arrays. Fast path for millions of faces."""
    V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); q=F.shape[1]
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,q,dtype=np.int32))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    for n,a in attrs.items(): _set(me,n,'FLOAT' if np.ndim(a)==1 else('FLOAT_COLOR' if a.shape[1]==4 else 'FLOAT_VECTOR'),'POINT',a)
    me.update(calc_edges=True); return put(bpy.data.objects.new(name,me),c,m,**k)
def setv(o,V,attrs={}):
    o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel())
    for n,a in attrs.items(): _set(o.data,n,'FLOAT' if np.ndim(a)==1 else('FLOAT_COLOR' if a.shape[1]==4 else 'FLOAT_VECTOR'),'POINT',a)
    o.data.update()
def gridfaces(nu,nv):
    i=np.arange(nu*nv).reshape(nu,nv); return np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
def scatter(name,objs,P,rot,scale,idx,c=None,col=None,normal=None):
    """static instances. objs = list of objects; idx = which one for each point; rot = angle around Z or (n,3) Euler"""
    P=np.asarray(P); out=[]
    for j,ob in enumerate(objs):
        k=np.where(idx==j)[0]
        if not len(k): continue
        me=bpy.data.meshes.new(f'{name}{j}'); me.vertices.add(len(k)); me.vertices.foreach_set('co',P[k].astype(np.float32).ravel())
        r=np.asarray(rot)[k]; r=np.c_[np.zeros((len(k),2)),r] if r.ndim==1 else r; sc=np.asarray(scale)[k]; sc=np.repeat(sc[:,None],3,1) if sc.ndim==1 else sc
        _set(me,'r','FLOAT_VECTOR','POINT',r); _set(me,'s','FLOAT_VECTOR','POINT',sc)
        if col is not None:_set(me,'col','FLOAT_COLOR','POINT',col[k])
        g,N,i,o=_tree(f'{name}{j}'); oi=N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=ob; oi.inputs['As Instance'].default_value=True; iop=N('GeometryNodeInstanceOnPoints')
        na=lambda n:(lambda q:(q.inputs[0].__setattr__('default_value',n),q.outputs[0])[1])(N('GeometryNodeInputNamedAttribute',data_type='FLOAT_VECTOR'))
        er=N('FunctionNodeEulerToRotation'); g.links.new(na('r'),er.inputs[0]); g.links.new(i.outputs[0],iop.inputs['Points']); g.links.new(oi.outputs['Geometry'],iop.inputs['Instance']); g.links.new(er.outputs[0],iop.inputs['Rotation']); g.links.new(na('s'),iop.inputs['Scale']); g.links.new(iop.outputs[0],o.inputs[0])
        x=put(bpy.data.objects.new(f'{name}{j}',me),c); x.modifiers.new('g','NODES').node_group=g; out.append(x)
    return out
class Volume:
    """density grid of each frame: fn(frame)->(array float32 [x,y,z], origin xyz, voxel size) or None. Written as VDB, one file for each frame."""
    def __init__(s,name,fn,m,keep=False):
        s.name,s.fn,s.m=name,fn,m; s.o=None; s.old=[]; HOOKS.append(s.hook)
    def hook(s,f):
        import openvdb
        if s.o:
            d=s.o.data; bpy.data.objects.remove(s.o); bpy.data.volumes.remove(d); s.o=None
        # Blender keeps grids in memory by file name: each frame needs its own name
        while len(s.old)>1: 
            q=s.old.pop(0)
            if os.path.exists(q): os.remove(q)
        r=s.fn(f)
        if r is None: return
        A,org,vx=r; p=os.path.join(HERE,'cache','vdb',f'{s.name}_{os.getpid()}_{f}.vdb'); os.makedirs(os.path.dirname(p),exist_ok=True)
        g=openvdb.FloatGrid(); g.copyFromArray(np.asarray(A,np.float32),tolerance=1e-3); g.name='density'; t=openvdb.createLinearTransform(1.); t.postScale((vx,)*3 if np.ndim(vx)==0 else tuple(vx)); t.postTranslate(tuple(float(x) for x in org)); g.transform=t
        openvdb.write(p,grids=[g]); s.old.append(p); v=bpy.data.volumes.new(s.name); v.filepath=p; v.materials.append(s.m); s.o=bpy.data.objects.new(s.name,v); bpy.context.scene.collection.objects.link(s.o)
def smoke(name,dens,col=(.9,.9,.9),aniso=.3,detail=None,emit=0.,ecol=(1,1,1),contrast=(.35,.7)):
    """volume material; detail = noise size in metres that breaks the grid up"""
    def b(nt,N):
        d=attr(nt,'density')
        if detail:
            n=noise(nt,pos(nt),1/detail,5,.62); d=M_(nt,'MULTIPLY',d,M_(nt,'MULTIPLY',ramp(nt,n,(contrast[0],0),(contrast[1],1)),1.6))
        v=N('VolumePrincipled',i_Color=(tuple(col)+(1,))[:4],i_Anisotropy=aniso,i_Density=M_(nt,'MULTIPLY',d,dens)); v.inputs['Density Attribute'].default_value=''
        if emit: nt.links.new(M_(nt,'MULTIPLY',d,emit*dens),v.inputs['Emission Strength']); v.inputs['Emission Color'].default_value=(tuple(ecol)+(1,))[:4]
        return v
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=lambda t,**k:node(nt,t,**k); o=N('OutputMaterial'); nt.links.new(b(nt,N).outputs[0],o.inputs['Volume']); return m
def volfile(name,m):
    """volume from cache/vol/<name>_<frame>.npz (puff.py)"""
    def fn(f):
        p=os.path.join(HERE,'cache','vol',f'{name}_{f:04d}.npz')
        if not os.path.exists(p): print('LOG no volume',p); return None
        d=np.load(p); return d['D'].astype(np.float32)*(float(d['mx'])/255),d['org'],(d['vx'] if d['vx'].ndim else float(d['vx']))
    return Volume(name,fn,m)
def superell(a,b,n=4.,N=96):
    t=np.linspace(0,T.TAU,N,endpoint=False); c,s=np.cos(t),np.sin(t); return np.c_[a*np.sign(c)*np.abs(c)**(2/n),b*np.sign(s)*np.abs(s)**(2/n)]
def loft(name,R,c=None,m=None,cap=True,sm=35,mi=None,**k):
    """skin over closed rings: R (nr, n, 3)"""
    R=np.asarray(R,float); nr,n=R.shape[:2]; V=R.reshape(-1,3); F=[(i*n+j,i*n+(j+1)%n,i*n+n+(j+1)%n,i*n+n+j) for i in range(nr-1) for j in range(n)]; I=[(mi[i] if mi else 0) for i in range(nr-1) for j in range(n)]
    if cap: F+=[tuple(range(n))[::-1],tuple((nr-1)*n+j for j in range(n))]; I+=[mi[0] if mi else 0,mi[-1] if mi else 0]
    o=mesh(name,V,F,c,m,sm,**k); o.data.polygons.foreach_set('material_index',np.array(I,np.int32)); return o
def lathe(name,prof,c=None,m=None,n=64,sm=35,mi=None,**k):
    """prof = (radius, z) list, turned around Z"""
    a=np.linspace(0,T.TAU,n,endpoint=False); return loft(name,[np.c_[r*np.cos(a),r*np.sin(a),np.full(n,z)] for r,z in prof],c,m,True,sm,mi,**k)
def align(o,p,d,up='Z'):
    """put the object at p with its Z axis along d"""
    o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector(d).to_track_quat(up,'Y'); return o
def screw(name,r,c,m,p,d,slot=True):
    """round-head screw with a slot"""
    o=lathe(name,[(r,0),(r,.25*r),(r*.92,.42*r),(r*.7,.55*r),(r*.35,.62*r),(.01*r,.64*r)],c,m,32); align(o,p,d)
    if slot:
        s=box(name+'s',(r*1.7,r*.26,r*.3),c,simple('slotdark',(.01,.01,.01),.6),0,(0,0,.56*r)); align(s,p,d)
    return o
