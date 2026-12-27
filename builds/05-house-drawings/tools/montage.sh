# bash tools/montage.sh OUT.jpg tb tc td [samples] : reference frames above, own frames below (a at fixed 5.9 s)
cd "$(dirname "$0")/.."; T=$(mktemp -d); W=$(cygpath -m $T)
node tools/shot.mjs $W/m.png ${2:-5.9},${3:-11},${4:-15.9},${5:-29} 1280 720 ${6:-16} 4
R=../../shots/05; ffmpeg -y -v error -i $R-a.jpg -i $R-b.jpg -i $R-c.jpg -i $R-d.jpg -filter_complex "[0]pad=1286:726[a];[1]pad=1286:726[b];[2]pad=1286:726[c];[3]pad=1286:726[d];[a][b][c][d]hstack=4" -frames:v 1 $W/r.png
ffmpeg -y -v error -i $W/r.png -i $W/m.png -filter_complex "[0]scale=5144:-1[r];[1]scale=5144:-1[m];[r][m]vstack,split[x][y];[x]crop=2572:ih:0:0[l];[y]crop=2572:ih:2572:0[q];[l][q]vstack,scale=1900:-1" -frames:v 1 -update 1 -q:v 2 $1; rm -r $T
