# sh lockrun.sh LOG command... : waits for the GPU lock, runs, releases
L=../.gpu-lock; i=0; until mkdir $L 2>/dev/null; do i=$((i+1)); [ $((i%200)) = 0 ] && { s=$(awk '{print $NF}' $L/owner 2>/dev/null); [ -n "$s" ] && [ $(( $(date +%s) - s )) -gt 6000 ] && rm -r $L; }; sleep 0.2; done
echo "11 $(date +%s)" > $L/owner; log=$1; shift; "$@" > $log 2>&1; r=$?; rm -r $L; exit $r
