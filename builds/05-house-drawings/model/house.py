"""The one model of the house. Units: inches. x = east, y = north (rear), z = up. Front faces south.
All sheets, schedules, checks and the 3D film read this file. Feet are used for input only (ft())."""
from shapely.geometry import Polygon, box, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import math
def ft(v): return round(v * 12, 3)
def P(*pts): return Polygon([(ft(a), ft(b)) for a, b in pts])
def fmt(i, sixteenth=False):
    """12.5 -> 1'-0 1/2\" """
    s = '-' if i < -0.01 else ''; q = math.floor(abs(i) * 2 + .5 + 1e-6); f, r = divmod(q, 24); w, h = divmod(r, 2)
    return f"{s}{f}'-{w}{' 1/2' if h else ''}\""
# ---------------------------------------------------------------- levels
GRADE, SLAB_G, F1, C1, F2, C2 = -18, -14, 0, 120, 136, 244
TE, TI = 6.0, 4.5                      # exterior / interior wall thickness
ROOF_T = 8.0                           # roof thickness, measured vertically
SPRING2, SPRING1 = C2 + ROOF_T, C1 + ROOF_T
NOTE = "CONCEPT DESIGN. NOT FOR CONSTRUCTION. A LICENSED ARCHITECT MUST REVIEW IT."
# ---------------------------------------------------------------- program (step 1: rooms and target areas in sq ft, before the walls)
PROGRAM = [  # level, room, target, neighbours (bubble plan)
 (1,'FOYER',125,'STUDY,GALLERY'),(1,'STUDY',200,'FOYER'),(1,'GREAT ROOM',330,'GALLERY,BREAKFAST'),(1,'BREAKFAST',195,'KITCHEN,GREAT ROOM'),
 (1,'KITCHEN',270,'BREAKFAST,PANTRY,MUDROOM'),(1,'PANTRY',30,'KITCHEN'),(1,'DINING ROOM',205,'SERVERY'),(1,'PRIMARY BEDROOM',330,'VESTIBULE'),
 (1,'PRIMARY BATH',150,'VESTIBULE'),(1,'PRIMARY CLOSET',180,'VESTIBULE'),(1,'LAUNDRY',100,'MUDROOM'),(1,'MUDROOM',80,'KITCHEN,GARAGE,LAUNDRY'),
 (1,'POWDER',33,'SERVERY'),(1,'3-CAR GARAGE',800,'MUDROOM'),
 (2,'BEDROOM 2',190,'UPPER HALL'),(2,'BEDROOM 3',185,'UPPER HALL'),(2,'BEDROOM 4',240,'UPPER HALL'),(2,'BATH 2',80,'UPPER HALL'),(2,'BATH 3',70,'UPPER HALL'),(2,'LOFT',190,'UPPER HALL')]
# ---------------------------------------------------------------- footprints (exterior faces)
MAIN = P((21,6),(36,6),(36,10),(56,10),(56,6),(71,6),(71,46),(21,46))
WING = P((0,14),(4,14),(4,12),(16,12),(16,14),(21,14),(21,52),(0,52))
SERV = P((71,27),(93,27),(93,44),(71,44))
GAR  = P((71,2),(93,2),(93,4),(106,4),(106,27),(71,27))
FOOT1 = unary_union([MAIN, WING, SERV, GAR]); COND1 = unary_union([MAIN, WING, SERV]); FOOT2 = MAIN
OPEN_BELOW = box(ft(21.5), ft(29), ft(42), ft(45.5)); WELL = box(ft(48.1), ft(10.5), ft(55.9), ft(21.5))
# ---------------------------------------------------------------- walls
class Wall:
    def __init__(s, id, lvl, ax, c0, c1, a, b, ext=False, out=0, rated=False):
        s.id, s.lvl, s.ax, s.c0, s.c1, s.a, s.b, s.ext, s.out, s.rated = id, lvl, ax, c0, c1, a, b, ext, out, rated; s.ops = []
    @property
    def rect(s): return box(s.a, s.c0, s.b, s.c1) if s.ax == 'h' else box(s.c0, s.a, s.c1, s.b)
    @property
    def t(s): return s.c1 - s.c0
    @property
    def face(s): return s.c0 if s.out < 0 else s.c1      # exterior face coordinate
    def has(s, c, u): return s.c0 - .6 <= c <= s.c1 + .6 and s.a <= u <= s.b
