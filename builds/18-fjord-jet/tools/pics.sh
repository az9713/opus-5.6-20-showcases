#!/bin/bash
# tools/pics.sh out.jpg a b c ... -> contact sheet, 3 per row (files in shots/play)
cd "$(dirname "$0")/../shots/play"; o=$1; shift; i=""; f=""; l=""; n=0; for s in "$@"; do i="$i -i $s.png"; f="$f[$n]scale=640:360[a$n];"; l="$l[a$n]"; x=$((n%3*640)); y=$((n/3*360)); p="$p${p:+|}${x}_$y"; n=$((n+1)); done
ffmpeg -y -v error $i -filter_complex "$f${l}xstack=inputs=$n:layout=$p:fill=black" -q:v 3 $o
