#!/bin/bash
# bash tools/film.sh : wait for the GPU lock, render the missing film frames, then remove the lock.
cd "$(dirname "$0")/.."; P=$(pwd -W); K=../.gpu-lock
until mkdir $K 2>/dev/null; do sleep 2; done
echo "15 $(date +%s)" > $K/owner; trap 'rm -r $K' EXIT; echo "lock $(date +%H:%M:%S)"
bash tools/gd.sh 2700 $P/godot -- test film=$P/film/f
echo "end $(date +%H:%M:%S)"
