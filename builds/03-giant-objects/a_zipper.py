"""Brass zipper parts. Slider: origin = middle of the slider, at the level of the tape; the closed side points to -Y, the open side to +Y. Unit = metre."""
from kit import *
def prism(name,P,z0,z1,c,m,bev=1.2,seg=3,**k):
    P=np.asarray(P,float); n=len(P); V=[(x,y,z) for z in(z0,z1) for x,y in P]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; o=mesh(name,V,F,c,m,35,**k)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(28); o.modifiers.move(len(o.modifiers)-1,0)
    return o
def rr(w,h,r,n=7,y=0.):
    o=[]
    for cx,cy,a0 in((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)): o+=[(cx+r*math.cos(math.radians(a0+90*i/(n-1))),y+cy+r*math.sin(math.radians(a0+90*i/(n-1)))) for i in range(n)]
    return o
def brass(n='brass',c=(.74,.59,.36),r=.27): return worn(n,c,r,1.,24.,1.2,.35,bmp=.6,dirtc=(.20,.12,.05))
def tooth():
    c=coll('src_tooth',False); m=brass('brass_t',(.72,.56,.33),.3); parts=[]
    def f(b,bm):
        def bx(s,o): r=b.ops.create_cube(bm,size=1); b.ops.scale(bm,vec=s,verts=r['verts']); b.ops.translate(bm,vec=o,verts=r['verts'])
        bx((13,7.6,3.2),(8.5,0,4.2)); bx((13,7.6,3.2),(8.5,0,-3.4)); bx((9.5,7.6,8.6),(2.2,0,.4)); bx((5.4,5.,4.6),(-3.6,0,.4)); bx((4.6,4.4,1.6),(1.6,0,5.2))
    return bm_obj('tooth',f,c,m,35,.85,3)
def build():
    c=coll('zipper',False); m=brass(); d=brass('brass_d',(.55,.34,.12),.34)
    S=[(-17,-44),(-20,-40),(-20.5,-12),(-26,6),(-38,26),(-43,36),(-42,43),(-36,46),(-16,44),(-7,36),(0,31),(7,36),(16,44),(36,46),(42,43),(43,36),(38,26),(26,6),(20.5,-12),(20,-40),(17,-44)][::-1]
    prism('top',S,10.5,16.5,c,m,1.8,4); prism('bot',S,-12,-7,c,m,1.4,3); prism('wedge',[(-6,20),(6,20),(12,34),(0,30),(-12,34)][::1],-8,11,c,d,.8)
    for sg in(-1,1):
        E=np.array([(20.5,-41),(20.8,-12),(26.5,6),(38.5,26),(42.5,34)]); I=E+np.array([[-4.6,0],[-4.6,0],[-4.2,1.6],[-3.6,2.8],[-3.4,2.6]]); q=np.r_[E,I[::-1]]*[sg,1]; prism(f'fl{sg}',q if sg<0 else q[::-1],3.5,11.5,c,m,.7)
    # lug and tab: the tab lies toward the camera
    ar=[(y,16+z) for y,z in((-15,0),(-14.5,8),(-10,13.5),(-3,16),(6,16),(13,13),(17,7),(18,0),(12,0),(10.5,5),(5,9.6),(-3,9.6),(-8,6.5),(-9.5,0))]; o=prism('lug',ar,-7,7,c,m,1.3,3); o.rotation_euler=(math.pi/2,0,math.pi/2)
    N=40; out=rr(18.5,44,12,9,-58); a=np.linspace(0,T.TAU,36,endpoint=False)
    def tab(b,bm):
        def ring(P,z): return [bm.verts.new((x,y,z)) for x,y in P]
        hole=[(8.2*math.cos(q),-86+6.2*math.sin(q)) for q in a]; slot=rr(8.2,5.6,3.4,6,-22.5)
        for z,fl in((0,True),(5.4,False)):
            L=[ring(P,z) for P in(out,hole,slot)]; E=[]
            for r in L: E+=[bm.edges.new((r[i],r[(i+1)%len(r)])) for i in range(len(r))]
            b.ops.triangle_fill(bm,use_beauty=True,edges=E); tab.L.append(L)
        for r0,r1 in zip(*tab.L):
            for i in range(len(r0)): j=(i+1)%len(r0); bm.faces.new((r0[i],r0[j],r1[j],r1[i]))
        b.ops.recalc_face_normals(bm,faces=bm.faces)
    tab.L=[]; o=bm_obj('tab',tab,c,m,35,.9,3); t=bpy.data.objects.new('tabp',None); c.objects.link(t); t.location=(0,2,24.5); t.rotation_euler=(.135,0,0); o.parent=t
    for i in range(5): q=box(f'gr{i}',(2.2,30,1.),c,d,.35,off=((i-2)*5.2,-53,5.55)); q.parent=t
    build.tab=t; return c
