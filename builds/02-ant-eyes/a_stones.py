"""40 stone shapes (gravel and soil crumbs), pavement and soil ground. `python a_stones.py` makes the shapes."""
import numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__))
try: import bpy; from kit import *
except ImportError: from sdf import *
NS=40
def gen():
    out={}; V,F=ico(4); out['f']=F
    for k in range(NS):
        rs=np.random.RandomState(k); crumb=k>=28; m=rs.randint(9,18) if not crumb else 26; n=rs.randn(m,3); n/=L(n)[:,None]; d=rs.uniform(.62,1.0,m); n=np.concatenate([n,-n[:4]]); d=np.r_[d,rs.uniform(.6,1,4)]; p=rs.choice([14,24,44]) if not crumb else 7
        r=(np.maximum(V@n.T/d,0)**p).sum(1)**(-1/p); v=V*np.minimum(r,1.5)[:,None]; s=rs.uniform(.62,1.,3); s[0]=1; v=v*s
        v=v*(1+(.05 if not crumb else .16)*noise(v,1.3,k+3,2)+(.022 if not crumb else .07)*noise(v,4.5,k+9,3)+.010*noise(v,14,k+5,2))[:,None]; v-=v.mean(0); v/=np.abs(v).max(); out[f'v{k}']=v.astype(np.float32)
    np.savez_compressed(HERE+'/cache/stones.npz',**out); print('stones',NS,len(V))
if __name__=='__main__': gen()
def rock_mat(name='rock',wet=0.,gain=1.,soil=0.):
    def b(nt,N):
        tc=N('TexCoord').outputs['Object']; oi=N('ObjectInfo'); add=N('VectorMath',operation='ADD'); nt.links.new(tc,add.inputs[0]); rn=N('VectorMath',operation='SCALE'); rn.inputs[0].default_value=(7.1,3.3,5.7); nt.links.new(oi.outputs['Random'],rn.inputs['Scale']); nt.links.new(rn.outputs[0],add.inputs[1])
        t=tex(nt,N,'dry_riverbed_rock/dry_riverbed_rock_diff_2k.jpg',add.outputs[0],.33,box=True); hs=N('HueSaturation',i_Saturation=.35 if soil<.5 else .5,i_Value=1.6,i_Color=t); ic=N('Attribute',attribute_type='INSTANCER',attribute_name='icol'); c=mixc(nt,N,1.,hs.outputs[0],ic.outputs[0],'MULTIPLY'); c=mixc(nt,N,1.,c,(2.6*gain,)*3,'MULTIPLY')
        n=N('TexNoise',i_Vector=add.outputs[0],i_Scale=5.,i_Detail=6.,i_Roughness=.65); v=N('Value'); v.name='wet'; v.outputs[0].default_value=wet; c=mixc(nt,N,v.outputs[0],c,mixc(nt,N,1.,c,(.42,.42,.44),'MULTIPLY')); r=M_(N,'SUBTRACT',.82,M_(N,'MULTIPLY',v.outputs[0],.62))
        return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=r,i_Specular_IOR_Level=.4,i_Normal=N('Bump',i_Strength=.5,i_Distance=.06,i_Height=n.outputs[0]).outputs[0])
    return mat(name,b,(.45,.40,.36))
def shapes(m,ks=range(28)):
    """hidden collection with the stone shapes"""
    z=npz('stones'); c=coll('stones'+m.name,False)
    for k in ks: mesh(f'st{k:02d}{m.name}',z[f'v{k}'],z['f'],c,m)
    return c
GREY=np.array([(.62,.58,.54),(.44,.42,.42),(.80,.75,.68),(.30,.29,.30),(.70,.56,.46),(.55,.50,.46)]); EARTH=np.array([(.34,.28,.24),(.24,.20,.18),(.46,.40,.34),(.17,.15,.14),(.40,.32,.26),(.54,.49,.43)])
def scatter_stones(name,h,xy,size,m,ks=range(28),pal=GREY,seed=0,sink=.25):
    rs=np.random.RandomState(seed); n=len(xy); size=np.broadcast_to(size,(n,)); c=_D.get('sh'+m.name) or shapes(m,ks); _D['sh'+m.name]=c; col=pal[rs.randint(len(pal),size=n)]*rs.uniform(.6,1.25,(n,1))
    return Points(name,c,(np.c_[xy,h(xy[:,0],xy[:,1])+size*(.45-sink)],rs.uniform(-3.14,3.14,(n,3)),size[:,None]*rs.uniform(.75,1.15,(n,3))),idx=rs.randint(len(ks),size=n),col=col)