WALLS = []
def ext_walls(poly, lvl):
    c = list(poly.exterior.coords)[:-1]
    if not poly.exterior.is_ccw: c.reverse()
    c = [p for i, p in enumerate(c) if abs((p[0]-c[i-1][0])*(c[(i+1)%len(c)][1]-p[1])-(p[1]-c[i-1][1])*(c[(i+1)%len(c)][0]-p[0])) > 1e-6]
    n = len(c)
    turn = lambda i: (c[i][0]-c[i-1][0])*(c[(i+1)%n][1]-c[i][1])-(c[i][1]-c[i-1][1])*(c[(i+1)%n][0]-c[i][0])   # >0 convex
    for i in range(n):
        p, q = c[i], c[(i+1)%n]; cp, cq = turn(i) > 0, turn((i+1)%n) > 0
        if abs(p[1]-q[1]) < 1e-6:                         # h wall runs through convex corners, and fills reflex corners
            s = 1 if q[0] > p[0] else -1; a, b = (p[0], q[0]) if s > 0 else (q[0], p[0]); ca, cb = (cp, cq) if s > 0 else (cq, cp)
            a -= 0 if ca else TE; b += 0 if cb else TE; y = p[1]
            WALLS.append(Wall(f'X{lvl}{len(WALLS)+1:02d}', lvl, 'h', *( (y, y+TE) if s > 0 else (y-TE, y)), a, b, True, -s))
        else:
            s = 1 if q[1] > p[1] else -1; a, b = (p[1], q[1]) if s > 0 else (q[1], p[1]); ca, cb = (cp, cq) if s > 0 else (cq, cp)
            a += TE if ca else 0; b -= TE if cb else 0; x = p[0]
            WALLS.append(Wall(f'X{lvl}{len(WALLS)+1:02d}', lvl, 'v', *( (x-TE, x) if s > 0 else (x, x+TE)), a, b, True, s))
ext_walls(FOOT1, 1)
def V(l, x, y0, y1, t=TI): WALLS.append(Wall(f'N{l}{len(WALLS)+1:02d}', l, 'v', ft(x)-t/2, ft(x)+t/2, ft(y0), ft(y1)))
def H(l, y, x0, x1, t=TI): WALLS.append(Wall(f'N{l}{len(WALLS)+1:02d}', l, 'h', ft(y)-t/2, ft(y)+t/2, ft(x0), ft(x1)))
# 6 in. walls between the volumes
V(1,21.25,14,46,6); V(1,70.75,6.5,44,6); H(1,27.25,71,92.5,6)
for w in WALLS[-3:]: w.rated = w.c0 == ft(27) 
WALLS[-2].rated = True
# primary suite
H(1,35,.5,21); H(1,22.8,.5,21); V(1,16.6,22.8,35); V(1,12.4,22.8,28.8); H(1,28.8,12.4,16.6); V(1,6.8,22.8,25.4); H(1,25.4,6.8,12.4)
# study, gallery, stair, servery, powder, pantry
H(1,21.5,21.5,35.99); V(1,35.8,10.5,24.19); H(1,24,21.5,35.99); V(1,28.6,21.5,24); H(1,29,21.5,34)
V(1,48,10.5,21.69); V(1,56,10.5,21.5); H(1,21.5,51.9,70.5); V(1,52,14.5,21.5); V(1,61.2,21.5,29); V(1,66.3,21.5,29); H(1,29,61.01,70.5)
# service wing
H(1,35.5,71,92.5); V(1,82,27.5,35.5); V(1,84,35.5,43.5)
ext_walls(FOOT2, 2)
H(2,20.3,21.5,35.8); H(2,22.7,21.5,35.8); V(2,32.2,20.3,22.7); V(2,35.8,10.5,29.19); H(2,29,21.5,35.8)
V(2,56,10.5,21.69); H(2,21.5,56,70.5); H(2,19,61.81,70.5); V(2,62,19,21.5); V(2,60.6,21.5,29); H(2,29,53.81,70.5); V(2,54,29,45.5); H(2,31.6,60.81,70.5); V(2,61,29,31.6)
# ---------------------------------------------------------------- openings
WTYPES = {  # w, h, style, units, net clear opening of one unit (w, h)
 'A':(108,66,'FIXED CENTRE + 2 CASEMENTS',3,(30,60)), 'B':(72,60,'TWIN CASEMENT',2,(30,54)), 'C':(36,60,'CASEMENT',1,(30,54)),
 'D':(48,24,'AWNING',1,(42,10)), 'E':(48,36,'TWIN CASEMENT',2,(18,30)), 'F':(48,60,'FIXED',1,(0,0)),
 'G':(72,48,'TWIN CASEMENT',2,(30,42)), 'H':(36,48,'CASEMENT',1,(30,42)), 'J':(108,60,'FIXED CENTRE + 2 CASEMENTS',3,(30,54))}
