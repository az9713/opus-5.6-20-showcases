"""3D solids from the house model. One solid = planar polygon (rings) in a frame O,U,V, extruded along D.
mat = (front, back, sides). grp = film group. Elevations, sections and the film use this one list."""
from house import *
import numpy as np
SOL = []
def add(poly, O, U, V, D, mat, grp, tag=''):
    for p in polys(poly) if not isinstance(poly, Polygon) else [poly]:
        if p.is_empty or p.area < .05: continue
        p = p.simplify(.01); r = [[(round(x,2), round(y,2)) for x, y in list(c.coords)[:-1]] for c in [p.exterior, *p.interiors]]
        SOL.append(dict(r=r, O=tuple(map(float,O)), U=U, V=V, D=tuple(map(float,D)), m=mat if isinstance(mat, tuple) else (mat,)*3, g=grp, t=tag))
def bx(x0,y0,z0,x1,y1,z1,mat,grp,tag=''): add(box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)),(0,0,z0),(1,0,0),(0,1,0),(0,0,z1-z0),mat,grp,tag)
def slab(poly, z0, z1, mat, grp, tag=''): add(poly,(0,0,z1),(1,0,0),(0,1,0),(0,0,z0-z1),mat,grp,tag)
class Loc:
    """wall frame: u along the wall, z up, n outward from the exterior face (or from the c1 face)"""
    def __init__(s, w): s.w = w; s.sg = w.out or 1; s.f = w.face
    def poly(s, p, n0, n1, mat, grp, tag=''):    # front = outward side
        w = s.w; a, b = max(n0,n1), min(n0,n1); c = s.f+s.sg*a
        if w.ax == 'h': add(p,(0,c,0),(1,0,0),(0,0,1),(0,s.sg*(b-a),0),mat,grp,tag)
        else: add(p,(c,0,0),(0,1,0),(0,0,1),(s.sg*(b-a),0,0),mat,grp,tag)
    def bx(s, u0,u1,z0,z1,n0,n1,mat,grp,tag=''): s.poly(box(u0,z0,u1,z1),n0,n1,mat,grp,tag)
def prof_poly(w, z0):
    t = top_profile(w); return Polygon([(w.a,z0)]+[(w.b,z0)]+[(u,z) for u,z in reversed(t)]).buffer(0)
def holes(w, grow=0): return unary_union([box(o.u-o.w/2-grow, o.z0-grow, o.u+o.w/2+grow, o.z1+grow) for o in w.ops])
# ------------------------------------------------ foundation, slabs, floors
inn = lambda p, d: p.buffer(-d, join_style=2)
for w in WALLS:
    if w.lvl == 1 and w.ext: slab(w.rect.buffer(-.5, join_style=2), -46 if not GAR.buffer(1).contains(w.rect) else -46, -10, 'conc', 'base', 'foundation'); slab(w.rect.buffer(7, join_style=2), -56, -46, 'conc', 'found', 'footing')
slab(inn(COND1, 6), -14, -1, 'conc', 'base', 'slab'); slab(inn(GAR, 6).union(box(ft(71),ft(3),ft(80),ft(26))).intersection(inn(GAR,5)), SLAB_G-4, SLAB_G, 'conc', 'base', 'slab')
fin = {'WOOD':'oak','TILE':'tile','CARPET':'carpet'}
for r in RM:
    if r.poly is None or r.fin not in fin or r.kind in ('void',) or r.name == 'STAIR WELL': continue
    z = F1 if r.lvl == 1 else F2; slab(r.poly.buffer(2.3, join_style=2), z-1, z, fin[r.fin], f'floor{r.lvl}', 'floor')
