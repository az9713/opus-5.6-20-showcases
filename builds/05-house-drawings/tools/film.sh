# bash tools/film.sh : waits for the GPU lock, renders the 1,800 frames, releases the lock
cd "$(dirname "$0")/.."; until mkdir ../.gpu-lock 2>/dev/null; do o=$(cut -d' ' -f2 ../.gpu-lock/owner 2>/dev/null); [ -n "$o" ] && [ $(( $(date +%s) - o )) -gt 6000 ] && rm -r ../.gpu-lock; sleep 15; done
echo "05 $(date +%s)" > ../.gpu-lock/owner; trap 'rm -r ../.gpu-lock' EXIT; date +%s > .t0; node tools/render.mjs "$1" 1920 1080 ${2:-96} > render.log 2>&1; date +%s > .t1; tail -2 render.log
