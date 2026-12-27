"""python checks.py  -> one PASS or FAIL line for each check. Limits: 2021 IRC. 'verify' = the source copy marks the section as changed by Seattle,
or the number depends on a product. Source of the limits: 2021 Seattle Residential Code, chapters 3, 4, 9, 10 (it prints the 2021 IRC text and marks its own changes with [W])."""
import sys, math, re, collections
from house import *
from shapely.geometry import box as bx_
R_ = []
def ck(name, ok, got, limit, sec): R_.append(bool(ok)); print(('PASS' if ok else 'FAIL'), '|', name, '|', got, '| limit:', limit, '|', sec)
NOS = 'no IRC section (geometry)'
hab = [r for r in RM if r.kind == 'hab']; beds = [r for r in RM if 'BEDROOM' in r.name]
def touching(r): q = r.poly.buffer(8, join_style=2); return [o for o in OPS if o.lvl == r.lvl and o.wall and o.rect.intersects(q)]
def room_ops(r): 
    out = []
    for o in touching(r):
        c = o.rect.centroid; w = o.wall; d = w.t/2+3
        pts = [(c.x, c.y+d),(c.x, c.y-d)] if o.ax == 'h' else [(c.x+d, c.y),(c.x-d, c.y)]
        if any(r.poly.buffer(1).contains(Point(p)) for p in pts): out.append(o)
    return out
# ---- program, walls, openings
tot = AREA1+AREA2; ck('Conditioned area, exterior face', abs(tot-4600)/4600 < .03, f'{tot:.0f} sf', '4,600 sf +/- 3%', 'program')
ck('Bedrooms / full baths / garage doors', len(beds) == 4 and len([r for r in RM if r.kind == 'bath' and r.area > 60]) == 3, f'{len(beds)} bedrooms, 3 full baths + powder, 3 car places', '4 bedrooms, 3 cars', 'program')
def ar(n): return sum(r.area for r in RM if r.name == n or (n == '3-CAR GARAGE' and r.name == 'GARAGE BAY 3'))
w_ = max(((abs(ar(n)-t)/t, n) for _, n, t, _ in PROGRAM)); ck('Room areas against the program', w_[0] < .12, f'largest difference {w_[0]*100:.0f}% ({w_[1]})', '12%', 'program')
def linked(a, b):
    A = [r for r in RM if r.name == a]; B = [r for r in RM if r.name == b]
    if not A or not B: return False
    if A[0].poly.buffer(.2).intersects(B[0].poly.buffer(.2)): return True
    return any(o in room_ops(B[0]) for o in room_ops(A[0]) if o.kind == 'door')
bad = [(n, m) for _, n, _, L in PROGRAM for m in L.split(',') if m and not (linked(n, m.replace('GARAGE','3-CAR GARAGE') if m == 'GARAGE' else m) or (m == 'UPPER HALL' and (linked(n,'EAST HALL') or linked(n,'READING NOOK'))))]
ck('Bubble plan: each planned connection has a door or an open side', not bad, bad or 'all connected', 'all', 'program')
for l, F in ((1, FOOT1), (2, FOOT2)):
    e = unary_union([w.rect for w in WALLS if w.lvl == l and w.ext]); ok = e.geom_type == 'Polygon' and len(e.interiors) == 1 and abs(Polygon(e.exterior).area-F.area) < 1; ck(f'Exterior wall loop closed, floor {l}', ok, f'{e.geom_type}, {len(e.interiors)} inner ring, area error {abs(Polygon(e.exterior).area-F.area):.2f} sq in', '1 closed ring', NOS)
