"""Writes house.dxf: model space at full size (inches), six paper layouts 36x24 with a viewport at 1/4\" = 1'-0\"."""
from proj import *
import ezdxf, sys
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.math import Vec2
S = 48; DATE = '2026-12-26'
doc = ezdxf.new('R2018', setup=False); doc.header['$INSUNITS'] = 1; doc.header['$LUNITS'] = 4; doc.header['$LUPREC'] = 1; doc.header['$MEASUREMENT'] = 0; doc.header['$LTSCALE'] = 1; doc.header['$PSLTSCALE'] = 0
doc.styles.new('ARCH', dxfattribs=dict(font='romans.shx', width=.9)); doc.styles.new('TITLE', dxfattribs=dict(font='romans.shx', width=1.0))
for n, pat in (('DASHED',[18,12,-6]),('HIDDEN2',[9,6,-3]),('CENTER2',[36,24,-4,4,-4])): doc.linetypes.add(n, pat, description=n)
LAY = {'A-WALL':(7,50),'A-WALL-PATT':(251,9),'A-DOOR':(2,25),'A-DOOR-SWNG':(2,13),'A-GLAZ':(4,30),'A-FLOR-STRS':(30,18),'A-FLOR-PFIX':(9,18),'A-FLOR-CASE':(9,18),'A-FLOR-OVHD':(8,13,'DASHED'),'A-FURN':(8,13),'A-SITE':(30,18),'A-COLS':(7,40),
 'A-DIMS':(3,13),'A-ANNO-TEXT':(7,18),'A-ANNO-NOTE':(7,18),'A-ANNO-TTLB':(7,50),'A-TAGS-DOOR':(2,18),'A-TAGS-GLAZ':(4,18),'A-ANNO-SYMB':(6,25),'A-ANNO-SCHD':(7,18),'A-GRID':(9,13),'A-ROOF':(1,35),'A-ROOF-PATT':(14,9),'A-ROOF-OVHD':(1,13,'DASHED'),
 'A-ELEV':(7,30),'A-ELEV-FINE':(9,13),'A-ELEV-PATT':(8,9),'A-ELEV-GRND':(7,70),'A-SECT':(7,50),'A-SECT-PATT':(8,9),'A-SECT-BYND':(9,13),'E-SAFE-ALRM':(6,18),'A-VPRT':(8,0)}
for n, v in LAY.items(): doc.layers.add(n, color=v[0], lineweight=v[1], linetype=v[2] if len(v) > 2 else 'CONTINUOUS')
doc.layers.get('A-VPRT').dxf.plot = 0
ds = doc.dimstyles.new('ARCH-48'); 
for k, v in dict(dimtxt=4.2, dimtxsty='ARCH', dimtad=1, dimgap=1.4, dimasz=3.2, dimtsz=0, dimblk='ARCHTICK', dimexo=6, dimexe=4, dimdle=3, dimlunit=4, dimdec=1, dimzin=1, dimtih=0, dimtoh=0, dimclrd=3, dimclre=3, dimclrt=3, dimtix=1, dimtofl=1, dimrnd=.5, dimscale=1, dimfrac=2).items(): ds.set_dxf_attrib(k, v)
if 'ARCHTICK' not in doc.blocks: b = doc.blocks.new('_ARCHTICK'); b.add_lwpolyline([(-.5,-.5),(.5,.5)], dxfattribs=dict(const_width=.12))
msp = doc.modelspace()
# ---------------------------------------------------------------- blocks
def block(name, items, layer):
    if name in doc.blocks: return name
    b = doc.blocks.new(name)
    for q in items:
        a = dict(layer='0')
        if q[0] == 'r': b.add_lwpolyline([(q[1],q[2]),(q[3],q[2]),(q[3],q[4]),(q[1],q[4])], close=True, dxfattribs=a)
        elif q[0] == 'c': b.add_circle((q[1],q[2]), q[3], dxfattribs=a)
        elif q[0] == 'l': b.add_lwpolyline(q[1:], dxfattribs=a)
        elif q[0] == 'e': b.add_ellipse((q[1],q[2]), (q[3],0) if q[3] >= q[4] else (0,q[4]), min(q[3],q[4])/max(q[3],q[4]), dxfattribs=a)
        elif q[0] == 'a': b.add_arc((q[1],q[2]), q[3], q[4], q[5], dxfattribs=a)
    return name
def rr(x0,y0,x1,y1,r=3): return ('l',(x0+r,y0),(x1-r,y0),(x1,y0+r),(x1,y1-r),(x1-r,y1),(x0+r,y1),(x0,y1-r),(x0,y0+r),(x0+r,y0))
def sym(k, w, d):
    a, b = w/2, d/2; R = ('r',-a,-b,a,b)
    if k == 'bed': return [R,('l',(-a,-b+24),(a,-b+24)),rr(-a+4,-b+4,-3,-b+19),rr(3,-b+4,a-4,-b+19),('l',(-a,-b+40),(a*.2,-b+40),(a,-b+24))]
    if k == 'night': return [R,('c',0,0,6)]
    if k == 'sofa': return [rr(-a,-b,a,b),('l',(-a+8,b),(-a+8,-b+9),(a-8,-b+9),(a-8,b)),('l',(-w/6+2,-b+9),(-w/6+2,b)),('l',(w/6-2,-b+9),(w/6-2,b))]
    if k == 'lounge': return [rr(-a,-b,a,b),('l',(-a+5,b),(-a+5,-b+7),(a-5,-b+7),(a-5,b))]
    if k == 'coffee': return [R,('r',-a+3,-b+3,a-3,b-3)]
    if k == 'chair': return [rr(-10,-9,10,11),('l',(-10,-12),(10,-12))]
    if k == 'round': return [('c',0,0,a)]+[('c',x,y,9) for x, y in ((0,42),(0,-42),(42,0),(-42,0))]
    if k == 'dining': return [('r',-a+6,-b,a-6,b)]+[rr(i*(a+2)-9,y-9,i*(a+2)+9,y+9) for i in (-1,1) for y in (-b+14,-b*.25-2,b*.25+2,b-14)]
    if k == 'desk': return [R,('r',-12,-b+4,12,-b+7)]
    if k == 'dresser' or k == 'console' or k == 'media': return [R,('l',(0,-b),(0,b))]
    if k == 'wc': return [('r',-10,-b,10,-b+8),('e',0,-b+17.5,7,10)]
    if k in ('vanity','vanity2'): n = 2 if k == 'vanity2' else 1; return [R]+[('e',(i-(n-1)/2)*w/n,1,8,6) for i in range(n)]
    if k == 'tub': return [rr(-a,-b,a,b,9),rr(-a+4,-b+4,a-4,b-4,8),('c',a-12,0,1.5)]
    if k == 'tub2': return [R,rr(-a+3,-b+3,a-3,b-3,6),('c',-a+9,0,1.5)]
    if k == 'shower': return [R,('l',(-a,-b),(a,b)),('l',(a,-b),(-a,b)),('c',0,0,2),('l',(-a,b),(a-28,b),(a-28,b+1.5),(-a,b+1.5))]
    if k == 'counter': return [R,('l',(-a,b-2),(a,b-2))]
    if k == 'kisland' or k == 'island' or k == 'bench': return [R,('r',-a+2,-b+2,a-2,b-2)]
    if k == 'sink': return [('r',-a,-b+4,-1,b-3),('r',1,-b+4,a,b-3),('c',0,-b+2,1.2)]
    if k == 'range': return [R]+[('c',x,y,4) for x in (-11,0,11) for y in (-4,6)]
    if k == 'fridge': return [R,('l',(-a,b-3),(a,b-3)),('l',(0,b-3),(0,b))]
    if k == 'stool': return [('c',0,0,8)]
    if k == 'washer': return [R,('c',0,0,9)]
    if k == 'ahu': return [R,('l',(-a,-b),(a,b))]
    if k == 'wheater': return [('c',0,0,a)]
    if k == 'shelf': return [R,('l',(-a,0),(a,0))]
    if k == 'lockers': return [R]+[('l',(-a+w*i/4,-b),(-a+w*i/4,b)) for i in range(1,4)]
    if k == 'fire': return [('l',(-a+6,b),(-a+6,b+20),(a-6,b+20),(a-6,b)),('l',(-21,b),(-15,-b+8),(15,-b+8),(21,b)),R]
    if k == 'car': return [rr(-a,-b,a,b,14),rr(-a+7,-b+58,a-7,-b+80,5),rr(-a+9,-b+18,a-9,-b+34,5),('l',(-a+7,-b+34),(-a+7,-b+60)),('l',(a-7,-b+34),(a-7,-b+60)),('l',(-a+10,b-48),(a-10,b-48))]
    return [R]
def tagblock(name, layer, shape, att='NO', h=4.2, extra=()):
    b = doc.blocks.new(name)
    if shape == 'oval': b.add_ellipse((0,0),(9.6,0),.62)
    elif shape == 'hex': b.add_lwpolyline([(7.4*math.cos(math.pi/3*i), 7.4*math.sin(math.pi/3*i)) for i in range(6)], close=True)
    elif shape == 'circ': b.add_circle((0,0), 6.2)
    t = b.add_attdef(att, dxfattribs=dict(height=h, style='ARCH')); t.set_placement((0,0), align=TA.MIDDLE_CENTER)
    for n in extra: q = b.add_attdef(n, (0,-20), dxfattribs=dict(height=2, style='ARCH')); q.is_invisible = True
    return name
