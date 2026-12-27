#!/bin/bash
# ./join.sh framedir out.mp4 [step] : grade, bloom, light grain, H.264 CRF 16, 30 frames per second, sound
ST=${3:-1}; F=$(SIG=${SIG:-7} ./post.sh filter); mkdir -p out; for f in $(ls $1/[0-9]*.png | grep -v tmp); do echo "file '$(cygpath -m $PWD/$f)'"; echo "duration $(python -c "print($ST/30)")"; done > out/list.txt 2>/dev/null
IN=(-framerate 30 -i "$1/%04d.png"); [ $ST = 1 ] || IN=(-f concat -safe 0 -i out/list.txt)
ffmpeg -v error -y "${IN[@]}" -i cache/sound.wav -filter_complex "[0:v]$F,noise=alls=4:allf=t,format=yuv420p[v]" -map "[v]" -map 1:a -r 30 -c:v libx264 -preset slow -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -t 16 -movflags +faststart "$2"
