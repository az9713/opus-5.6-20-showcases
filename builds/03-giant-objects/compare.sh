#!/bin/bash
# reference (left) and film frame after the grade (right) -> final/compare-shotN.jpg ; one picture for each second -> final/seconds.jpg
cd "$(dirname "$0")"; mkdir -p out/g; R=../../shots
for p in 1:a:0100 3:b:0390 4:c:0560 5:d:0700; do IFS=: read n l f <<< "$p"; ./post.sh frames/$f.png out/g/$f.png; python sheet.py final/compare-shot$n.jpg 2 1280 $R/03-$l.jpg out/g/$f.png; done
for f in 0225 0815 0885; do ./post.sh frames/$f.png out/g/$f.png; done; python sheet.py final/shots-2-and-6-no-reference.jpg 3 960 out/g/0225.png out/g/0815.png out/g/0885.png
rm -rf out/sec; mkdir -p out/sec; ffmpeg -v error -y -i final/giant-objects.mp4 -vf "select='not(mod(n-15,30))',scale=640:-1" -vsync 0 out/sec/%02d.png; python sheet.py final/seconds.jpg 6 420 out/sec/*.png
