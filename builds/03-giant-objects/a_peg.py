"""Wooden clothes peg with a steel spring. Origin = tip of the jaws; the legs go up +Z; width along X. 330 m long."""
from kit import *
def wood():
    def b(nt,N):
        p=N('TexCoord').outputs['Object']; q=V_(nt,'MULTIPLY',p,(1/9.,1/9.,1/170.)); g=noise(nt,q,1.,7,.65,dist=.6); r=N('TexWave',i_0=V_(nt,'MULTIPLY',p,(.05,.075,.0035)),i_Scale=1.,i_Distortion=5.,i_Detail=3.).outputs[1]; f=noise(nt,V_(nt,'MULTIPLY',p,(.9,.9,.02)),1.,4,.7); c=mixc(nt,r,(.40,.245,.125),(.58,.40,.225)); c=mixc(nt,ramp(nt,g,(.4,0),(.75,.6)),c,(.27,.15,.07)); c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,f,(.55,0),(.7,1)),.35),c,(.16,.09,.05)); d=ramp(nt,noise(nt,p,.018,7,.7),(.52,0),(.75,.55)); c=mixc(nt,d,c,(.20,.17,.14))
        z=N('SeparateXYZ',i_0=p).outputs[2]; c=mixc(nt,M_(nt,'MULTIPLY',ramp(nt,M_(nt,'ADD',M_(nt,'DIVIDE',z,60.),M_(nt,'MULTIPLY',noise(nt,p,.09,5),.8)),(.45,1),(.8,0)),.8),c,(.86,.89,.93))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.62,i_Specular_IOR_Level=.3,i_Normal=bump(nt,M_(nt,'ADD',f,M_(nt,'MULTIPLY',r,.8)),.6,1.1))
    return mat('wood',b,(.6,.42,.24,1))
def build():
    c=coll('peg',False); w=wood(); st=worn('p_steel',(.55,.56,.58),.24,1.,60.,1.,.3); W=27.
    # side profile of one leg (y,z), inner face at y=1.2; the legs open toward the top
    pr=[(1.,0),(9,0),(17,9),(24,30),(27.5,70),(28,118),(25.5,124),(25.5,131),(28,137),(29,175),(34,235),(41,300),(44,328),(41,334),(33,334),(29,326),(20,250),(13.5,190),(10.5,160),(6.5,150),(3.2,141),(3.2,112),(6.5,103),(6.5,92),(2.6,82),(1.4,60)]
    for sg in(-1,1):
        P=np.array(pr)*[sg,1]; P=P if sg>0 else P[::-1]; n=len(P); V=[(x,y,z) for x in(-W,W) for y,z in P]; F=[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; o=mesh(f'leg{sg}',V,F,c,w,35); b=o.modifiers.new('b','BEVEL'); b.width=2.2; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=math.radians(30); o.modifiers.move(len(o.modifiers)-1,0)
        for y in(108.,): pass
    # spring: coil through the notch, arms around the legs
    t=np.linspace(0,1,420); n=5.5; x=-W-2+(2*W+4)*t; a=t*n*T.TAU; R=9.6; tube('coil',np.c_[x,R*np.sin(a),127+R*np.cos(a)],3.6,c,st,16)
    for sg,x0 in((-1,-W-2),(1,W+2)):
        s0=np.array([x0,0,127+R]) if sg<0 else np.array([x0,R*math.sin(n*T.TAU),127+R*math.cos(n*T.TAU)]); K_=np.array([s0,s0+[sg*3.5,-sg*9,-4],s0+[sg*4.2,-sg*20,-26],s0+[sg*3.2,-sg*25,-46],s0+[-sg*3,-sg*27.5,-51],s0+[-sg*20,-sg*28,-51],s0+[-sg*50,-sg*28,-51]]); Q=T.hermite(np.linspace(0,1,70),np.c_[np.linspace(0,1,len(K_)),K_]); tube(f'arm{sg}',Q,3.6,c,st,16)
    return c
