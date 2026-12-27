"""picture of the FLIP test for the report"""
import bpy,math; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='cache/flip.blend'); s=bpy.context.scene; s.render.engine='BLENDER_WORKBENCH'; s.render.resolution_x,s.render.resolution_y=640,360; s.display.shading.show_cavity=True
cd=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cd); s.collection.objects.link(o); s.camera=o; o.location=(1.0,-3.6,1.5); o.rotation_euler=(Vector((0,.2,.35))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.data.objects['dom'].color=(.12,.05,.03,1); s.display.shading.color_type='OBJECT'
for f in(20,45,70): s.frame_set(f); s.render.filepath=f'//../out/flip_{f}.png'; bpy.ops.render.render(write_still=True)
