#!/bin/bash
# Master script: builds the full film again from zero. Existing frames in frames/ are kept (resumable).
set -e; cd "$(dirname "$0")"; mkdir -p cache out final
python timeline.py
[ -f cache/ink.npy ] || python -W ignore ink.py        # about 6 min on the CPU
./film.sh frames samples=auto                           # Cycles, 1280x720, blocks of 38 min
python -W ignore sound.py                               # needs cache/letters.json and cache/net.npz from the render
./join.sh frames final/one-marble.mp4
