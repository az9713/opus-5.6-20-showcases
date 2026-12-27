"""Asset: the inner stage. Prism on a gold turntable, ring of small mirrors, lamp, cup, and the light rays."""
from kit import *
import colorsys
Z=1.62; RM=8.9; NM=T.NM; d0=np.array([math.cos(T.A0),math.sin(T.A0)])
SIDE=4.4
def hue(h):
    """spectrum colour, h 0..1 = red .. violet .. pink"""
    return np.array(srgb(''.join(f'{int(255*x):02X}' for x in colorsys.hsv_to_rgb(h%1,1,1))))
def glow_floor():
    def b(nt,N):
        tc=N('TexCoord'); s=N('SeparateXYZ',i_Vector=tc.outputs['Object']); M=lambda op,a,b_=None:N('Math',operation=op,**({'i_0':a} if b_ is None else {'i_0':a,'i_1':b_})).outputs[0]
        an=M('FRACT',M('ADD',M('DIVIDE',M('ARCTAN2',s.outputs[1],s.outputs[0]),T.TAU),1.-T.A0/T.TAU)); h=N('CombineColor',mode='HSV',i_0=an,i_1=1.0,i_2=1.); r=N('VectorMath',operation='LENGTH'); nt.links.new(s.outputs[0],r.inputs[0]) if 0 else nt.links.new(tc.outputs['Object'],r.inputs[0])
        fall=M('SUBTRACT',1.05,M('DIVIDE',r.outputs['Value'],11.)); v=N('Value'); v.name='power'; v.outputs[0].default_value=0
        bc=N('Mix',data_type='RGBA'); nt.links.new(M('MINIMUM',M('MULTIPLY',v.outputs[0],1.),.94),bc.inputs[0]); bc.inputs[6].default_value=srgb('F3EEE4'); bc.inputs[7].default_value=(.03,.03,.035,1)   # lit by the spectrum only
        return N('BsdfPrincipled',i_Base_Color=bc.outputs[2],i_Roughness=.22,i_Coat_Weight=.4,i_Emission_Color=h.outputs[0],i_Emission_Strength=M('MULTIPLY',fall,v.outputs[0]))
    return mat('glowfloor',b,WHITE)
def build(f=None):
    f0=0 if f is None else int(f[0]); f=np.array([0,1]) if f is None else f; t=f/30; g=gold(.13)
    cyl('stage',9.55,.5,None,glow_floor(),128,bevel=.05,loc=(0,0,.05)); 
    for r,h in((9.75,.75),(10.05,.55)):
        n=128; a=np.linspace(0,T.TAU,n,endpoint=False); v=[(q*math.cos(x),q*math.sin(x),z) for q,z in((r-.12,0),(r-.12,h),(r+.12,h),(r+.12,0)) for x in a]
        o=mesh(f'wall{r}',v,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(3) for i in range(n)],None,g,35)
    nt=_M['glowfloor'].node_tree; bake(nt,'nodes["power"].outputs[0].default_value',1.35*T.smooth(t,T.BEAM+.5,T.BEAM+2.7)*(1-.0*t),f0)
    torus('tt',3.1,.10,None,g,96,10,loc=(0,0,.32)); torus('tt2',3.5,.05,None,g,96,8,loc=(0,0,.31)); cyl('ttd',3.0,.16,None,gold(.3),96,bevel=.03,loc=(0,0,.33))
    # prism: triangular, axis z. It turns into the beam with a small overshoot
    R=SIDE/math.sqrt(3); h=3.1; v=[(R*math.cos(a),R*math.sin(a),z) for z in(0,h) for a in(math.pi/2,math.pi/2+T.TAU/3,math.pi/2+2*T.TAU/3)]
    def fp(b,bm):
        q=[bm.verts.new(x) for x in v]; [bm.faces.new([q[i] for i in fc]) for fc in((2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5))]
    pr=bm_obj('prism',fp,None,glass((.985,.995,1,1),1.55),None,.05,2,loc=(0,0,.42)); x=np.clip((t-T.LAST)/.65,0,None); an=T.A0+.18-1.25*np.exp(-4.2*x)*np.cos(7.5*x)
    bake(pr,'rotation_euler',np.c_[0*an,0*an,an],f0)
    # lever that the last domino strikes
    lv=box('lever',(3.1,.22,.2),None,g,.04,(4.4,0,.42)); bake(lv,'rotation_euler',np.c_[0*an,0*an,an-(T.A0+.18)+T.A0+.30],f0)
    # cup for the marble, lamp
    cu=torus('cup',.62,.12,None,g,64,12,loc=(*d0*T.CUP_R,.86)); cyl('cups',.18,.7,None,g,24,loc=(*(d0*T.CUP_R+np.array([-d0[1],d0[0]])*.62),.5)); cyl('cups2',.18,.7,None,g,24,loc=(*(d0*T.CUP_R-np.array([-d0[1],d0[0]])*.62),.5))
    lp=cyl('lamp',.62,1.5,None,g,48,bevel=.08,loc=(*d0*(RM+.35),Z),rot=(0,math.pi/2,T.A0)); torus('lens',.42,.09,None,lacquer(RED,.2),48,10,loc=(*d0*(RM-.42),Z),rot=(0,math.pi/2,T.A0))
    # mirrors
    k=np.arange(NM); a=T.A0+T.TAU*(k+.5)/NM; hid=coll('mir_src'); hid.hide_render=True
    m1=box('mir',(.62,.05,.80),hid,mat('mirror',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.95,.96,1,1),i_Metallic=1.,i_Roughness=.02)),.015); m2=cyl('mpost',.045,.95,hid,g,12); m3=box('mfr',(.72,.045,.90),hid,g,.02)
    E=np.c_[0*a,0*a,a+math.pi/2]; ring=lambda r,z:np.c_[r*np.cos(a),r*np.sin(a),0*a+z]
    Points('mirrors',m1,lambda q:(ring(RM,Z),E,None),None,None,True); Points('frames',m3,lambda q:(ring(RM+.04,Z),E,None),None,None,True); Points('posts',m2,lambda q:(ring(RM+.08,.75),E,None),None,None,True)
    rays(hid)
