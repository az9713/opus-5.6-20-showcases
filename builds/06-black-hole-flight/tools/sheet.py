# python tools/sheet.py round cols name... -> shots/round/sheet.jpg. A name a, b, c or d gets its reference frame above it (use a! to leave it out)
import sys, os; from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d = os.path.join(R, 'shots', sys.argv[1]); cols = int(sys.argv[2]); W, H = 1920 // cols, 0; ims = []
for n in sys.argv[3:]:
    k = n.rstrip('!'); l = [] if n.endswith('!') or k not in 'abcd' else [os.path.join(R, '..', '..', 'shots', f'06-{k}.jpg')]; l.append(os.path.join(d, k + '.png')); t = [Image.open(f).convert('RGB') for f in l]; t = [i.resize((W, i.height * W // i.width), Image.LANCZOS) for i in t]; c = Image.new('RGB', (W, sum(i.height for i in t))); y = 0
    for i in t: c.paste(i, (0, y)); y += i.height
    ims.append(c)
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]; o = Image.new('RGB', (1920, sum(max(i.height for i in r) for r in rows))); y = 0
for r in rows:
    for x, i in enumerate(r): o.paste(i, (x * W, y))
    y += max(i.height for i in r)
o.save(os.path.join(d, 'sheet.jpg'), quality=88)
