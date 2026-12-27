#!/bin/bash
# grade + bloom, the same for stills and film: ./post.sh in.png out.png . All steps are in RGB (saturation 1.08, light contrast curve)
F="format=gbrp,split[a][b];[b]curves=all='0/0 0.72/0 1/0.9',gblur=sigma=iw/70:steps=2[b2];[a][b2]blend=all_mode=screen:all_opacity=0.30,curves=all='0/0 0.25/0.235 0.75/0.765 1/1',colorchannelmixer=rr=1.063:rg=-.0572:rb=-.0058:gr=-.017:gg=1.0228:gb=-.0058:br=-.017:bg=-.0572:bb=1.0742"
F=${F//sigma=iw\/70/sigma=${SIG:-9}}
[ "$1" = filter ] && { echo "$F"; exit; }
ffmpeg -v error -y -i "$1" -vf "$F" "$2"