tagblock('TAG-DOOR','A-TAGS-DOOR','oval',extra=('SIZE','TYPE')); tagblock('TAG-WINDOW','A-TAGS-GLAZ','hex',extra=('SIZE','SILL','LEVEL')); tagblock('ALARM','E-SAFE-ALRM','circ',h=3.6)
b = doc.blocks.new('GRID-BUBBLE'); b.add_circle((0,0), 11); b.add_attdef('NO', dxfattribs=dict(height=7, style='ARCH')).set_placement((0,0), align=TA.MIDDLE_CENTER)
b = doc.blocks.new('SECTION-MARK'); b.add_circle((0,0), 11); b.add_line((-11,0),(11,0)); b.add_lwpolyline([(-11,0),(0,17),(11,0)])
b.add_attdef('NO', dxfattribs=dict(height=5, style='ARCH')).set_placement((0,5), align=TA.MIDDLE_CENTER); b.add_attdef('SHEET', dxfattribs=dict(height=4, style='ARCH')).set_placement((0,-5), align=TA.MIDDLE_CENTER)
b = doc.blocks.new('NORTH'); b.add_circle((0,0), .62); b.add_lwpolyline([(0,.62),(-.3,-.42),(0,-.2),(.3,-.42)], close=True); b.add_solid([(0,.62),(-.3,-.42),(0,.62),(0,-.2)]); b.add_text('N', height=.2, dxfattribs=dict(style='TITLE')).set_placement((0,.82), align=TA.MIDDLE_CENTER)
b = doc.blocks.new('VIEW-TITLE'); b.add_circle((0,0), .24); b.add_line((.24,0),(3.85,0))
b.add_attdef('NO', dxfattribs=dict(height=.2, style='TITLE')).set_placement((0,0), align=TA.MIDDLE_CENTER); b.add_attdef('TITLE', dxfattribs=dict(height=.145, style='TITLE')).set_placement((.36,.09), align=TA.BOTTOM_LEFT); b.add_attdef('SCALE', dxfattribs=dict(height=.1, style='ARCH')).set_placement((.36,-.08), align=TA.TOP_LEFT)
def titleblock():
    b = doc.blocks.new('TITLEBLOCK-D'); T = lambda s, y, h, st='ARCH': b.add_text(s, height=h, dxfattribs=dict(style=st)).set_placement((34.05, y), align=TA.MIDDLE_CENTER)
    b.add_lwpolyline([(.35,.35),(35.65,.35),(35.65,23.65),(.35,23.65)], close=True, dxfattribs=dict(const_width=.03)); b.add_lwpolyline([(.5,.5),(35.5,.5),(35.5,23.5),(.5,23.5)], close=True); b.add_line((32.6,.5),(32.6,23.5))
    for y in (21.3,18.7,16.1,11.6,9.9,8.6,7.3,6.0,4.2,2.2): b.add_line((32.6,y),(35.5,y))
    T('QUAIL RIDGE',20.6,.26,'TITLE'); T('FARMHOUSE',20.15,.26,'TITLE'); T('A TWO-STORY HOUSE',19.6,.11); T('4 BEDROOMS, 3-CAR GARAGE',19.35,.1); T('SITE: NOT SELECTED',19.05,.1)
    T('FLOOR AREAS',18.45,.13,'TITLE')
    for i, (a, v) in enumerate((('FIRST FLOOR',AREA1),('SECOND FLOOR',AREA2),('CONDITIONED TOTAL',AREA1+AREA2),('GARAGE',AREAG),('PORCHES',(PORCH_F.area+PORCH_R.area)/144))):
        y = 18.05-.36*i; b.add_text(a, height=.095, dxfattribs=dict(style='ARCH')).set_placement((32.75,y), align=TA.LEFT); b.add_text(f'{v:,.0f} SF', height=.095, dxfattribs=dict(style='ARCH')).set_placement((35.35,y), align=TA.RIGHT)
    T('DESIGN BASIS',15.8,.13,'TITLE')
    for i, s in enumerate(('2021 INTERNATIONAL','RESIDENTIAL CODE (IRC)','LOCAL CHANGES: VERIFY','DIMENSIONS: FACE OF FRAMING','AREAS: EXTERIOR FACE,','NO OPEN SPACE AT FLOOR 2','WALLS: 6" EXT., 4 1/2" INT.')): T(s,15.4-.3*i-(.15 if i > 2 else 0),.095)
    T('DRAWN BY',11.3,.09); T('CLAUDE (AI MODEL)',10.8,.14,'TITLE'); T('CHECKED BY: NOBODY YET',10.2,.095)
    T('DATE',9.65,.09); T(DATE,9.15,.16,'TITLE'); T('SCALE',8.35,.09); b.add_attdef('SCALE', dxfattribs=dict(height=.12, style='TITLE')).set_placement((34.05,7.85), align=TA.MIDDLE_CENTER)
    T('REVISION',7.05,.09); T('CONCEPT 1',6.55,.14,'TITLE')
    for i, s in enumerate(('CONCEPT DESIGN.','NOT FOR CONSTRUCTION.','A LICENSED ARCHITECT','MUST REVIEW IT.')): T(s,5.7-.36*i,.125,'TITLE')
    b.add_attdef('TITLE1', dxfattribs=dict(height=.17, style='TITLE')).set_placement((34.05,3.5), align=TA.MIDDLE_CENTER); b.add_attdef('TITLE2', dxfattribs=dict(height=.17, style='TITLE')).set_placement((34.05,3.1), align=TA.MIDDLE_CENTER)
    T('SHEET',2.0,.09); b.add_attdef('SHEET', dxfattribs=dict(height=.5, style='TITLE')).set_placement((34.05,1.3), align=TA.MIDDLE_CENTER)
titleblock()
# ---------------------------------------------------------------- drawing helper: paper origin per sheet, local model offset
class View:
    """x,y of a view are model inches. (px,py) = paper place of the local origin"""
    def __init__(s, sh, px, py, k=S): s.sh, s.k = sh, k; s.ox, s.oy = sh.ox+px*S, sh.oy+py*S
    def p(s, x, y): return (s.ox+x*S/s.k, s.oy+y*S/s.k)
    def line(s, pts, lay, close=False, **k): return msp.add_lwpolyline([s.p(*q[:2]) for q in pts], close=close, dxfattribs=dict(layer=lay, **k))
    def poly(s, g, lay, **k):
        for p in polys(g):
            for r in [p.exterior, *p.interiors]: s.line(list(r.coords)[:-1], lay, True, **k)
    def hatch(s, g, lay, pat=None, color=256):
        for p in polys(g):
            h = msp.add_hatch(color=color, dxfattribs=dict(layer=lay))
            for i, r in enumerate([p.exterior, *p.interiors]): h.paths.add_polyline_path([s.p(*q) for q in list(r.coords)[:-1]], is_closed=True, flags=1 if i == 0 else 16)
            if pat: h.set_pattern_fill('H'+pat[0], scale=1, definition=pat[1])
    def text(s, t, x, y, h=.1, lay='A-ANNO-TEXT', al=TA.MIDDLE_CENTER, rot=0, st='ARCH'): return msp.add_text(t, height=h*S, rotation=rot, dxfattribs=dict(layer=lay, style=st)).set_placement(s.p(x, y), align=al)
    def lead(s, x, y, tx, ty, t, h=.085, lay='A-ANNO-NOTE'):
        L = 1 if tx >= x else -1; s.line([(x,y),(tx-L*6,ty),(tx,ty)], lay); q = s.p(x,y); msp.add_circle(q, 1.1, dxfattribs=dict(layer=lay)); t = t if isinstance(t, list) else [t]
        for i, a in enumerate(t): s.text(a, tx+L*3, ty-(i-(len(t)-1)/2)*h*S*1.6*s.k/S, h, lay, TA.MIDDLE_LEFT if L > 0 else TA.MIDDLE_RIGHT)
    def ins(s, name, x, y, lay, at=None, rot=0, sc=1): 
        r = msp.add_blockref(name, s.p(x, y), dxfattribs=dict(layer=lay, rotation=rot, xscale=sc, yscale=sc, zscale=sc)); 
        if at: r.add_auto_attribs(at)
        return r
    def dim(s, a, b, base, ang):
        """a, b: coordinates along the axis; base: position of the dimension line; ang 0 or 90. a,b may be (along, foot)"""
        (a, fa), (b, fb) = [(q if isinstance(q, tuple) else (q, base)) for q in (a, b)]
        P = (lambda u, v: s.p(u, v)) if ang == 0 else (lambda u, v: s.p(v, u))
        d = msp.add_linear_dim(base=P(a, base), p1=P(a, fa), p2=P(b, fb), angle=ang, dimstyle='ARCH-48', text=fmt(abs(b-a)), dxfattribs=dict(layer='A-DIMS')); d.render(); d.dimension.dxf.text = '<>' ; return d
    def chain(s, cs, base, foot, ang):
        cs = sorted(cs)
        for a, b in zip(cs, cs[1:]):
            if b-a > .5: s.dim((a, foot(a) if callable(foot) else foot), (b, foot(b) if callable(foot) else foot), base, ang)
