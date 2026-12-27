#!/bin/bash
# ./montage.sh dir out.jpg cols width : grade all stills of a folder and make one sheet
mkdir -p $1/g; for f in $1/[01]*.png; do SIG=5 ./post.sh $f $1/g/$(basename $f) & done; wait; python sheet.py $2 $3 $4 $1/g/*.png
