#!/bin/bash
# ./still.sh outdir res samples shots frames : stills + one sheet
mkdir -p $1; rm -f $1/*.png; ./bl.sh shots=$4 frames=$5 res=$2 samples=$3 out=$1; python sheet.py $1/s.jpg ${6:-3} ${7:-640} $1/[01]*[0-9].png
