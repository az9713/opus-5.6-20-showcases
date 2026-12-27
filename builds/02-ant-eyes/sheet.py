"""contact sheet: python sheet.py out.jpg cols width img..."""
import sys; from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]; I=[Image.open(f).convert('RGB') for f in fs]; I=[i.resize((w,round(i.height*w/i.width)),Image.LANCZOS) for i in I]
h=max(i.height for i in I); r=-(-len(I)//c); S=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(I): S.paste(i,(k%c*w,k//c*h)); ImageDraw.Draw(S).text((k%c*w+4,k//c*h+3),fs[k].replace('\\','/').split('/')[-1][:14],fill=(255,0,90))
S.save(o,quality=90)
