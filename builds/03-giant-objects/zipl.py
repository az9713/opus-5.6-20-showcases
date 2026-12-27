"""Shot 5: zip line geometry shared by the CPU step and Blender (numpy only). Local axes: u = up the glacier (view direction), v = to the right."""
import numpy as np, timeline as T
HEAD=-28.; OX,OY=1830.,-2560.; LEN=1250.; WM=132.; TAPE=46.; PITCH=17.; DEEP=44.
def world(u,v): a=np.radians(HEAD); s,c=np.sin(a),np.cos(a); return OX+u*s+v*c,OY+u*c-v*s
def slider(f): t=T.lt(f,5); return 135.-31.*t-1.2*np.sin(t*2.)          # u of the slider: it comes toward the camera
def half(u,f):
    """half width of the opening"""
    q=np.clip((np.asarray(u,float)-slider(f)-6)/(LEN+62-slider(f)),0,1); return (WM-30.+11.*T.lt(f,5))*np.sin(np.pi*q**.74)**(1.12-.55*T.ss(.5,1.,q))
def shift(u,v,f): w=half(u,f); return np.sign(v)*(np.abs(v)+w*np.exp(-np.abs(v)/330.))
class Ras:
    def __init__(s,d): s.R,s.u0,s.v0,s.c=d['ZG'],float(d['u0']),float(d['v0']),float(d['cg'])
    def __call__(s,u,v):
        a=np.clip((np.asarray(u,float)-s.u0)/s.c,0,s.R.shape[0]-1.001); b=np.clip((np.asarray(v,float)-s.v0)/s.c,0,s.R.shape[1]-1.001); i=a.astype(int); j=b.astype(int); p=a-i; q=b-j; R=s.R; return (R[i,j]*(1-q)+R[i,j+1]*q)*(1-p)+(R[i+1,j]*(1-q)+R[i+1,j+1]*q)*p