def rays(hid):
    """each ray: start, end, hue, start time, speed; an instance of a unit cylinder that grows"""
    ang=lambda i:T.A0+T.TAU*(np.asarray(i)+.5)/NM; pt=lambda i:np.array([(RM-.06)*math.cos(ang(i)),(RM-.06)*math.sin(ang(i)),Z]); S=[]; W=np.array([1,.97,.92,1])*1.0
    lamp=np.r_[d0*(RM-.4),Z]; cup=np.r_[d0*(T.CUP_R+.95),Z]; cup2=np.r_[d0*(T.CUP_R-.95),Z]; face=np.r_[d0*1.35,Z]; b=T.BEAM
    S.append((lamp,cup,W*9,b,.12,.12)); S.append((cup2,face,W*12,b+.12,.12,.075))
    n=24
    for j in range(n):                                       # the fan: from the prism to the far half of the ring
        i=NM//2-n//2+j; o=np.r_[-d0*1.0+np.array([-d0[1],d0[0]])*(.5-j/n)*1.2,Z+.0]; S.append((o,pt(i),hue(.02+.8*i/NM+.1)*3.2,b+.35,.22,.035))
    for j in range(NM):                                      # the web: mirror j sends its colour to mirror j+19
        o=abs(j-NM/2+.5); S.append((pt(j),pt((j+19)%NM),hue(j/NM)*2.4,T.mirror_time(o*2),.30,.026))
        S.append((pt(j),pt((j+15)%NM),hue(j/NM+.04)*1.1,T.mirror_time(o*2)+.7,.30,.018))
    A=np.array([s[0] for s in S]); B=np.array([s[1] for s in S]); C=np.array([s[2] for s in S]); C[:,3]=1; T0=np.array([s[3] for s in S]); DU=np.array([s[4] for s in S]); RR=np.array([s[5] for s in S]); d=B-A; L=np.linalg.norm(d,axis=1); yaw=np.arctan2(d[:,1],d[:,0]); E=np.c_[0*yaw,0*yaw+math.pi/2,yaw]
    def bb(nt,N):
        at=N('Attribute',attribute_type='INSTANCER',attribute_name='col'); return N('AddShader',i_0=N('Emission',i_Color=at.outputs['Color'],i_Strength=.45).outputs[0],i_1=N('BsdfTransparent').outputs[0])
    m=mat('ray',bb); 
    def cy(b,bm): b.ops.create_cone(bm,cap_ends=False,segments=8,radius1=1,radius2=1,depth=1); b.ops.translate(bm,vec=(0,0,.5),verts=bm.verts)
    o=bm_obj('rayc',cy,hid,m,180)
    def fn(q):
        u=np.clip((q/30-T0)/DU,0,1); return A,E,np.c_[RR*(u>0),RR*(u>0),np.maximum(L*u,1e-4)]
    p=Points('rays',o,fn,C); p.o.visible_shadow=False; p.o.visible_diffuse=False
from kit import _M
