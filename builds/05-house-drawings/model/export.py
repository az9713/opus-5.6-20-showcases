"""Film data: the lines of the six sheets, read from house.dxf (not from the model), and the 3D solids of the model.
seg = ax, ay, bx, by (feet, origin = house origin of A-101), rgb, part, t0, t1, class"""
import json, base64, os, numpy as np, readback
from ezdxf.addons.drawing.recorder import SolidLinesRecord, PathRecord, FilledPathsRecord, PointsRecord
from solids import SOL, MAIN, ft, STAIR
import house
doc, a = readback.load(); readback.stroke_font(doc); cv = dict(doc.header.custom_vars.properties); V = {k: tuple(map(float, v.split(','))) for k, v in cv.items()}
ORD = [['A-ANNO-TTLB','A-GRID'],['A-WALL','A-SECT','A-ROOF','A-ELEV','A-ELEV-GRND','A-COLS'],['A-GLAZ','A-DOOR','A-DOOR-SWNG'],['A-FLOR-STRS','A-FLOR-PFIX','A-FLOR-CASE','A-SECT-BYND','A-ELEV-FINE'],['A-FURN','A-SITE','A-FLOR-OVHD','A-ROOF-OVHD'],['A-ROOF-PATT','A-ELEV-PATT','A-SECT-PATT'],['A-DIMS'],['A-TAGS-DOOR','A-TAGS-GLAZ','A-ANNO-SYMB','E-SAFE-ALRM'],['A-ANNO-TEXT','A-ANNO-NOTE','A-ANNO-SCHD','0']]
SLOT = [(0,.10),(.03,.30),(.28,.40),(.36,.48),(.44,.58),(.44,.62),(.58,.80),(.72,.88),(.76,1.0)]
rank = {l: i for i, L in enumerate(ORD) for l in L}; out = []; 
names = ['A-101','A-102','A-103','A-201','A-202','A-301']; X0, Y0 = (V['VIEW_P1'][0]-V['SHEET_A-101'][0])/48, (V['VIEW_P1'][1]-V['SHEET_A-101'][1])/48
GEO = {'A-WALL','A-COLS','A-GLAZ','A-DOOR','A-DOOR-SWNG','A-FLOR-STRS','A-FLOR-PFIX','A-FLOR-CASE','A-FURN','A-ROOF','A-ELEV','A-ELEV-PATT','A-ROOF-PATT'}
REG = {'A-102':[(6,'VIEW_P2',(2,6,17,17.4))],'A-201':[(7,'VIEW_front',(2,2.55,30,12)),(8,'VIEW_rear',(2,13.55,30,23.4))],'A-202':[(9,'VIEW_left',(2,13.55,19.5,23.4)),(10,'VIEW_right',(2,2.55,19.5,12))]}
for si, n in enumerate(names):
    pl, cfg = readback.recorder(doc, n); B_ = {}; sx, sy = V['SHEET_'+n]
    for rec, p in pl.recordings():
        if p.layer in ('A-WALL-PATT','A-VPRT'): continue
        L = []
        if isinstance(rec, SolidLinesRecord): v = rec.lines.vertices(); L = [(v[i].x,v[i].y,v[i+1].x,v[i+1].y) for i in range(0, len(v)-1, 2)]
        else:
            ps = [rec.path] if isinstance(rec, PathRecord) else rec.paths if isinstance(rec, FilledPathsRecord) else [] if not hasattr(rec, 'points') else None
            if ps is None: q = rec.points.vertices(); L = [(q[i].x,q[i].y,q[(i+1)%len(q)].x,q[(i+1)%len(q)].y) for i in range(len(q))] if len(q) > 1 else []
            else:
                for path in ps:
                    q = list(path.to_path2d().flattening(.01)) if hasattr(path, 'to_path2d') else list(path.flattening(.01)); L += [(a.x,a.y,b.x,b.y) for a, b in zip(q, q[1:])]
        c = p.color; col = tuple(int(c[i:i+2],16)/255 for i in (1,3,5))
        for s in L:
            if abs(s[0]-s[2])+abs(s[1]-s[3]) > 1e-4: B_.setdefault(rank.get(p.layer, 8), []).append((s, col, p.layer, p.handle))
    tot = 0
    for r, L in sorted(B_.items()):
        s0, s1 = SLOT[r]; k = len(L); tot += k; d = (s1-s0)
        if r in (6, 7, 8): L.sort(key=lambda q: round(q[0][0]*1.2+(0 if q[0][1] > 11 else .4)))           # texts and dimensions run from left to right
        elif r > 0:                                                                                                      # one object after the other, from west to east: the cursor can follow
            mx = {}
            for q in L: mx[q[3]] = min(mx.get(q[3], 1e9), q[0][0], q[0][2])
            L.sort(key=lambda q: (round(mx[q[3]], 1), q[3]))
        dur = d*(.06 if r < 3 else .04)
        for i, (s, col, lay, _) in enumerate(L):
            t0 = s0+(d-dur)*i/k; t1 = t0+dur; w = [(s[0]-X0)*4, (s[1]-Y0)*4, (s[2]-X0)*4, (s[3]-Y0)*4]; out.append(w+list(col)+[si, t0, t1, r])
            for part, vk, (x0,y0,x1,y1) in REG.get(n, []):
                if lay in GEO and not (part == 6 and lay == 'A-ROOF') and x0 < s[0] < x1 and y0 < s[1] < y1 and x0 < s[2] < x1 and y0 < s[3] < y1:
                    ox, oy = (V[vk][0]-sx)/48, (V[vk][1]-sy)/48; out.append([(s[0]-ox)*4, (s[1]-oy)*4, (s[2]-ox)*4, (s[3]-oy)*4]+list(col)+[part, 0, .01, r])
    print(n, tot)
A = np.array(out, np.float32); print('segments', A.shape); off = {k: [(V[k][0]-V['SHEET_'+n][0])/48*4-X0*4, (V[k][1]-V['SHEET_'+n][1])/48*4-Y0*4] for n, L in REG.items() for _, k, _ in L}
sol = [dict(r=[[c for p in r for c in p] for r in s['r']], O=[round(v,2) for v in s['O']], U=[round(v,5) for v in s['U']], V=[round(v,5) for v in s['V']], D=[round(v,2) for v in s['D']], m=s['m'], g=s['g'], t=s['t'][:6]) for s in SOL if s['g'] != 'found']
planes = [dict(n=p.name, g=p.grp, a=p.a, b=p.b, c=p.c, v=[list(map(list, v.exterior.coords)) for v in p.vis]) for p in house.PLANES]
json.dump(dict(seg=base64.b64encode(A.tobytes()).decode(), off=off, frame=[(.35-X0)*4,(.35-Y0)*4,(35.65-X0)*4,(23.65-Y0)*4], sol=sol, planes=planes), open('../src/data.json','w'), separators=(',',':')); print(os.path.getsize('../src/data.json')/1e6, 'MB', len(sol))
