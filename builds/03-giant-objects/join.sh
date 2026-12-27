#!/bin/bash
# ./join.sh framedir out.mp4 : grade, bloom, light grain, H.264 CRF 16, sound
F=$(SIG=9 ./post.sh filter); ffmpeg -v error -y -framerate 30 -i "$1/%04d.png" -i cache/sound.wav -filter_complex "[0:v]$F,noise=alls=3:allf=t,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 30 -movflags +faststart "$2"