HOLE2 = unary_union([OPEN_BELOW, box(ft(48.19),ft(10.5),ft(55.81),ft(21.5))])
slab(inn(FOOT2, 6).difference(HOLE2.buffer(.01)), C1, F2-1, ('oak','gyp','trim'), 'floor2', 'joist')
for rng, z, g in ((inn(FOOT2,6), C2, 'ceil'), (inn(unary_union([WING]),6).union(box(ft(20),ft(14.5),ft(21.0),ft(46))), C1, 'ceil'), (inn(unary_union([SERV,GAR]),6), C1, 'ceil')): slab(rng, z, z+5, ('soffit','gyp','gyp'), g, 'ceiling')
# ------------------------------------------------ walls
done = {1: Polygon(), 2: Polygon()}
for w in sorted(WALLS, key=lambda w: (not w.ext, w.t < 5)):
    L = Loc(w)
    if w.ext:
        p = prof_poly(w, -10 if w.lvl == 1 else F2).difference(holes(w)); L.poly(p, 0, -TE, ('siding','gyp','cut'), f'ext{w.lvl}', w.id); done[w.lvl] = done[w.lvl].union(w.rect)
    else:
        z0, z1 = (F1-1, C1) if w.lvl == 1 else (F2-1, C2)
        if w.lvl == 1 and GAR.buffer(2).contains(w.rect): z0 = -14
        for r in polys(w.rect.difference(done[w.lvl])):
            a, b = (r.bounds[0], r.bounds[2]) if w.ax == 'h' else (r.bounds[1], r.bounds[3])
            p = box(a, z0, b, z1).difference(holes(w)); L.poly(p, 0, -w.t, ('gyp','gyp','cut'), f'int{w.lvl}', w.id)
        done[w.lvl] = done[w.lvl].union(w.rect)
# ------------------------------------------------ exterior finish: stone, battens, trim
for w in WALLS:
    if not w.ext: continue
    L = Loc(w); f = finish(w); pr = prof_poly(w, -18 if w.lvl == 1 else F2); outd = [o for o in w.ops if o.kind == 'door']; low = -10 if w.lvl == 1 else F2
    if f:
        st = pr.intersection(box(-BIG,-18,BIG,STONE_TOP)).difference(holes(w, 4.2)).difference(unary_union([box(o.u-o.w/2-4,-18,o.u+o.w/2+4,99) for o in outd]))
        ua = [w.a - (4 if any(abs(w.a-0)<1e9 and v.ext and v.lvl==1 and finish(v) and v.ax!=w.ax and abs(v.face-w.a)<1 and w.ax=='h' for v in WALLS) else 0), w.b + (4 if any(v.ext and v.lvl==1 and finish(v) and v.ax!=w.ax and abs(v.face-w.b)<1 and w.ax=='h' for v in WALLS) else 0)]
        for q in polys(st):
            a, z0, b, z1 = q.bounds; a = ua[0] if a <= w.a+.1 else a; b = ua[1] if b >= w.b-.1 else b; q = q.union(box(a, z0, a+1, z1)).union(box(b-1, z0, b, z1)) if q.area > 0 else q
            q = q.union(box(ua[0],z0,w.a+.5,z1)) if a == ua[0] < w.a else q; q = q.union(box(w.b-.5,z0,ua[1],z1)) if b == ua[1] > w.b else q
            L.poly(q, 4, 0, 'stone', 'stone', 'stone')
            if z1 >= STONE_TOP-.1: L.bx(a-.8 if a == ua[0] else a, b+.8 if b == ua[1] else b, STONE_TOP, STONE_TOP+2, 0, 5.2, 'cap', 'stone', 'cap')
        low = STONE_TOP+2
    if w.lvl == 1 and wall_group(w) is None and any(abs(w.face-c) < 1 for c in (ft(21),ft(71),ft(6),ft(10),ft(36),ft(56),ft(46))): L.bx(w.a, w.b, 126, 135, 0, 1.2, 'trim', 'trim1', 'band')
    blocked = holes(w, 4.0); tp = pr.intersection(box(-BIG, low, BIG, 999)).buffer(-.01)
    if w.lvl == 1: tp = tp.intersection(box(-BIG,-99,BIG,126 if wall_group(w) is None else 999))
    if w.id == w.id and w.lvl == 1 and w.ax == 'h' and w.out < 0 and round(w.face/12) in (12, 2):   # cedar accent in the two front gables
        g = Polygon([(u,z) for u,z in top_profile(w)]).buffer(0).intersection(box(-BIG, C1+9, BIG, 999)); L.poly(g, .9, 0, 'cedar', 'cedar', 'cedar'); tp = tp.difference(box(-BIG, C1, BIG, 999)); a, _, b, _ = g.bounds; L.bx(a-6, b+6, C1+2, C1+9, 0, 1.6, 'trim', 'trim1', 'band')
    n = round((w.b-w.a)/16); 
    for i in range(1, n):
        u = w.a+(w.b-w.a)*i/n; strip = tp.intersection(box(u-1, -99, u+1, 999)).difference(blocked)
        for q in polys(strip): L.poly(q, .8, 0, 'batten', f'batt{w.lvl}', 'batten')
