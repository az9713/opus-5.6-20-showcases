#!/bin/bash
# Master script: builds the film again from zero. Existing frames in frames/ stay (a stopped render continues at the next missing frame).
set -e; cd "$(dirname "$0")"; mkdir -p cache out final
[ -f cache/top.npy ] || python sim_top.py              # thin-film simulation of shot 2, about 8 min on the CPU
./film.sh frames samples=auto                          # Cycles, 1280x720, blocks of 38 min
python sound.py
./join.sh frames final/chocolate-cake.mp4
python jump.py frames
# optional: blender -b -t 6 --factory-startup -P flip_test.py   (FLIP test, 50 min; the film does not use it)
