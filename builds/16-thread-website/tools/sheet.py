# python tools/sheet.py out.jpg cols cellwidth img... -> contact sheet
import sys
from PIL import Image
o, n, w, *f = sys.argv[1:]; n, w = int(n), int(w); I = [Image.open(x).convert('RGB') for x in f]; I = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in I]
rows = [I[k:k + n] for k in range(0, len(I), n)]; H = [max(i.height for i in r) for r in rows]; S = Image.new('RGB', (n * w + (n - 1) * 8, sum(H) + 8 * (len(H) - 1)), '#222'); y = 0
for r, h in zip(rows, H):
    for k, i in enumerate(r): S.paste(i, (k * (w + 8), y))
    y += h + 8
S.save(o, quality=90)
