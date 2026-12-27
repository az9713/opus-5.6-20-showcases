"""4 views of one asset: render.py asset=name"""
from kit import *
def run(a,out):
    import importlib; s=reset(60,32); world((.35,.38,.42),strength=.7); x,y,z,d,el=0,0,1.6,17,.32
    area('key',(-20,16,24),(0,0,1),(12,12),9000,(1,.95,.88)); area('rim',(18,14,10),(0,0,1),(6,14),9000,(1,.9,.75)); g=mat('floor',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.30,.28,.25,1),i_Roughness=.8))
    if a in('ant','face'):
        import a_ant; S=a_ant.surf_z(lambda x,y:0*x); a_ant.Ant('a',np.zeros((3,3))+np.arange(3)[:,None]*(.15,0,0),S,0,H=(1,0,0),mand=.35)
        if a=='face': x,y,z,d,el=2.8,0,1.6,7.,.15
    else: x,y,z,d,el=importlib.import_module('a_'+a).demo()
    sheet('floor',*np.meshgrid(np.linspace(-300,300,2),np.linspace(-300,300,2),indexing='ij'),np.zeros((2,2)),None,g)
    cd=bpy.data.cameras.new('c'); o=put(bpy.data.objects.new('c',cd)); s.camera=o; cd.clip_end=9000; cd.clip_start=.01; cd.lens=50; s.frame_set(1)
    for i in range(4):
        q=[.15,.9,1.57,2.6][i]; p=Vector((x+d*math.cos(q)*math.cos(el),y-d*math.sin(q)*math.cos(el),z+d*math.sin(el))); aim(o,p,(x,y,z)); s.render.filepath=os.path.join(HERE,out,f'{a}_{i}.png'); bpy.ops.render.render(write_still=True)
    print('BUILD asset',a,flush=True)
