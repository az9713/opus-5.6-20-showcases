"""4 views of one asset: render.py asset=name"""
from kit import *
def run(a,out):
    import a_cake as C,a_glaze as G,a_room as Rm,a_hand as Hd
    s=reset(50,40); FR0[0]=0; c=(0,0,3); d=75; el=.35; f=0
    if a=='cake': C.build((-180,179.9),.035)
    elif a=='hand': H0,ax=Hd.spatula(); h=Hd.hand(); q=Vector((0,1,0)).rotation_difference(Vector(ax)); h.rotation_mode='QUATERNION'; h.rotation_quaternion=q; h.location=Vector(H0)+Vector(ax)*1.6; c=(1,6,3)
    elif a=='person': Hd.person(0); c=(2,0,8); d=230
    elif a=='rack': Rm.rack(); Rm.tray(); d=130; c=(0,0,0)
    else:
        import a_props as Pr; c,d=Pr.show(a)
    Rm.world(1.); Rm.window((-52+c[0],-20,45),c,(50,50),40000); area('f',(60,-20,30),c,(40,40),9000)
    cd=bpy.data.cameras.new('c'); o=put(bpy.data.objects.new('c',cd)); s.camera=o; cd.clip_end=2000; cd.lens=60
    for h in HOOKS:h(f)
    s.frame_set(f)
    for i in range(4):
        q=-math.pi/2+i*math.pi/2+.3; p=Vector(c)+d*Vector((math.cos(q)*math.cos(el),math.sin(q)*math.cos(el),math.sin(el))); o.location=p; o.rotation_euler=(Vector(c)-p).to_track_quat('-Z','Y').to_euler(); s.render.filepath=os.path.join(HERE,out,f'{a}_{i}.png'); bpy.ops.render.render(write_still=True)
    print('BUILD asset',a,flush=True)
