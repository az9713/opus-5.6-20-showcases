"""4 views of one asset: render.py asset=name. CFG: module, distance, height of the target, elevation, studio floor height"""
from kit import *
CFG={'vacuum':(1050,40,.35,-60),'iron':(260,30,.35,0),'peg':(900,165,.25,-60),'sewing':(700,130,.25,0),'zipper':(330,0,.5,-40),'match':(46,0,.35,-5),'boat':(38,4,.3,0),'burner':(5.2,0,.6,-.5)}
def run(a,out,spp):
    import importlib
    d,z,el,fl=CFG[a]; s=reset(50,spp); HZ['beta']=0.; m=importlib.import_module({'boat':'a_iron','match':'a_burner'}.get(a,'a_'+a)); world(.55,'cache/kloofendal_48d_partly_cloudy_puresky_light.hdr'); sunlamp(130,38,3.); c=getattr(m,a if a in('boat','match') else 'build')(); inst(c,'a') if isinstance(c,bpy.types.Collection) else None
    k=d*20; mesh('fl',[(-k,-k,fl),(k,-k,fl),(k,k,fl),(-k,k,fl)],[(0,1,2,3)],None,simple('fl',(.22,.21,.2),.8))
    cd=bpy.data.cameras.new('c'); o=put(bpy.data.objects.new('c',cd)); s.camera=o; cd.clip_end=1e6; cd.lens=45
    for i in range(4):
        q=-math.pi/2+i*math.pi/2+.45; p=Vector((d*math.cos(q)*math.cos(el),d*math.sin(q)*math.cos(el),z+d*math.sin(el))); o.location=p; o.rotation_euler=(Vector((0,0,z))-p).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(HERE,out,f'{a}_{i}.png'); bpy.ops.render.render(write_still=True)
    print('BUILD asset',a,flush=True)
