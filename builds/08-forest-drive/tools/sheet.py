# python tools/sheet.py OUT COLS W FILE... : contact sheet
import sys; from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; h=w*9//16
S=Image.new('RGB',(c*w,-(-len(F)//c)*h)); [S.paste(f.resize((w,h),1),(i%c*w,i//c*h)) for i,f in enumerate(F)]; S.save(o,quality=88)