def corners(poly):
    c = list(poly.exterior.coords)[:-1]; ccw = poly.exterior.is_ccw; n = len(c)
    for i in range(n):
        a, p, q = c[i-1], c[i], c[(i+1)%n]; cr = (p[0]-a[0])*(q[1]-p[1])-(p[1]-a[1])*(q[0]-p[0]); cr = cr if ccw else -cr
        if cr > 1: 
            d = lambda m, k: (1 if m > 0 else -1) if abs(m) > .5 else k
            m = inn(poly, .5); sx = -1 if m.contains(Point(p[0]+2, p[1]+2)) or m.contains(Point(p[0]+2, p[1]-2)) else 1; sy = -1 if m.contains(Point(p[0]+2, p[1]+2)) or m.contains(Point(p[0]-2, p[1]+2)) else 1
            yield p[0], p[1], sx, sy
for x, y, sx, sy in corners(FOOT1):
    onm = MAIN.exterior.distance(Point(x,y)) < 1 and y < ft(40) and ft(20) < x < ft(72); st = y < ft(15) and (x, y) not in ((0, ft(14)),(ft(21),ft(14)),(ft(106),ft(4)))
    bx(x+sx, y+sy, (STONE_TOP+2) if st else -10, x-sx*4.5, y-sy*4.5, F2 if onm else C1, 'trim', 'trim1', 'corner')
