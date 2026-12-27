"""Vacuum cleaner head, 600 m wide. Origin = middle of the lower edge of the plastic. Mouth looks down, tube goes up."""
from kit import *
def build():
    c=coll('vacuum',False); S=150.
    dark=worn('v_plastic',(.045,.047,.052),.38,0.,S,.8,.35,dirtc=(.17,.15,.12)); rub=worn('v_rubber',(.02,.02,.022),.6,0.,S,.5,.5,dirtc=(.13,.115,.095)); chrome=worn('v_chrome',(.72,.73,.75),.13,1.,S,.8,.12); grey=worn('v_grey',(.16,.165,.175),.42,0.,S,.6,.35,dirtc=(.2,.18,.15)); steel=worn('v_steel',(.42,.43,.45),.3,1.,S,1.,.4,aniso=.5)
    sh=lambda a,b,z,n=5.:np.c_[superell(a,b,n,160),np.full(160,z)]
    loft('bumper',[sh(296,71,-1),sh(303,78,3),sh(305,80,9),sh(303,78,15),sh(297,72,18)],c,rub)
    loft('sole',[sh(286,60,-8),sh(290,64,-6),sh(290,64,4)],c,steel)
    loft('body',[sh(296,71,17),sh(299,74,21),sh(298,73,29),sh(288,64,37),sh(262,50,43),sh(230,40,46),sh(180,30,47)],c,dark)
    loft('trim',[sh(299.6,74.6,22.5),sh(300.6,75.6,23.5),sh(300.6,75.6,26),sh(299.6,74.6,27)],c,chrome)
    loft('hump',[np.c_[superell(a,b,4.,96)+np.array([0,y]),np.full(96,z)] for a,b,y,z in((112,46,2,40),(110,44,2,52),(102,38,2,60),(80,28,2,64))],c,dark)
    for i in range(9): box(f'rib{i}',(3.2,30,3),c,dark,.8,loc=(-150-i*11,0,46.6)); box(f'ribr{i}',(3.2,30,3),c,dark,.8,loc=(150+i*11,0,46.6))
    for x in(-262,-126,126,262): screw(f'sc{x}',6.5,c,steel,(x,-46 if abs(x)>200 else -36,36.5 if abs(x)>200 else 44.3),(0,-.55,1))
    d=Vector((.02,.20,1)).normalized(); d2=Vector((-.30,.26,1)).normalized()      # neck, then tube
    p=Vector((0,2,52)); ob=lathe('swivel',[(44,0),(46,4),(46,14),(40,20),(40,30),(43,33),(43,58),(39,62)],c,grey,72); align(ob,p,d); q=p+d*56
    ob=lathe('collar',[(38,-6),(44,2),(46,10),(46,34),(43,40),(37,42)],c,rub,72); align(ob,q,d2)
    for k in range(5): ob=torus(f'cr{k}',46.2,1.3,c,rub,72,8); align(ob,q+d2*(12+5*k),d2)
    ob=lathe('tube',[(33,30),(33,262)],c,chrome,96); align(ob,q,d2); box('slide',(9,5,190),c,grey,2,off=(0,-35,150)); align(bpy.data.objects['slide'],q,d2)
    a=q+d2*250; ob=lathe('grip',[(35,0),(40,3),(42,10),(42,62),(39,70),(46,74),(48,80),(48,96),(44,102)],c,grey,72); align(ob,a,d2)
    ob=sphere('led',4.2,c,emit('led',(1,.02,.01),60.),24,12); fr=d2.to_track_quat('Z','Y'); ob.location=a+d2*46+fr@Vector((14,-40.5,0)); ob=torus('ledr',5,1.1,c,chrome,24,8); align(ob,ob.location,(0,-1,0)); ob.location=a+d2*46+fr@Vector((14,-40.8,0))
    pr=[]; n=52
    for k in range(n): z=100+k*13.; pr+=[(43,z),(49.5,z+2.5),(50.5,z+5.5),(49.5,z+8.5),(43,z+11)]
    ob=lathe('hose',pr,c,rub,72); align(ob,a,d2)
    rs=np.random.RandomState(2); n=2600; X=rs.rand(n)*570-285; Y=np.where(rs.rand(n)<.5,-54,54)+rs.randn(n)*3.5; h=30+7*rs.rand(n); lean=rs.randn(n,2)*2.2; w=.75; V=np.zeros((n*6,3)); 
    for j in range(3): t=j*T.TAU/3; V[j::6]=np.c_[X+w*math.cos(t),Y+w*math.sin(t),np.full(n,-4.)]; V[3+j::6]=np.c_[X+lean[:,0]+.35*w*math.cos(t),Y+lean[:,1]+.35*w*math.sin(t),-4-h]
    b=np.arange(n)[:,None]*6; F=np.concatenate([b+np.array([j,(j+1)%3,3+(j+1)%3,3+j]) for j in range(3)]); npmesh('bristles',V,F,simple('bristle',(.012,.012,.013),.45),c,{},False)
    return c
def bird():
    """gull with 2 bent wings; the flap comes from 3 poses"""
    m=simple('bird',(.85,.85,.83),.7); out=[]
    for k,a in enumerate((.75,.1,-.55)):
        V=[(0,1.6,0),(0,-1.4,0),(.28,0,.12),(-.28,0,.12)]; F=[(0,2,1),(0,1,3)]
        for s in(-1,1):
            i=len(V); z1=math.sin(a)*2.2; z2=z1+math.sin(a*.3-.12)*2.6; V+=[(0,.7,.1),(0,-.5,.1),(s*2.1,.9,z1),(s*2.1,-.3,z1),(s*4.6,-.2,z2),(s*4.3,-.6,z2)]; F+=[(i,i+1,i+3,i+2),(i+2,i+3,i+5,i+4)]
        out.append(mesh(f'bird{k}',V,F,coll(f'src_bird{k}',False),m))
    return out