def field(seed,amps,scales):
    """smooth random height field h(x,y)"""
    rs=np.random.RandomState(seed); W=[]
    for a,s in zip(amps,scales):
        for _ in range(7): t=rs.rand()*T.TAU; W.append((a/2.6,np.cos(t)*T.TAU/s*rs.uniform(.7,1.4),np.sin(t)*T.TAU/s*rs.uniform(.7,1.4),rs.rand()*T.TAU))
    def h(x,y): x=np.asarray(x,float); return sum(a*np.sin(kx*x+ky*np.asarray(y,float)+p) for a,kx,ky,p in W)
    return h
def ground(name,h,x0,x1,y0,y1,n,m): X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,int(n*(y1-y0)/(x1-x0))+2),indexing='ij'); return sheet(name,X,Y,h(X,Y),None,m,uvs=1.)
def pave_mat(wet=0.,name='pave'):
    def b(nt,N):
        g=N('NewGeometry').outputs['Position']; t=tex(nt,N,'granular_concrete/granular_concrete_diff_2k.jpg',g,1/90.); d=tex(nt,N,'granular_concrete/granular_concrete_disp_2k.jpg',g,1/90.,data=True); n=N('TexNoise',i_Vector=g,i_Scale=1.1,i_Detail=7.,i_Roughness=.7); n2=N('TexNoise',i_Vector=g,i_Scale=.05,i_Detail=3.)
        c=mixc(nt,N,1.,t,(1.75,1.66,1.55),'MULTIPLY'); c=mixc(nt,N,1.,c,ramp(N,n.outputs[0],(.3,(.62,.6,.58)),(.62,(1.1,1.08,1.05))),'MULTIPLY'); v=N('Value'); v.name='wet'; v.outputs[0].default_value=wet
        pud=M_(N,'MULTIPLY',v.outputs[0],N('MapRange',i_0=n2.outputs[0],i_1=.40,i_2=.58).outputs[0]); c=mixc(nt,N,v.outputs[0],c,mixc(nt,N,1.,c,(.40,.41,.43),'MULTIPLY')); r=M_(N,'SUBTRACT',M_(N,'SUBTRACT',.85,M_(N,'MULTIPLY',v.outputs[0],.45)),M_(N,'MULTIPLY',pud,.36))
        hh=M_(N,'ADD',M_(N,'MULTIPLY',n.outputs[0],1.),M_(N,'MULTIPLY',d,1.2)); bs=M_(N,'SUBTRACT',.75,M_(N,'MULTIPLY',pud,.68)); return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=r,i_Specular_IOR_Level=.45,i_Normal=N('Bump',i_Strength=bs,i_Distance=.35,i_Height=hh).outputs[0])
    return mat(name,b,(.6,.57,.53))
def soil_mat(gain=1.,name='soil',wet=0.):
    def b(nt,N):
        g=N('NewGeometry').outputs['Position']; t=tex(nt,N,'brown_mud_dry/brown_mud_dry_diff_2k.jpg',g,1/55.,box=True); d=tex(nt,N,'brown_mud_dry/brown_mud_dry_disp_2k.jpg',g,1/55.,box=True,data=True); n=N('TexNoise',i_Vector=g,i_Scale=2.2,i_Detail=6.,i_Roughness=.7)
        c=mixc(nt,N,1.,t,(gain,)*3,'MULTIPLY'); c=mixc(nt,N,1.,c,ramp(N,n.outputs[0],(.3,(.5,.5,.5)),(.65,(1.2,1.2,1.2))),'MULTIPLY'); return N('BsdfPrincipled',i_Base_Color=c,i_Roughness=.88-.4*wet,i_Specular_IOR_Level=.3,i_Normal=N('Bump',i_Strength=.9,i_Distance=.5,i_Height=M_(N,'ADD',M_(N,'MULTIPLY',d,1.5),M_(N,'MULTIPLY',n.outputs[0],.7))).outputs[0])
    return mat(name,b,(.40,.29,.21))
def demo():
    m=rock_mat(); x,y=np.meshgrid(np.arange(8)*4.-14,np.arange(5)*4.-8); xy=np.c_[x.ravel(),y.ravel()]; z=npz('stones')
    for k in range(NS): mesh(f's{k}',z[f'v{k}'],z['f'],None,mat('rt',lambda nt,N:N('BsdfPrincipled',i_Base_Color=(.4,.36,.32,1),i_Roughness=.8)),loc=(*xy[k],1),scale=1.7)
    return 0,0,0,36,.7
