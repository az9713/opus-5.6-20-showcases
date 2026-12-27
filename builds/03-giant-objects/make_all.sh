#!/bin/bash
# Rebuilds the film from zero. Needs Blender 5.3 (bl.sh), Python with numpy, scipy, numba, Pillow, opencv, and ffmpeg.
cd "$(dirname "$0")"; set -e; export PYTHONUTF8=1; mkdir -p cache/vol out final
[ -d dl/dem-lake ] || python dem.py                     # 1 elevation tiles
[ -f dl/list.json ] || python fetch.py                  # 2 CC0 textures and skies
python sky.py                                           # 3 light maps and sky crops
for s in 1 2 3 5; do python p$s.py; done; python p4.py; python v4.py; python p6.py    # 4 land, sea, cloth, trees, dust, fog
python sound.py                                         # 5 sound
./film.sh frames samples=auto                           # 6 render: Blender, resumable, in blocks with the GPU lock
python jump.py frames                                   # 7 pop test
./join.sh frames final/giant-objects.mp4                # 8 grade, H.264, AAC
./compare.sh                                            # 9 comparison pictures
