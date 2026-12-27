"""Gas burner ring (radius 1, axis +Z looks at the camera, +X = right) and a match (stick 1 x 1 x 15, head at the origin, stick along +X)."""
from kit import *
NP=84
def teardrop(name,L,w,c,m,n=20,k=24,pw=.62):
    u=np.linspace(0,1,k); r=w*np.sin(np.pi*u**pw)**.9*(1-u*.35); r[0]=w*.25; r[-1]=1e-4; return lathe(name,list(zip(r,L*u)),c,m,n,180)
def flamem(name,col0,col1,st,pwr=1.6,L=1.):
    """additive light: bright in the middle of the surface, soft at its outline. colour from the root to the tip"""
    def b(nt,N):
        z=N('SeparateXYZ',i_0=N('TexCoord').outputs['Object']).outputs[2]; u=attr(nt,'fz') if L!=1. else M_(nt,'DIVIDE',z,1.,clamp=True); f=M_(nt,'POWER',M_(nt,'SUBTRACT',1.,N('LayerWeight',i_Blend=.5).outputs['Facing']),pwr); a=M_(nt,'MULTIPLY',f,ramp(nt,u,(0,.35),(.18,1.),(.7,.55),(1.,0))); on=N('Attribute',attribute_type='INSTANCER',attribute_name='on').outputs['Fac']
        e=N('Emission',i_Color=mixc(nt,u,col0,col1),i_Strength=M_(nt,'MULTIPLY',a,st)); return N('AddShader',i_0=e.outputs[0],i_1=N('BsdfTransparent').outputs[0])
    return mat(name,b,tuple(col0)+(1,),haze=False)
def build():
    c=coll('burner',False); ir=worn('b_iron',(.05,.05,.055),.45,.6,1.,1.,.4); br=worn('b_brass',(.45,.30,.13),.35,1.,1.,1.,.4)
    lathe('head',[(.89,-.22),(.98,-.22),(1.0,-.18),(1.0,.0),(.985,.03),(.96,.045),(.925,.045),(.91,.02),(.91,-.05),(.89,-.05)],c,ir,160,30); lathe('band',[(.99,-.12),(1.008,-.115),(1.008,-.045),(.99,-.04)],c,br,160)
    a=np.arange(NP)*T.TAU/NP
    for i,q in enumerate(a): o=cyl(f'port{i}',.014,.05,c,simple('port',(.01,.01,.012),.8),12); align(o,(1.0*math.cos(q),1.0*math.sin(q),-.08),(math.cos(q),math.sin(q),0))
    return c
def sun():
    def b(nt,N):
        p=N('TexCoord').outputs['Object']; n=noise(nt,p,5.,8,.62); g=noise(nt,p,22.,4,.6); r=V_(nt,'LENGTH',p,out=1); lim=ramp(nt,r,(.3,1),(.90,.5)); v=N('Value'); v.label=v.name='heat'; c=mixc(nt,ramp(nt,M_(nt,'ADD',M_(nt,'MULTIPLY',n,.7),M_(nt,'MULTIPLY',g,.3)),(.38,0),(.62,1)),(1.,.20,.025),(1.,.56,.17)); return N('Emission',i_Color=c,i_Strength=M_(nt,'MULTIPLY',lim,v.outputs[0]))
    m=mat('sunm',b,(1,.6,.2,1)); R=np.linspace(.90,0.001,18); return lathe('sun',[(r,.16*math.sqrt(max(1-(r/.95)**2,0))-.04) for r in R],coll('src_sun',False),m,128,180)
def match():
    c=coll('match',False)
    def wd(nt,N):
        p=N('TexCoord').outputs['Object']; x=N('SeparateXYZ',i_0=p).outputs[0]; g=noise(nt,V_(nt,'MULTIPLY',p,(.35,4.,4.)),1.,6,.65); n=noise(nt,p,1.6,6,.65); w=mixc(nt,g,(.40,.25,.12),(.66,.48,.28)); ch=ramp(nt,M_(nt,'ADD',M_(nt,'DIVIDE',x,5.),M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',n,.5),.5)),(.36,1),(.52,0)); ed=ramp(nt,M_(nt,'ADD',M_(nt,'DIVIDE',x,5.),M_(nt,'MULTIPLY',M_(nt,'SUBTRACT',n,.5),.5)),(.40,0),(.47,1),(.54,0)); return N('BsdfPrincipled',i_Base_Color=mixc(nt,ch,w,(.012,.010,.010)),i_Roughness=.8,i_Emission_Color=(1,.16,.02,1),i_Emission_Strength=M_(nt,'MULTIPLY',ed,1.6),i_Normal=bump(nt,M_(nt,'ADD',g,n),.8,.06))
    box('stick',(15,1,1),c,mat('mwood',wd,(.6,.45,.25,1)),.07,off=(8.0,0,0)); h=sphere('mhead',1,c,mat('mhead',lambda nt,N:N('BsdfPrincipled',i_Base_Color=mixc(nt,noise(nt,N('TexCoord').outputs['Object'],2.5,6),(.02,.012,.01),(.16,.03,.02)),i_Roughness=.85,i_Emission_Color=(1,.22,.03,1),i_Emission_Strength=M_(nt,'MULTIPLY',ramp(nt,noise(nt,N('TexCoord').outputs['Object'],3.5,5),(.52,0),(.68,1)),5.),i_Normal=bump(nt,noise(nt,N('TexCoord').outputs['Object'],6.,5),.8,.08)),(.2,.03,.02,1)),48,24,scale=(1.35,.86,.86)); return c
