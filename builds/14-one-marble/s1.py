"""Shot 1 (0-4 s): the marble rolls across the gold title on cream paper."""
from kit import *
import a_marble,a_title,a_caustic
SUN=(-15,9.5,24)
CAM0=(np.array([0,-15.2,13.9]),np.array([0,1.75,.2]),55.)          # also the last camera of shot 8
def stage():
    """paper, letters, background marbles, light: shots 1 and 8 use the same"""
    world(.50); floor(300); a_title.build()
    sw=[a_marble.swirl('sw0',[RED,YEL,BLU,GRN],0),a_marble.swirl('sw1',[BLU,RED,YEL],1),a_marble.swirl('sw2',[YEL,GRN,WHITE,RED],2)]
    B=[(-8.6,9.2,1.05,sw[0]),(-5.6,7.7,1.0,RED),(-2.3,8.4,.78,GRN),(-.7,7.7,.55,RED),(3.1,7.1,1.12,RED),(5.4,9.4,1.15,None),(7.3,7.0,1.0,sw[1]),(8.6,11.0,1.3,GRN),(10.9,9.3,1.0,sw[2]),(-11.4,7.2,.9,BLU),(.9,11.6,1.0,YEL),(-3.6,12.5,1.2,sw[2]),(12.6,6.2,.8,YEL),(-13.5,10.8,1.3,GRN),(4.0,13.4,1.2,BLU)]
    for i,(x,y,r,k) in enumerate(B):
        if isinstance(k,bpy.types.Collection): inst(k,f'bg{i}',None,(x,y,r),(i*1.3,i*.7,i),r)
        else:
            tint=(1,1,1,1) if k is None else tuple(.10+.90*v for v in k[:3])+(1,)
            o=sphere(f'bg{i}',r,None,glass(tint,1.47),64,32,loc=(x,y,r)); caster(o)
    area('key',(-5,30,21),(0,1,0),(14,10),2300,(1,.96,.9)); area('strip',(12,2,9),(0,1,0),(2,12),700,(1,.93,.82)); area('front',(0,-22,16),(0,0,0),(16,4),420,(1,.97,.93)).visible_glossy=False
    spot('sun',SUN,(0,2,0),62000,.55,50)
def build():
    stage(); f=frames(1); P=T.s1_path(f); a_marble.hero(P,T.roll(P),0); a_caustic.decal(P,SUN,0,.55)
    k=T.smooth(f,8,66); trk=T.keys(f,[(0,0),(30,.15),(75,1),(121,1)]); 
    c0,t0,l0=CAM0; off=T.keys(f,[(0,(0,-9.5,8.0)),(75,(-1.2,-8.2,4.6)),(121,(-3.4,-6.6,2.5))])
    tg=t0*(1-k[:,None])+(P+np.array([.6,-.1,-.25]))*k[:,None]; cp=c0*(1-k[:,None])+(P+off)*k[:,None]
    camera(cp,tg,l0+k*2,P,.10+.05*k,0)
