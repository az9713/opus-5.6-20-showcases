#!/bin/bash
# grade + bloom, the same for stills and film: ./post.sh in.png out.png
F="format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/0.9',gblur=sigma=iw/70:steps=2[b2];[a][b2]blend=all_mode=screen:all_opacity=0.55,eq=saturation=1.22:contrast=1.03,colorbalance=rm=.022:gm=-.004:bm=-.006:rh=.012:gh=-.004:bh=-.014,vignette=a=PI/11"
F=${F//sigma=iw\/70/sigma=${SIG:-9}}
[ "$1" = filter ] && { echo "$F"; exit; }
ffmpeg -v error -y -i "$1" -vf "$F" "$2"