class Op:
    def __init__(s, kind, lvl, ax, c, u, w, h, sill=0, **k):
        s.kind, s.lvl, s.ax, s.c, s.u, s.w, s.h, s.sill = kind, lvl, ax, ft(c), ft(u), w, h, sill
        s.style = k.get('style', ''); s.hinge = k.get('hinge', -1); s.swing = k.get('swing', 1); s.type = k.get('type'); s.note = k.get('note', ''); s.tag = None; s.id = None; s.wall = None
        s.base = (F1 if lvl == 1 else F2); s.slab = k.get('slab')
    @property
    def z0(s): return s.base + s.sill
    @property
    def z1(s): return s.z0 + s.h
    @property
    def rect(s):
        w = s.wall; return box(s.u-s.w/2, w.c0, s.u+s.w/2, w.c1) if s.ax == 'h' else box(w.c0, s.u-s.w/2, w.c1, s.u+s.w/2)
    def leaves(s):
        """swinging leaves: (hinge point, closed end, open end). swing = +1 opens to +c side"""
        if s.style not in ('swing','pair','entry'): return []
        w = s.wall; c = w.c1 if s.swing > 0 else w.c0; L = s.w if s.style == 'swing' else s.w/2; out = []
        for hs in ([s.hinge] if s.style == 'swing' else [-1, 1]):
            h = s.u + hs*s.w/2; e = h - hs*L; o = c + s.swing*L
            out.append(((h,c),(e,c),(h,o)) if s.ax == 'h' else ((c,h),(c,e),(o,h)))
        return out
    def sweep(s):
        out = []
        for h, e, o in s.leaves():
            r = math.dist(h, e); a0 = math.atan2(e[1]-h[1], e[0]-h[0]); a1 = math.atan2(o[1]-h[1], o[0]-h[0]); d = (a1-a0+math.pi) % (2*math.pi)-math.pi
            out.append(Polygon([h]+[(h[0]+r*math.cos(a0+d*i/16), h[1]+r*math.sin(a0+d*i/16)) for i in range(17)]))
        return out
OPS = []
def W(l, ax, c, u, ty, sill, note=''): w, h, st, *_ = WTYPES[ty]; OPS.append(Op('window', l, ax, c, u, w, h, sill, type=ty, style=st, note=note))
def D(l, ax, c, u, w, style='swing', hinge=-1, swing=1, h=84, note='', slab=None): OPS.append(Op('door', l, ax, c, u, w, h, 0, style=style, hinge=hinge, swing=swing, note=note, slab=slab))
# doors, first floor (101...)
D(1,'h',10,42,72,'entry',swing=1,h=96,note='EGRESS DOOR. INSULATED WOOD, GLASS')
D(1,'v',35.8,14.5,60,'pair',swing=-1,h=96,note='GLASS, 10-LITE')
D(1,'h',21.5,25,60,'bifold',swing=-1,h=84)
D(1,'h',24,32.2,60,'bifold',swing=1,h=84)
D(1,'v',21.25,26.5,36,'swing',hinge=1,swing=-1)
D(1,'h',35,19,34,'swing',hinge=1,swing=1)
D(1,'v',16.6,31.6,32,'swing',hinge=1,swing=-1)
D(1,'h',28.8,14.6,28,'swing',hinge=1,swing=-1)
D(1,'h',25.4,9.6,48,'bifold',swing=1)
D(1,'h',22.8,19,32,'swing',hinge=1,swing=-1)
D(1,'v',21,48.6,36,'swing',hinge=1,swing=-1,h=96,note='FULL GLASS, TEMPERED')
D(1,'h',46,31.75,144,'slider',h=96,note='4-PANEL, TEMPERED')
D(1,'h',46,48,96,'slider',h=96,note='2-PANEL, TEMPERED')
D(1,'h',21.5,54,28,'swing',hinge=1,swing=1,note='STORAGE BELOW STAIR')
D(1,'v',61.2,27,30,'swing',hinge=1,swing=1)
D(1,'h',29,68.5,28,'swing',hinge=-1,swing=-1)
D(1,'v',70.75,31.6,36,'swing',hinge=1,swing=1)
D(1,'h',27.25,78,36,'swing',hinge=-1,swing=1,h=80,note='20-MIN, SELF-CLOSING, SELF-LATCHING')
D(1,'h',35.5,79.6,32,'swing',hinge=-1,swing=1)
D(1,'v',82,33.6,30,'swing',hinge=1,swing=1)
D(1,'v',84,37.6,30,'swing',hinge=-1,swing=1)
D(1,'h',44,74,36,'swing',hinge=-1,swing=-1,h=84,note='HALF GLASS, TEMPERED')
D(1,'h',2,82,192,'overhead',h=96,slab=SLAB_G,note='WOOD, INSULATED, GLASS TOP ROW')
D(1,'h',4,99.5,108,'overhead',h=96,slab=SLAB_G,note='WOOD, INSULATED, GLASS TOP ROW')
D(1,'h',27,99.5,36,'swing',hinge=1,swing=-1,h=84,slab=SLAB_G,note='EXTERIOR, STEEL')
D(1,'h',21.5,58.6,48,'cased',h=96)
# doors, second floor (201...)
D(2,'v',35.8,17.9,32,'swing',hinge=1,swing=-1)
D(2,'h',20.3,26.5,72,'bifold',swing=-1)
D(2,'v',35.8,21.5,20,'swing',hinge=-1,swing=1)
D(2,'v',35.8,26.9,32,'swing',hinge=1,swing=-1)
D(2,'h',21.5,58.4,32,'swing',hinge=-1,swing=-1)
D(2,'h',19,66.3,72,'bifold',swing=-1)
D(2,'v',60.6,27,30,'swing',hinge=1,swing=1)
D(2,'h',29,58.2,32,'swing',hinge=-1,swing=1)
D(2,'h',31.6,65.8,72,'bifold',swing=1)
# windows
for a in [(1,'h',6,28.5,'A',30),(1,'v',21,10,'C',36),(1,'h',6,63.5,'A',30),(1,'h',12,10,'E',60),(1,'v',0,38.2,'C',36),(1,'v',0,48.4,'C',36),(1,'v',0,31.2,'D',72,'TEMPERED'),
          (1,'h',52,10.5,'J',36),(1,'h',46,62.3,'G',48),(1,'h',44,79.6,'H',48),(1,'h',44,88.5,'H',48),(1,'v',106,10,'H',48),(1,'v',106,20,'H',48),
          (2,'h',6,28.5,'B',24),(2,'h',6,63.5,'B',24),(2,'h',10,42,'B',24),(2,'h',10,49.9,'C',24,'TEMPERED'),(2,'h',10,53.5,'C',24,'TEMPERED'),(2,'v',21,9.6,'C',24),
          (2,'h',46,25.9,'F',24),(2,'h',46,31.75,'F',24),(2,'h',46,37.6,'F',24),(2,'h',46,48,'B',24),(2,'h',46,62.3,'B',24)]: W(*a)