def denim():
    def b(nt,N):
        q=N('CombineXYZ',i_0=attr(nt,'tu'),i_1=attr(nt,'tv')).outputs[0]; t=tex(nt,q,'dl/denim_fabric/denim_fabric_diff_2k.jpg',21.) if os.path.exists(os.path.join(HERE,'dl/denim_fabric/denim_fabric_diff_2k.jpg')) else noise(nt,q,1.); lu=N('RGBToBW',i_0=t).outputs[0]; c=mixc(nt,ramp(nt,lu,(.05,0),(.5,1)),(.010,.016,.032),(.055,.085,.14)); s=ramp(nt,noise(nt,q,.09,7,.72),(.55,0),(.68,1)); tw=N('TexWave',i_0=q,i_Scale=.5,bands_direction='DIAGONAL',i_Distortion=1.); c=mixc(nt,M_(nt,'MULTIPLY',s,.85),c,(.80,.84,.90))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.9,i_Sheen_Weight=.2,i_Normal=bump(nt,M_(nt,'ADD',tw.outputs[1],M_(nt,'MULTIPLY',lu,2.)),.6,.8))
    return mat('denim',b,(.03,.05,.09,1))
def tents():
    """tent (6 m), person (1.8 m), snow vehicle (7 m)"""
    t=bm_obj('tent',lambda b,bm:b.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=1),coll('src_tent',False),mat('tent',lambda nt,N:N('BsdfPrincipled',i_Base_Color=N('Attribute',attribute_type='INSTANCER',attribute_name='col').outputs['Color'],i_Roughness=.6),(1,.3,.02,1)),40); co=np.zeros(len(t.data.vertices)*3); t.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); a=np.arctan2(co[:,1],co[:,0]); r=1-.10*np.abs(np.sin(a*3)); t.data.vertices.foreach_set('co',(co*np.c_[r*3.4,r*3.,np.full(len(r),2.7)]).ravel())
    p=lathe('person',[(.22,0),(.3,.5),(.36,1.2),(.3,1.5),(.12,1.6),(.2,1.75),(.16,1.95),(.02,2.02)],coll('src_person',False),mat('person',lambda nt,N:N('BsdfPrincipled',i_Base_Color=N('Attribute',attribute_type='INSTANCER',attribute_name='col').outputs['Color'],i_Roughness=.7),(.6,.1,.05,1)),12)
    k=coll('src_cat',False); red=simple('catred',(.50,.03,.02),.35); bk=simple('catblack',(.02,.02,.02),.7)
    for y in(-1.7,1.7): box(f'trk{y}',(7,1.3,1.3),k,bk,.4,loc=(0,y,.7))
    box('cb',(6,2.4,1.2),k,red,.2,loc=(0,0,1.8)); box('cab',(2.6,2.5,1.6),k,red,.25,loc=(1.2,0,3)); box('cg',(2.2,2.54,.8),k,simple('catg',(.02,.03,.04),.1),.1,loc=(1.5,0,3.2)); box('bl',(.4,5.4,1.3),k,simple('caty',(.55,.32,.03),.5),.1,loc=(4.1,0,.8)); return t,p,k
