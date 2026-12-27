"""Small buildings: 4 house types, red barn, church with steeple, alpine cabin. build() -> list of source objects. Metres, origin on the ground."""
from kit import *
def _geo(parts):
    """parts: list of (verts, faces, material index)"""
    V,F,I=[],[],[]; o=0
    for v,f,m in parts:
        for q in f: F.append(tuple(j+o for j in q)); I.append(m)
        V+=list(v); o+=len(v)
    return V,F,I
def bx(x0,x1,y0,y1,z0,z1,m): return([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def gable(x0,x1,y0,y1,z0,h,o,wall,roof,t=.35):
    """ridge along x. walls of the gable + two roof slabs with overhang o"""
    ym=(y0+y1)/2; P=[([(x0,y0,z0),(x0,y1,z0),(x0,ym,z0+h),(x1,y0,z0),(x1,y1,z0),(x1,ym,z0+h)],[(0,2,1),(3,4,5)],wall)]; s=h/(ym-y0)
    for a in(-1,1):
        ye=ym+a*(ym-y0+o); ze=z0-s*o; v=[(x0-o,ym,z0+h),(x1+o,ym,z0+h),(x1+o,ye,ze),(x0-o,ye,ze)]; v+=[(p[0],p[1],p[2]+t) for p in v]; P.append((v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],roof))
    return P
def wins(x0,x1,y,z,n,m,s=1): return[bx(a-.5,a+.5,y-.06,y+.06,z,z+1.6,m) for a in np.linspace(x0+1.5,x1-1.5,n)]
def obj(name,parts,mats):
    V,F,I=_geo(parts); o=mesh(name,V,F,coll('src_'+name,False),mats); o.data.polygons.foreach_set('material_index',np.array(I,np.int32)); return o
def clad(name,c,rough=.7,line=0.,var=.25):
    def b(nt,N):
        p=N('TexCoord').outputs['Object']; n=noise(nt,p,.7,5); r=N('ObjectInfo').outputs['Random']; k=mixc(nt,M_(nt,'MULTIPLY',n,var),c,(c[0]*.5,c[1]*.5,c[2]*.5))
        return N('BsdfPrincipled',i_Base_Color=k,i_Roughness=rough)
    return mat(name,b,tuple(c)+(1,))
def build(snow=False):
    W=clad('w_white',(.72,.70,.66)); C=clad('w_cream',(.62,.55,.42)); G=clad('w_grey',(.33,.35,.36)); R=clad('w_red',(.26,.035,.022)); D=clad('roof_dark',(.055,.055,.062),.55); D2=clad('roof_brown',(.10,.07,.055),.6); T1=clad('roof_tin',(.36,.38,.40),.35); K=simple('win',(.02,.025,.03),.1); B=clad('brick',(.25,.09,.06)); out=[]
    for i,(l,w,h,wall,roof) in enumerate(((13,8,5.6,W,D),(10,7.5,5.,C,D2),(15,8.5,5.8,W,T1),(11,8,5.2,G,D))):
        P=[bx(-l/2,l/2,-w/2,w/2,-2,h,0)]+gable(-l/2,l/2,-w/2,w/2,h,w*.42,.5,0,1)+[bx(l*.2,l*.2+.9,-.5,.5,h,h+w*.42+1.3,3)]
        for y in(-w/2,w/2): P+=wins(-l/2,l/2,y,1.,4,2)+wins(-l/2,l/2,y,3.6,4,2)
        a=l/2-3.5; P+=[bx(a-3,a,w/2,w/2+5,-2,3.2,0)]+[bx(a-3.3,a+.3,w/2,w/2+5.3,3.2,3.6,1)]; out.append(obj(f'house{i}',P,[wall,roof,K,B]))
    P=[bx(-11,11,-6,6,-2,6.5,0)]+gable(-11,11,-6,6,6.5,5.5,.7,0,1)+[bx(-11.1,-10.95,-2,2,0,4.5,2)]; out.append(obj('barn',P,[R,T1,W]))
    P=[bx(-15,13,-7,7,-2,9,0)]+gable(-15,13,-7,7,9,6,.6,0,1)+[bx(13,18,-3.2,3.2,-2,17,0),bx(13.5,17.5,-2.6,2.6,17,18,1),bx(14,17,-1.9,1.9,18,23,0),bx(13.8,17.2,-2.1,2.1,23,23.5,0)]
    q=[(14,-1.9,23.5),(17,-1.9,23.5),(17,1.9,23.5),(14,1.9,23.5),(15.5,0,36)]; P.append((q,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],1)); P+=[bx(15.4,15.6,-.1,.1,36,38.4,0),bx(15.4,15.6,-.8,.8,37.2,37.5,0)]
    for y in(-7,7): P+=[bx(a-.8,a+.8,y-.06,y+.06,2,7,2) for a in np.linspace(-12.5,10.5,6)]
    P+=[bx(14.8,16.2,y-.05,y+.05,19,22,2) for y in(-1.95,1.95)]+[bx(17.95,18.05,-1.2,1.2,0,4,2)]; out.append(obj('church',P,[W,D,K])); return out
def cabin():
    L=clad('logs',(.17,.085,.04),.8); S=clad('shingle',(.12,.09,.07),.8); K=emit('warmwin',(1,.62,.25),2.2); St=clad('stone',(.3,.29,.27))
    P=[bx(-7,7,-5,5,-2,5,0)]+gable(-7,7,-5,5,5,5,1.3,0,1,.5)+[bx(3,4.6,-3.4,-1.8,5,12,3),bx(-7.6,7.6,-8,-5,-2,.6,0),bx(-7.6,7.6,-8,-7.8,.6,1.6,0),bx(-1,0.2,-5.08,-5,.6,2.9,3)]+wins(-7,7,-5,1.6,4,2)+wins(-7,7,5,1.6,4,2)+[bx(-7.08,-6.98,-2,-.6,5.6,7.4,2),bx(-7.08,-6.98,.6,2,5.6,7.4,2)]; return obj('cabin',P,[L,S,K,St])
