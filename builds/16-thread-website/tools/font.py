# makes three weights (400, 500, 700) from the two masters on disk; subset to Latin; woff2 -> src/*.woff2
import sys, copy
from fontTools.ttLib import TTFont
from fontTools import subset
src, out = sys.argv[1], sys.argv[2]
A, B = (TTFont(f'{src}/BricolageGrotesque-{w}.ttf') for w in ('Regular', 'Bold'))
print('fvar' in A, A['head'].unitsPerEm, A['OS/2'].usWeightClass, B['OS/2'].usWeightClass)
uni = list(range(32, 127)) + [0xa0, 0xa9, 0xb0, 0xb7, 0xd7, 0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d, 0x2026, 0x20ac, 0x2192, 0x2212, 0xe9]
for w in (400, 500, 700):
    t = (w - 400) / 300; f = copy.deepcopy(A if t < 1 else B); bad = 0
    if 0 < t < 1:
        for g in f.getGlyphOrder():
            a, b = f['glyf'][g], B['glyf'][g]
            if a.isComposite() or a.numberOfContours <= 0:
                if a.isComposite():
                    for ca, cb in zip(a.components, b.components): ca.x = round(ca.x + (cb.x - ca.x) * t); ca.y = round(ca.y + (cb.y - ca.y) * t)
            elif len(a.coordinates) == len(b.coordinates):
                for i, (p, q) in enumerate(zip(a.coordinates, b.coordinates)): a.coordinates[i] = (round(p[0] + (q[0] - p[0]) * t), round(p[1] + (q[1] - p[1]) * t))
            else: bad += 1; continue
            wa, la = f['hmtx'][g]; wb, lb = B['hmtx'][g]; f['hmtx'][g] = (round(wa + (wb - wa) * t), round(la + (lb - la) * t))
        f['OS/2'].usWeightClass = w
    o = subset.Options(); o.flavor = 'woff2'; o.hinting = False; o.layout_features = ['kern', 'liga', 'tnum', 'mark', 'ccmp']
    s = subset.Subsetter(o); s.populate(unicodes=uni); s.subset(f); f.flavor = 'woff2'; f.save(f'{out}/b{w}.woff2'); print(w, 'incompatible glyphs:', bad)