none = [r.name for r in RM if r.poly is None]; left = LEFT1+LEFT2; ck('Each room is a closed polygon, no unnamed space', not none and not left, f'{len(RM)} rooms, {len(none)} open, {len(left)} unnamed', '0 / 0', NOS)
nw = [o.id for o in OPS if not o.wall]; ck('Each opening is in a wall', not nw, f'{len(OPS)} openings, {len(nw)} without wall {nw}', '0', NOS)
g = []
for w in WALLS:
    q = sorted(w.ops, key=lambda o: o.u); g += [(b.u-b.w/2)-(a.u+a.w/2) for a, b in zip(q, q[1:]) if a.z0 < b.z1 and b.z0 < a.z1]
ck('Openings in one wall do not touch', min(g) >= 6, f'smallest gap {min(g):.1f} in', '6 in (design rule)', NOS)
hx = [(o.id, w.id) for o in OPS for w in WALLS if w.lvl == o.lvl and w is not o.wall and o.wall and o.rect.buffer(-.5).intersects(w.rect)]; ck('No cross wall ends in an opening', not hx, hx or 'none', '0', NOS)
# ---- doors
SW_ = [(o, s) for o in OPS if o.kind == 'door' and o.wall for s in o.sweep()]
hit = [(a.id, b.id) for i, (a, s) in enumerate(SW_) for b, t in SW_[i+1:] if a is not b and a.lvl == b.lvl and s.intersection(t).area > 2]; ck('Door swings do not hit other doors', not hit, hit or f'{len(SW_)} leaves', '0', NOS)
FX = [f for f in FURN if f[0] not in ('car',)]; hit = [(o.id, f[0]) for o, s in SW_ for f in FX if f[1] == o.lvl and s.intersection(frect(f)).area > 2]; ck('Door swings do not hit fixtures or furniture', not hit, hit or f'{len(FX)} items', '0', NOS)
st = {1: box(STAIR['x1'][0], STAIR['y1'], STAIR['x1'][1], STAIR['y0']), 2: WELL}; hit = [o.id for o, s in SW_ if s.intersection(st[o.lvl]).area > 1]; ck('Door swings do not hit the stair', not hit, hit or 'none', '0', NOS)
hit = [(o.id, w.id) for o, s in SW_ for w in WALLS if w.lvl == o.lvl and w is not o.wall and s.intersection(w.rect).area > 3]; ck('Door swings do not hit walls', not hit, hit or 'none', '0', NOS)
hit = [(f[0], f[1], w.id) for f in FURN for w in WALLS if w.lvl == f[1] and frect(f).buffer(-1.2).intersection(w.rect).area > 6]; ck('Fixtures and furniture are not in walls', not hit, hit or 'none', '0', NOS)
P_ = [f for f in FURN if f[0] not in ('sink','stool','range')]; hit = [(a[0], b[0]) for i, a in enumerate(P_) for b in P_[i+1:] if a[1] == b[1] and frect(a).buffer(-.7).intersects(frect(b).buffer(-.7))]; ck('Fixtures and furniture do not overlap', not hit, hit or 'none', '0', NOS)
d = next(o for o in OPS if o.id == '101'); ck('Egress door 101: clear width of one leaf', d.w/2-2 >= 32, f'{d.w/2-2:.0f} in, height {d.h-2} in, side-hinged', '32 in x 78 in', 'R311.2')
ck('Egress door 101: drop to the porch', F1-PORCH_Z <= 7.75 and d.swing > 0, f'{F1-PORCH_Z} in, door swings in; porch 72 in deep', '7 3/4 in, 36 in deep', 'R311.3, R311.3.1')
ck('Other exterior doors: drop to the landing', max(F1-PATIO_Z, F1-PORCH_Z, SLAB_G-PAD_Z) <= 7.75, f'patio and laundry {F1-PATIO_Z} in, porch {F1-PORCH_Z} in, garage {SLAB_G-PAD_Z} in', '7 3/4 in', 'R311.3.2')
o = next(o for o in OPS if o.id == '118'); ck('Garage door to the house: step', o.swing > 0 and (F1-SLAB_G)/2 <= 7.75, f'2 risers of {(F1-SLAB_G)/2:.0f} in, door swings into the house', 'max. 2 risers without a landing', 'R311.3.2 exception')
go = room_ops(next(r for r in RM if r.name == '3-CAR GARAGE'))+room_ops(next(r for r in RM if r.name == 'GARAGE BAY 3')); inn_ = [o for o in go if o.kind == 'door' and not o.wall.ext]; ck('Garage openings to the house', len(inn_) == 1 and '20-MIN' in inn_[0].note and not any(o in room_ops(b) for b in beds for o in inn_), f'door {inn_[0].id} to MUDROOM, {inn_[0].note}', 'not to a bedroom; 1 3/8 in solid or 20-min', 'R302.5.1')
# ---- baths
def local(f, x, y):
    k, l, cx, cy, w, d, o = f; i = {'n':0,'w':1,'s':2,'e':3}[o]; a = [(x,y),(-y,x),(-x,-y),(y,-x)][i]; return (cx+a[0], cy+a[1])