nd = {1: 101, 2: 201}
for o in OPS:
    if o.slab is not None: o.base = o.slab
    if o.kind == 'door':
        o.id = str(nd[o.lvl]); nd[o.lvl] += 1
    else: o.id = o.type
    hit = [w for w in WALLS if w.lvl == o.lvl and w.ax == o.ax and w.has(o.c, o.u) and w.a <= o.u-o.w/2 and w.b >= o.u+o.w/2]
    o.wall = hit[0] if hit else None
    if o.wall: o.wall.ops.append(o)
# ---------------------------------------------------------------- rooms: polygons = footprint minus walls, split at open plan lines
SPLIT = {1:[((21.4,29),(56.2,29)),((42,29),(42,45.6)),((54,29),(54,45.6)),((56,21.4),(56,29)),((55.9,29),(61.2,29)),((35.9,21.5),(48.1,21.5)),((47.9,21.5),(52.1,21.5)),((51.9,14.6),(56.1,14.6)),((93,2.4),(93,27)),((35.8,24),(35.8,29.1))],
         2:[((35.9,29),(54,29)),((42,29),(42,45.6)),((48.1,10.4),(48.1,21.5)),((48.1,21.5),(56,21.5)),((35.9,21.5),(48.1,21.5)),((56,21.6),(56,29))]}
