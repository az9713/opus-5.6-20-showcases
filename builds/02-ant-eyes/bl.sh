#!/bin/bash
# short call of headless Blender: ./bl.sh shots=1 frames=0
cd "$(dirname "$0")"; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P render.py -- "$@" 2>&1 | grep -E "^(BUILD|FRAME|LIMIT|REDO|ALLDONE|STOPPED|Traceback|  File|[A-Za-z]*Error|Error|LOG)|ERROR|[Oo]ut of memory|WARN.*(memory|shader)" 