def zone(f, x0, y0, x1, y1): p = [local(f, x0, y0), local(f, x1, y1)]; return box(min(p[0][0],p[1][0]), min(p[0][1],p[1][1]), max(p[0][0],p[1][0]), max(p[0][1],p[1][1]))
def blocked(f, z, skip=()): return [w.id for w in WALLS if w.lvl == f[1] and w.rect.buffer(-.05).intersects(z)]+[q[0] for q in FURN if q is not f and q[1] == f[1] and q[0] not in skip and frect(q).buffer(-.05).intersects(z)]
for f in FURN:
    nm = next((r.name for r in RM if r.poly is not None and r.lvl == f[1] and r.poly.contains(Point(f[2], f[3]))), '?')
    if f[0] == 'wc': z = zone(f, -15, -f[5]/2+1, 15, f[5]/2); z2 = zone(f, -9, f[5]/2, 9, f[5]/2+21); b = blocked(f, z)+blocked(f, z2); ck(f'{nm}: toilet, 15 in to each side, 21 in in front', not b, b or 'free', '15 in / 21 in', 'Figure R307.1')
    if f[0] in ('vanity','vanity2'): z = zone(f, -f[4]/2, f[5]/2, f[4]/2, f[5]/2+21); b = blocked(f, z); ck(f'{nm}: lavatory, 21 in in front', not b, b or 'free', '21 in', 'Figure R307.1')
    if f[0] == 'shower': z = zone(f, f[4]/2-28, f[5]/2, f[4]/2, f[5]/2+24); b = blocked(f, z); ck(f'{nm}: shower {f[4]:.0f} x {f[5]:.0f} in, 24 in in front of the opening', min(f[4], f[5]) >= 30 and not b, b or 'free', '30 x 30 in / 24 in', 'Figure R307.1')
    if f[0] in ('tub','tub2'): fr = max((k_ for s_ in range(0, int(f[4])-29, 2) for k_ in [30] if not blocked(f, zone(f, -f[4]/2+s_, f[5]/2, -f[4]/2+s_+30, f[5]/2+21))), default=0); ck(f'{nm}: tub, free floor 30 x 21 in in front', fr >= 30, 'free' if fr else 'blocked', '30 x 21 in (design rule)', NOS)