ROOMS = [ # level, name, point inside, floor finish, kind
 (1,'STUDY',(28,14),'WOOD','hab'),(1,'CLOSET',(24,22.8),'WOOD','clo'),(1,'COATS',(32,22.8),'WOOD','clo'),(1,'FOYER',(42,16),'TILE','hall'),(1,'GALLERY',(42,25),'WOOD','hall'),(1,'PASSAGE',(28,26),'WOOD','hall'),
 (1,'GREAT ROOM',(32,37),'WOOD','hab'),(1,'BREAKFAST',(48,37),'WOOD','hab'),(1,'KITCHEN',(60,37),'WOOD','kit'),(1,'DINING ROOM',(63,14),'WOOD','hab'),(1,'SERVERY',(58.5,25),'WOOD','hall'),
 (1,'POWDER',(64,25),'TILE','bath'),(1,'PANTRY',(68.5,24),'TILE','clo'),(1,'STAIR',(50,18),'WOOD','stair'),(1,'STORAGE',(54,19),'WOOD','clo'),
 (1,'PRIMARY BEDROOM',(10,43),'WOOD','hab'),(1,'PRIMARY BATH',(8,30),'TILE','bath'),(1,'W.C.',(14.5,25),'TILE','bath'),(1,'LINEN',(9.6,24),'TILE','clo'),(1,'VESTIBULE',(18.5,29),'WOOD','hall'),(1,'PRIMARY CLOSET',(10,19),'WOOD','clo'),
 (1,'MUDROOM',(76,32),'TILE','util'),(1,'LAUNDRY',(78,40),'TILE','util'),(1,'MECHANICAL',(88,31),'CONC.','util'),(1,'HOBBY ROOM',(89,40),'TILE','util'),(1,'3-CAR GARAGE',(82,14),'CONC.','gar'),(1,'GARAGE BAY 3',(99,14),'CONC.','gar'),
 (2,'BEDROOM 2',(28,13),'CARPET','hab'),(2,'CLOSET 2',(26,21.5),'CARPET','clo'),(2,'LINEN 2',(34,21.5),'WOOD','clo'),(2,'BATH 2',(28,26),'TILE','bath'),(2,'READING NOOK',(42,15),'WOOD','hall'),(2,'UPPER HALL',(45,25),'WOOD','hall'),
 (2,'EAST HALL',(58.4,25),'WOOD','hall'),(2,'STAIR WELL',(52,16),'WOOD','stair'),(2,'BEDROOM 3',(63,12),'CARPET','hab'),(2,'CLOSET 3',(66,20.2),'CARPET','clo'),(2,'BATH 3',(65,25),'TILE','bath'),
 (2,'LOFT',(48,38),'WOOD','hab'),(2,'OPEN TO BELOW',(32,37),'-','void'),(2,'BEDROOM 4',(62,40),'CARPET','hab'),(2,'CLOSET 4',(66,30.3),'CARPET','clo')]
def wall_union(l, openings=False):
    u = unary_union([w.rect for w in WALLS if w.lvl == l])
    return u.difference(unary_union([o.rect.buffer(.01, join_style=2) for o in OPS if o.lvl == l and o.wall])) if openings else u
def lside(p):   # largest inscribed axis-aligned size: bounds of the biggest rectangle on the room's own coordinate grid
    xs = sorted({round(c[0],2) for c in p.exterior.coords}); ys = sorted({round(c[1],2) for c in p.exterior.coords}); best = None; q = p.buffer(.05)
    for i, a in enumerate(xs):
        for b in xs[i+1:]:
            for j, c in enumerate(ys):
                for d in ys[j+1:]:
                    if (best is None or (b-a)*(d-c) > best[0]) and q.contains(box(a,c,b,d)): best = ((b-a)*(d-c), a, c, b, d)
    return best[1:]
class Room: pass
RM = []
for l in (1, 2):
    free = [FOOT1, FOOT2][l-1].difference(wall_union(l)); 
    cut = unary_union([LineString([(ft(a),ft(b)) for a,b in s]).buffer(.02) for s in SPLIT[l]]); free = free.difference(cut)
    parts = [g for g in free.geoms if g.area > 144]; used = set(); PARTS = parts
    for L, name, pt, fin, kind in ROOMS:
        if L != l: continue
        k = [i for i, g in enumerate(parts) if g.contains(Point(ft(pt[0]), ft(pt[1])))]
        r = Room(); r.lvl, r.name, r.fin, r.kind, r.pt = l, name, fin, kind, (ft(pt[0]), ft(pt[1])); r.poly = parts[k[0]] if k and k[0] not in used else None
        if k: used.add(k[0])
        if r.poly is not None:
            r.poly = r.poly.simplify(.05); r.area = r.poly.area/144; r.b = lside(r.poly); r.w, r.d = r.b[2]-r.b[0], r.b[3]-r.b[1]
        RM.append(r)
    if l == 1: LEFT1 = [g for i, g in enumerate(parts) if i not in used]
    else: LEFT2 = [g for i, g in enumerate(parts) if i not in used]
