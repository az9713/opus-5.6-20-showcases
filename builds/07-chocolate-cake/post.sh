#!/bin/bash
# muted film grade, the same for stills and film: ./post.sh in.png out.png | ./post.sh filter
F="format=gbrp,split[a][b];[b]curves=all='0/0 0.78/0 1/0.7',gblur=sigma=${SIG:-7}:steps=2[b2];[a][b2]blend=all_mode=screen:all_opacity=0.35,curves=r='0/0.016 0.25/0.212 0.5/0.500 0.75/0.790 1/0.99':g='0/0.022 0.25/0.212 0.5/0.482 0.75/0.775 1/0.982':b='0/0.028 0.25/0.226 0.5/0.485 0.75/0.762 1/0.962',eq=saturation=0.97"
[ "$1" = filter ] && { echo "$F"; exit; }
ffmpeg -v error -y -i "$1" -vf "$F" "$2"
