"""Shared Blender helpers: scene, materials with distance haze, baked motion, instances, hair, lights, camera. Based on kit.py of build 14."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix, Vector, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import timeline as T
from timeline import sm,keys,wob
HOOKS=[]; _M={}; _D={}; RES=(1280,720); C=os.path.join(HERE,'cache'); DL=os.path.join(HERE,'dl')
def srgb(h): c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def npz(n):
    k='npz'+n
    if k not in _D: _D[k]=np.load(f'{C}/{n}.npz')
    return _D[k]
# ---------------------------------------------------------------- scene
def reset(res=100,samples=48,engine='CYCLES'):
    bpy.ops.wm.read_factory_settings(use_empty=True); HOOKS.clear(); _M.clear(); [_D.pop(k) for k in list(_D) if not k.startswith('npz')]
    s=bpy.context.scene; s.frame_start,s.frame_end=0,T.NF-1; r=s.render; r.fps=30; r.resolution_x,r.resolution_y,r.resolution_percentage=RES[0],RES[1],res
    r.image_settings.file_format='PNG'; r.image_settings.color_depth='8'; r.image_settings.compression=30; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position='START'; r.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; r.engine=engine
    if engine=='CYCLES':
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
        for d in p.devices: d.use=d.type=='OPTIX'
        c=s.cycles; c.device='GPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.adaptive_min_samples=12
        c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_use_gpu=True; c.denoising_prefilter='FAST'; c.denoising_quality='BALANCED'
        c.max_bounces=6; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=5; c.transparent_max_bounces=8; c.volume_bounces=0
        c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=1.; c.sample_clamp_indirect=5; c.sample_clamp_direct=30; c.use_animated_seed=True; c.use_auto_tile=False
        s.cycles_curves.shape='RIBBONS'; s.cycles_curves.subdivisions=2
    else:
        s.display.shading.light='STUDIO'; s.display.shading.color_type='OBJECT'; s.display.shading.show_cavity=True; s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    return s
def coll(name,link=True):
    c=bpy.data.collections.new(name)
    if link: bpy.context.scene.collection.children.link(c)
    return c
def put(o,c=None,m=None,loc=None,rot=None,scale=None,parent=None):
    (c or bpy.context.scene.collection).objects.link(o)
    if m is not None and not o.data.materials: o.data.materials.append(m)
    if m is not None: o.color=m.diffuse_color
    if loc is not None:o.location=loc
    if rot is not None:o.rotation_euler=rot
    if scale is not None:o.scale=scale if hasattr(scale,'__len__') else(scale,)*3
    if parent is not None:o.parent=parent
    return o
# ---------------------------------------------------------------- materials
def node(nt,t,**k):
    n=nt.nodes.new(t if t.startswith(('Geometry','Function','Node')) else 'ShaderNode'+t)
    for a,v in k.items():
        if a.startswith('i_'):
            key=a[2:].replace('_',' '); sock=n.inputs[int(key)] if key.isdigit() else n.inputs[key]
            if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,sock)
            else: sock.default_value=v
        else: setattr(n,a,v)
    return n
def M_(N,op,a,b=0.,c=0.): n=N('Math',operation=op,i_0=a,i_1=b,i_2=c); return n.outputs[0]
def haze(col=(.9,.8,.6),sun=(1.6,1.2,.7),sdir=(0,1,.3),k=.004,g=10.,world=.3,top=1.):
    """distance haze for camera rays: colour = col + sun*cos(angle to the sun)^g. No volume, so no noise. Call before the materials."""
    g_=bpy.data.node_groups.new('haze','ShaderNodeTree'); g_.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); g_.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
    N=lambda t,**k:node(g_,t,**k); i,o=N('NodeGroupInput'),N('NodeGroupOutput'); v=N('Value'); v.name='k'; v.outputs[0].default_value=k; cd=N('CameraData'); lp=N('LightPath')
    f=M_(N,'MULTIPLY',cd.outputs['View Distance'],v.outputs[0]); f=M_(N,'SUBTRACT',1.,M_(N,'EXPONENT',M_(N,'MULTIPLY',f,-1.))); f=M_(N,'MULTIPLY',M_(N,'MULTIPLY',f,top),lp.outputs['Is Camera Ray'])
    e=N('Emission',i_Color=_hz(g_,N,col,sun,sdir,g)); m=N('MixShader',i_0=f,i_1=i.outputs[0],i_2=e.outputs[0]); g_.links.new(m.outputs[0],o.inputs[0]); _D['haze']=g_; _D['hz']=(col,sun,sdir,g,world); return g_
def _hz(nt,N,col,sun,sdir,g):
    geo=N('NewGeometry'); d=N('VectorMath',operation='DOT_PRODUCT'); nt.links.new(geo.outputs['Incoming'],d.inputs[0]); s=Vector(sdir).normalized(); d.inputs[1].default_value=-s
    p=M_(N,'POWER',M_(N,'MAXIMUM',d.outputs['Value'],0.),g); a=N('Mix',data_type='RGBA',blend_type='ADD',clamp_factor=False); nt.links.new(p,a.inputs[0]); a.inputs[6].default_value=(*col,1); a.inputs[7].default_value=(*sun,1); return a.outputs[2]
def mat(name,build,diff=(.8,.8,.8,1),disp=None,hazed=True):
    if name in _M: return _M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); m.diffuse_color=(*diff[:3],1); out=nt.nodes.new('ShaderNodeOutputMaterial'); sh=build(nt,lambda t,**k:node(nt,t,**k)); m.cycles.emission_sampling='NONE'
    if hazed and 'haze' in _D:
        g=nt.nodes.new('ShaderNodeGroup'); g.node_tree=_D['haze']; nt.links.new(sh.outputs[0],g.inputs[0]); sh=g
    nt.links.new(sh.outputs[0],out.inputs[0]); _M[name]=m; return m
def ramp(N,fac,*ps):
    r=N('ValToRGB',i_0=fac); e=r.color_ramp.elements
    while len(e)<len(ps): e.new(.5)
    for q,(p,c) in zip(e,ps): q.position=p; q.color=(*c[:3],1)
    return r.outputs[0]
def mixc(nt,N,f,a,b,mode='MIX'):
    m=N('Mix',data_type='RGBA',blend_type=mode,clamp_factor=False)
    for s,v in((m.inputs[0],f),(m.inputs[6],a),(m.inputs[7],b)):
        if isinstance(v,bpy.types.NodeSocket): nt.links.new(v,s)
        else: s.default_value=v if not hasattr(v,'__len__') else (*v[:3],1)
    return m.outputs[2]
def tex(nt,N,path,vec=None,scale=1.,box=False,data=False,blend=.3):
    im=bpy.data.images.load(f'{DL}/{path}',check_existing=True); im.colorspace_settings.name='Non-Color' if data else 'sRGB'; n=N('TexImage'); n.image=im
    if box: n.projection='BOX'; n.projection_blend=blend
    if vec is not None: mp=N('VectorMath',operation='SCALE'); nt.links.new(vec,mp.inputs[0]); mp.inputs['Scale'].default_value=scale; nt.links.new(mp.outputs[0],n.inputs[0])
    return n.outputs[0]
# ---------------------------------------------------------------- geometry
def mesh(name,v,f,c=None,m=None,col=None,uv=None,smooth=True,**k):
    me=bpy.data.meshes.get(name)
    if me is None or me.name!=name:
        v=np.asarray(v,np.float32); f=np.asarray(f,np.int32); me=bpy.data.meshes.new(name); n=f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,n,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
        if col is not None: me.color_attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',np.c_[np.asarray(col,np.float32),np.ones(len(v),np.float32)].ravel())
        if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv',np.asarray(uv,np.float32)[f.ravel()].ravel())
        me.validate()
    return put(bpy.data.objects.new(name,me),c,m,**k)
def hair(name,P,r0,m=None,r1=.25,c=None,**k):
    """P = (N curves, K points, 3); radius r0 at the root, r0*r1 at the tip"""
    h=bpy.data.hair_curves.get(name)
    if h is None:
        N,K=P.shape[:2]; h=bpy.data.hair_curves.new(name); h.add_curves([K]*N); h.position_data.foreach_set('vector',np.asarray(P,np.float32).ravel()); a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT')
        r=np.broadcast_to(np.asarray(r0,np.float32).reshape(-1,1),(N,K))*np.linspace(1,r1,K)[None]; a.data.foreach_set('value',np.asarray(r,np.float32).ravel()); h.set_types(type='CATMULL_ROM')
    return put(bpy.data.objects.new(name,h),c,m,**k)
def sheet(name,X,Y,Z,c=None,m=None,uvs=.01,**k):
    n,q=X.shape; I=np.arange(n*q).reshape(n,q); f=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return mesh(name,np.stack([X,Y,Z],-1).reshape(-1,3),f,c,m,uv=np.stack([X,Y],-1).reshape(-1,2)*uvs,**k)
def tubemesh(P,R,k=16,sq=1.):
    """tube along the points P (n,3) with radii R -> vertices, quads, uv (u around, v along)"""
    P=np.asarray(P,float); n=len(P); R=np.broadcast_to(np.asarray(R,float),(n,)); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; u=np.cross(t[0],(0,.3,1) if abs(t[0][2])<.9 else(1,0,0)); u/=np.linalg.norm(u); U=[]
    for q in t: u=u-q*(u@q); u/=np.linalg.norm(u); U.append(u)
    U=np.array(U); W=np.cross(t,U); a=np.linspace(0,T.TAU,k,endpoint=False); v=P[:,None]+R[:,None,None]*(np.cos(a)[None,:,None]*U[:,None]+sq*np.sin(a)[None,:,None]*W[:,None]); I=np.arange(n*k).reshape(n,k); A,B=I[:-1],I[1:]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return v.reshape(-1,3),np.stack([A,np.roll(A,-1,1),np.roll(B,-1,1),B],-1).reshape(-1,4),np.stack([np.tile(np.abs(np.linspace(-1,1,k,endpoint=False)),n),np.repeat(s,k)],1)
def join(parts):
    """list of (v,f,uv or col) -> one"""
    o=0; V,F,U=[],[],[]
    for v,f,u in parts: V.append(v); F.append(f+o); U.append(u); o+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(U)
# ---------------------------------------------------------------- baked motion
def bake(o,path,arr,f0=0):
    arr=np.asarray(arr,float); arr=arr[:,None] if arr.ndim==1 else arr; ad=o.animation_data or o.animation_data_create()
    if not ad.action:
        act=bpy.data.actions.new(o.name); sl=act.slots.new(id_type=o.id_type,name=o.name[:60]); ad.action=act; ad.action_slot=sl; act.layers.new('L').strips.new(type='KEYFRAME')
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot,ensure=True); vec=not path.endswith(']') and hasattr(o.path_resolve(path),'__len__')
    for i in range(arr.shape[1]):
        fc=bag.fcurves.new(path,index=i) if vec or arr.shape[1]>1 else bag.fcurves.new(path); n=len(arr); fc.keyframe_points.add(n); fc.keyframe_points.foreach_set('co',np.c_[np.arange(n)+f0,arr[:,i]].ravel()); fc.keyframe_points.foreach_set('interpolation',np.ones(n,dtype=np.int32)); fc.update()
def bake_xf(o,P=None,Q=None,f0=0):
    if P is not None: bake(o,'location',P,f0)
    if Q is not None:
        Q=np.array(Q,float); s=np.sign((Q[1:]*Q[:-1]).sum(1)); s[s==0]=1; Q[1:]*=np.cumprod(s)[:,None]; o.rotation_mode='QUATERNION'; bake(o,'rotation_quaternion',Q,f0)
def nz(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def frame(x,up):
    """rotation matrices (n,3,3) with column 0 = x, column 2 near up"""
    x=nz(x); y=nz(np.cross(np.broadcast_to(up,x.shape),x)); return np.stack([x,y,np.cross(x,y)],-1)
def m2q(R):
    R=np.asarray(R); return np.array([list(Matrix(r.tolist()).to_quaternion()) for r in R])
def rot(ax,a):
    a=np.atleast_1d(np.asarray(a,float)); c,s=np.cos(a),np.sin(a); o,z=np.ones_like(a),np.zeros_like(a)
    return np.stack({'x':[o,z,z,z,c,-s,z,s,c],'y':[c,z,s,z,o,z,-s,z,c],'z':[c,-s,z,s,c,z,z,z,o]}[ax],-1).reshape(-1,3,3)
def frames(s): a,b=T.SHOTS[s]; return np.arange(a,b+2)
def camera(P,Tg,lens,focus=None,blur=0.,f0=0,roll=None,name='cam'):
    """focus = point(s) or distance(s); blur = aperture radius in mm"""
    P=np.asarray(P,float); n=len(P); cd=bpy.data.cameras.new(name); o=put(bpy.data.objects.new(name,cd)); bpy.context.scene.camera=o; cd.clip_start=.01; cd.clip_end=20000; cd.sensor_width=36; Tg=np.broadcast_to(np.asarray(Tg,float),(n,3)); Q=[]
    for i in range(n):
        q=(Vector(Tg[i])-Vector(P[i])).to_track_quat('-Z','Y'); q=q@Quaternion((0,0,1),float(roll[i])) if roll is not None else q; Q.append(list(q))
    bake_xf(o,P,Q,f0); lens=np.broadcast_to(np.asarray(lens,float),(n,)); bake(cd,'lens',lens,f0)
    if focus is not None:
        cd.dof.use_dof=True; focus=np.asarray(focus,float); 
        if focus.shape[-1:]==(3,): d=nz(Tg-P); fd=((np.broadcast_to(focus,(n,3))-P)*d).sum(1)
        else: fd=np.broadcast_to(focus,(n,))
        bake(cd,'dof.focus_distance',fd,f0); bake(cd,'dof.aperture_fstop',lens*1e-3/(2*np.maximum(np.broadcast_to(np.asarray(blur,float),(n,)),1e-5)),f0); cd.dof.aperture_blades=0
    return o
# ---------------------------------------------------------------- instances. Moving points hold frame f (a) and f+1 (b): true motion blur
def _set(me,name,typ,arr):
    a=me.attributes.get(name) or me.attributes.new(name,typ,'POINT'); a.data.foreach_set({'FLOAT_VECTOR':'vector','FLOAT_COLOR':'color','FLOAT':'value','INT':'value'}[typ],np.asarray(arr,np.int32 if typ=='INT' else np.float32).ravel())
def _tree(name):
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=lambda t,**k:node(g,t,**k); return g,N,N('NodeGroupInput'),N('NodeGroupOutput')
def _att(g,N,name,typ='FLOAT_VECTOR'): a=N('GeometryNodeInputNamedAttribute',data_type=typ); a.inputs[0].default_value=name; return a.outputs[0]
def _mix(g,N,name):
    t=N('GeometryNodeInputSceneTime'); fr=N('Math',operation='FRACT'); g.links.new(t.outputs['Frame'],fr.inputs[0]); m=N('Mix',data_type='VECTOR'); g.links.new(fr.outputs[0],m.inputs[0]); g.links.new(_att(g,N,name+'a'),m.inputs[4]); g.links.new(_att(g,N,name+'b'),m.inputs[5]); return m.outputs[1]
class Points:
    """instances of an object or (with idx) of the objects of a collection. src: arrays (pos,euler,scale) = static, or fn(frame)->arrays"""
    def __init__(s,name,obj,src,idx=None,col=None,c=None):
        st=not callable(src); s.fn=(lambda f:src) if st else src; p,e,sc=s.fn(0); s.n=n=len(p); s.me=me=bpy.data.meshes.new(name); me.vertices.add(n); s.o=put(bpy.data.objects.new(name,me),c)
        if col is not None:_set(me,'icol','FLOAT_COLOR',np.c_[col,np.ones(n)])
        if idx is not None:_set(me,'idx','INT',idx)
        g,N,i,o=_tree(name); iop=N('GeometryNodeInstanceOnPoints'); pts=i.outputs[0]
        if not st: sp=N('GeometryNodeSetPosition'); g.links.new(pts,sp.inputs[0]); g.links.new(_mix(g,N,'p'),sp.inputs['Position']); pts=sp.outputs[0]
        g.links.new(pts,iop.inputs['Points']); er=N('FunctionNodeEulerToRotation'); g.links.new(_att(g,N,'ra') if st else _mix(g,N,'r'),er.inputs[0]); g.links.new(er.outputs[0],iop.inputs['Rotation']); g.links.new(_att(g,N,'sa') if st else _mix(g,N,'s'),iop.inputs['Scale'])
        if isinstance(obj,bpy.types.Collection): oi=N('GeometryNodeCollectionInfo'); oi.inputs['Collection'].default_value=obj; oi.inputs['Separate Children'].default_value=True; oi.inputs['Reset Children'].default_value=True
        else: oi=N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value=obj; oi.inputs['As Instance'].default_value=True
        g.links.new(oi.outputs['Instances' if 'Instances' in oi.outputs else 'Geometry'],iop.inputs['Instance'])
        if idx is not None: iop.inputs['Pick Instance'].default_value=True; g.links.new(_att(g,N,'idx','INT'),iop.inputs['Instance Index'])
        g.links.new(iop.outputs[0],o.inputs[0]); s.o.modifiers.new('g','NODES').node_group=g; s.st=st; s.hook(0)
        if not st: HOOKS.append(s.hook)
    def hook(s,f):
        for k,ff in(('a',f),('b',f+1)):
            p,e,sc=s.fn(ff); e=np.zeros((s.n,3)) if e is None else np.asarray(e,float); sc=np.ones(s.n) if sc is None else np.asarray(sc,float); sc=np.repeat(sc[:,None],3,1) if sc.ndim==1 else sc
            if k=='a': e0=e; s.me.vertices.foreach_set('co',np.asarray(p,np.float32).ravel())
            else: e=e0+np.mod(e-e0+math.pi,T.TAU)-math.pi
            for nm,v in zip('prs',(p,e,sc)): _set(s.me,nm+k,'FLOAT_VECTOR',v)
            if s.st: break
        s.me.update()
class Deform:
    """mesh whose vertices follow fn(frame) -> positions"""
    def __init__(s,name,verts,faces,fn,m,c=None,uv=None):
        s.o=mesh(name,verts,faces,c,m,uv=uv); s.me=s.o.data; s.fn=fn; g,N,i,o=_tree(name); sp=N('GeometryNodeSetPosition'); g.links.new(i.outputs[0],sp.inputs[0]); g.links.new(_mix(g,N,'p'),sp.inputs['Position']); g.links.new(sp.outputs[0],o.inputs[0]); s.o.modifiers.new('g','NODES').node_group=g; s.hook(0); HOOKS.append(s.hook)
    def hook(s,f):
        a,b=s.fn(f),s.fn(f+1); s.me.vertices.foreach_set('co',np.asarray(a,np.float32).ravel()); _set(s.me,'pa','FLOAT_VECTOR',a); _set(s.me,'pb','FLOAT_VECTOR',b); s.me.update()
# ---------------------------------------------------------------- light
def aim(o,frm,to): o.location=frm; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(frm)).to_track_quat('-Z','Y'); return o
def area(name,loc,to,size,power,col=(1,.95,.88),cam=False):
    l=bpy.data.lights.new(name,'AREA'); l.energy=power; l.color=col; l.shape='RECTANGLE'; l.size,l.size_y=size if hasattr(size,'__len__') else(size,size); o=aim(put(bpy.data.objects.new(name,l)),loc,to); o.visible_camera=cam; return o
def point(name,loc,power,r=.3,col=(1,.9,.8)): l=bpy.data.lights.new(name,'POINT'); l.energy=power; l.color=col; l.shadow_soft_size=r; o=put(bpy.data.objects.new(name,l),loc=loc); o.visible_camera=False; return o
def sun(sdir,power,col=(1,.86,.66),ang=1.5): l=bpy.data.lights.new('sun','SUN'); l.energy=power; l.color=col; l.angle=math.radians(ang); return aim(put(bpy.data.objects.new('sun',l)),Vector(sdir)*100,(0,0,0))
def world(col=(.02,.02,.02),hdri=None,strength=1.,rotz=0.,clampv=12.,sat=1.,tint=(1,1,1),back=1.):
    """plain colour or HDRI, clamped (the sun is a lamp), with the haze in front for camera rays; back = strength for camera rays"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=lambda t,**k:node(nt,t,**k); lp=N('LightPath')
    if hdri:
        tc=N('TexCoord'); mp=N('Mapping'); mp.inputs['Rotation'].default_value=(0,0,rotz); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); e=N('TexEnvironment'); e.image=bpy.data.images.load(f'{DL}/{hdri}/{hdri}_2k.hdr',check_existing=True); nt.links.new(mp.outputs[0],e.inputs[0])
        mn=N('VectorMath',operation='MINIMUM'); nt.links.new(e.outputs[0],mn.inputs[0]); mn.inputs[1].default_value=(clampv,)*3; hs=N('HueSaturation',i_Saturation=sat,i_Color=mn.outputs[0]); cc=mixc(nt,N,1.,hs.outputs[0],tint,'MULTIPLY')
    else: cc=N('RGB').outputs[0]; cc.default_value=(*col,1)
    v=N('Value'); v.name='s'; v.outputs[0].default_value=strength; a=N('Background',i_Color=cc,i_Strength=v.outputs[0]); vb=M_(N,'MULTIPLY',v.outputs[0],back); b=N('Background',i_Color=cc,i_Strength=vb); front=b
    if 'hz' in _D:
        col_,sun_,sd,g,fw=_D['hz']; wf=N('Value'); wf.name='haze'; wf.outputs[0].default_value=fw; front=N('MixShader',i_0=wf.outputs[0],i_1=b.outputs[0],i_2=N('Background',i_Color=_hz(nt,N,col_,sun_,sd,g)).outputs[0])
    nt.links.new(N('MixShader',i_0=lp.outputs['Is Camera Ray'],i_1=a.outputs[0],i_2=front.outputs[0]).outputs[0],N('OutputWorld').inputs[0]); w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512; return w
def bake_val(tree,node_name,vals,f0): bake(tree,f'nodes["{node_name}"].outputs[0].default_value',vals,f0)
__all__=[n for n in list(globals()) if not n.startswith('__')]