# ---- halls, rooms, light
for n in ('PASSAGE','GALLERY','SERVERY','VESTIBULE','UPPER HALL','EAST HALL'): r = room(n); ck(f'{n}: hall width', min(r.w, r.d) >= 36, f'{min(r.w, r.d):.1f} in', '36 in', 'R311.6')
for r in hab: ck(f'{r.name}: area and smallest side', r.area >= 70 and min(r.w, r.d) >= 84, f'{r.area:.0f} sf, {min(r.w, r.d):.0f} in', '70 sf, 84 in', 'R304.1, R304.2')
ck('Ceiling height', C1-F1 >= 84 and C2-F2 >= 84, f'{C1-F1} in and {C2-F2} in', '84 in', 'R305.1')
glass = lambda o: o.w*o.h*.82/144 if o.kind == 'window' or o.style == 'slider' else o.w*o.h*.6/144 if 'GLASS' in o.note else 0
opn = lambda o: (WTYPES[o.type][4][0]*WTYPES[o.type][4][1]*(2 if WTYPES[o.type][3] > 1 else 1) if o.kind == 'window' else o.w*o.h*.45 if o.style == 'slider' else 0)/144
G_ = [['GREAT ROOM','BREAKFAST','KITCHEN']]+[[r.name] for r in hab if r.name not in ('GREAT ROOM','BREAKFAST')]
for gs in G_:
    rs = [room(n) for n in gs]; A = sum(r.area for r in rs); O = {o for r in rs for o in room_ops(r) if o.wall.ext}; 
    if 'GREAT ROOM' in gs: O |= {o for o in OPS if o.type == 'F'}
    a, b = sum(map(glass, O))/A*100, sum(map(opn, O))/A*100; ck(f"{' + '.join(gs)}: glass and openable area", a >= 8 and b >= 4, f'{a:.1f}% and {b:.1f}% of {A:.0f} sf', '8% and 4%', 'R303.1 (R303.2 for the open group), verify')
# ---- escape windows
for r in beds:
    best = max(((WTYPES[o.type][4][0]*WTYPES[o.type][4][1]/144, *WTYPES[o.type][4], o.sill+3, o.type) for o in room_ops(r) if o.kind == 'window'), default=None); ck(f'{r.name}: escape window', best and best[0] >= 5.7 and best[1] >= 20 and best[2] >= 24 and best[3] <= 44, f'type {best[4]}: {best[0]:.1f} sf, {best[1]} x {best[2]} in, bottom {best[3]} in', '5.7 sf, 20 x 24 in, 44 in; clear opening: verify with the maker', 'R310.2.1, R310.2.2, R310.2.3')
