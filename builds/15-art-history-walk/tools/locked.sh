#!/bin/bash
# bash tools/locked.sh : wait for the GPU lock, measure the frame rate, then render the film frames. The lock is always removed.
cd "$(dirname "$0")/.."; P=$(pwd -W); K=../.gpu-lock
until mkdir $K 2>/dev/null; do sleep 3; done
echo "15 $(date +%s)" > $K/owner; trap 'rm -r $K' EXIT; echo "lock $(date +%H:%M:%S)"
if [ "$1" != film ]; then bash tools/gd.sh 170 $P/godot -- test perf | tee shots/perf.txt; fi
if [ "$1" != perf ] && ! awk '/PERF .*fps/{for(i=1;i<=NF;i++) if($i=="fps"&&$(i-1)<45) b=1} END{exit !b}' shots/perf.txt; then bash tools/gd.sh 2400 $P/godot -- test film=$P/film/f; fi
echo "end $(date +%H:%M:%S)"
