# reference (page area only) above, build below: python tools/cmp.py round out a=hero b=fan ...
import sys
from PIL import Image
r, o, *p = sys.argv[1:]; S = []
for q in p:
    k, n = q.split('='); a = Image.open(f'../../shots/16-{k}.jpg').convert('RGB').crop((64, 36, 1216, 684)).resize((1440, 810), Image.LANCZOS); b = Image.open(f'shots/{r}/1440-{n}.jpg').convert('RGB'); c = Image.new('RGB', (1440, 810 + 8 + b.height), '#222'); c.paste(a, (0, 0)); c.paste(b, (0, 818)); S.append(c)
W = Image.new('RGB', (1448 * len(S) - 8, S[0].height), '#222')
for i, c in enumerate(S): W.paste(c, (1448 * i, 0))
W.save(o, quality=90)