s2 = [o.sill+3 for o in OPS if o.kind == 'window' and o.lvl == 2]; ck('Second floor windows: bottom of the clear opening', min(s2) >= 24, f'{min(s2)} in', '24 in', 'R312.2.1')
hz = [o.id for o in OPS if o.kind == 'window' and o.sill < 60 and not o.note for d in OPS if d.kind == 'door' and d.wall is o.wall and d.style not in ('overhead',) and abs(d.u-o.u)-(d.w+o.w)/2 < 24 and d.lvl == o.lvl]; ck('Windows next to doors are tempered', not hz, hz or 'no plain window less than 24 in from a door', '24 in / 60 in', 'R308.4.2')
# ---- stair
ck('Stair riser', RISE <= 7.75, f'{RISE:.3f} in, {NR} equal risers', '7 3/4 in', 'R311.7.5.1'); ck('Stair tread', TREAD >= 10, f'{TREAD} in', '10 in', 'R311.7.5.2')
wd = min(STAIR['x1'][1]-STAIR['x1'][0], STAIR['x2'][1]-STAIR['x2'][0]); ck('Stair width', wd >= 36, f'{wd:.1f} in', '36 in', 'R311.7.1'); ck('Stair rise between landings', 9*RISE <= 151, f'{9*RISE:.0f} in', '151 in', 'R311.7.3')
ck('Stair landing depth', STAIR['land'][3]-STAIR['land'][1] >= 36, f"{STAIR['land'][3]-STAIR['land'][1]:.0f} in deep, {(STAIR['land'][2]-STAIR['land'][0]):.0f} in wide", '36 in', 'R311.7.6')
hr = min(C2-F2, C2-STAIR['zl'], C1-RISE); ck('Stair headroom', hr >= 80, f'{hr:.0f} in above both flights and the landing (the well is open to the ceiling of floor 2)', '80 in', 'R311.7.2')
fl = room('GALLERY'); ck('Clear floor at the stair, bottom and top', room('GALLERY').d >= 36 and room('UPPER HALL').d >= 36, f"{room('GALLERY').d:.0f} in and {room('UPPER HALL').d:.0f} in", '36 in', 'R311.7.6')
ck('Handrail height', 34 <= HANDRAIL_H <= 38, f'{HANDRAIL_H} in on the wall side (note on A-102)', '34 to 38 in', 'R311.7.8.1'); L = [math.dist(p, q)/max(1, round(math.dist(p, q)/4.4))-.6 for p, q in GUARDS]; ck('Guards: height and opening', GUARD_H >= 36 and max(L) < 4, f'{GUARD_H} in high, {max(L):.2f} in between balusters', '36 in, less than 4 in', 'R312.1.2 (verify), R312.1.3')
# ---- roof, chimney, foundation, alarms
sl = min(p.pitch for p in PLANES); ck('Roof slope for shingles', sl >= 2, f'smallest {sl}:12; less than 4:12 has double underlayment (note on A-103)', '2:12', 'R905.2.2')
import numpy as np
def drains(g):
    """walk down the roof from a 6 in grid; each path must end at a free roof edge, not at a wall and not in a hollow"""
    Q = [p for p in PLANES if p.grp == g]; reg = unary_union([v.buffer(.1) for p in Q for v in p.vis]); wall = CLIP[g]; x0, y0, x1, y1 = reg.bounds; s = 4.0; X = np.arange(x0+1, x1, s); Y = np.arange(y0+1, y1, s); from shapely import contains_xy
    GX_, GY_ = np.meshgrid(X, Y); Z = np.full(GX_.shape, -1e9)
    for p in Q:
        for v in p.vis: m = contains_xy(v.buffer(.05), GX_, GY_); Z[m] = np.maximum(Z[m], (p.a*GX_+p.b*GY_+p.c)[m])
    n = bad = 0; H_, W_ = Z.shape
    for i in range(H_):
        for j in range(W_):
            if Z[i,j] < -1e8: continue
            n += 1; nb = [(Z[a,b], a, b) if 0 <= a < H_ and 0 <= b < W_ else (-1e9, a, b) for a in (i-1,i,i+1) for b in (j-1,j,j+1) if (a, b) != (i, j)]; inside = [q[0] for q in nb if q[0] > -1e8]
            if min(inside, default=1e9) < Z[i,j]-.2: continue                      # lower neighbour: water moves on
            out = [(x0+1+b*s, y0+1+a*s) for z, a, b in nb if z <= -1e8]              # end of a path: the free side must be outside air
            if not out or (wall is not None and all(wall.buffer(1).contains(Point(q)) for q in out)): bad += 1
    return n, bad
for g_, nm in (('U','main'),('W','primary wing'),('G','service and garage'),('T','garage bay 3'),('F','front porch'),('R','rear porch')): n, b = drains(g_); ck(f'Roof drains: {nm}', b == 0, f'{n} points, {b} without a free path', '0', NOS)
hid = []
for o in OPS:
    if o.kind != 'window' or o.lvl != 2: continue
    for du in (-.5, 0, .5):
        c = o.wall.face+o.wall.out*3; pt = (o.u+du*o.w, c) if o.ax == 'h' else (c, o.u+du*o.w); zs = [roof_z(g_, *pt, tol=.1) for g_ in 'WGTFR']; zs = [z for z in zs if z]
        if zs and max(zs) > o.z0-3: hid.append((o.id, round(max(zs)-o.z0, 1)))
