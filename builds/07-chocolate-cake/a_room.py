"""Light and room: one large soft window at the left and behind, dark cards, weak bounce, cool green-grey blurred kitchen; wire rack and tray."""
from kit import *
import a_cake as C
def world(top=.55,low=.05):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=lambda t,**k:node(nt,t,**k)
    s=N('SeparateXYZ',i_0=N('TexCoord').outputs['Generated']); r=ramp(N,math_(N,'MULTIPLY_ADD',s.outputs[2],.5),(0.,srgb('1A2220')),(.5,srgb('424846')),(.72,srgb('5C625F')),(1.,srgb('949793')))
    m=N('Math',operation='MULTIPLY_ADD'); nt.links.new(s.outputs[2],m.inputs[0]); m.inputs[1].default_value=.5; m.inputs[2].default_value=.5
    for l in list(nt.links):
        if l.to_node.type=='VALTORGB': nt.links.remove(l)
    nt.links.new(m.outputs[0],[n for n in nt.nodes if n.type=='VALTORGB'][0].inputs[0])
    b=N('Background',i_Color=r,i_Strength=top); o=N('OutputWorld'); nt.links.new(b.outputs[0],o.inputs[0])
def card(name,loc,to,size,col=G3(.01)):
    """matte card that the glaze reflects; the camera does not see it"""
    m=mat(f'card{name}',lambda nt,N:N('BsdfDiffuse',i_Color=col)); o=mesh(name,[(-size[0]/2,-size[1]/2,0),(size[0]/2,-size[1]/2,0),(size[0]/2,size[1]/2,0),(-size[0]/2,size[1]/2,0)],[(0,1,2,3)],None,m,loc=loc)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.visible_camera=False; o.visible_shadow=False; o.hide_render=bpy.context.scene.render.engine!='CYCLES'; return o
def window(loc=(-52,34,40),to=(0,-2,4),size=(58,52),power=60000,bars=True,col=(1.,.975,.93)):
    area('window',loc,to,size,power,col)
    if bars:                                                     # window frame: thin dark bars shape the highlight
        d=(Vector(to)-Vector(loc)).normalized(); p=Vector(loc)+d*1.5; q=d.to_track_quat('-Z','Y'); m=mat('bar',lambda nt,N:N('BsdfDiffuse',i_Color=G3(.02)))
        for off,s in(((0,0,0),(2.2,size[1],.5)),((0,size[1]*.12,0),(size[0],1.8,.5))):
            o=box('bar',s,None,m,0); o.location=p+q@Vector(off); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; o.visible_camera=False; o.visible_shadow=False; o.visible_diffuse=False
def backdrop(y=75,bright=1.,wall='7C8C86',light=None):
    """far wall with tiles, a pale zone and dark shapes; always strongly out of focus"""
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; br=N('TexBrick',i_Vector=g,i_Scale=.06,i_Mortar_Size=.012,i_Color1=srgb(wall),i_Color2=[x*.86 for x in srgb(wall)[:3]]+[1],i_Mortar=[x*.6 for x in srgb(wall)[:3]]+[1])
        n=N('TexNoise',i_Vector=g,i_Scale=.018,i_Detail=2.).outputs[0]; c=mixc(N,ramp(N,n,(.40,G3(0)),(.62,G3(1))),br.outputs[0],[x*.35 for x in srgb(wall)[:3]]+[1])
        return N('Emission',i_Color=c,i_Strength=bright)
    o=mesh('wall',[(-160,y,-40),(160,y,-40),(160,y,120),(-160,y,120)],[(0,1,2,3)],None,mat('wall',b,srgb(wall))); 
    for v,t in zip(o.data.vertices,range(4)): pass
    return o
def blob(loc,size,col,strength):
    """soft emissive shape in the far background"""
    return sphere('blob',1,None,emit(srgb(col),strength,f'blob{col}{strength}'),24,12,loc=loc,scale=size)
def m_wire():
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=5.,i_Detail=4.).outputs[0]; bp=N('Bump',i_Strength=.25,i_Distance=.02,i_Height=n)
        return N('BsdfPrincipled',i_Base_Color=srgb('0C1211'),i_Roughness=.46,i_Specular_IOR_Level=.35,i_Normal=bp.outputs[0])
    return mat('wire',b,srgb('0C1211'))
def rack(w=34,d=26,pitch=1.05,z=-.10,c=None,rot=.16,r=.075):
    """black wire rack: two layers of wires, a thick frame and feet"""
    m=m_wire(); X=np.arange(-w/2,w/2+.01,pitch); Y=np.arange(-d/2,d/2+.01,pitch); J=np.random.RandomState(2); q=np.linspace(0,1,9)[:,None]
    def wire(a,b,zz): p=np.array(a)*(1-q)+np.array(b)*q; p=np.c_[p,np.full(9,zz)]; p[1:-1,:2]+=J.normal(0,.012,(7,2)); return p
    A=[wire((x,-d/2),(x,d/2),z) for x in X]+[wire((-w/2,y),(w/2,y),z-2*r+.02) for y in Y]; o=tube('rack',A,r,c,m,12); o.rotation_euler[2]=rot
    a=np.linspace(0,T.TAU,97); sx=np.sign(np.cos(a))*np.abs(np.cos(a))**.25; sy=np.sign(np.sin(a))*np.abs(np.sin(a))**.25; f=tube('frame',np.c_[sx*w/2,sy*d/2,np.full(97,z-.1)],r*2.2,c,m,12); f.rotation_euler[2]=rot
    for x in(-w*.36,w*.36):
        for y in(-d*.49,d*.49): e=tube('foot',np.array([(x-1.2,y,z-.2),(x-.9,y*1.03,z-2.6),(x+.9,y*1.03,z-2.6),(x+1.2,y,z-.2)]),r*1.6,c,m,10); e.rotation_euler[2]=rot
    return o
def m_tray(c='46504D'):
    def b(nt,N):
        g=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=g,i_Scale=.6,i_Detail=6.,i_Roughness=.7).outputs[0]
        return N('BsdfPrincipled',i_Base_Color=srgb(c),i_Metallic=.5,i_Roughness=ramp(N,n,(.3,G3(.28)),(.7,G3(.5))))
    return mat('tray'+c,b,srgb('18211F'))
def tray(z=-3.0,size=(46,36),c=None,bright=False): return box('tray',(size[0],size[1],.3),c,m_tray('717B78' if bright else '46504D'),.1,loc=(0,0,z-.15))
def table(z=-3.35,col='8D9894'):
    m=mat('table',lambda nt,N:N('BsdfPrincipled',i_Base_Color=srgb(col),i_Roughness=.45)); return mesh('table',[(-120,-60,z),(120,-60,z),(120,26,z),(-120,26,z)],[(0,1,2,3)],None,m)
