#!/bin/bash
# ./cmpall.sh name [res samples] : one still per shot (frames in F) + the 4 references
N=$1; R=${2:-50}; S=${3:-40}; F=${F:-"1:58 2:135 3:225 4:330 5:372"}; mkdir -p out/$N; for x in $F; do ./bl.sh shots=${x%:*} frames=${x#*:} res=$R samples=$S out=out/$N; done
W=${W:-800} ./cmp.sh out/$N.jpg ../../shots/07-b.jpg out/$N/0*[0-9].png