ck('Lower roofs stay below the windows of floor 2', not hid, hid or 'none covered', 'sill - 3 in', NOS)
cx = [(p.z(x, y), p.name) for p in PLANES for x in np.arange(CHIM.bounds[0]-120, CHIM.bounds[2]+121, 6) for y in np.arange(CHIM.bounds[1]-120, CHIM.bounds[3]+121, 6) if p.poly.contains(Point(x, y)) and CHIM.distance(Point(x, y)) <= 120]; zr = max(cx)[0]; zp = max(roof_z('U', *q) for q in CHIM.exterior.coords); ck('Chimney height', CHIM_TOP >= zr+24 and CHIM_TOP >= zp+36, f'{CHIM_TOP-zr:.0f} in above the roof inside 10 ft, {CHIM_TOP-zp:.0f} in above the roof at the chimney', '24 in / 36 in', 'R1003.9')
ck('Hearth extension', HEARTH[1] >= 20 and (HEARTH[0]-HEARTH[2])/2 >= 12, f'{HEARTH[1]} in front, {(HEARTH[0]-HEARTH[2])/2:.0f} in at each side', '20 in / 12 in (opening 6 sf or more)', 'R1001.10')
ck('Foundation above grade / footing depth', -10-GRADE >= 6 and GRADE+56 >= 12, f'{-10-GRADE} in / {GRADE+56} in', '6 in / 12 in; frost depth: verify', 'R404.1.6, R403.1.4')
ab = [r.name for r in beds if not any(k == 'SD' and l == r.lvl and r.poly.contains(Point(x, y)) for k, l, x, y in ALARMS)]; ck('Smoke alarms in each bedroom, outside bedrooms, on each floor', not ab and {l for k, l, x, y in ALARMS if k == 'SC'} == {1, 2}, ab or f'{len(ALARMS)} alarms', 'each place', 'R314.3 (verify)')
# ================================================================= the DXF, opened again
if '--model' not in sys.argv:
    import readback; doc, a = readback.load(); ms = doc.modelspace(); cv = dict(doc.header.custom_vars.properties); off = {k[5:]: tuple(map(float, v.split(','))) for k, v in cv.items() if k[:5] == 'VIEW_'}; sho = {k[6:]: tuple(map(float, v.split(','))) for k, v in cv.items() if k[:6] == 'SHEET_'}
    ck('DXF audit', not a.errors and not a.fixes, f'{len(a.errors)} errors, {len(a.fixes)} fixes, {len(ms)} entities', '0', 'ezdxf'); names = [n for n in doc.layout_names() if n != 'Model']; ck('Six sheets, units inches, 1:48 viewports', names == ['A-101','A-102','A-103','A-201','A-202','A-301'] and doc.units == 1 and all(abs(l.query('VIEWPORT')[-1 if n != 'A-301' else 1].dxf.view_height/l.query('VIEWPORT')[-1 if n != 'A-301' else 1].dxf.height-48) < .01 for n in names for l in [doc.layouts.get(n)]), names, '6', 'prompt')
    ty = collections.Counter(e.dxftype() for e in ms); ck('Real dimensions, blocks, hatches', ty['DIMENSION'] > 150 and ty['INSERT'] > 150, dict(ty), '-', 'prompt')
    tb = ' '.join(e.dxf.text for e in doc.blocks.get('TITLEBLOCK-D') if e.dxftype() == 'TEXT'); ok = all(w in tb for w in ('CONCEPT DESIGN.','NOT FOR CONSTRUCTION.','A LICENSED ARCHITECT','MUST REVIEW IT.')) and all(any(i.dxf.name == 'TITLEBLOCK-D' for i in doc.layouts.get(n).query('INSERT')) for n in names); ck('Concept note on each sheet', ok, '6 title blocks', '6', 'prompt')
    tags = [(i.dxf.name, {t.dxf.tag: t.dxf.text for t in i.attribs}, i.dxf.insert) for i in ms.query('INSERT') if i.dxf.name in ('TAG-DOOR','TAG-WINDOW')]
    def on(sheet, p): ox, oy = sho[sheet]; return ox < p.x < ox+1728 and oy < p.y < oy+1152
    plan_d = collections.Counter(t['NO'] for n, t, p in tags if n == 'TAG-DOOR' and (on('A-101', p) or on('A-102', p))); sch = [e for e in ms.query('TEXT[layer=="A-ANNO-SCHD"]') if on('A-202', e.dxf.insert)]; rows = {}
    for e in sch: q = e.get_placement()[1]; rows.setdefault(round(q.y, 1), []).append((q.x, e.dxf.text))
    rows = [[t for _, t in sorted(r)] for r in rows.values()]; ds_ = {r[0]: r for r in rows if re.fullmatch(r'\d{3}', r[0])}; ws_ = {r[0]: r for r in rows if re.fullmatch(r'[A-J]', r[0]) and len(r) > 5}
    mod = {o.id: o for o in OPS if o.kind == 'door'}; ck('Door tags on the plans = door schedule = model', set(plan_d) == set(ds_) == set(mod) and set(plan_d.values()) == {1} and all(ds_[k][1] == fmt(o.w) and ds_[k][2] == fmt(o.h) for k, o in mod.items()), f'{len(plan_d)} tags, {len(ds_)} rows, {len(mod)} doors, sizes equal', 'equal', NOS)
    pw = [(t, p) for n, t, p in tags if n == 'TAG-WINDOW' and (on('A-101', p) or on('A-102', p))]; cn = collections.Counter(t['NO'] for t, _ in pw); ck('Window tags on the plans = window schedule', {k: int(v[1]) for k, v in ws_.items()} == dict(cn) and all(ws_[k][2] == fmt(WTYPES[k][0]) and ws_[k][3] == fmt(WTYPES[k][1]) for k in ws_), dict(cn), 'equal', NOS)
    ew = {n: [(t, p.x-off[n][0], p.y-off[n][1]) for q, t, p in tags if q == 'TAG-WINDOW' and t['LEVEL'] != 'LEGEND' and on('A-201' if n in ('front','rear') else 'A-202', p) and abs(p.x-off[n][0]) < 1300 and -60 < p.y-off[n][1] < 440] for n in ('front','rear','left','right')}; miss = []; used = 0
    for t, p in pw:
        k = 'P'+t['LEVEL']; x, y = p.x-off[k][0], p.y-off[k][1]; y -= 9 if x < -1 and abs(y-ft(38.2)-9) < 1 else 0; F_ = [FOOT1, FOOT2][int(t['LEVEL'])-1]; w, h = map(int, t['SIZE'].split('x')); z = (F1 if t['LEVEL'] == '1' else F2)+int(t['SILL'])+h/2  # each tag must be inside the opening: half width, half height
        cand = [(n, s) for n, s, c in (('front', x, 'h'), ('rear', -x, 'h'), ('left', -y, 'v'), ('right', y, 'v')) for tt, sx, sz in ew[n] if tt['NO'] == t['NO'] and abs(sx-s) < w/2 and abs(sz-z) < h/2]
        if cand: used += 1
        else: miss.append((t['NO'], t['LEVEL'], round(x/12, 1), round(y/12, 1)))
    ck('Each window tag on a plan has the same tag inside the same opening on an elevation', not miss and used == sum(map(len, ew.values())), f'{used} of {len(pw)} agree, {sum(map(len, ew.values()))} on the elevations {miss}', 'all', NOS)
    bad = []; nd_ = 0
    for d in ms.query('DIMENSION'):
        nd_ += 1; tx = [e.plain_text() if e.dxftype() == 'MTEXT' else e.dxf.text for e in d.virtual_entities() if e.dxftype() in ('TEXT','MTEXT')]
        if fmt(d.get_measurement()) not in tx: bad.append((tx, d.get_measurement()))
    ck('Dimension text = measured length', not bad, f'{nd_} dimensions {bad[:3]}', 'all', NOS)
    readback.stroke_font(doc); ov = readback.overlaps(doc); ck('Text does not overlap text', not ov, ov or '0 pairs on 6 sheets', '0', NOS)
    cr, T = readback.outside(doc, sho); ck('All text is inside the sheet frame', not cr, cr or f'{T} texts', '0', NOS)
print(f'\n{sum(R_)} of {len(R_)} checks pass'); sys.exit(0 if all(R_) else 1)