for x, y, sx, sy in corners(FOOT2): bx(x+sx, y+sy, F2-1, x-sx*4.5, y-sy*4.5, C2, 'trim', 'trim2', 'corner')
def vent(xc, y, z, w, h, grp):
    bx(xc-w/2-2.5, y-1.8, z-2.5, xc+w/2+2.5, y, z+h+2.5, 'trim', grp, 'vent')
    for i in range(int(h//4)): bx(xc-w/2, y-2.6, z+i*4+.6, xc+w/2, y-1.7, z+i*4+3, 'louver', grp, 'vent')
for xc, y, z, w, h, g in ((28.5,6,262,22,24,'trim2'),(63.5,6,262,22,24,'trim2'),(82,2,148,20,20,'trim1')): vent(ft(xc), ft(y), z, w, h, g)
# ------------------------------------------------ windows and doors
def window(o):
    w = o.wall; L = Loc(w); g = f'win{o.lvl}'; a, b, z0, z1 = o.u-o.w/2, o.u+o.w/2, o.z0, o.z1; n = WTYPES[o.type][3]
    for r in ((a-4,b+4,z1,z1+5),(a-5,b+5,z0-3,z0),(a-4,a,z0,z1),(b,b+4,z0,z1)): L.bx(*r, 0, 1.4, 'trim', g, 'casing')
    for r in ((a,b,z0,z0+2),(a,b,z1-2,z1),(a,a+2,z0+2,z1-2),(b-2,b,z0+2,z1-2)): L.bx(*r, -4.5, -.6, 'frame', g, 'wframe')
    L.bx(a+2, b-2, z0+2, z1-2, -2.8, -2.4, 'glass', g, 'glass')
    ws = [o.w/n]*n if n != 3 else [o.w*.25, o.w*.5, o.w*.25]; u = a
    for k, q in enumerate(ws):
        if k: L.bx(u-1.4, u+1.4, z0+2, z1-2, -4.4, -.8, 'frame', g, 'wframe')
        m = max(2, round(q/18)) if o.type != 'D' else 3
        zt = z1-2-min(18, .3*o.h) if o.type not in ('D','E') else (z0+z1)/2 if o.type == 'E' else None
        if zt: L.bx(u+1, u+q-1, zt-.5, zt+.5, -2.9, -1.6, 'frame', g, 'muntin')
        for i in range(1, m): L.bx(u+q*i/m-.45, u+q*i/m+.45, zt or z0+2, z1-2, -2.9, -1.6, 'frame', g, 'muntin')
        u += q
def glassdoor(L, a, b, z0, z1, g, n0=-4, n1=-2, fr=4, mat='frame', tag='door', rows=0):
    for r in ((a,b,z0,z0+fr+3),(a,b,z1-fr,z1),(a,a+fr,z0+fr+3,z1-fr),(b-fr,b,z0+fr+3,z1-fr)): L.bx(*r, n0, n1, mat, g, tag)
    L.bx(a+fr, b-fr, z0+fr+3, z1-fr, n0+.8, n0+1.2, 'glass', g, 'doorglass')
    for i in range(1, rows): z = z0+fr+3+(z1-z0-2*fr-3)*i/rows; L.bx(a+fr, b-fr, z-.5, z+.5, n0, n1, mat, g, tag)
def door(o):
    w = o.wall; L = Loc(w); g = f'door{o.lvl}'; a, b, z0, z1 = o.u-o.w/2, o.u+o.w/2, o.z0, o.z1
    if w.ext:
        for r in ((a-4.5,b+4.5,z1,z1+6),(a-4.5,a,z0,z1),(b,b+4.5,z0,z1)): L.bx(*r, 0, 1.4, 'trim', g, 'casing')
        if o.style == 'overhead':
            n = 8 if o.w > 150 else 4; h = o.h/4
            L.bx(a, b, z0, z1, -4, -2.6, 'garage', g, 'door')
            for r in range(4):
                for i in range(n):
                    u0, u1, y0, y1 = a+o.w*i/n+2.6, a+o.w*(i+1)/n-2.6, z0+r*h+2.6, z0+(r+1)*h-2.6
                    if r == 3: L.bx(u0, u1, y0, y1, -2.6, -2.3, 'glassd', g, 'doorglass'); 
                    for q in ((u0-1.6,u1+1.6,y0-1.6,y0),(u0-1.6,u1+1.6,y1,y1+1.6),(u0-1.6,u0,y0,y1),(u1,u1+1.6,y0,y1)): L.bx(*q, -2.6, -1.7, 'garage', g, 'door')
        elif o.style == 'slider':
            n = 4 if o.w > 120 else 2; q = o.w/n
            for i in range(n): glassdoor(L, a+i*q, a+(i+1)*q, z0, z1, g, *((-4,-2.4) if i%2 else (-2.4,-.8)))
        elif o.style == 'entry':
            q = o.w/2
            for i in (0, 1):
                u0, u1 = a+i*q+.3, a+(i+1)*q-.3; L.bx(u0, u1, z0, z1, -4.2, -3.2, 'entry', g, 'door'); fr = 5
                for r in ((u0,u1,z0,z0+9),(u0,u1,z1-5,z1),(u0,u0+fr,z0+9,z1-5),(u1-fr,u1,z0+9,z1-5),(u0+fr,u1-fr,z0+34,z0+40)): L.bx(*r, -3.2, -2.2, 'entry', g, 'door')
                L.bx(u0+fr, u1-fr, z0+40, z1-5, -3.2, -3, 'glassd', g, 'doorglass'); L.bx((u0+u1)/2-.5, (u0+u1)/2+.5, z0+40, z1-5, -3, -2.3, 'entry', g, 'door'); L.bx(u0+fr, u1-fr, z0+66, z0+67, -3, -2.3, 'entry', g, 'door')
                hx = u1-2.5 if i == 0 else u0+2.5; L.bx(hx-.6, hx+.6, z0+34, z0+50, -2.2, -.4, 'frame', g, 'door')
        elif 'STEEL' in o.note: L.bx(a, b, z0, z1, -3.5, -2, 'trim', g, 'door')
        else: glassdoor(L, a+.3, b-.3, z0, z1, g, -3.8, -2.2, 5, 'frame', rows=2)
        L.bx(a, b, z0-2, z0+.6, -5.5, 1, 'cap', g, 'sill')
    elif o.style != 'cased':
        if o.style == 'bifold':
            for i in range(4): L.bx(a+o.w*i/4+.3, a+o.w*(i+1)/4-.3, z0+.5, z1-.5, -w.t/2-.7, -w.t/2+.7, 'door', g, 'door')
        else:
            for h, e, op in o.leaves():
                x0, x1, y0, y1 = min(h[0],op[0]), max(h[0],op[0]), min(h[1],op[1]), max(h[1],op[1])
                if x1-x0 < .1: s = 1 if e[0] > h[0] else -1; x0, x1 = sorted((h[0], h[0]+s*1.4))
                else: s = 1 if e[1] > h[1] else -1; y0, y1 = sorted((h[1], h[1]+s*1.4))
                bx(x0, y0, z0+.5, x1, y1, z1-.5, 'door', g, 'door')
    if not w.ext or o.style == 'cased':
        for n0, n1 in ((0,.7),(-w.t-.7,-w.t)):
            for r in ((a-3,b+3,z1,z1+3),(a-3,a,z0,z1),(b,b+3,z0,z1)): L.bx(*r, n0, n1, 'trimi', g, 'casing')
for o in OPS: (window if o.kind == 'window' else door)(o)
# ------------------------------------------------ roof
for p in PLANES:
    if p.grp in 'F' : bk = 'cedarp'
    else: bk = 'soffit'
    for v in p.vis: add(v, (0,0,p.c), (1,0,p.a), (0,1,p.b), (0,0,-ROOF_T), ('shingle',bk,'fascia'), 'roof'+p.grp, 'roof:'+p.name)
bx(*CHIM.bounds[:2], 0, *CHIM.bounds[2:], CHIM_TOP, 'stone', 'chim', 'chimney'); x0,y0,x1,y1 = CHIM.bounds; bx(x0-3,y0-3,CHIM_TOP,x1+3,y1+3,CHIM_TOP+5,'cap','chim','chimney'); bx(x0+8,y0+15,CHIM_TOP+5,x1-8,y1-15,CHIM_TOP+18,'cap','chim','chimney')
# ------------------------------------------------ porches and site
slab(PORCH_F, -18, PORCH_Z, 'conc', 'site', 'porch'); slab(PORCH_R, -18, PORCH_Z, 'conc', 'site', 'porch'); slab(PATIO, -18, PATIO_Z, 'paver', 'site', 'patio')
for s, z in zip(STEPS_F, (-7.3, -12.6)): slab(s, -18, z, 'conc', 'site', 'step')
slab(box(ft(47), ft(56), ft(56), ft(57)), -18, -7.3, 'conc', 'site', 'step'); slab(box(ft(47), ft(57), ft(56), ft(58)), -18, -12.6, 'conc', 'site', 'step')
slab(WALK, -19, -17, 'conc', 'site', 'walk'); slab(DRIVE, -20, -15, 'conc', 'site', 'drive'); slab(box(ft(72),ft(44),ft(76),ft(47.5)), -18, PATIO_Z, 'conc', 'site', 'step'); slab(box(ft(72),ft(47.5),ft(76),ft(48.5)), -18, -11, 'conc', 'site', 'step'); slab(box(ft(97.5),ft(27),ft(101.5),ft(30.5)), -20, PAD_Z, 'conc', 'site', 'step')
slab(box(ft(76.5),ft(26.08),ft(79.5),ft(27)), SLAB_G, -7, 'conc', 'base', 'step')
for cs, base in ((COLS_F, True), (COLS_R, False)):
    for x, y in cs:
        if base: bx(x-9,y-9,-2,x+9,y+9,34,'stone','porch','column'); bx(x-10,y-10,34,x+10,y+10,36.5,'cap','porch','column')
        else: bx(x-6.5,y-6.5,-2,x+6.5,y+6.5,6,'trim','porch','column')
        bx(x-4.5,y-4.5,36.5 if base else 6,x+4.5,y+4.5,106,'trim','porch','column'); bx(x-6,y-6,102,x+6,y+6,106,'trim','porch','column')
bx(ft(36.3),ft(4.2),106,ft(56),ft(5),118.5,'trim','porch','beam'); bx(ft(42.2),ft(55),104,ft(70.9),ft(55.8),116.5,'trim','porch','beam')
for x in (36.3, 55.7): add(Polygon([(ft(4.2),118),(ft(9.95),118),(ft(9.95),PS_F-8+.25*(ft(5.95))),(ft(4.2),PS_F-8+.25*ft(.2))]),(ft(x),0,0),(0,1,0),(0,0,1),(4,0,0),'trim','porch','beam')
for x in (42.3, 70.4): add(Polygon([(ft(46),116),(ft(55.8),116),(ft(55.8),PS_R-8+.25*ft(.2)),(ft(46),PS_R-8+.25*ft(10))]),(ft(x),0,0),(0,1,0),(0,0,1),(4,0,0),'siding','porch','beam')
m = 5/12; xm = ft(42); add(Polygon([(ft(37.4),118),(ft(46.6),118),(xm,PS_F-8+m*ft(4.8)-1)]),(0,ft(4.05),0),(1,0,0),(0,0,1),(0,3,0),'cedar','cedar','cedar')
for x, z, y in ((38.3,74,10),(45.7,74,10)): bx(ft(x)-3,ft(y)-7,z,ft(x)+3,ft(y),z+14,'lamp','lamp','lamp')
for x in (72.9, 92.0): bx(ft(x)-3,ft(2)-7,60,ft(x)+3,ft(2),74,'lamp','lamp','lamp')
for a in ((49,8.6,'b'),): 
    x, y = ft(a[0]), ft(a[1]); bx(x,y-9,14,x+60,y+9,16.5,'walnut','furn1','bench'); bx(x,y+7,16,x+60,y+9,36,'walnut','furn1','bench'); [bx(q,y-8,-2,q+3,y+8,14,'walnut','furn1','bench') for q in (x+2,x+55)]
# ------------------------------------------------ stair and guards
S = STAIR; x1a, x1b = S['x1']; x2a, x2b = S['x2']
for k in range(1, 9): bx(x1a, S['y0']-(k-1)*TREAD, 0, x1b, S['y0']-k*TREAD, k*RISE, ('oak','oak','trimi'), 'stair', 'stair')
bx(S['land'][0], S['land'][1], S['zl']-11, S['land'][2], S['land'][3], S['zl'], ('oak','oak','trimi'), 'stair', 'stair')
for k in range(1, 9): z = S['zl']+k*RISE; bx(x2a, S['y1']+(k-1)*TREAD, z-RISE-6, x2b, S['y1']+k*TREAD, z, ('oak','oak','trimi'), 'stair', 'stair')
def guard(p, q, z, z2=None, grp='stair'):
    (xa,ya),(xb,yb) = p, q; L = math.dist(p, q); n = max(1, round(L/4.4)); z2 = z if z2 is None else z2
    for i in range(n+1):
        f = i/n; x, y, zz = xa+(xb-xa)*f, ya+(yb-ya)*f, z+(z2-z)*f; r = 1.8 if i in (0, n) else .3; bx(x-r, y-r, zz, x+r, y+r, zz+GUARD_H-1, 'walnut' if r > 1 else 'frame', grp, 'guard')
    if ya == yb: add(Polygon([(xa,z+GUARD_H-2),(xb,z2+GUARD_H-2),(xb,z2+GUARD_H),(xa,z+GUARD_H)]),(0,ya-1.2,0),(1,0,0),(0,0,1),(0,2.4,0),'walnut',grp,'guard')
    else: add(Polygon([(ya,z+GUARD_H-2),(yb,z2+GUARD_H-2),(yb,z2+GUARD_H),(ya,z+GUARD_H)]).buffer(0),(xa-1.2,0,0),(0,1,0),(0,0,1),(2.4,0,0),'walnut',grp,'guard')
for p, q in GUARDS: guard(p, q, F2)
xw = ft(52.0); guard((xw,S['y1']),(xw,S['y0']), S['zl']+RISE*.5, F2)
# ------------------------------------------------ furniture parts: local x across, y from back to front, z up
def parts(k, w, d):
    a, b = w/2, d/2; R = []; r = lambda *q: R.append(q)
    if k == 'bed': r(-a-1,-b,0,a+1,-b+3,46,'walnut'); r(-a,-b+3,7,a,b,13,'walnut'); r(-a+1,-b+3,13,a-1,b-1,23,'linen'); r(-a,-b+30,14,a,b,25,'blue'); [r(s*a*.5-14,-b+5,23,s*a*.5+14,-b+20,28,'linen') for s in (-1,1)]
    elif k in ('night','console','dresser','media'): h = {'night':22,'console':34,'dresser':34,'media':22}[k]; r(-a,-b,3,a,b,h,'walnut'); 
    elif k == 'sofa': r(-a,-b,4,a,b,17,'sofa'); r(-a,-b,17,a,-b+9,32,'sofa'); r(-a,-b,17,-a+8,b,24,'sofa'); r(a-8,-b,17,a,b,24,'sofa')
    elif k == 'lounge': r(-a,-b,5,a,b,16,'tan'); r(-a,-b,16,a,-b+7,31,'tan'); r(-a,-b,16,-a+5,b,23,'tan'); r(a-5,-b,16,a,b,23,'tan')
    elif k == 'coffee': r(-a,-b,14,a,b,17,'walnut'); [r(i*(a-3)-1.5,j*(b-3)-1.5,0,i*(a-3)+1.5,j*(b-3)+1.5,14,'frame') for i in (-1,1) for j in (-1,1)]
    elif k == 'round': 
        r(-a*.7,-b,27,a*.7,b,29,'walnut'); r(-a,-b*.7,27,a,b*.7,29,'walnut'); r(-4,-4,0,4,4,27,'walnut'); r(-12,-12,0,12,12,2,'walnut')
        for x, y in ((0,-42),(0,42),(-42,0),(42,0)): r(x-9,y-9,16,x+9,y+9,18,'tan'); r(x-(9 if not x else (9 if x<0 else -7)),y-(9 if not y else (9 if y<0 else -7)),18,x+(9 if not x else (-7 if x<0 else 9)),y+(9 if not y else (-7 if y<0 else 9)),35,'tan'); r(x-7,y-7,0,x+7,y+7,16,'walnut')
    elif k == 'dining':
        r(-a+6,-b,27,a-6,b,29.5,'walnut'); [r(i*(a-10)-2,j*(b-6)-2,0,i*(a-10)+2,j*(b-6)+2,27,'walnut') for i in (-1,1) for j in (-1,1)]
        for i in (-1,1):
            for y in (-b+14,-b*.25-2,b*.25+2,b-14): r(i*(a+2)-9,y-9,16,i*(a+2)+9,y+9,18,'tan'); q = i*(a+10); r(min(q,q+2*i),y-9,18,max(q,q+2*i),y+9,37,'tan'); r(i*(a+2)-7,y-7,0,i*(a+2)+7,y+7,16,'walnut')
    elif k == 'desk': r(-a,-b,27,a,b,29.5,'walnut'); r(-a,-b,0,-a+16,b,27,'walnut'); r(a-2,-b,0,a,b,27,'walnut'); r(-12,-3,29.5,12,-1.5,46,'frame')
    elif k == 'chair': r(-10,-10,15,10,10,18,'tan'); r(-10,-12,18,10,-9,36,'tan'); r(-8,-8,0,8,8,15,'frame')
    elif k == 'stool': r(-8,-8,24,8,8,26,'walnut'); r(-6,-6,0,6,6,24,'frame')
    elif k == 'counter': r(-a,-b,0,a,b-1,35,'cab'); r(-a,-b,35,a,b,36.5,'top')
    elif k == 'kisland': r(-a+2,-b+2,0,a-2,b-2,35,'cabd'); r(-a,-b,35,a,b,37,'top')
    elif k == 'sink': r(-a,-b+4,36.6,a,b-3,37,'steel'); r(-.8,-b+1,37,.8,-b+3,49,'steel')
    elif k == 'range': r(-a,-b,0,a,b,36.8,'steel'); r(-a,-b,66,a,b-8,72,'steel'); r(-10,-b,72,10,-b+14,120,'steel')
    elif k == 'fridge': r(-a,-b,0,a,b,72,'steel')
    elif k == 'island': r(-a,-b,0,a,b,34,'cab'); r(-a,-b,34,a,b,35.5,'top')
    elif k == 'shelf': [r(-a,-b,z,a,b,z+1,'cab') for z in (3,18,34,50,66,82)]; [r(x,-b,3,x+1,b,83,'cab') for x in (-a,0,a-1)]
    elif k == 'bench': r(-a,-b,0,a,b,18,'cab')
    elif k == 'lockers': r(-a,-b,0,a,b,18,'cab'); r(-a,-b,18,a,-b+2,80,'cab'); r(-a,-b,66,a,b-4,80,'cab'); [r(-a+w*i/4-.5,-b,18,-a+w*i/4+.5,b-4,66,'cab') for i in range(1,4)]
    elif k in ('vanity','vanity2'): r(-a,-b,4,a,b-1,33,'cabd'); r(-a,-b,33,a,b,34.5,'top'); r(-a,-b,44,a,-b+1,78,'mirror')
    elif k == 'wc': r(-9,-b,14,9,-b+8,30,'white'); r(-7,-b+6,0,7,b,16,'white')
    elif k == 'tub': r(-a,-b,0,a,b,3,'white'); r(-a,-b,3,a,-b+3,23,'white'); r(-a,b-3,3,a,b,23,'white'); r(-a,-b+3,3,-a+3,b-3,23,'white'); r(a-3,-b+3,3,a,b-3,23,'white')
    elif k == 'tub2': r(-a,-b,0,a,b,3,'white'); r(-a,b-3,3,a,b,18,'white'); r(-a,-b,3,-a+3,b-3,18,'white'); r(a-3,-b,3,a,b-3,18,'white'); r(-a,-b,18,a,-b+.6,96,'tile')
    elif k == 'shower': r(-a,-b,0,a,b,1,'tile'); r(-a,b-.5,1,a-28,b,78,'glass'); r(a-.5,-b,1,a,b,78,'glass')
    elif k == 'washer': r(-a,-b,0,a,b,38,'white'); r(-9,b,12,9,b+.6,30,'frame')
    elif k == 'ahu': r(-a,-b,0,a,b,66,'steel')
    elif k == 'wheater': r(-a,-b,0,a,b,58,'white')
    elif k == 'fire': r(-HEARTH[2]/2,b,8,HEARTH[2]/2,b+.8,42,'soot'); r(-a,-b,50,a,b+6,56,'walnut'); r(-HEARTH[0]/2,b,0,HEARTH[0]/2,b+HEARTH[1],1.2,'cap')
    elif k == 'car':
        c = 'car'; r(-a+2,-b+2,9,a-2,b-2,33,c); r(-a+4,-b,12,a-4,b,26,c); r(-a+7,-b+20,33,a-7,b-62,52,'glassc'); r(-a+8,-b+28,52,a-8,b-74,54.5,c)
        for i in (-1,1):
            for y in (-b+36,b-36): r(i*(a-5)-4.5,y-13,0,i*(a-5)+4.5,y+13,26,'tire')
        r(-a+7,b-.5,22,-a+18,b+.4,27,'lampc'); r(a-18,b-.5,22,a-7,b+.4,27,'lampc')
    return R
ROT = {'n':0,'w':1,'s':2,'e':3}
def rot(x, y, o): return [(x,y),(-y,x),(-x,-y),(y,-x)][ROT[o]]
CARS = ['carA','carB','carC']; nc = 0
for f in FURN:
    k, l, x, y, w, d, o = f; z = F1 if l == 1 else F2; z = SLAB_G if k == 'car' else z
    for q in parts(k, w, d):
        (xa,ya),(xb,yb) = rot(q[0],q[1],o), rot(q[3],q[4],o); m = q[6] if q[6] != 'car' else CARS[nc%3]; bx(x+xa, y+ya, z+q[2], x+xb, y+yb, z+q[5], m, f'furn{l}', 'furn:'+k)
    nc += k == 'car'
# ------------------------------------------------ faces
def faces(sol):
    O, U, V, D = map(np.array, (sol['O'], sol['U'], sol['V'], sol['D'])); n = np.cross(U, V); fl = np.dot(n, D) > 0   # front must face away from D
    R = [np.array([O+u*U+v*V for u, v in r]) for r in sol['r']]; n = n/np.linalg.norm(n); n = -n if fl else n
    yield R, n, sol['m'][0]; yield [r+D for r in R], -n, sol['m'][1]
    for i, r in enumerate(R):
        p = Polygon([(a, b) for a, b in sol['r'][i]]); s = (1 if p.exterior.is_ccw else -1)*(1 if i == 0 else -1); k = len(r)
        for j in range(k):
            a, b = r[j], r[(j+1)%k]; e = b-a; m = np.cross(e, np.cross(U, V))*s; m = m-np.dot(m, D)/np.dot(D, D)*D; L = np.linalg.norm(m)
            if L > 1e-9: yield [np.array([a, b, b+D, a+D])], m/L, sol['m'][2]
if __name__ == '__main__':
    import collections; print(len(SOL), collections.Counter(s['g'] for s in SOL)); print(sum(1 for s in SOL for _ in faces(s)))
