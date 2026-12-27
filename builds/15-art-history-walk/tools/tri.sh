#!/bin/bash
# bash tools/tri.sh ROUND [style numbers] : the 3 fixed camera positions of each style -> shots/ROUND/<style>_<n>.jpg and one sheet for each two styles
R=$(cd "$(dirname "$0")/.." && pwd -W); K=${2:-0,1,2,3,4,5}; L=""; for k in ${K//,/ }; do for s in 4 15 30; do L="$L,$k:$s"; done; done; O=$R/shots/$1; mkdir -p "$O"
bash "$R/tools/gd.sh" 170 "$R/godot" -- test shot="$O" "list=${L:1}" "${@:3}"
python - "$O" "$K" <<'P'
import sys,os; from PIL import Image; o,k=sys.argv[1:]; N=['point','wood','tene','deco','op','dada']; w,h=880,495
for j,q in enumerate(map(int,k.split(','))):
    s=Image.new('RGB',(2*w,2*h))
    for i in range(3): f=f'{o}/{N[q]}_{i}.jpg'; os.replace(f'{o}/{j*3+i}.jpg',f); s.paste(Image.open(f).resize((w,h),Image.LANCZOS),(i%2*w,i//2*h))
    r=f'{o}/../../../../shots/15-{dict(point="a",wood="b",deco="d",op="c").get(N[q],"a")}.jpg'; s.paste(Image.open(r).resize((w,h),Image.LANCZOS),(w,h)); s.save(f'{o}/sheet_{N[q]}.jpg',quality=88)
P
