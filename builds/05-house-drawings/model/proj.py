"""Exact hidden-line views (elevations, sections, roof plan) of the 3D solids."""
from solids import *
from shapely.strtree import STRtree
from shapely.geometry import MultiLineString, GeometryCollection
from shapely.ops import polygonize, linemerge
EXT = lambda s: s['g'][:3] in ('ext','sto','tri','win','roo','chi','por','sit','bas','lam','ced') or (s['g'][:4] == 'door' and s['m'][0] not in ('door','trimi'))
VIEWS = {'front':((1,0,0),(0,1,0)),'rear':((-1,0,0),(0,-1,0)),'right':((0,1,0),(-1,0,0)),'left':((0,-1,0),(1,0,0)),'top':((1,0,0),(0,0,-1))}
def cut_poly(sol, ax, c):
    """cross-section of one solid with the plane axis ax = c, as polygons in (other axis, z)"""
    segs = []; o = 1-ax
    for R, n, m in faces(sol):
        P3 = []
        for r in R:
            for i in range(len(r)):
                a, b = r[i], r[(i+1)%len(r)]; da, db = a[ax]-c, b[ax]-c
                if (da > 0) != (db > 0): f = da/(da-db); q = a+(b-a)*f; P3.append((q[o], q[2]))
        P3.sort(); 
        for i in range(0, len(P3)-1, 2):
            if P3[i] != P3[i+1]: segs.append(LineString([[round(v,2) for v in P3[i]], [round(v,2) for v in P3[i+1]]]))
    return [p for p in polygonize(unary_union(segs))] if segs else []
def view(name, sols, cut=None):
    """-> [(visible polygon (s,t), material, tag)], [(cut polygon, material, tag)]. s,t = paper right, paper up"""
    sx, d = (np.array(v, float) for v in VIEWS[name]); tv = np.array((0,1,0) if name == 'top' else (0,0,1), float); F = []; C = []
    ax = 0 if abs(d[0]) > .5 else 1
    for s in sols:
        P0 = np.array([np.array(s['O'])+u*np.array(s['U'])+v*np.array(s['V']) for u, v in s['r'][0]]); P1 = np.vstack([P0, P0+np.array(s['D'])])
        if cut is not None:
            dd = (P1@d); c0 = cut*d[ax]
            if dd.max() <= c0: continue
            if dd.min() < c0 and s['t'][:4] != 'furn': C += [(Polygon([(x*sx[1-ax], z) for x, z in p.exterior.coords]) if name != 'top' else p, s['m'], s['t']) for p in cut_poly(s, ax, cut)]
        for R, n, m in faces(s):
            if n@d > -1e-3: continue
            q = Polygon([(p@sx, p@tv) for p in R[0]], [[(p@sx, p@tv) for p in h] for h in R[1:]])
            if q.area < .3: continue
            # depth = a*s + b*t + c on the face plane
            nd, ns, nt = n@d, n@sx, n@tv; k = n@R[0][0]; a, b, c = -ns/nd, -nt/nd, k/nd
            if cut is not None: q = q.intersection(halfplane(a, b, c-cut*d[ax])) if dd.min() < c0 else q
            if not q.is_valid: q = q.buffer(0)
            for p in polys(q): F.append((p, a, b, c, m, s['t']))
    occ = [f for f in F if f[0].area > 6]; T = STRtree([f[0] for f in occ]); CU = unary_union([c[0].buffer(.02) for c in C]) if C else None; out = []
    for p, a, b, c, m, t in F:
        sub = []
        for j in T.query(p):
            q = occ[j]
            if q[0] is p: continue
            da, db, dc = a-q[1], b-q[2], c-q[3]-.06
            h = q[0] if abs(da)+abs(db) < 1e-7 and dc > 0 else None if abs(da)+abs(db) < 1e-7 else q[0].intersection(halfplane(da, db, dc))
            if h is not None and not h.is_empty: sub.append(h)
        v = p.difference(unary_union(sub)) if sub else p
        if CU is not None: v = v.difference(CU)
        out += [(g, m, t) for g in polys(v) if g.area > 1.5]
    return out, C
def lines(items):
    """merge the outlines of polygons into unique lines"""
    import shapely; u = unary_union([shapely.set_precision(LineString(r.coords), .05) for p in items for r in [p.exterior, *p.interiors]])
    m = linemerge(u) if u.geom_type != 'LineString' else u; gs = m.geoms if hasattr(m, 'geoms') else [m]; return [list(g.simplify(.03).coords) for g in gs if g.length > .8]
if __name__ == '__main__':
    import time
    from PIL import Image, ImageDraw
    ex = [s for s in SOL if EXT(s) and s['g'][:4] != 'batt']; im = Image.new('RGB', (1900,1500), (20,22,28)); dr = ImageDraw.Draw(im); 
    for i, n in enumerate(('front','rear','left','right')):
        t = time.time(); v, _ = view(n, ex); print(n, len(v), time.time()-t); ox, oy = 60+950*(i%2)+(870 if n in('rear','left') else 0), 360+370*(i//2)
        for l in lines([p for p,_,_ in v]): dr.line([(ox+x*.66, oy-y*.66) for x, y in l], (220,220,220))
    for i, (n, c) in enumerate((('rear',37.0*12+.0137),('left',50*12+.0137))):
        t = time.time(); v, C = view('front' if n=='rear' else 'left', SOL, c); print('sec', len(v), len(C), time.time()-t); ox, oy = 60+(1500 if n=='left' else 0), 1300
        if n=='left': ox = 960+ 700*0+ 60+ 600
        for l in lines([p for p,_,_ in v]): dr.line([(ox+x*.66, oy-y*.66) for x, y in l], (150,150,150))
        for p,m,t in C: dr.polygon([(ox+x*.66, oy-y*.66) for x, y in p.exterior.coords], (200,80,60))
    im.save(__import__('sys').argv[1])