def room(n): return next(r for r in RM if r.name == n)
AREA1 = COND1.area/144; AREA2 = (FOOT2.area-OPEN_BELOW.area)/144; AREAG = GAR.area/144
# ---------------------------------------------------------------- stair: 18 risers, U shape
NR = 18; RISE = (F2-F1)/NR; TREAD = 10.5; SW = 3.7*12
FL1 = (ft(48.1)+1.35, ft(21.5)); LAND_Y = ft(21.5)-8*TREAD
STAIR = dict(x1=(ft(48.19), ft(51.81)), x2=(ft(52.19), ft(55.81)), y0=ft(21.5), y1=LAND_Y, land=(ft(48.19), ft(10.5), ft(55.81), LAND_Y), zl=9*RISE)
GUARDS = [((ft(48.1),ft(10.5)),(ft(48.1),ft(21.5))),((ft(48.1),ft(21.5)),(ft(52),ft(21.5))),((ft(36),ft(29)),(ft(42),ft(29))),((ft(42),ft(29)),(ft(42),ft(45.5)))]
GUARD_H = 38; HANDRAIL_H = 36; PORCH_Z, PATIO_Z, PAD_Z = -2, -5, -16; HEARTH = (72, 20, 42)      # hearth width, depth, fireplace opening width
# ---------------------------------------------------------------- furniture and fixtures: kind, level, cx, cy (ft), width, depth (in), facing
FURN = [(k, l, ft(x), ft(y), w, d, f) for k, l, x, y, w, d, f in [
 ('bed',1,4.1,43.3,78,86,'e'),('night',1,1.5,39.05,22,20,'e') ,('night',1,1.5,47.55,22,20,'e'),('lounge',1,14.2,49.2,32,32,'s'),('lounge',1,16.5,45.4,32,32,'w'),('dresser',1,20.05,41.7,72,20,'w'),
 ('tub',1,2.1,31.2,66,32,'e'),('shower',1,3.55,25.25,71.5,54,'n'),('vanity2',1,9.0,33.85,84,22,'s'),('wc',1,14.5,24.16,20,28,'n'),
 ('island',1,9.6,17.6,84,32,'n'),('shelf',1,1.3,17.8,78,18,'e'),('shelf',1,8.5,22,180,14,'s'),('bench',1,10,13.3,72,18,'n'),
 ('desk',1,28.4,12.6,72,34,'n'),('chair',1,28.4,10.0,24,24,'n'),('chair',1,26.6,15.4,24,24,'s'),('chair',1,30.2,15.4,24,24,'s'),('shelf',1,22.15,17.2,84,14,'e'),
 ('fire',1,22.7,37.3,84,29,'e'),('sofa',1,34,33.2,92,38,'n'),('sofa',1,37.9,38.6,84,38,'w'),('lounge',1,29.6,41.7,32,32,'s'),('lounge',1,34.2,42.2,32,32,'s'),('coffee',1,32.6,37.6,52,30,'n'),
 ('round',1,47.8,37,60,60,'n'),
 ('counter',1,60.2,44.45,148,25,'s'),('sink',1,62.3,44.45,33,22,'s'),('counter',1,69.45,40.85,111,25,'w'),('range',1,69.4,39.4,36,27,'w'),('fridge',1,69.1,34.6,38,33,'w'),('kisland',1,62.3,37.3,96,42,'w'),
 ('stool',1,59.7,34.7,16,16,'e'),('stool',1,59.7,36.5,16,16,'e'),('stool',1,59.7,38.2,16,16,'e'),('stool',1,59.7,40,16,16,'e'),
 ('dining',1,63.5,13.6,48,96,'n'),('console',1,69.7,13.6,72,18,'w'),
 ('wc',1,64.75,22.85,20,28,'n'),('vanity',1,62.46,22.55,24,20,'n'),('shelf',1,69.95,23.9,52,13,'w'),
 ('lockers',1,74.5,34.5,78,18,'s'),('washer',1,77.2,42.2,28,30,'s'),('washer',1,81.9,42.2,28,30,'s'),('counter',1,83,38.9,0,0,'w'),('ahu',1,86.5,29.4,30,30,'n'),('wheater',1,90.8,29.2,24,24,'n'),('desk',1,89.6,41.9,60,26,'s'),
 ('car',1,77.2,14.4,74,186,'s'),('car',1,86.8,14.4,74,186,'s'),('car',1,99.5,15,74,186,'s'),
 ('bed',2,23.2+1.9,13.9,64,84,'e'),('night',2,22.4,10.4,20,18,'e'),('night',2,22.4,17.4,20,18,'e'),('dresser',2,34.6,12,54,20,'w'),
 ('tub2',2,22.9,25.45,60,32,'e'),('wc',2,25.95,24.05,20,28,'n'),('vanity2',2,30.4,23.8,60,21,'n'),
 ('lounge',2,38.6,13,32,32,'e'),('lounge',2,45.4,13,32,32,'w'),('coffee',2,42,14,30,30,'n'),
 ('bed',2,66.9,13.9,64,84,'w'),('night',2,69.6,10.4,20,18,'w'),('night',2,69.6,17.4,20,18,'w'),('dresser',2,57.2,11.5,54,20,'e'),
 ('tub2',2,69.1,24.2,60,32,'w'),('wc',2,65.4,22.85,20,28,'n'),('vanity',2,62.4,22.6,34,21,'n'),
 ('sofa',2,48.2,34.2,92,38,'n'),('coffee',2,48.2,37.6,48,26,'n'),('media',2,48,44.7,84,18,'s'),
 ('bed',2,66.7,38.6,78,86,'w'),('night',2,69.6,34.48,22,18,'w'),('night',2,69.6,42.72,22,18,'w'),('dresser',2,55.2,38.6,72,20,'e'),('lounge',2,57.4,43.4,32,32,'e')] if w]
