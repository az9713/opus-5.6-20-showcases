"""Asset: about 4,000 dominoes in rings. The fall wave comes from timeline.domino_wave (calculated, then baked)."""
from kit import *
D=T.dominoes()
def flower(r,phi):
    """colour of a domino from polar coordinates: 8 petals. Only red, yellow, green, blue, cream, gold."""
    u=(r-T.R_IN)/(T.R_OUT-T.R_IN); p=np.mod(phi*8/T.TAU,1)-.5; e=np.abs(np.cos(phi*4)); big=.20+.60*e**.8; c=np.tile(np.array(GRN),(len(r),1))
    s=np.abs(np.sin(phi*4)); small=.60*s**1.6+.16
    G=np.array(srgb('E8B64A')); Wt=np.array(WHITE)
    c[(u<small+.05)]=Wt; c[u<small-.02]=BLU
    c[u<big+.055]=Wt; c[u<big]=RED; c[(u<big-.13)&(e>.5)]=YEL; c[(u<big-.33)&(e>.72)]=RED
    c[u<.20]=RED; c[u<.13]=YEL; c[u<.05]=G
    c[(u>.86)]=G; c[u>.90]=BLU
    d=np.abs(u-.78)<.022; c[d&(s>.93)]=YEL; c[(np.abs(u-.78)<.05)&(s>.985)]=RED
    return c
def domino_mesh(name,c,back):
    """origin at the front lower edge; +Y is the fall direction; the rear face (up after the fall) has the colour"""
    def f(b,bm):
        b.ops.create_cube(bm,size=1); b.ops.scale(bm,vec=(T.DW,T.DD,T.DH),verts=bm.verts); b.ops.translate(bm,vec=(0,-T.DD/2,T.DH/2),verts=bm.verts)
        bm.faces.ensure_lookup_table()
        for q in bm.faces: q.material_index=1 if q.normal.y<-.5 else 0
        b.ops.bevel(bm,geom=list(bm.edges),offset=.035,segments=2,affect='EDGES',material=0)
    return bm_obj(name,f,c,[lacquer(srgb('F4ECDB'),.32,'ivory'),back],180)
def state(f,d=D):
    th=T.fall(f/30-d[:,3]); n=len(d); return np.c_[d[:,0],d[:,1],np.zeros(n)],np.c_[-th,np.zeros(n),d[:,2]],None
def colours(d=D):
    c=flower(d[:,5],d[:,6]); c[d[:,4]<0]=srgb('E8B64A'); return c
def build(static=False):
    hid=coll('dom_src'); hid.hide_render=True; m=domino_mesh('dom',hid,inst_lacquer(.3,.5))
    return Points('dominoes',m,(lambda f:state(480)) if static else state,colours(),None,static)
def mini(c,hid,s,loc):
    d=D[D[:,4]>=0]; m=domino_mesh('mdom',hid,inst_lacquer(.3,.3,.12)); p,e,_=state(9999,d)
    return Points('mdominoes',m,lambda f:(p*s+np.array(loc),e,np.full(len(d),s)),colours(d),c,True)
