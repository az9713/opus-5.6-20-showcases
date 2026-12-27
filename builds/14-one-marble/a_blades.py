"""Asset: tunnel of coloured glass blades: stages of 16 swept blades around a free hole."""
from kit import *
NB=16; R0,R1=2.0,13.
def blade(name,c,m,rim):
    nq,nw=18,5; v=[]
    for j in range(nw):
        w=j/(nw-1)
        for i in range(nq):
            q=i/(nq-1); r=R0+(R1-R0)*q**1.25; a=.95*q**.8+w*.36; v.append((r*math.cos(a),r*math.sin(a),-w*4.6-.4*math.sin(w*math.pi)))
    F=[(j*nq+i,j*nq+i+1,(j+1)*nq+i+1,(j+1)*nq+i) for j in range(nw-1) for i in range(nq-1)]
    o=mesh(name,v,F,c,m,180); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.26; s.offset=0
    v=np.array(v).reshape(nw,nq,3); tube(name+'e',v[0],.085,c,rim,8); tube(name+'i',v[:,0],.035,c,gold(.12),8); return o
def bladeglass(c):
    t={RED:(1,.17,.15,1),YEL:(1,.93,.26,1),GRN:(.14,.80,.42,1),BLU:(.16,.36,1,1)}[c]
    def b(nt,N):
        d=N('MixShader',i_0=.5,i_1=N('BsdfDiffuse',i_Color=t).outputs[0],i_2=N('BsdfTranslucent',i_Color=t).outputs[0]); g=N('BsdfGlass',i_Color=t,i_IOR=1.32); m=N('MixShader',i_0=.20,i_1=g.outputs[0],i_2=d.outputs[0])
        return N('AddShader',i_0=m.outputs[0],i_1=N('Emission',i_Color=t,i_Strength=.10).outputs[0])
    return mat(f'bg{c[0]:.2f}{c[1]:.2f}{c[2]:.2f}',b,c)
def build(clear=True,n=len(T.RINGZ)):
    cols=[RED,YEL,GRN,BLU]; tint=lambda c:tuple(.06+.94*x for x in c[:3])+(1,)
    cs=[]
    for i in range(4):
        c=coll(f'blade{i}',False); blade(f'bl{i}',c,bladeglass(cols[i]),mat('whiteglow',lambda nt,N:N('BsdfPrincipled',i_Base_Color=WHITE,i_Roughness=.2,i_Emission_Color=WHITE,i_Emission_Strength=.35))); cs.append(c)
    for s in range(n):
        z=T.RINGZ[s]
        for b in range(NB): inst(cs[(b*4//NB+0)%4],f'b{s}_{b}',None,(0,0,z),(0,0,T.TAU*(b+.5*(s%2))/NB+s*.55))
        torus(f'hoop{s}',R0-.02,.07,None,gold(.12),96,8,loc=(0,0,z-2.4))