def frect(f):
    k, l, x, y, w, d, o = f; a, b = (w, d) if o in 'ns' else (d, w); return box(x-a/2, y-b/2, x+a/2, y+b/2)
CHIM = box(ft(21.5), ft(35.3), ft(23.9), ft(39.3)); CHIM_TOP = 424
# ---------------------------------------------------------------- roof: gables over rectangles
class Plane:
    def __init__(s, name, grp, poly, a, b, c, pitch): s.name, s.grp, s.poly, s.a, s.b, s.c, s.pitch = name, grp, poly, a, b, c, pitch
    def z(s, x, y): return s.a*x+s.b*y+s.c
PLANES = []; RIDGES = []
def gable(name, grp, x0, y0, x1, y1, ridge, pitch, spring, ov=(16,12,12,12)):
    """ridge 'x' or 'y'. ov = overhang (eaves, low rake, high rake, -)"""
    x0, y0, x1, y1 = map(ft, (x0, y0, x1, y1)); m = pitch/12; e, r0, r1 = ov[0], ov[1], ov[2]
    if ridge == 'x':
        ym = (y0+y1)/2; PLANES.append(Plane(name+'-S', grp, box(x0-r0, y0-e, x1+r1, ym), 0, m, spring-m*y0, pitch)); PLANES.append(Plane(name+'-N', grp, box(x0-r0, ym, x1+r1, y1+e), 0, -m, spring+m*y1, pitch))
    else:
        xm = (x0+x1)/2; PLANES.append(Plane(name+'-W', grp, box(x0-e, y0-r0, xm, y1+r1), m, 0, spring-m*x0, pitch)); PLANES.append(Plane(name+'-E', grp, box(xm, y0-r0, x1+e, y1+r1), -m, 0, spring+m*x1, pitch))
gable('MAIN','U',21,10,71,46,'x',8,SPRING2,(16,12,12))
gable('BAY-L','U',21,6,36,18.5,'y',8,SPRING2,(12,12,0)); gable('BAY-R','U',56,6,71,18.5,'y',8,SPRING2,(12,12,0))
gable('WING','W',0,14,21,52,'x',6,SPRING1,(16,12,12)); gable('CLOSET','W',4,12,16,20.5,'y',6,SPRING1,(12,12,0))
gable('SERVICE','G',71,2,93,44,'x',7,SPRING1,(16,12,12)); gable('GARAGE','G',73,2,91,12,'y',7,SPRING1,(12,16,0))
gable('BAY3','T',93,4,106,27,'x',7,SPRING1,(16,0,12))
PS_F, PS_R = 126, 124
PLANES.append(Plane('PORCH-F','F',box(ft(35.2),ft(4)-14,ft(56.8),ft(10)),0,.25,PS_F-.25*ft(4),3))
gable('ENTRY','F',37.2,4,46.8,10,'y',5,PS_F,(8,14,0))
PLANES.append(Plane('PORCH-R','R',box(ft(42)-12,ft(46),ft(71)+10,ft(56)+14),0,-.25,PS_R+.25*ft(56),3))
CLIP = {'U':None,'W':MAIN,'G':MAIN,'T':box(ft(71),ft(2),ft(93),ft(44)),'F':MAIN,'R':unary_union([MAIN])}
BIG = 1e5
def halfplane(a, b, c):
    """polygon where a*x+b*y+c > 0"""
    n = math.hypot(a, b)
    if n < 1e-9: return box(-BIG,-BIG,BIG,BIG) if c > 1e-6 else Polygon()
    nx, ny = a/n, b/n; d = -c/n; px, py = nx*d, ny*d; tx, ty = -ny, nx; L = 20000
    return Polygon([(px+tx*L,py+ty*L),(px-tx*L,py-ty*L),(px-tx*L+nx*L,py-ty*L+ny*L),(px+tx*L+nx*L,py+ty*L+ny*L)])
