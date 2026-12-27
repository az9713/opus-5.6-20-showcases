# final render in blocks: 38 minutes with the GPU lock, then 130 s without it. Continues at the next missing frame
until sh lockrun.sh render.log node tools/render.mjs frames 1920 1080 32 0 5400 38; do cat render.log >> render_all.log; echo "block end $(date +%s)"; grep -q "rendered" render.log || exit 1; sleep 130; done; cat render.log >> render_all.log; echo done $(date +%s)
