"""Opens house.dxf again: audit, text-overlap test, one PNG for each sheet, and film lines (sheets.bin/json).
python readback.py png|lines|audit [sheet ...]"""
import sys, json, os, math, ezdxf, font
from ezdxf import disassemble
from shapely.geometry import Polygon, LineString
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); DXF = os.path.join(HERE, '..', 'house.dxf')
def load():
    doc = ezdxf.readfile(DXF); a = doc.audit(); return doc, a
def stroke_font(doc):
    f = font.install()
    for s in doc.styles: s.dxf.font = f
def overlaps(doc):
    """pairs of texts that overlap, in model space and in each layout"""
    out = []
    for lay in doc.layouts:
        T = []
        for e in disassemble.recursive_decompose(lay):
            if e.dxftype() in ('TEXT','ATTRIB','MTEXT') and not (e.dxftype() == 'ATTRIB' and e.is_invisible):
                s = e.plain_text() if e.dxftype() != 'ATTRIB' else e.dxf.text
                if not s.strip(): continue
                p = [ (v.x, v.y) for v in disassemble.make_primitive(e).vertices()]
                if len(p) >= 4: T.append((Polygon(p[:4]).buffer(0), s, e.dxf.layer))
        G = [t[0].buffer(-.12*min(t[0].bounds[2]-t[0].bounds[0], t[0].bounds[3]-t[0].bounds[1]), join_style=2) for t in T]; tr = STRtree(G)
        for i, g in enumerate(G):
            for j in tr.query(g):
                if j > i and g.intersection(G[j]).area > 0: out.append((lay.name, T[i][1], T[j][1], [round(v) for v in g.centroid.coords[0]]))
    return out
def outside(doc, sheets):
    out = []; n = 0
    for e in disassemble.recursive_decompose(doc.modelspace()):
        if e.dxftype() not in ('TEXT','MTEXT','ATTRIB') or (e.dxftype() == 'ATTRIB' and e.is_invisible): continue
        v = [(q.x, q.y) for q in disassemble.make_primitive(e).vertices()]; n += 1
        if len(v) < 4 or v[0][1] < -2400: continue
        for no, (ox, oy) in sheets.items():
            i = [ox+.5*48 <= x <= ox+32.6*48 and oy+.5*48 <= y <= oy+23.5*48 for x, y in v]
            if all(i): break
        else: out.append(((e.plain_text() if e.dxftype() != 'ATTRIB' else e.dxf.text), [round(q) for q in v[0]]))
    return out, n
def recorder(doc, name):
    """polylines and filled triangles of one layout as the drawing front end shows them"""
    from ezdxf.addons.drawing import Frontend, RenderContext, config, layout as dl
    from ezdxf.addons.drawing.recorder import Recorder, PointsRecord, SolidLinesRecord, PathRecord, FilledPathsRecord
    ctx = RenderContext(doc); r = Recorder(); cfg = config.Configuration(background_policy=config.BackgroundPolicy.CUSTOM, custom_bg_color='#212830', lineweight_scaling=1, hatch_policy=config.HatchPolicy.NORMAL)
    Frontend(ctx, r, config=cfg).draw_layout(doc.layouts.get(name)); return r.player(), cfg
def png(doc, name, path, dpi=150):
    from ezdxf.addons.drawing import Frontend, RenderContext, config, pymupdf, layout as dl
    cfg = config.Configuration(background_policy=config.BackgroundPolicy.CUSTOM, custom_bg_color='#212830', lineweight_scaling=.9, min_lineweight=.22)
    be = pymupdf.PyMuPdfBackend(); Frontend(RenderContext(doc), be, config=cfg).draw_layout(doc.layouts.get(name))
    open(path, 'wb').write(be.get_pixmap_bytes(dl.Page(36, 24, dl.Units.inch, dl.Margins.all(0)), fmt='png', dpi=dpi))
if __name__ == '__main__':
    mode, names = sys.argv[1], sys.argv[2:]; doc, a = load(); print('audit: errors', len(a.errors), 'fixes', len(a.fixes)); stroke_font(doc); names = names or [n for n in doc.layout_names() if n != 'Model']
    if mode == 'audit': o = overlaps(doc); print('text overlaps', len(o)); [print('  ', q) for q in o]
    if mode == 'png':
        os.makedirs(os.path.join(HERE, '..', 'sheets'), exist_ok=True)
        for n in names: png(doc, n, os.path.join(HERE, '..', 'sheets', n+'.png'), 150); print(n)