def polys(g): return [] if g.is_empty else [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type == 'Polygon' and p.area > 1]
for p in PLANES:
    v = p.poly
    for q in PLANES:
        if q is p or q.grp != p.grp: continue
        v = v.difference(q.poly.intersection(halfplane(q.a-p.a, q.b-p.b, q.c-p.c)))
    if CLIP[p.grp] is not None: v = v.difference(CLIP[p.grp])
    p.vis = polys(v.simplify(.05))
def roof_z(grp, x, y, tol=1.0):
    z = [p.z(x, y) for p in PLANES if p.grp == grp and p.poly.buffer(tol).contains(Point(x, y))]; return max(z) if z else None
def wall_group(w):
    """roof group that closes the top of an exterior wall"""
    if w.lvl == 2: return 'U'
    m = (w.a+w.b)/2; pt = Point(m, w.face) if w.ax == 'h' else Point(w.face, m)
    if MAIN.exterior.distance(pt) < 1 and not (WING.exterior.distance(pt) < 1 and (w.a+w.b)/2 > ft(46)): return None
    if WING.buffer(1).contains(pt): return 'W'
    return 'T' if pt.x > ft(93)+1 else 'G'
def top_profile(w):
    """[(u, z)...] top of the wall under the roof"""
    g = wall_group(w)
    if not w.ext: return [(w.a, C1 if w.lvl == 1 else C2), (w.b, C1 if w.lvl == 1 else C2)]
    if g is None: return [(w.a, F2), (w.b, F2)]
    f = lambda u: roof_z(g, *((u, w.face) if w.ax == 'h' else (w.face, u)))
    us = [w.a+i*(w.b-w.a)/round((w.b-w.a)) for i in range(round(w.b-w.a)+1)]
    pts = [(u, (f(u) or SPRING1)-ROOF_T) for u in us]; out = [pts[0]]          # fine samples, then exact corner points kept
    for i in range(1, len(pts)-1):
        s0 = (pts[i][1]-pts[i-1][1])/(pts[i][0]-pts[i-1][0]); s1 = (pts[i+1][1]-pts[i][1])/(pts[i+1][0]-pts[i][0])
        if abs(s0-s1) > 1e-4: out.append(pts[i])
    return out+[pts[-1]]
STONE_TOP = 24
def finish(w):
    """exterior finish of a wall: (stone base?, siding)"""
    if not w.ext: return None
    f = (w.ax, round(w.face/12, 2))
    stone = w.lvl == 1 and (f in (('h',6),('h',12),('h',2),('h',4)) or f in (('v',4),('v',16),('v',36),('v',56)) and w.b <= ft(14.1))
    return stone
COLS_F = [(ft(x), ft(4.6)) for x in (37.2, 46.8, 55.2)]; COLS_R = [(ft(x), ft(55.4)) for x in (42.8, 52.2, 61.4, 70.3)]
PORCH_F = box(ft(36), ft(4), ft(56), ft(10)); PORCH_R = box(ft(42), ft(46), ft(71), ft(56)); PATIO = box(ft(21), ft(46), ft(42), ft(56)); DRIVE = P((73,2),(93,2),(93,4),(105,4),(105,-6),(73,-6))
WALK = box(ft(39), ft(-1), ft(45), ft(1.6)); STEPS_F = [box(ft(38.5), ft(3), ft(45.5), ft(4)), box(ft(38.5), ft(2), ft(45.5), ft(3))]
ALARMS = [(k, l, ft(x), ft(y)) for k, l, x, y in [('SD',1,9,38.2),('SC',1,18.7,33.6),('SC',1,38.4,26.2),('SD',2,27,17.65),('SD',2,60.3,16.8),('SD',2,59,36.6),('SC',2,46.6,27.6)]]
if __name__ == '__main__':
    print(f'area 1: {AREA1:.0f}  area 2: {AREA2:.0f}  total {AREA1+AREA2:.0f}  garage {AREAG:.0f}')
    for o in OPS:
        if not o.wall: print('NO WALL', o.kind, o.id, o.c/12, o.u/12)
    for r in RM: print(r.lvl, r.name.ljust(18), 'NONE' if r.poly is None else f'{r.area:6.0f} sf  {fmt(r.w)} x {fmt(r.d)}')
    print('unnamed pieces', [(round(g.centroid.x/12,1), round(g.centroid.y/12,1), round(g.area/144,1)) for g in LEFT1+LEFT2])
    for p in PLANES: print(p.name, p.pitch, [round(v.area/144) for v in p.vis])
    for w in WALLS:
        if w.ext: print(w.id, w.ax, round(w.face/12,1), round(w.a/12,1), round(w.b/12,1), wall_group(w), [(round(u/12,1), round(z)) for u, z in top_profile(w)])
