#!/bin/bash
# bash tools/shot.sh OUT "k:s[:yaw[:pitch[:u]]],..." [more arguments] -> shots/OUT/<n>.jpg and sheet.jpg (3 pictures in a row)
R=$(cd "$(dirname "$0")/.." && pwd -W); O=$R/shots/$1; L=$2; shift 2; mkdir -p "$O"
bash "$R/tools/gd.sh" 150 "$R/godot" -- test shot="$O" "list=$L" "$@"
python - "$O" "$L" <<'P'
import sys; from PIL import Image; o,l=sys.argv[1:]; n=len(l.split(',')); c=min(n,3); w=640; h=360; s=Image.new('RGB',(c*w,-(-n//c)*h))
for i in range(n): s.paste(Image.open(f'{o}/{i}.jpg').resize((w,h),Image.LANCZOS),(i%c*w,i//c*h))
s.save(o+'/sheet.jpg',quality=90)
P