SHEETS = []
class Sheet:
    def __init__(s, no, t1, t2, i, scale='1/4" = 1\'-0"', north=False):
        s.no = no; s.ox, s.oy = (i%3)*1860, -(i//3)*1290; s.i = i; SHEETS.append(s); s.lay = doc.layouts.new(no); s.lay.page_setup(size=(36,24), margins=(0,0,0,0), units='inch')
        for v in list(s.lay.query('VIEWPORT')): 
            if v.dxf.id != 1: s.lay.delete_entity(v)
        s.lay.add_viewport(center=(16.55,12), size=(32.1,23), view_center_point=(s.ox+16.55*S, s.oy+12*S), view_height=23*S, dxfattribs=dict(layer='A-VPRT'))
        s.lay.add_blockref('TITLEBLOCK-D', (0,0), dxfattribs=dict(layer='A-ANNO-TTLB')).add_auto_attribs(dict(SCALE=scale, TITLE1=t1, TITLE2=t2, SHEET=no))
        if north: s.lay.add_blockref('NORTH', (34.05,22.3), dxfattribs=dict(layer='A-ANNO-TTLB'))
        elif not north: s.lay.add_text('ELEVATIONS AND SECTIONS', height=.1, dxfattribs=dict(layer='A-ANNO-TTLB', style='ARCH')).set_placement((34.05,22.5), align=TA.MIDDLE_CENTER); s.lay.add_text('FRONT OF HOUSE = SOUTH', height=.1, dxfattribs=dict(layer='A-ANNO-TTLB', style='ARCH')).set_placement((34.05,22.2), align=TA.MIDDLE_CENTER)
        msp.add_lwpolyline([(s.ox+.35*S,s.oy+.35*S),(s.ox+35.65*S,s.oy+.35*S),(s.ox+35.65*S,s.oy+23.65*S),(s.ox+.35*S,s.oy+23.65*S)], close=True, dxfattribs=dict(layer='A-VPRT'))
    def title(s, no, t, px, py, scale='SCALE: 1/4" = 1\'-0"'): msp.add_blockref('VIEW-TITLE', (s.ox+px*S, s.oy+py*S), dxfattribs=dict(layer='A-ANNO-SYMB', xscale=S, yscale=S, zscale=S)).add_auto_attribs(dict(NO=str(no), TITLE=t, SCALE=scale))
    def ptext(s, t, px, py, h=.1, al=TA.LEFT, lay='A-ANNO-NOTE', st='ARCH'): return msp.add_text(t, height=h*S, dxfattribs=dict(layer=lay, style=st)).set_placement((s.ox+px*S, s.oy+py*S), align=al)
    def notes(s, head, ls, px, py, h=.088, dy=.165):
        s.ptext(head, px, py, .13, st='TITLE')
        for i, l in enumerate(ls): s.ptext(l, px, py-.24-dy*i, h)
    def table(s, head, cols, rows, px, py, ws, rh=.215, h=.088):
        W_ = sum(ws); X = lambda v: s.ox+v*S; Y = lambda v: s.oy+v*S; n = len(rows)+1; s.ptext(head, px+W_/2, py+.1, .14, TA.BOTTOM_CENTER, 'A-ANNO-SCHD', 'TITLE'); a = dict(layer='A-ANNO-SCHD')
        for i in range(n+1): msp.add_line((X(px),Y(py-rh*i)),(X(px+W_),Y(py-rh*i)), dxfattribs=a)
        x = px
        for i, w in enumerate([0]+ws): x += w; msp.add_line((X(x),Y(py)),(X(x),Y(py-rh*n)), dxfattribs=a)
        for j, r in enumerate([cols]+rows):
            x = px
            for w, c in zip(ws, r): 
                L = len(str(c)) > 10 or w > 1.9; s.ptext(str(c), x+.07 if L else x+w/2, py-rh*(j+.5), h, TA.MIDDLE_LEFT if L else TA.MIDDLE_CENTER, 'A-ANNO-SCHD'); x += w
# ---------------------------------------------------------------- plan parts
def tagpos(o):
    c = (o.wall.c0+o.wall.c1)/2; L = o.leaves()
    if o.kind == 'window': d = o.wall.out*22; return (o.u+(0 if o.lvl == 1 or d > 0 or not 40 < o.u/12 < 56 else 13 if o.type == 'B' else -10 if o.u < ft(51.7) else 10), c+d) if o.ax == 'h' else (c+d, o.u+(9 if o.lvl == 1 and abs(o.u-ft(38.2)) < 1 else 0))
    TW = {'101':(0,-24),'102':(28,0),'103':(0,-12),'104':(0,14),'107':(-14,0),'109':(0,10),'112':(0,-15),'113':(0,-15),'114':(0,12),'115':(-14,0),'123':(0,-16),'124':(0,-16),'126':(0,-12),'202':(0,-12),'203':(16,-21),'206':(0,-12),'209':(0,12)}
    if o.id in TW: d = TW[o.id]; return (o.u+d[0], c+d[1]) if o.ax == 'h' else (c+d[0], o.u+d[1])
    if L: h, e, op = L[0]; return ((h[0]+e[0]+op[0]*1.4)/3.4-(h[0]-e[0])*.12, (h[1]+e[1]+op[1]*1.4)/3.4-(h[1]-e[1])*.12)
    return (o.u, c+14) if o.ax == 'h' else (c+14, o.u)
def plan(v, l):
    wl = wall_union(l, True); v.poly(wl, 'A-WALL'); v.hatch(wl, 'A-WALL-PATT', color=251 if 0 else 256)
    for o in OPS:
        if o.lvl != l: continue
        r = o.rect.bounds; w = o.wall; H_ = o.ax == 'h'
        if o.kind == 'window':
            v.poly(o.rect, 'A-GLAZ'); m = (w.c0+w.c1)/2
            for d in (-.9,.9): v.line([(r[0],m+d),(r[2],m+d)] if H_ else [(m+d,r[1]),(m+d,r[3])], 'A-GLAZ')
        elif o.style in ('slider','overhead','cased','bifold'):
            m = (w.c0+w.c1)/2
            if o.style == 'slider':
                n = 4 if o.w > 120 else 2; q = o.w/n
                for i in range(n): d = (-.3,1.5) if i%2 else (-1.5,.3); a = o.u-o.w/2+i*q; v.poly(box(a-1,m+d[0],a+q+1,m+d[1]), 'A-DOOR')
            elif o.style == 'overhead': v.poly(box(o.u-o.w/2, w.c1-2.5, o.u+o.w/2, w.c1-.5), 'A-DOOR'); v.line([(o.u-o.w/2,w.c1),(o.u-o.w/2,w.c1+90),(o.u+o.w/2,w.c1+90),(o.u+o.w/2,w.c1)], 'A-FLOR-OVHD')
            elif o.style == 'cased':
                for c in (w.c0, w.c1): v.line([(o.u-o.w/2,c),(o.u+o.w/2,c)] if H_ else [(c,o.u-o.w/2),(c,o.u+o.w/2)], 'A-FLOR-OVHD')
            else:
                q = o.w/4; s = o.swing; c = w.c1 if s > 0 else w.c0; a = o.u-o.w/2
                for x0, dr in ((a,1),(a+o.w,-1)): P_ = [(x0,c),(x0+dr*q*.5,c+s*q*.86),(x0+dr*q,c)]; v.line(P_ if H_ else [(y,x) for x,y in P_], 'A-DOOR')
        else:
            for h, e, op in o.leaves():
                rad = math.dist(h,e); a0 = math.degrees(math.atan2(e[1]-h[1],e[0]-h[0])); a1 = math.degrees(math.atan2(op[1]-h[1],op[0]-h[0]))
                if (a1-a0)%360 > 180: a0, a1 = a1, a0
                msp.add_arc(v.p(*h), rad*S/v.k, a0, a1, dxfattribs=dict(layer='A-DOOR-SWNG')); x = (op[0]-h[0], op[1]-h[1]); s = 1.4; dx, dy = (e[0]-h[0])/rad*s, (e[1]-h[1])/rad*s; v.line([h,op,(op[0]+dx,op[1]+dy),(h[0]+dx,h[1]+dy)], 'A-DOOR', True)
            if w.ext:
                for c in (w.c0, w.c1): v.line([(o.u-o.w/2,c),(o.u+o.w/2,c)] if H_ else [(c,o.u-o.w/2),(c,o.u+o.w/2)], 'A-DOOR-SWNG')
        t = tagpos(o)
        if o.kind == 'window': v.ins('TAG-WINDOW', *t, 'A-TAGS-GLAZ', dict(NO=o.type, SIZE=f'{o.w}x{o.h}', SILL=str(o.sill), LEVEL=str(l)))
        else: v.ins('TAG-DOOR', *t, 'A-TAGS-DOOR', dict(NO=o.id, SIZE=f'{o.w}x{o.h}', TYPE=o.style.upper()))
    for f in FURN:
        k, L, x, y, w, d, o = f
        if L != l: continue
        lay = 'A-FLOR-PFIX' if k in ('tub','tub2','wc','vanity','vanity2','shower','sink','washer','wheater') else 'A-FLOR-CASE' if k in ('counter','kisland','shelf','range','fridge','island','fire','lockers','bench') else 'A-FURN'
        v.ins(block(f'{k.upper()}-{w:g}X{d:g}', sym(k, w, d), lay), x, y, lay, rot={'n':0,'w':90,'s':180,'e':270}[o])
    for k, L, x, y in ALARMS:
        if L == l: v.ins('ALARM', x, y, 'E-SAFE-ALRM', dict(NO=k))
LBL = {'STUDY':(27.6,19.3),'FOYER':(42,17.3),'GREAT ROOM':(35.2,30.55),'GALLERY':(43,26.6),'BREAKFAST':(48,31.7),'KITCHEN':(65.4,31.0),'DINING ROOM':(63.4,20.3),'PRIMARY BEDROOM':(11.3,43.8),'PRIMARY BATH':(9.7,29.8),'PRIMARY CLOSET':(13.4,20.3),'VESTIBULE':(18.75,28.9),'MUDROOM':(77.4,32.1),'LAUNDRY':(77.0,39.2),'3-CAR GARAGE':(82,24.9),'STAIR':(52,12.4),'STORAGE':(53.95,16.6),'POWDER':(63.75,25.3),'PANTRY':(67.95,24.3),'PASSAGE':(28,25.4),'SERVERY':(58.2,24.2),'CLOSET':(24.6,22.4),'COATS':(32.2,22.4),'W.C.':(13.25,23.9),'LINEN':(9.6,23.7),'MECHANICAL':(86.6,33.4),'HOBBY ROOM':(88.6,38.4),
 'BEDROOM 2':(30.6,17.2),'BEDROOM 3':(61.0,14.4),'BEDROOM 4':(58.4,40.6),'BATH 2':(30.1,27.2),'BATH 3':(65.6,27.35),'LOFT':(47.6,40.4),'UPPER HALL':(43.4,24.8),'READING NOOK':(42,17.3),'EAST HALL':(58.4,24.6),'OPEN TO BELOW':(32,40.6),'CLOSET 2':(26.4,21.4),'LINEN 2':(33.9,21.2),'CLOSET 3':(66.2,20.2),'CLOSET 4':(66,30.3),'STAIR WELL':(52,12.4)}
SMALL = ('CLOSET','COATS','LINEN','LINEN 2','PANTRY','W.C.','STORAGE','CLOSET 2','CLOSET 3','CLOSET 4','STAIR','STAIR WELL','VESTIBULE','SERVERY','EAST HALL','MECHANICAL','PASSAGE','POWDER')
def labels(v, l):
    for r in RM:
        if r.lvl != l or r.name == 'GARAGE BAY 3': continue
        x, y = map(ft, LBL.get(r.name, (r.pt[0]/12, r.pt[1]/12))); nm = {'W.C.':'WC','LINEN 2':'LINEN','CLOSET 2':'CLOSET','CLOSET 3':'CLOSET','CLOSET 4':'CLOSET','STAIR WELL':'DN','STAIR':'UP'}.get(r.name, r.name)
        if r.name == '3-CAR GARAGE': w_, d_ = ft(34), ft(24.5); sz = "34'-0\" X 24'-6\" MAX."
        else: sz = f'{fmt(r.w)} X {fmt(r.d)}'
        if r.name in SMALL:
            ws = nm.split(); v.text(nm, x, y+(3 if r.kind != 'stair' else 0), .075); 
            if r.kind != 'stair' and r.name not in ('W.C.','LINEN 2'):
                if r.name in ('PANTRY','STORAGE'): a_, b_ = sz.split(' X '); v.text(a_+' X', x, y-5, .058); v.text(b_, x, y-10, .058)
                else: v.text(sz, x, y-5, .058)
        else:
            v.text(nm, x, y+4, .105, st='TITLE'); v.text(sz, x, y-4.6, .078)
            if r.kind in ('hab','kit','gar'): v.text({'OPEN TO BELOW':'','GREAT ROOM':"20'-4\" CLG"}.get(r.name, "11'-2\" CLG, SLOPE FLOOR 1/8\" PER FT TO DOORS" if r.kind == 'gar' else "10'-0\" CLG" if l == 1 else "9'-0\" CLG"), x, y-12, .078)
def titled(s, no, name, px, py): s.title(no, name, px, py)
def breaks(l, out, ax, lo=-1e9, hi=1e9):
    """opening edges or centres and corners on one side of the house"""
    ws = [w for w in WALLS if w.ext and w.lvl == l and w.ax == ax and w.out == out]; far = (min if out < 0 else max)(w.face for w in ws); ws = [w for w in ws if abs(w.face-far) < ft(36)]; full = [FOOT1, FOOT2][l-1]; c = {round(p[0 if ax == 'h' else 1], 2) for w in ws for p in full.exterior.coords if abs(p[1 if ax == 'h' else 0]-w.face) < .5 and w.a-7 <= p[0 if ax == 'h' else 1] <= w.b+7}
    foot = {}
    for w in ws:
        for u in c:
            if w.a-7 <= u <= w.b+7: foot[u] = w.face if u not in foot else (min if out < 0 else max)(foot[u], w.face)
    pts = set(c)
    for w in ws:
        E_ = {id(o): [o.u-o.w/2, o.u+o.w/2] for o in w.ops}
        for o in sorted(w.ops, key=lambda o: o.u):
            e = E_[id(o)]; near = [q for q in list(c)+[x for k, v_ in E_.items() if k != id(o) for x in v_]+[x for x in pts if x not in e]]
            use = e if all(min([abs(q-x) for q in near] or [99]) >= 20 for x in e) and o.w >= 30 else [o.u]
            for x in use: pts.add(x); foot[x] = w.face
    return sorted(pts), sorted(c), foot
# ================================================================= A-101
s1 = Sheet('A-101','FIRST','FLOOR PLAN',0,north=True); v = View(s1, 3.6, 5.65); P1 = v
def site(v):
    v.poly(PORCH_F,'A-SITE'); v.poly(PORCH_R,'A-SITE'); v.poly(PATIO.difference(WING),'A-SITE'); v.poly(DRIVE,'A-SITE'); v.poly(WALK,'A-SITE')
    for s in STEPS_F+[box(ft(47),ft(56),ft(56),ft(57)),box(ft(47),ft(57),ft(56),ft(58)),box(ft(72),ft(44),ft(76),ft(47.5)),box(ft(72),ft(47.5),ft(76),ft(48.5)),box(ft(97.5),ft(27),ft(101.5),ft(30.5)),box(ft(76.5),ft(26.08),ft(79.5),ft(27))]: v.poly(s,'A-SITE')
    for x, y in COLS_F: v.poly(box(x-9,y-9,x+9,y+9),'A-COLS'); v.poly(box(x-4.5,y-4.5,x+4.5,y+4.5),'A-COLS')
    for x, y in COLS_R: v.poly(box(x-6.5,y-6.5,x+6.5,y+6.5),'A-COLS'); v.poly(box(x-4.5,y-4.5,x+4.5,y+4.5),'A-COLS')
site(v); plan(v, 1); labels(v, 1)
ov = unary_union([p.poly for p in PLANES if p.grp in 'WGTFR']); v.poly(ov.union(FOOT1).buffer(.1), 'A-ROOF-OVHD')
v.line([(ft(93),ft(4.5)),(ft(93),ft(27))],'A-FLOR-OVHD'); v.poly(OPEN_BELOW,'A-FLOR-OVHD'); v.text('OPEN ABOVE', ft(24.6), ft(44.6), .07); v.text('GIRDER ABOVE', ft(92.3), ft(12), .06, rot=90)
def stairs(v, l):
    S_ = STAIR; a, b = S_['x1']; c, d = S_['x2']; mid = S_['y0']-5.2*TREAD
    if l == 1:
        for k in range(0, 9): v.line([(a,S_['y0']-k*TREAD),(b,S_['y0']-k*TREAD)],'A-FLOR-STRS')
        v.line([(b,S_['y1']),(b,S_['y0'])],'A-FLOR-STRS'); v.line([(b,S_['y1']),(d,S_['y1'])],'A-FLOR-STRS')
        for k in range(3, 8): v.line([(c,S_['y1']+k*TREAD),(d,S_['y1']+k*TREAD)],'A-FLOR-OVHD')
    else:
        for k in range(0, 9): v.line([(a,S_['y0']-k*TREAD),(b,S_['y0']-k*TREAD)],'A-FLOR-STRS'); v.line([(c,S_['y0']-k*TREAD),(d,S_['y0']-k*TREAD)],'A-FLOR-STRS')
        v.poly(box(b,S_['y1'],c,S_['y0']),'A-FLOR-STRS')
        for p, q in GUARDS: v.poly(LineString([p,q]).buffer(1.6, cap_style=3),'A-FLOR-STRS')
    x = (a+b)/2 if l == 1 else (c+d)/2; v.line([(x,S_['y0']+(10 if l == 1 else 6)),(x,S_['y1']+8)],'A-FLOR-STRS'); v.line([(x-3,S_['y1']+15),(x,S_['y1']+8),(x+3,S_['y1']+15)],'A-FLOR-STRS'); v.text(f'{NR}R AT {RISE:.2f}"', (a+d)/2, ft(11.5), .06)
stairs(v, 1)
def outer(v, l, B, T, L_, R_, step=24, lo=None):
    full = [FOOT1, FOOT2][l-1]; x0, y0, x1, y1 = full.bounds
    for out, ax, base, sg in ((-1,'h',B,-1),(1,'h',T,1),(-1,'v',L_,-1),(1,'v',R_,1)):
        a, c, f = breaks(l, out, ax); lo, hi = (x0, x1) if ax == 'h' else (y0, y1); c = sorted(set(c)|{lo, hi}); a = sorted(set(a)|{lo, hi})
        def thin(q, fix): 
            o = [q[0]]
            for u in q[1:]:
                if u-o[-1] < 17 and u not in fix: continue
                if u-o[-1] < 17 and o[-1] not in fix: o.pop()
                o.append(u)
            return o
        a = thin(a, set(c)); foot = lambda u: f.get(u, base); ang = 0 if ax == 'h' else 90
        v.chain(a, base, foot, ang); 
        if a != c and len(c) > 2: v.chain(c, base+sg*step, base, ang); k = 2
        else: k = 1
        v.chain([lo, hi], base+sg*step*k, base+sg*step*(k-1), ang)
outer(v, 1, ft(-8.4), ft(59.6), ft(-4), ft(109.4))
GX = [(0,'1'),(21,'2'),(36,'3'),(56,'4'),(71,'5'),(93,'6'),(106,'7')]; GY = [(6,'A'),(14,'B'),(27,'C'),(46,'D'),(52,'E')]
for x, n in GX: v.line([(ft(x),ft(64)),(ft(x),ft(65.7))],'A-GRID'); v.ins('GRID-BUBBLE',ft(x),ft(66.6),'A-GRID',dict(NO=n))
for y, n in GY: v.line([(ft(-8.4),ft(y)),(ft(-9.4),ft(y))],'A-GRID'); v.ins('GRID-BUBBLE',ft(-10.3),ft(y),'A-GRID',dict(NO=n))
def rdim(v, name, hy=None, vx=None):
    r = room(name); a, b, c, d = r.b
    if hy: v.dim(a, c, ft(hy), 0)
    if vx: v.dim(b, d, ft(vx), 90)
for n, h, x in (('STUDY',8.0,34.2),('GREAT ROOM',30.0+4.9,25.6),('BREAKFAST',42.6,43.6),('KITCHEN',42.2,56),('DINING ROOM',8.4,57.45),('PRIMARY BEDROOM',36.9,15.6),('PRIMARY BATH',32.2,4.65),('PRIMARY CLOSET',15.55,18.3),('FOYER',13.2,37.4),('LAUNDRY',None,72.2),('MUDROOM',None,None)): rdim(v, n, h, x)
v.dim(ft(71.5), ft(93), ft(18.6)+90, 0); v.dim(ft(2.5), ft(27), ft(90.9), 90); v.dim(ft(93), ft(105.5), ft(22.85), 0); v.dim(ft(4.5), ft(26.5), ft(104.3), 90)
v.text('FIREPLACE, DIRECT VENT GAS', ft(24.5), ft(37.3), .06, rot=90); v.text('ISLAND', ft(62.3), ft(37.3), .075, rot=90); v.text('FRIDGE', ft(69.1), ft(34.6), .058, rot=90); v.text('RANGE', ft(68), ft(39.4), .055, rot=90); v.text('W', ft(77.2), ft(42.2), .08); v.text('D', ft(81.9), ft(42.2), .08); v.text('AHU', ft(86.5), ft(29.4), .07); v.text('WH', ft(90.8), ft(29.2), .07); v.text('LOCKERS', ft(74.5), ft(34.5), .06); v.text('SHOWER', ft(3.5), ft(26.5), .06); v.text('COVERED PORCH', ft(51), ft(7.2), .09, st='TITLE'); v.text("20'-0\" X 6'-0\"", ft(51), ft(6.4), .07); v.text('COVERED REAR PORCH', ft(56.5), ft(51.4), .1, st='TITLE'); v.text("29'-0\" X 10'-0\"", ft(56.5), ft(50.5), .078); v.text('PATIO, PAVERS', ft(32), ft(51.4), .1, st='TITLE'); v.text("21'-0\" X 10'-0\"", ft(32), ft(50.5), .078); v.text('CONCRETE DRIVEWAY', ft(82), ft(-3), .09, st='TITLE')
def secmark(v, x, y, n, sheet, rot): v.ins('SECTION-MARK', x, y, 'A-ANNO-SYMB', dict(NO=n, SHEET=sheet), rot)
CUT_Y, CUT_X = 37.0*12+.0137, 50*12+.0137
for x, r in ((-1.9,0),(107.5,0)): secmark(v, ft(x-(.5 if x < 0 else 0)), CUT_Y-2, '1', 'A-301', r)
v.line([(ft(-1),CUT_Y),(ft(2),CUT_Y)],'A-ANNO-SYMB',linetype='CENTER2'); v.line([(ft(94),CUT_Y),(ft(106.6),CUT_Y)],'A-ANNO-SYMB',linetype='CENTER2')
for y in (0.1,59.0-1.2): 
    r = msp.add_blockref('SECTION-MARK', v.p(CUT_X+(26 if y > 5 else 0)*0, ft(y)), dxfattribs=dict(layer='A-ANNO-SYMB', rotation=90)); r.add_auto_attribs(dict(NO='2', SHEET='A-301'))
v.line([(CUT_X,ft(1)),(CUT_X,ft(4))],'A-ANNO-SYMB',linetype='CENTER2')
s1.title(1,'FIRST FLOOR PLAN',1.0,1.05)
s1.notes('GENERAL NOTES',['1. EACH SHEET SHOWS THE CONCEPT STATUS IN THE TITLE BLOCK.','2. DIMENSIONS ARE TO THE FACE OF FRAMING. DO NOT SCALE THE SHEETS.','3. ROOM SIZES ARE CLEAR SIZES BETWEEN WALLS.','4. HEADERS, FOOTINGS AND TRUSSES: ENGINEER TO DESIGN.','5. DOOR NUMBERS AND WINDOW LETTERS: SEE SCHEDULES ON A-202.'],9.3,1.55)
s1.notes('GARAGE SEPARATION',['1/2" GYPSUM ON THE GARAGE SIDE (TABLE R302.6).','DOOR 118: 20-MIN OR 1 3/8" SOLID (R302.5.1).','FLOOR SLOPES TO THE VEHICLE DOORS (R309.1).'],15.6,1.55)
s1.notes('SYMBOLS',['SD  SMOKE ALARM (R314)','SC  SMOKE + CO ALARM (R314, R315)','DASHED RED: ROOF EDGE ABOVE'],20.7,1.55)
s1.notes('SAFETY GLASS',['IN DOORS AND WHERE THE SCHEDULE SAYS "TEMPERED"','(R308.4). ARCHITECT TO CONFIRM EACH PLACE.'],25.2,1.55)
# ================================================================= A-102
s2 = Sheet('A-102','SECOND','FLOOR PLAN',1,north=True); v = View(s2, -2.0, 5.6); P2 = v
for p in PLANES:
    if p.grp != 'U':
        for g in p.vis: v.poly(g.difference(FOOT2.buffer(1)).intersection(box(ft(14.4),ft(-2),ft(77.4),ft(59))), 'A-ROOF')
plan(v, 2); labels(v, 2); stairs(v, 2); v.poly(unary_union([p.poly for p in PLANES if p.grp == 'U']), 'A-ROOF-OVHD')
v.line([(OPEN_BELOW.bounds[0],OPEN_BELOW.bounds[1]),(OPEN_BELOW.bounds[2],OPEN_BELOW.bounds[3])],'A-FLOR-OVHD'); v.line([(OPEN_BELOW.bounds[0],OPEN_BELOW.bounds[3]),(OPEN_BELOW.bounds[2],OPEN_BELOW.bounds[1])],'A-FLOR-OVHD')
outer(v, 2, ft(-1.4), ft(59.8), ft(14.4), ft(77.4))
for x, n in GX[1:5]: v.line([(ft(x),ft(64)),(ft(x),ft(65.7))],'A-GRID'); v.ins('GRID-BUBBLE',ft(x),ft(66.6),'A-GRID',dict(NO=n))
for n, h, x in (('BEDROOM 2',8.5,33.0),('BEDROOM 3',8.5,58.9),('BEDROOM 4',33.6,61.15),('BATH 2',None,27.6),('BATH 3',24.6,None),('LOFT',30.6,43.3),('READING NOOK',11.6,46.9),('OPEN TO BELOW',31.2,23.4),('UPPER HALL',23.2,38.7)): rdim(v, n, h, x)
v.text("GUARD 38\" HIGH", ft(39), ft(29.8), .058); v.text('GUARD', ft(41.2), ft(33.5), .058, rot=90)
s2.title(1,'SECOND FLOOR PLAN',2.4,1.05)
rows = [[r.name, r.fin, {'hab':'5 1/4" WOOD','bath':'TILE','util':'TILE'}.get(r.kind,'5 1/4" WOOD') if r.kind != 'gar' else '-', 'GYP', ("20'-4\"" if r.name == 'GREAT ROOM' else "11'-2\"" if r.kind == 'gar' else "10'-0\"" if r.lvl == 1 else "9'-0\""), f'{sum(q.area for q in RM if q.name == r.name or (r.kind == "gar" and q.kind == "gar")):.0f}'] for r in RM if r.kind not in ('void',) and r.name not in ('STAIR WELL','STORAGE','GARAGE BAY 3')]
s2.table('ROOM FINISH SCHEDULE',['ROOM','FLOOR','BASE','WALLS','CEILING','AREA SF'],rows,22.9,22.7,[2.2,1.2,1.5,.95,1.2,1.2],.2,.082)
s2.table('ROOM PROGRAM: TARGET AND RESULT',['ROOM','TARGET SF','RESULT SF'],[[n,t,f'{sum(q.area for q in RM if q.name == n or (n == "3-CAR GARAGE" and q.name == "GARAGE BAY 3")):.0f}'] for _,n,t,_ in PROGRAM if n in ('GREAT ROOM','KITCHEN','DINING ROOM','STUDY','PRIMARY BEDROOM','BEDROOM 2','BEDROOM 3','BEDROOM 4','LOFT','3-CAR GARAGE')],22.9,13.4,[2.2,1.2,1.2],.2,.082)
s2.notes('NOTES',['1. GUARDS: 38" HIGH. OPENINGS LESS THAN 4".','2. HANDRAIL AT 36" ON EACH FLIGHT.','3. BEDROOM CASEMENTS GIVE THE','   EMERGENCY ESCAPE OPENING (R310).','4. SMOKE ALARMS: INTERCONNECT ALL.','5. BATH FANS: DUCT TO THE OUTSIDE.'],28.0,13.3)
# stair section comes with the sections below
# ================================================================= A-103
s3 = Sheet('A-103','ROOF','PLAN',2,north=True); v = View(s3, 3.05, 4.9); P3 = v
top, _ = view('top', [s for s in SOL if s['g'][:4] == 'roof' or s['g'] == 'chim'])
SH = ('SHINGLE',[(0,(0,0),(0,8),[])])
for g, m, t in top:
    if m == 'shingle':
        p = next(p for p in PLANES if 'roof:'+p.name == t); ns = abs(p.b) > abs(p.a); v.hatch(g, 'A-ROOF-PATT', ('SHINGLE-H' if ns else 'SHINGLE-V', [(0 if ns else 90,(0,0),(0,9) if ns else (9,0),[])])); 
for l in lines([g for g, m, t in top if m in ('shingle',)]): v.line(l, 'A-ROOF')
for l in lines([g for g, m, t in top if 'chim' in t]): v.line(l, 'A-WALL')
v.poly(FOOT1, 'A-ROOF-OVHD', color=8); v.poly(FOOT2, 'A-ROOF-OVHD', color=8)
def slope(v, x, y, p, d):
    x, y = ft(x), ft(y); dx, dy = {'s':(0,-1),'n':(0,1),'w':(-1,0),'e':(1,0)}[d]; v.line([(x,y),(x+dx*34,y+dy*34)],'A-ANNO-TEXT'); a, b = x+dx*34, y+dy*34; v.line([(a-dx*8-dy*4,b-dy*8-dx*4),(a,b),(a-dx*8+dy*4,b-dy*8+dx*4)],'A-ANNO-TEXT'); v.text(f'{p}:12', x-dx*10+(20 if dy else 0), y-dy*7+(0 if dy else 0), .1)
for a in ((46,22,8,'s'),(46,36,8,'n'),(25.4,10,8,'w'),(31.8,10,8,'e'),(60.4,10,8,'w'),(66.8,10,8,'e'),(10,28,6,'s'),(10,42,6,'n'),(7.6,15.2,6,'w'),(12.6,15.2,6,'e'),(82,19,7,'s'),(82,32,7,'n'),(78.6,5,7,'w'),(85.6,5,7,'e'),(99.6,12,7,'s'),(99.6,19,7,'n'),(52.4,7.4,3,'s'),(56,49.5,3,'n')): slope(v, *a)
outer3 = [(ft(-1),''),]
bx0 = unary_union([p.poly for p in PLANES]).bounds
v.chain(sorted({ft(0)-12,ft(21)-12,ft(71)+12,ft(93)+12,ft(106)+12}), ft(-3), ft(-3)+20, 0); v.chain([ft(0)-12,ft(106)+12], ft(-5), ft(-3), 0)
v.chain(sorted({ft(2)-16,ft(23),ft(44)+16}), ft(110), ft(108.2), 90); v.chain(sorted({ft(14)-16,ft(33),ft(52)+16}), ft(-4), ft(-2.2), 90)
for x, n in GX: v.line([(ft(x),ft(60)),(ft(x),ft(62))],'A-GRID'); v.ins('GRID-BUBBLE',ft(x),ft(62.9),'A-GRID',dict(NO=n))
for t, x, y, tx, ty in (('RIDGE, CONTINUOUS VENT',50,28,75,51),('VALLEY, METAL FLASHING',35.97,10.06,36.2,1.0),('STONE CHIMNEY, TOP 2 FT ABOVE RIDGE',22.7,37.3,12,58.4),('VALLEY',73.93,2.9,67.5,-0.6),('STEP FLASHING AT WALL',71,34,89,51.8),('LOW SLOPE 3:12: DOUBLE UNDERLAYMENT (R905.2.2)',66,53,75,57.8),('GUTTER, TYPICAL AT EAVES',30,47.3,32,55.4),('RIDGE',10,33,-1,56)): v.lead(ft(x),ft(y),ft(tx),ft(ty),t)
for x, y in ((21,4.9),(36.6,8.6),(55.4,8.6),(0,53.3),(20,53.3),(0,12.7),(72,0.7),(106,2.7),(106,28.3),(93,45.3),(42,47.4),(70,57.1),(37,2.9),(56.6,2.9)): msp.add_circle(v.p(ft(x),ft(y)), 5, dxfattribs=dict(layer='A-TAGS-GLAZ')); v.text('DS', ft(x)+(14 if x not in (36.6,) else 14), ft(y)+(-8 if y < 20 else 8), .058, 'A-TAGS-GLAZ')
s3.title(1,'ROOF PLAN',1.0,1.05)
RA = sum(p_.area*math.hypot(1, p.pitch/12) for p in PLANES for p_ in p.vis)/144
s3.notes('ROOF NOTES',['1. ASPHALT SHINGLES, DARK GRAY, ON 30 LB FELT AND 1/2" DECK.',f'2. SLOPED ROOF AREA: ABOUT {RA:,.0f} SF.','3. EAVES 16" (MAIN ROOFS), RAKES 12".','4. DS = DOWNSPOUT. DRAIN 5 FT OR MORE FROM THE HOUSE.','5. ATTIC VENTS: 1/150 OF THE ATTIC AREA (R806.2).'],10.5,1.55)
# ================================================================= elevations
MATL = {'glass':'A-GLAZ','frame':'A-GLAZ','glassd':'A-DOOR','entry':'A-DOOR','garage':'A-DOOR','shingle':'A-ROOF','fascia':'A-ROOF','soffit':'A-ROOF','cedarp':'A-ROOF'}
def rank(m, t):
    if t in ('door','doorglass','sill'): return 'A-DOOR'
    if t in ('wframe','muntin','glass'): return 'A-GLAZ'
    return MATL.get(m, 'A-ELEV')
ELEX = [s for s in SOL if EXT(s) and s['g'][:4] != 'batt']; ELV = {}
def nice(v, items, low=None):
    by = {}
    clip = box(-BIG, low, BIG, BIG) if low is not None else None
    for g, m, t in items:
        for q in polys(g.intersection(clip) if clip is not None else g): by.setdefault(rank(m, t), []).append((q, m, t))
    for lay, L in by.items():
        for l in lines([q for q, _, _ in L]): v.line(l, lay)
    return by
STONEH = ('STONE',[(0,(0,0),(9,9),[]),(90,(0,0),(9,18),[9,-9])]); BATT = ('BATTEN',[(90,(0,0),(16,0),[])]); SHAKE = ('SHAKE',[(0,(0,0),(3,6),[]),(90,(0,0),(3,6),[6,-6])]); ROOFH = ('ROOFING',[(0,(0,0),(0,6),[])])
def elev(v, name):
    vis, _ = view(name, ELEX); ELV[name] = vis; nice(v, vis, GRADE)
    for mt, pat, lay in (('siding',BATT,'A-ELEV-PATT'),('stone',STONEH,'A-ELEV-PATT'),('shingle',ROOFH,'A-ROOF-PATT'),('cedar',SHAKE,'A-ELEV-PATT')):
        for g, m, t in vis:
            if m == mt and g.area > 60:
                org = v.p(0,0); d = [(a,(o[0],o[1]),of,ln) for a,o,of,ln in pat[1]]; v.hatch(g.intersection(box(-BIG,GRADE,BIG,BIG)), lay, (pat[0], d))
    x0, x1 = min(g.bounds[0] for g,_,_ in vis), max(g.bounds[2] for g,_,_ in vis); v.line([(x0-40,GRADE),(x1+(14 if name == 'left' else 40),GRADE)],'A-ELEV-GRND')
    f = unary_union([w.rect.buffer(7, join_style=2) for w in WALLS if w.lvl == 1 and w.ext]); sx = VIEWS[name][0]; q = [sum(a*b for a, b in zip(p, sx)) for g in polys(f) for p in g.exterior.coords]; v.line([(min(q),GRADE),(min(q),-56),(max(q),-56),(max(q),GRADE)],'A-FLOR-OVHD')
    for o in OPS:
        if o.kind != 'window' or (o.ax == 'h') != (name in ('front','rear')) or o.wall.out != {'front':-1,'rear':1,'left':-1,'right':1}[name]: continue
        sg = sx[0] if o.ax == 'h' else sx[1]; seen = [g for g, m, t in vis if t == 'glass' and box(sg*o.u-o.w/2, o.z0, sg*o.u+o.w/2, o.z1).buffer(1).contains(g)]
        if sum(g.area for g in seen) > .3*o.w*o.h: tw = o.type in 'BEG'; v.ins('TAG-WINDOW', sg*o.u-(o.w/4 if tw else 0), o.z0+o.h*(.27 if o.type == 'E' else .42), 'A-TAGS-GLAZ', dict(NO=o.type, SIZE=f'{o.w}x{o.h}', SILL=str(o.sill), LEVEL=str(o.lvl)), sc=.9)
    for o in OPS:
        if o.kind == 'door' and o.wall.ext and (o.ax == 'h') == (name in ('front','rear')) and o.wall.out == {'front':-1,'rear':1,'left':-1,'right':1}[name]:
            sg = sx[0] if o.ax == 'h' else sx[1]; fx, fz = {'101':(18,.24),'113':(24,.42),'112':(18,.42),'123':(12,.38),'124':(13.5,.38)}.get(o.id, (0,.41)); v.ins('TAG-DOOR', sg*o.u+fx, o.z0+o.h*fz, 'A-TAGS-DOOR', dict(NO=o.id, SIZE=f'{o.w}x{o.h}', TYPE=o.style.upper()), sc=.8 if o.style == 'overhead' else 1)
    return x0, x1
LV = [(GRADE,'GRADE'),(F1,'FIRST FLOOR'),(C1,'CEILING 1'),(F2,'SECOND FLOOR'),(C2,'CEILING 2'),(round(SPRING2+8*18),'RIDGE')]
def levels(v, x, sg=1, lv=LV):
    for z, n in lv:
        v.line([(x-sg*16,z),(x+sg*30,z)],'A-DIMS'); v.line([(x+sg*30-4,z+5),(x+sg*30,z),(x+sg*30+4,z+5),(x+sg*30-4,z+5)],'A-DIMS'); dz = {'CEILING 1':-6.5,'SECOND FLOOR':6.5}.get(n, 0)
        v.text(f'{n}  {"+" if z > 0 else ""}{fmt(z)}', x+sg*38, z+dz, .082, 'A-DIMS', TA.MIDDLE_LEFT if sg > 0 else TA.MIDDLE_RIGHT)
    zs = [z for z, _ in lv if z not in (C1, C2)]; v.chain(zs, x+sg*8, x, 90)
s4 = Sheet('A-201','FRONT AND REAR','ELEVATIONS',3); vf = View(s4, 2.6, 3.0); elev(vf,'front'); vr = View(s4, 2.6+106/4, 14.0); elev(vr,'rear')
levels(vf, ft(108.6)); levels(vr, ft(2.6))
for x, n in GX: vf.line([(ft(x),-62),(ft(x),-70)],'A-GRID'); vf.ins('GRID-BUBBLE',ft(x),-81,'A-GRID',dict(NO=n)); vr.line([(-ft(x),-62),(-ft(x),-70)],'A-GRID'); vr.ins('GRID-BUBBLE',-ft(x),-81,'A-GRID',dict(NO=n))
s4.title(1,'FRONT ELEVATION (SOUTH)',21.0,1.32); s4.title(2,'REAR ELEVATION (NORTH)',15.75,12.32)
for t, x, y, tx, ty in (('ASPHALT SHINGLES, DARK GRAY',46,330,8,420),('BOARD AND BATTEN SIDING, WHITE',22.6,205,15,330),('CEDAR SHAKES IN GABLE',10,136,8,290),('STONE BASE WITH CAP',22.5,6,-4,60),('WOOD GARAGE DOORS',95,60,99.5,300),('8" X 8" POST ON STONE PIER',55.2,60,73,352),('LOUVER VENT',63.5,272,76,390),('STONE CHIMNEY',22.7,405,30,425)):
    if t[:5] == 'STONE' and 'BASE' in t: vf.lead(ft(23),4,ft(7.5),-38,t)
    elif t[:4] == 'WOOD': vf.lead(ft(99.5),70,ft(94),262,t)
    else: vf.lead(ft(x),y,ft(tx),ty,t)
for t, x, y, tx, ty in (('ASPHALT SHINGLES',-46,330,-86,400),('BOARD AND BATTEN SIDING',-85,60,-96,290),('PORCH ROOF 3:12',-66,140,-76,330),('SLIDING GLASS DOOR',-31.75,60,-12,290)): vr.lead(ft(x),y,ft(tx),ty,t)
# ================================================================= A-202
s5 = Sheet('A-202','SIDE ELEVATIONS','AND SCHEDULES',4); vl = View(s5, 2.6+53/4+1.3, 14.0); elev(vl,'left'); vg = View(s5, 3.6, 3.0); elev(vg,'right')
levels(vl, ft(6.4)); levels(vg, ft(59.5))
s5.title(1,'LEFT ELEVATION (WEST)',6.22,12.32); s5.title(2,'RIGHT ELEVATION (EAST)',10.95,1.32)
vl.lead(ft(-33),240,ft(-50),330,['ROOF PITCH','6:12']); vl.lead(ft(-43.3),60,ft(-53),-40,'BOARD AND BATTEN SIDING'); vg.lead(ft(36),180,ft(50),320,['ROOF PITCH','7:12']); vg.lead(ft(35.5),340,ft(48),400,'STONE CHIMNEY')
for v_, sg in ((vl,-1),(vg,1)):
    for y, n in GY: v_.line([(sg*ft(y),-62),(sg*ft(y),-70)],'A-GRID'); v_.ins('GRID-BUBBLE',sg*ft(y),-81,'A-GRID',dict(NO=n))
ST = {'swing':'SWING','pair':'PAIR, SWING','entry':'PAIR, SWING','bifold':'BIFOLD','slider':'SLIDING','overhead':'OVERHEAD','cased':'CASED OPENING'}
rmat = lambda o: 'EXTERIOR' if o.wall.ext else 'RATED' if '20-MIN' in o.note else 'INTERIOR'
s5.table('DOOR SCHEDULE',['NO.','WIDTH','HEIGHT','TYPE','CLASS','NOTE'],[[o.id,fmt(o.w),fmt(o.h),ST[o.style],rmat(o),o.note.replace('EGRESS DOOR. ','EGRESS. ') or '-'] for o in OPS if o.kind == 'door'],21.4,22.75,[.6,.85,.85,1.55,1.1,5.6],.2,.08)
win = {}
for o in OPS:
    if o.kind == 'window': win.setdefault(o.type, []).append(o)
egr = lambda t: (lambda nc: f'{nc[0]*nc[1]/144:.1f}' if nc[0] else 'FIXED')(WTYPES[t][4])
s5.table('WINDOW SCHEDULE',['TYPE','QTY','WIDTH','HEIGHT','STYLE','SILL ABOVE FLOOR','CLEAR SF/UNIT','GLASS'],[[t,len(L),fmt(L[0].w),fmt(L[0].h),L[0].style,', '.join(sorted({fmt(o.sill) for o in L})),egr(t),'TEMPERED' if any(o.note for o in L) else '-'] for t, L in sorted(win.items())],21.4,14.8,[.6,.55,.85,.85,2.95,1.7,1.35,1.1],.2,.08)
s5.ptext('TEMPERED: ALL TYPE D, AND THE TWO TYPE C WINDOWS AT THE STAIR. CLEAR SF: VERIFY WITH THE MANUFACTURER.',21.4,12.55,.075)
vt = View(s5, 21.9, 4.7); x = 0; y = ft(18.6)
for i, (t, L) in enumerate(sorted(win.items())):
    o = L[0]
    if i == 5: x = 0; y = ft(6.2)
    loc = [s for s in SOL if s['t'] in ('casing','wframe','muntin','glass') and s['g'] == f'win{o.lvl}' and abs(s['O'][1 if o.ax == 'h' else 0]-o.wall.face) < 8]; F_ = 'front' if o.wall.out < 0 and o.ax == 'h' else 'rear' if o.ax == 'h' else 'left' if o.wall.out < 0 else 'right'; sg = VIEWS[F_][0][0 if o.ax == 'h' else 1]
    bb = box(sg*o.u-o.w/2-6, o.z0-4, sg*o.u+o.w/2+6, o.z1+6); it = [(g,m,tt) for g,m,tt in view(F_, [s for s in loc if abs((np.array(s['O'])+s['r'][0][0][0]*np.array(s['U']))[0 if o.ax == 'h' else 1]-o.u) < o.w])[0] if bb.contains(g)]
    from shapely.affinity import translate
    it = [(translate(g, x-(sg*o.u-o.w/2), y-o.z0), m, tt) for g, m, tt in it]; nice(vt, it); vt.dim((x,y-4),(x+o.w,y-4),y-14,0); vt.dim((y,x-6),(y+o.h,x-6),x-12,90); vt.ins('TAG-WINDOW',x+o.w/2,y+o.h+17,'A-TAGS-GLAZ',dict(NO=t,SIZE='-',SILL='-',LEVEL='LEGEND')); x += o.w+30
s5.title(3,'WINDOW TYPES',21.6,3.9); s5.title(4,'NOTES',21.6,3.0,' ')
s5.notes('',['1. EACH BEDROOM HAS A CASEMENT WITH 5.7 SF OR MORE CLEAR OPENING (R310.2.1).','2. DOOR 101 IS THE REQUIRED EGRESS DOOR: 32" CLEAR OR MORE (R311.2).','3. DOOR 118: SELF-CLOSING AND SELF-LATCHING (R302.5.1).','4. NUMBERS ON THE PLANS AND ELEVATIONS COME FROM THE SAME MODEL AS THIS TABLE.'],22.0,2.75)
# ================================================================= A-301
s6 = Sheet('A-301','BUILDING SECTIONS','AND WALL SECTION',5,'AS NOTED')
SECL = lambda m, t: 'A-GLAZ' if t in ('wframe','muntin','glass') else 'A-DOOR' if t in ('door','doorglass') else 'A-FLOR-STRS' if t in ('stair','guard') else 'A-ROOF' if t[:5] == 'roof:' else 'A-SECT-BYND'
def section(v, name, cut, clip=None):
    vis, C = view(name, SOL, cut); by = {}
    for g, m, t in vis:
        for q in polys(g.intersection(clip)) if clip is not None else [g]: by.setdefault(SECL(m, t), []).append(q)
    fb = unary_union([g.boundary for g, m, t in vis if t[:4] == 'furn']).buffer(.2)         # the front object gives the line, not the door behind it
    for lay, L in by.items():
        for l in lines(L):
            if lay == 'A-SECT-BYND': v.line(l, lay); continue
            q = LineString(l).difference(fb)
            for k in getattr(q, 'geoms', [q]):
                if k.length > .8: v.line(list(k.coords), lay)
    gr = {}
    for p, m, t in C:
        k = 'conc' if m[0] in ('conc','cap') else 'glaz' if t in ('wframe','muntin','glass','casing') else 'other'; p = p.intersection(clip) if clip is not None else p
        gr.setdefault(k, []).append(p)
    for k, L in gr.items():
        u = unary_union([p.buffer(.05, join_style=2) for p in L]).buffer(-.04, join_style=2)
        if k == 'glaz': v.poly(u, 'A-GLAZ')
        else: v.poly(u, 'A-SECT'); v.hatch(u, 'A-SECT-PATT', ('CONC' if k == 'conc' else 'CUT', [(45,(0,0),(-2.5,2.5),[])] if k != 'conc' else [(45,(0,0),(-4,4),[]),(-45,(0,0),(4,4),[])]))
    return vis
v = View(s6, 1.6, 3.05); section(v,'front',CUT_Y); v.line([(ft(-4),GRADE),(ft(-.5),GRADE)],'A-ELEV-GRND'); v.line([(ft(93.5),GRADE),(ft(97),GRADE)],'A-ELEV-GRND'); levels(v, ft(98), lv=LV[:-1]+[(C2+44+36,'ROOF AT CUT')][:0]); s6.title(1,'BUILDING SECTION, LOOKING NORTH',1.6,.95)
def rn(v, L):
    for t, x, z in L: v.text(t, ft(x), z, .085)
rn(v, [('PRIMARY BEDROOM',11,112),('GREAT ROOM',35.5,124),('BREAKFAST',48,107),('KITCHEN',57,107),('LOFT',48,232),('BEDROOM 4',62,232),('LAUNDRY',77,110),('HOBBY',89,110),('ATTIC',50,300)])
def truss(v, x0, x1, zc, n=6):
    pass
v.lead(ft(22.7),330,ft(8),370,['CHIMNEY,','STONE ON FRAME']); v.lead(ft(47),130,ft(38),152,'FLOOR 16"'); v.lead(ft(60),320,ft(74),372,'ROOF TRUSSES AT 24" O.C.')
v2 = View(s6, 2.4+0, 14.0); v2.ox += ft(58); section(v2,'left',CUT_X); v2.line([(ft(-62),GRADE),(ft(-57),GRADE)],'A-ELEV-GRND'); v2.line([(ft(-2),GRADE),(ft(4),GRADE)],'A-ELEV-GRND'); levels(v2, ft(5.5)); s6.title(2,'BUILDING SECTION, LOOKING EAST' if 0 else 'BUILDING SECTION, LOOKING EAST',2.4,11.95)
for sg_, xx in ((-1,-46),(1,-10)): pass
for a, b in (((-46+1,C2+5),(-37,316)),((-37,316),(-34,C2+5)),((-34,C2+5),(-28,388)),((-28,388),(-22,C2+5)),((-22,C2+5),(-19,316)),((-19,316),(-11,C2+5))): v2.line([(ft(a[0]),a[1]),(ft(b[0]),b[1]-(8 if b[1] > 300 else 0))] if b[1] > 300 else [(ft(a[0]),a[1]-8),(ft(b[0]),b[1])],'A-SECT-BYND')
rn(v2, [('BREAKFAST',-35.9,92),('LOFT',-37.5,232),('HALL',-25,232),('GALLERY',-25.3,107),('STAIR',-15.6,150),('REAR PORCH',-51,72)]); v2.lead(ft(-7),92,ft(1),92,'PORCH')
v2.lead(ft(-17),34,ft(-8),-68,f'{NR} RISERS {RISE:.2f}", TREADS {TREAD}"'); v2.lead(ft(-40),295,ft(-52),390,'TRUSS, 8:12')
# wall section at 1/2" = 1'-0", drawn at full size, from the model levels
s6.title(3,'WALL SECTION AT PRIMARY SUITE',22.6,11.95,'SCALE: 1/2" = 1\'-0"')
W0 = 3200; vw = View(s6, 0, 0, 48); vw.ox, vw.oy = 0, -3400                                       # full size, separate place in model space
s6.lay.add_viewport(center=(27.45,17.85), size=(9.9,11.0), view_center_point=(vw.ox+42, vw.oy+66), view_height=11.0*24, dxfattribs=dict(layer='A-VPRT'))
L = lambda pts, lay='A-SECT', close=False: vw.line(pts, lay, close)
def B_(x0,y0,x1,y1,lay='A-SECT',pat=None): vw.line([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lay,True); pat and vw.hatch(box(x0,y0,x1,y1),'A-SECT-PATT',pat)
CON = ('CONC',[(45,(0,0),(-3,3),[]),(-45,(0,0),(3,3),[6,-6])]); INS = ('INSUL',[(60,(0,0),(4,0),[]),(-60,(0,0),(4,0),[])]); EAR = ('EARTH',[(45,(0,0),(-4,4),[])])
B_(-10,-56,16,-46,pat=CON); B_(-.5,-46,7.5,-10,pat=CON); B_(7.5,-5,64,-1,pat=CON); B_(7.5,-9,64,-5,pat=('GRAVEL',[(0,(0,0),(3,2),[1,-4])])); B_(7.5,-46,9.5,-5,pat=INS)
B_(0,-10,6,-8.5); B_(.5,-8.5,6,-1); B_(.5,-1,6,0.5)
WS = 36; WH = 96
B_(.5,.5,6,WS-3,pat=INS); B_(.5,WS-3,6,WS-1.5); B_(0,.5,.5,WS-1.5); B_(-.8,-10,0,WS-3,'A-ELEV'); B_(6,.5,6.5,WS-1.5); B_(6.5,0,7.1,5.25)
B_(-1.6,WS-3,6.8,WS,'A-DOOR'); B_(1.6,WS,5.2,WS+2,'A-GLAZ'); B_(3.1,WS+2,3.6,WH-2,'A-GLAZ'); B_(1.6,WH-2,5.2,WH,'A-GLAZ')
B_(.5,WH,6,WH+9.25,pat=('WOOD',[(30,(0,0),(0,2),[])])); B_(0,WH,.5,C1); B_(-.8,WH+4,0,C1-2,'A-ELEV'); B_(6,WH,6.5,C1); B_(.5,WH+9.25,6,C1-3,pat=INS); B_(.5,C1-3,6,C1)
B_(6.5,C1-.5,64,C1); vw.hatch(box(6.5,C1+3.6,64,C1+17),'A-SECT-PATT',INS); L([(-14,C1),(64,C1)],'A-SECT'); L([(-14,C1+3.5),(64,C1+3.5)],'A-SECT-BYND')
m = .5; z = lambda x, d=0: SPRING1+m*x-d
L([(-16,z(-16)),(64,z(64))]); L([(-16,z(-16,1)),(64,z(64,1))]); L([(-16,z(-16,5)),(64,z(64,5))]); B_(-17,z(-16,8.5),-16,z(-16)+.4); L([(-22,z(-16,7)),(-22,z(-16,2)),(-21.4,z(-16,2)),(-21.4,z(-16,6.4)),(-17,z(-16,6.4))],'A-ELEV'); L([(-16,z(-16,8.4)),(0,z(-16,8.4))],'A-ELEV')
L([(22,C1+3.5),(38,z(38,5))],'A-SECT-BYND'); L([(38,z(38,5)),(56,C1+3.5)],'A-SECT-BYND'); L([(-46,GRADE),(-1,GRADE+1)],'A-ELEV-GRND'); vw.hatch(box(-46,-34,-10,GRADE),'A-SECT-PATT',EAR); L([(64,-12),(64,60),(61,63),(67,66),(64,69),(64,158)],'A-SECT-BYND')
def wl(x, y, ty, t): vw.line([(x,y),(70,ty),(74,ty)],'A-ANNO-NOTE'); [msp.add_text(a, height=2.0, dxfattribs=dict(layer='A-ANNO-NOTE', style='ARCH')).set_placement(vw.p(75.5, ty-(i-(len(t)-1)/2)*3.4), align=TA.MIDDLE_LEFT) for i, a in enumerate(t)]
for a in ((40,z(40),166,['SHINGLES ON FELT AND 1/2" DECK']),(46,z(46,3),155,['TRUSSES AT 24" O.C.','(ENGINEER TO DESIGN)']),(50,C1+11,141,['CEILING INSULATION R-49: VERIFY','WITH LOCAL ENERGY CODE']),(5,C1-1.5,127,['DOUBLE TOP PLATE,','HURRICANE TIES']),(4,WH+5,112,['HEADER: ENGINEER TO SIZE']),(3.4,66,90,['WINDOW TYPE J OR C']),(3,22,60,['2X6 AT 16" O.C.,','INSULATION R-20: VERIFY']),(-.4,14,42,['BOARD AND BATTEN ON','WRAP AND SHEATHING']),(6.2,8,26,['1/2" GYPSUM BOARD']),(5,-9.2,10,['TREATED SILL PLATE,','ANCHOR BOLTS']),(40,-3,-4,['4" SLAB ON VAPOR RETARDER','AND 4" GRAVEL']),(8.5,-30,-20,['RIGID INSULATION']),(3,-36,-33,['8" CONCRETE STEM WALL']),(10,-51,-47,['FOOTING 26" X 10": VERIFY','BOTTOM BELOW FROST LINE'])): wl(*a)
for t, x, y in (('GRADE',-38,-14.5),('6" MIN.',-14,-13.5)): msp.add_text(t, height=2.0, dxfattribs=dict(layer='A-ANNO-NOTE', style='ARCH')).set_placement(vw.p(x,y), align=TA.MIDDLE_CENTER)
s6.ptext('NOTE: FROST DEPTH, INSULATION VALUES AND CONNECTORS DEPEND ON THE SITE. THE SITE IS NOT SELECTED.',11.0,.75,.08)
s6.ptext('NOTE: SECTION 1 CUTS AT Y = 37\'-0", SECTION 2 AT X = 50\'-0" FROM GRID 1.',11.0,.98,.08)
# ---------------------------------------------------------------- stair section on A-102
vs = View(s2, 24.9, 5.0); clip = box(-ft(29.5), -14, -ft(9.6), C2+8); vs.ox += ft(29.5); section(vs,'left',ft(54)+.0137, clip); vs.dim(-(STAIR['y0']), -(STAIR['y1']), -26, 0); vs.chain([0, STAIR['zl'], F2], -ft(8.6), -ft(10), 90); s2.title(2,'STAIR SECTION, LOOKING EAST',22.9,3.6)
vs.lead(-ft(19.6),122,-ft(31.5),60,['HEADROOM 6\'-8"','MIN. (R311.7.2)']); s2.ptext(f'{NR} RISERS AT {RISE:.3f}", 16 TREADS AT 10 1/2" + 1 LANDING.',22.95,3.15,.08); s2.ptext('LIMITS: RISER 7 3/4" MAX. (R311.7.5.1), TREAD 10" MIN. (R311.7.5.2).',22.95,2.98,.08)
# ---------------------------------------------------------------- finish
for k_, q in dict(P1=P1,P2=P2,ROOF=P3,front=vf,rear=vr,left=vl,right=vg).items(): doc.header.custom_vars.append('VIEW_'+k_, f'{q.ox:.3f},{q.oy:.3f}')
for q in SHEETS: doc.header.custom_vars.append('SHEET_'+q.no, f'{q.ox:.3f},{q.oy:.3f}')
doc.layouts.delete('Layout1') if 'Layout1' in doc.layout_names() else None
msp.reset_extents = None; doc.set_modelspace_vport(height=2700, center=(2650, -80))
if __name__ == '__main__': out = sys.argv[1] if len(sys.argv) > 1 else '../house.dxf'; doc.saveas(out); print('saved', out, len(msp), 'entities;', doc.layout_names())
