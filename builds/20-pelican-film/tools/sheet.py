# python tools/sheet.py DIR OUT.jpg first last step cols width
import sys; from PIL import Image
d,out,a,b,s,c,w=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:8]); F=list(range(a,b,s)); h=w*9//16; S=Image.new('RGB',(c*w,-(-len(F)//c)*h))
for i,f in enumerate(F): S.paste(Image.open(f'{d}/f_{f:05d}.png').convert('RGB').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
S.save(out,quality=88)
