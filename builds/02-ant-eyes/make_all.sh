#!/bin/bash
# Master script: builds the full film again from zero. Existing frames in frames/ are kept (resumable).
set -e; cd "$(dirname "$0")"; mkdir -p cache out final
python a_ant.py; python a_stones.py; python a_bear.py; python a_shoe.py      # geometry (system Python: numpy, scipy, scikit-image, Pillow)
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P test_gait.py 2>&1 | grep LOG
if [ ! -f cache/photo.png ]; then ./bl.sh shots=4a frames=664 out=out/photo; python post.py out/photo; cp out/photo/g/0664.png cache/photo.png; python -c "import a_shoe; a_shoe.screen()"; fi
./film.sh frames                                       # Cycles, 1280x720, blocks of 38 min
python sound.py
python post.py frames final/ant-eyes.mp4               # grade, H.264 CRF 16, sound
python jump.py frames
python black.py frames .002; python test_sound.py
ffmpeg -v error -y -i final/ant-eyes.mp4 -vf "fps=1,scale=480:-1,tile=6x10" -frames:v 1 final/one-per-second.jpg
