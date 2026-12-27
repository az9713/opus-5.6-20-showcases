#!/bin/bash
# tools/sheet.sh round a b c -> shots/round/all.jpg
cd "$(dirname "$0")/../shots/$1"; r=$1; shift; i=""; n=0; l=""; for s in "$@"; do i="$i -i ${s}_cmp.jpg"; l="$l[$n]"; n=$((n+1)); done
ffmpeg -y -v error $i -filter_complex "${l}vstack=$n,scale=1700:-1" -q:v 3 all.jpg
