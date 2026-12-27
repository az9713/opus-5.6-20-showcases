"""Shot 3: seam geometry shared by the CPU step and Blender (numpy only). s = distance along the canyon axis, d = signed distance from it, u = |d|"""
import numpy as np, timeline as T
FS=1.22; STEP=150.; PER=30.; S0=2150.          # stitch length (m), frames for each stitch, needle position at frame 300
HOLE=30.                              # holes lie this far behind the rim
def feed(f):
    """needle position along the seam: the cloth moves while the needle is up"""
    q=(np.asarray(f,float)-300)/PER; n=np.floor(q); return S0+STEP*(n+T.ss(.08,.62,q-n))
def needle(f):
    """height of the needle tip above the ground, metres"""
    q=(np.asarray(f,float)-300)/PER; return 120*np.sin(np.pi*np.clip((q-np.floor(q)+.12)%1/.86,0,1))**.8*1.55-62
def close(s,sn): return 1-T.ss(-70.,330.,s-sn)
def warp(x,y,z,s,d,w,C,sn):
    """C = dict(S, P(n,2), N(n,2)) axis; w = half width of the canyon for each point. returns x,y,z moved"""
    u=np.abs(d); sg=np.sign(d); c=close(s,sn); w0=w-7.; o=u>=w
    u2=np.where(o,u-w0*c*np.exp(-np.maximum(u-w,0)/650.),u*(1-c*w0/w)); du=u2-u
    nx=np.interp(s,C['S'],C['N'][:,0]); ny=np.interp(s,C['S'],C['N'][:,1]); x2=x+nx*sg*du; y2=y+ny*sg*du
    ph=2*np.pi*(s-S0)/STEP; side=np.where(sg>0,0,np.pi)
    puff=c*np.exp(-u2/70.)*(17+9*np.cos(ph+side)); wr=c*np.exp(-u2/190.)*np.minimum(u2/30.,1)*(7.5*np.cos(ph*2+side+u2/75.*sg)+4*np.cos(ph*3.+1.3-u2/41.))
    hole=-c*13*np.exp(-((u2-HOLE)/13.)**2)*np.exp(-(1-np.cos(ph+side))*9)
    z=np.where(o,z,z-70*T.ss(.45,.95,c)*(1-u/np.maximum(w,1))); zz=z+np.where(o,puff+wr+hole,(puff)*c*(u/np.maximum(w,1))**3); return x2,y2,zz
