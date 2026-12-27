# bash tools/cmp.sh ROUND -> shots/ROUND/ab.jpg and cd.jpg (reference above, build below)
cd "$(dirname "$0")/../shots/$1" && for p in "a b" "c d"; do set -- $p; ffmpeg -y -v error -i $1_cmp.jpg -i $2_cmp.jpg -filter_complex "hstack" -q:v 3 $1$2.jpg; done
