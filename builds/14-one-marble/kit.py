"""One marble - shared Blender helpers: scene, materials, baked motion, instances, lights, camera."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix, Vector, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import timeline as T
HOOKS=[]          # functions(frame) that write per-frame arrays before each render
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
RED,YEL,GRN,BLU=srgb('CE0812'),srgb('FFE000'),srgb('00954C'),srgb('0A2FD0')
CREAM,WHITE,GOLD=srgb('F6E2B8'),srgb('F8EFDC'),(0.93,.60,.21,1)
FOUR=[RED,YEL,GRN,BLU]

# ---------------------------------------------------------------- scene
def reset(res=100, samples=64, engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); HOOKS.clear(); _M.clear(); _D.clear()
    s=bpy.context.scene; s.frame_start,s.frame_end=0,T.NF-1; r=s.render; r.fps=30
    r.resolution_x,r.resolution_y,r.resolution_percentage=RES[0],RES[1],res
    r.image_settings.file_format='PNG'; r.image_settings.color_depth='8'; r.image_settings.compression=30
    r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position='START'; r.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look=os.environ.get('LOOK','AgX - Medium High Contrast')
    s.view_settings.exposure=.38
    r.engine=engine
    if engine=='CYCLES':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
        for d in p.devices: d.use=d.type=='OPTIX'
        c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=16
        c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
        c.max_bounces=14; c.diffuse_bounces=3; c.glossy_bounces=5; c.transmission_bounces=12; c.transparent_max_bounces=16; c.volume_bounces=0
        c.caustics_reflective=False; c.caustics_refractive=True; c.blur_glossy=.6; c.sample_clamp_indirect=6; c.use_animated_seed=True
        c.use_auto_tile=False
    else:
        s.display.shading.light='STUDIO'; s.display.shading.color_type='OBJECT'; s.display.shading.show_cavity=True
        s.view_settings.view_transform='Standard'; s.view_settings.look='None'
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
def gold(rough=.16, col=GOLD, name=None):
    return mat(name or f'gold{rough}',lambda nt,N:N('BsdfPrincipled',i_Base_Color=col,i_Metallic=1.,i_Roughness=rough),(.85,.62,.25,1))
def lacquer(c, rough=.28, name=None):
    return mat(name or f'lac{c[0]:.3f}{c[1]:.3f}{c[2]:.3f}{rough}',lambda nt,N:N('BsdfPrincipled',i_Base_Color=c,i_Roughness=rough,i_Coat_Weight=.6,i_Coat_Roughness=.06),c)
def inst_lacquer(rough=.3, coat=.5, emit=0.):
    def b(nt,N):
        a=N('Attribute',attribute_type='INSTANCER',attribute_name='col')
        return N('BsdfPrincipled',i_Base_Color=a.outputs['Color'],i_Roughness=rough,i_Coat_Weight=coat,i_Coat_Roughness=.08,i_Emission_Color=a.outputs['Color'],i_Emission_Strength=emit)
    return mat(f'inst{rough}{coat}{emit}',b)
def glass(c=(1,1,1,1), ior=1.46, rough=0., name=None):
    return mat(name or f'glass{c[0]:.2f}{c[1]:.2f}{c[2]:.2f}{ior}{rough}',lambda nt,N:N('BsdfGlass',i_Color=c,i_IOR=ior,i_Roughness=rough),(c[0],c[1],c[2],.35))
def thin_glass(c, alpha=.72, gloss=.12, name=None):
    """Coloured pane without refraction: tinted transparency + clear reflection + a little body colour."""
    def b(nt,N):
        t=N('BsdfTransparent',i_Color=c); d=N('BsdfTranslucent',i_Color=c); g=N('BsdfGlossy',i_Roughness=.03)
        m=N('MixShader',i_0=1-alpha,i_1=t.outputs[0],i_2=d.outputs[0]); fr=N('LayerWeight',i_Blend=gloss)
        return N('MixShader',i_0=fr.outputs['Fresnel'],i_1=m.outputs[0],i_2=g.outputs[0])
    return mat(name or f'thin{c[0]:.3f}{c[1]:.3f}{c[2]:.3f}{alpha}',b,c)
def emit(c,s,name=None,add=False):
    def b(nt,N):
        e=N('Emission',i_Color=c,i_Strength=s)
        return N('AddShader',i_0=e.outputs[0],i_1=N('BsdfTransparent').outputs[0]) if add else e
    return mat(name or f'emit{c}{s}{add}',b,c)
def paper(c=CREAM, name='paper'):
    def b(nt,N):
        tc=N('TexCoord'); n=N('TexNoise',i_Vector=tc.outputs['Object'],i_Scale=9.,i_Detail=8.,i_Roughness=.7)
        n2=N('TexNoise',i_Vector=tc.outputs['Object'],i_Scale=.12,i_Detail=2.)
        mx=N('Mix',data_type='RGBA'); mx.inputs[0].default_value=.0; nt.links.new(n2.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=[x*.93 for x in c[:3]]+[1]; mx.inputs[7].default_value=c
        bp=N('Bump',i_Strength=.12,i_Distance=.03,i_Height=n.outputs[0])
        return N('BsdfPrincipled',i_Base_Color=mx.outputs[2],i_Roughness=.62,i_Specular_IOR_Level=.25,i_Normal=bp.outputs[0])
    return mat(name,b,c)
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
    cd.clip_start=.01; cd.clip_end=2000; cd.sensor_width=36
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
def world(strength=1., back=.90, horizon=srgb('F3E8D3'), top=(1,.98,.95,1), dark=srgb('6B5234'), low=srgb('E8D9BD')):
    """studio sky: bright top, warm horizon and a dark band, so that glass and gold have something to reflect"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=lambda t,**k:node(nt,t,**k)
    tc=N('TexCoord'); s=N('SeparateXYZ'); nt.links.new(tc.outputs['Generated'],s.inputs[0]); mr=N('MapRange',i_1=-1.,i_2=1.); nt.links.new(s.outputs[2],mr.inputs[0]); r=N('ValToRGB'); nt.links.new(mr.outputs[0],r.inputs[0])
    e=r.color_ramp.elements; e[0].position=0; e[0].color=low; e[1].position=1; e[1].color=top
    for p,c in((.49,low),(.52,horizon),(.60,dark),(.68,dark),(.78,horizon)):
        x=e.new(p); x.color=c
    lp=N('LightPath'); cm=N('Mix',data_type='RGBA'); nt.links.new(lp.outputs['Is Camera Ray'],cm.inputs[0]); nt.links.new(r.outputs[0],cm.inputs[6]); cm.inputs[7].default_value=[x*back for x in srgb('F3DFB6')[:3]]+[1]
    b=N('Background',i_Color=cm.outputs[2],i_Strength=strength); o=N('OutputWorld'); nt.links.new(b.outputs[0],o.inputs[0]); w['bg']=b.name; return w
def bake_world(vals,f0):
    w=bpy.context.scene.world; nt=w.node_tree; bake(nt,f'nodes["{w["bg"]}"].inputs[1].default_value',vals,f0)
def caster(o): o.cycles.is_caustics_caster=True
def receiver(o): o.cycles.is_caustics_receiver=True
def floor(size=600,m=None,z=0,**k):
    o=mesh('floor',[(-size,-size,z),(size,-size,z),(size,size,z),(-size,size,z)],[(0,1,2,3)],None,m or paper(),**k); receiver(o); return o
