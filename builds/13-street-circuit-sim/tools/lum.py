# mean light, contrast and saturation of the reference and of the build: python tools/lum.py r6
import sys; from PIL import Image; import numpy as np
for s in 'abcd':
    o=[]
    for f in (f'../../shots/13-{s}.jpg', f'shots/{sys.argv[1]}/{s}.png'):
        a=np.asarray(Image.open(f).convert('RGB').resize((640,360)),float)/255; l=a@[.2126,.7152,.0722]; o.append((l.mean(),l.std(),(a.max(2)-a.min(2)).mean(),l[250:].mean(),l[:110].mean()))
    print(s,'mean, contrast, colour, lower part, upper part | ref',*('%.2f'%v for v in o[0]),'| build',*('%.2f'%v for v in o[1]))
