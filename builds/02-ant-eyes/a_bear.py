"""The gummy bear (46 mm high), cut pieces, sweet material. `python a_bear.py` makes the shapes. The bear looks towards -Y."""
import numpy as np, os
HERE=os.path.dirname(os.path.abspath(__file__))
try: import bpy; from kit import *
except ImportError: from sdf import *
def gen():
    out={}; lo=np.float32((-21,-24,-1)); h=.27; p=grid(lo,(21,15,51),h); q=np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1)
    d=ell(p,(0,0,16.5),(13,10.3,15.5)); d=su(d,ell(p,(0,-1,36),(10.6,9.4,9.6)),2.5); d=su(d,ell(q,(8.2,.5,44.),(4.2,3.0,4.3)),1.4); d=ss(d,ell(q,(8.4,-2.6,44.2),(2.3,1.2,2.4)),1.); d=su(d,ell(p,(0,-9.6,33.6),(4.7,3.4,3.5)),1.6); d=su(d,ell(p,(0,-12.6,34.9),(1.5,.9,1.1)),.5)
    d=su(d,cap(q,(11.2,-3.5,23.5),(5.6,-11.0,18.5),4.5,4.1),1.3); d=su(d,cap(q,(8.6,-4,6.0),(9.8,-15.5,6.2),6.0,5.9),1.6); d=ss(d,cap(q,(9.8,-22.2,6.4),(9.8,-21.4,6.4),2.6),1.4); d=ss(d,ell(q,(3.7,-10.0,38.2),(1.0,.9,1.1)),.5)
    d=su(d,cap(p,(-2.6,-9.9,21),(2.6,-9.9,21),1.0),.5); d=np.maximum(d,-p[...,2]); rs=np.random.RandomState(4)                       # flat base
    for c,n,s in(((13.5,-6.5,29.),26,(3.8,3.4,4.6)),((-14.2,-6,12.5),18,(2.6,3.2,3.8)),((5.5,-9.5,44.5),12,(2.4,1.8,2.2)),((15.5,-17,8.),8,(1.6,2.2,2.2))):       # cut places: many small cubes removed
        for _ in range(n):
            w=np.float32(np.array(c)+rs.randn(3)*np.array(s)*.55); a=rs.uniform(0,3,3); ca,sa=np.cos(a),np.sin(a); R=np.array([[ca[0],-sa[0],0],[sa[0],ca[0],0],[0,0,1]])@np.array([[1,0,0],[0,ca[1],-sa[1]],[0,sa[1],ca[1]]]); b=rs.uniform(.9,1.9); i=[slice(max(0,int((w[k]-lo[k]-4.5)/h)),int((w[k]-lo[k]+4.5)/h)) for k in range(3)]; d[tuple(i)]=ss(d[tuple(i)],rbox((p[tuple(i)]-w)@np.float32(R),(0,0,0),(b,b,b*.9),.12),.3)
    d=d+.16*noise(p,.16,1,2)+.035*noise(p,.9,2,2); v,f,_=mc(d,lo,h); v=smooth_mesh(v,f,1); v[:,2]=np.maximum(v[:,2],.02); out['bear_v'],out['bear_f']=v,f; print('bear',len(v))
    for k in range(6):
        rs=np.random.RandomState(k+20); lo=np.float32((-1.5,)*3); h=.045; p=grid(lo,(1.5,)*3,h); b=rs.uniform(.72,.98,3); d=rbox(p,(0,0,0),b,.10)
        for _ in range(5): n=rs.randn(3); n/=np.linalg.norm(n); d=ss(d,-(p@np.float32(n))+rs.uniform(.80,1.0),.08)
        d=d+.09*noise(p,1.4,k+3,2)+.030*noise(p,5,k+4,2)+.05*np.abs(noise(p*np.float32((1,1,3)),1.8,k+7)); v,f,_=mc(d,lo,h); out[f'ch{k}_v'],out[f'ch{k}_f']=v,f
    np.savez_compressed(HERE+'/cache/bear.npz',**out)
if __name__=='__main__': gen()
def gummy(name='gummy',glow=0.,scale=1.,rough=.22):
    """sweet: deep subsurface light + clear refraction + wet coat"""
    def b(nt,N):
        o=N('TexCoord').outputs['Object']; n=N('TexNoise',i_Vector=o,i_Scale=1.1/scale,i_Detail=6.,i_Roughness=.62); n2=N('TexNoise',i_Vector=o,i_Scale=.35/scale,i_Detail=2.); bp=N('Bump',i_Strength=.7 if glow else .45,i_Distance=.30*scale,i_Height=n.outputs[0]).outputs[0]; r=M_(N,'ADD',rough-.12,M_(N,'MULTIPLY',n2.outputs[0],.28))
        s=N('BsdfPrincipled',i_Base_Color=(.70,.010,.055,1),i_Subsurface_Weight=1.,i_Subsurface_Radius=(1.,.045,.11),i_Subsurface_Scale=9.*scale,i_Roughness=r,i_Coat_Weight=.6,i_Coat_Roughness=.10,i_Normal=bp); s.inputs['Emission Color'].default_value=(1,.010,.004,1); lw=N('LayerWeight',i_Blend=.5); nt.links.new(M_(N,'MULTIPLY',M_(N,'POWER',M_(N,'SUBTRACT',1.,lw.outputs['Facing']),1.3),M_(N,'MULTIPLY',M_(N,'ADD',.35,n.outputs[0]),glow*1.4)),s.inputs['Emission Strength'])
        g=N('BsdfGlass',i_Color=(.95,.035,.11,1),i_Roughness=.16,i_IOR=1.38,i_Normal=bp); g=N('MixShader',i_0=N('LightPath').outputs['Is Shadow Ray'],i_1=g.outputs[0],i_2=N('BsdfTransparent',i_Color=(.9,.05,.04,1)).outputs[0]); q=N('MixShader',i_0=.45 if glow else .30,i_1=s.outputs[0],i_2=g.outputs[0]); return N('MixShader',i_0=N('LightPath').outputs['Is Shadow Ray'],i_1=q.outputs[0],i_2=N('BsdfTransparent',i_Color=(.60,.02,.085,1)).outputs[0])      # red light on the ground
    return mat(name,b,(.9,.05,.08))
def bear(loc=(0,0,0),rotz=0.,m=None): z=npz('bear'); return mesh('bear',z['bear_v'],z['bear_f'],None,m or gummy(),loc=loc,rot=(0,0,rotz))
def chunk(k,m,s=1.,**kw): z=npz('bear'); return mesh(f'ch{k}'+m.name,z[f'ch{k}_v'],z[f'ch{k}_f'],None,m,scale=s,**kw)
def demo(): bear(); [chunk(i,gummy('gs',0,.15),1.6,loc=(-20+6*i,-26,1.4)) for i in range(6)]; return 0,-4,20,92,.12
