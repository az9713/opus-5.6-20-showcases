"""One honest FLIP test (Mantaflow, CPU): viscous glaze poured on a cake quarter. blender -b -t 6 -P flip_test.py
Scale: 1 unit = 1 m in the solver settings; the cake is 10 times larger than real (radius 1 m) so that the solver is stable."""
import bpy,time,os
from mathutils import Vector
H=os.path.dirname(os.path.abspath(__file__)); C=os.path.join(H,'cache','flip')
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.frame_start,s.frame_end=1,70; s.render.fps=30
def cube(n,loc,sc): bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.scale=sc; bpy.ops.object.transform_apply(location=False,scale=True); return o
bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=1,depth=.6,location=(0,1.,.3)); cake=bpy.context.object
b=cake.modifiers.new('b','BEVEL'); b.width=.06; b.segments=4; b.limit_method='ANGLE'
bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.45,depth=.12,location=(0,.45,.72)); src=bpy.context.object
dom=cube('dom',(0,.35,.42),(1.7,1.1,.9))
def flu(o,t): m=o.modifiers.new('f','FLUID'); m.fluid_type=t; return {'DOMAIN':lambda:m.domain_settings,'FLOW':lambda:m.flow_settings,'EFFECTOR':lambda:m.effector_settings}[t]()
d=flu(dom,'DOMAIN'); d.domain_type='LIQUID'; d.resolution_max=int(os.environ.get('RES','150')); d.cache_directory=C; d.cache_type='ALL'; d.cache_frame_start,d.cache_frame_end=1,70
d.use_mesh=True; d.mesh_scale=2; d.use_viscosity=True; d.viscosity_value=.05; d.use_adaptive_timesteps=True
d.mesh_smoothen_pos=2; d.mesh_smoothen_neg=2
f=flu(src,'FLOW'); f.flow_type='LIQUID'; f.flow_behavior='GEOMETRY'
e=flu(cake,'EFFECTOR'); e.effector_type='COLLISION'; e.surface_distance=.0
for o in(src,): o.hide_render=True
t=time.time(); bpy.context.view_layer.objects.active=dom; dom.select_set(True)
print('LOG bake',bpy.ops.fluid.bake_all(),round(time.time()-t),'s',flush=True)
import numpy as np
for fr in(10,25,45,70):
    s.frame_set(fr); dg=bpy.context.evaluated_depsgraph_get(); me=dom.evaluated_get(dg).to_mesh(); print('LOG frame',fr,'verts',len(me.vertices),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H,'cache','flip.blend'))
