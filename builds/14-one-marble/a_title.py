"""Asset: gold letters on cream paper. Font: Century Gothic Bold from the Windows installation (fallback: Blender font)."""
from kit import *
import json
def build():
    ft=None
    for p in('C:/Windows/Fonts/GOTHICB.TTF',):
        if os.path.exists(p): ft=bpy.data.fonts.load(p)
    out=[]
    for txt,size,y,sp in(('ONE MARBLE.',1.12,0,1.42),('A THOUSAND MIRACLES.',.80,-1.35,1.42)):
        cu=bpy.data.curves.new(txt,'FONT'); cu.body=txt; cu.size=size; cu.align_x='CENTER'; cu.space_character=sp; cu.extrude=.035; cu.bevel_depth=.018; cu.bevel_resolution=2; cu.resolution_u=10
        if ft: cu.font=ft
        o=put(bpy.data.objects.new(txt,cu),None,gold(.2,(.80,.44,.10,1),'goldtype'),loc=(0,y,.035)); receiver(o); out.append(o)
    bpy.context.view_layer.update()
    # x position of each letter of line 1, for the sound
    me=bpy.data.meshes.new_from_object(out[0].evaluated_get(bpy.context.evaluated_depsgraph_get())); x=np.sort(np.array([v.co.x for v in me.vertices])); g=np.where(np.diff(x)>.12)[0]
    st=np.r_[x[0],x[g+1]]; en=np.r_[x[g],x[-1]]; json.dump([list(map(float,(a,b))) for a,b in zip(st,en)],open(os.path.join(HERE,'cache','letters.json'),'w')); bpy.data.meshes.remove(me)
    return out
