# python tools/mont.py OUT.jpg columns w files... : contact sheet
import sys; from PIL import Image
o,c,w,*f=sys.argv[1:]; c=int(c); w=int(w); I=[Image.open(x).convert('RGB') for x in f]; h=round(w*I[0].height/I[0].width); s=Image.new('RGB',(c*w,-(-len(I)//c)*h),(90,90,90))
for i,m in enumerate(I): s.paste(m.resize((w,round(w*m.height/m.width)),Image.LANCZOS),(i%c*w,i//c*h))
s.save(o,quality=88)
