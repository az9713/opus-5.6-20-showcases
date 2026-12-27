"""Shot 4 (16-21 s): dark room, white beam, prism, ring of mirrors."""
from kit import *
import a_marble,a_prism,s3
def build():
    v=bpy.context.scene.view_settings; v.look='AgX - Punchy'; v.exposure=.95
    f=frames(4); t=f/30; w=world(.55); s3.set_(f,True); L=s3.lights(); dim=1-.93*T.smooth(t,16.25,17.05); bake_world(.55*dim,480)
    for l in L: bake(l.data,'energy',l.data.energy*np.maximum(dim-.03,.012),480)
    P=T.s3_path(t); dr=np.maximum(t-20.62,0); P=P+0; P[:,2]-=.5*T.G*.35*dr**2; a_marble.hero(P,T.roll(np.where((t>16.2)[:,None],P[8],P),T.qmul(T.aa((1,1,0),.6),T.Q0)),480)
    on=T.smooth(t,T.BEAM+.5,T.BEAM+2.4)
    for i in range(6):
        a=T.A0+T.TAU*(i+.5)/6; l=bpy.data.lights.new(f'c{i}','POINT'); l.color=a_prism.hue((i+.5)/6)[:3]; l.shadow_soft_size=1.2; o=put(bpy.data.objects.new(f'c{i}',l),loc=(6*math.cos(a),6*math.sin(a),4.5)); bake(l,'energy',160*on,480); o.visible_camera=False; o.visible_glossy=False; o.visible_transmission=False
    d=a_prism.d0; n=np.array([-d[1],d[0]]); s=spot('beam',(*d*(9.2),1.62),(0,0,1.62),1.,.12,16,(1,.97,.92),True); bake(s.data,'energy',2600*T.smooth(t,T.BEAM,T.BEAM+.1),480)
    A=lambda x,y,z:(*(d*x+n*y),z)
    cp=T.keys(f,[(480,A(13.5,6.5,8.6)),(505,A(12.2,7.6,7.4)),(560,A(9.5,13.5,16.5)),(610,A(2,16.5,21.5)),(631,A(1,14.5,21.0))]); tg=T.keys(f,[(480,A(2,0,1.2)),(505,A(1.8,-.2,1.2)),(560,A(.3,.2,.8)),(631,A(.3,.2,.4))])
    camera(cp,tg,T.keys(f,[(480,36),(560,34),(631,34)]),T.keys(f,[(480,13),(505,12.5),(560,21),(631,25)]),T.keys(f,[(480,.12),(560,.10),(631,.08)]),480)
