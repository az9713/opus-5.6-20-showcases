#!/bin/bash
# ./compare.sh dir out.jpg : references above, own frames (graded) below
S=../../shots; mkdir -p out/cmp; i=0; for p in "a 1240" "b 350" "c 615" "d 690"; do set -- $p "$1" "$2"; SIG=9 ./post.sh $3/$(printf %04d $2).png out/cmp/$1.png; set -- "$3" "$4"; done
python sheet.py $2 4 640 $S/14-a.jpg $S/14-b.jpg $S/14-c.jpg $S/14-d.jpg out/cmp/a.png out/cmp/b.png out/cmp/c.png out/cmp/d.png
