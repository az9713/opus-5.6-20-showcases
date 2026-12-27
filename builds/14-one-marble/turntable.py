"""4 views of one asset. render.py asset=name"""
from kit import *
CFG={'marble':(0,0,0,3.4,.6),'gears':(6,0,0,34,.9),'dominoes':(0,0,0,86,.9),'prism':(0,0,1,24,.75),'blades':(0,0,-20,40,.35),'vessel':(0,0,0,25,.25),'pendulum':(0,0,4,30,.35),'net':(0,0,0,34,.7),'title':(0,0,0,17,1.0)}
def run(a,out):
    import importlib
    x,y,z,d,el=CFG[a]; f={'dominoes':400,'prism':560,'vessel':840,'net':1062,'pendulum':915}.get(a,0); s=reset(50,40); m=importlib.import_module('a_'+a); world(.62)
    r=m.build(np.arange(f,f+2)) if a=='prism' else (m.build(n=5) if a=='blades' else m.build())
    if a=='marble': inst(r,'m'); sphere('shell',1,None,glass((.995,.998,1,1),1.47),96,48)
    floor(300,z={'marble':-1,'vessel':-8.2,'net':-7,'blades':-60,'gears':-3}.get(a,0)); area('key',(x-d*.6,y+d*.5,z+d*1.1),(x,y,z),(d*.6,d*.6),d*d*12,(1,.96,.9)); area('rim',(x+d,y+d*.2,z+d*.5),(x,y,z),(d*.2,d),d*d*5,(1,.9,.78))
    cd=bpy.data.cameras.new('c'); o=put(bpy.data.objects.new('c',cd)); s.camera=o; cd.clip_end=2000; cd.clip_start=.01; cd.lens=45
    for h in HOOKS:h(f)
    s.frame_set(f)
    for i in range(4):
        q=-math.pi/2+i*math.pi/2+.3; p=Vector((x+d*math.cos(q)*math.cos(el),y+d*math.sin(q)*math.cos(el),z+d*math.sin(el))); o.location=p; o.rotation_euler=(Vector((x,y,z))-p).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(HERE,out,f'{a}_{i}.png'); bpy.ops.render.render(write_still=True)
    print('BUILD asset',a,flush=True)
