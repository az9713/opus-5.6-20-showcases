# sh lockrun.sh LOG command... : waits for the GPU lock, runs, releases
L=../.gpu-lock; until mkdir $L 2>/dev/null; do s=$(awk '{print $NF}' $L/owner 2>/dev/null); [ -n "$s" ] && [ $(( $(date +%s) - ${s:-0} )) -gt 6000 ] && rm -r $L; sleep 10; done
echo "12 $(date +%s)" > $L/owner; log=$1; shift; "$@" > $log 2>&1; r=$?; rm -r $L; exit $r
