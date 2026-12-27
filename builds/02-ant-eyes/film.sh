#!/bin/bash
# Resumable final render in blocks: ./film.sh OUTDIR key=value... (blocks of 38 min, then the GPU lock is free for 130 s)
cd "$(dirname "$0")"; OUT=$1; shift; L=../.gpu-lock; have=0; trap '[ $have = 1 ] && rm -r $L' EXIT
while :; do
  until mkdir $L 2>/dev/null; do
    o=$(awk '{print $NF}' $L/owner 2>/dev/null); [ -n "$o" ] && [ $(( $(date +%s)-o )) -gt 6000 ] && rm -r $L; sleep 1; done
  have=1; echo "02 $(date +%s)" > $L/owner; echo "BLOCK start $(date +%H:%M:%S)"
  B=$(date +%s); while :; do
  ./bl.sh out=$OUT limit=$((2280-$(date +%s)+B)) "$@" | tee out/block.log | awk '/^(BUILD|REDO|LIMIT|ALLDONE|STOPPED|Error|.*Error)/{print;fflush()} /^FRAME/{n++;s+=$4+0; if(n%50==0){print "n",n,"mean s",s/n,"last",$3;fflush()}}'
  grep -q ^REDO out/block.log && [ $(($(date +%s)-B)) -lt 2200 ] || break; done   # new process, same block
  rm -r $L; have=0; echo "BLOCK end $(date +%H:%M:%S)"
  grep -q ALLDONE out/block.log && break
  grep -q STOPPED out/block.log || { fail=$((fail+1)); [ $fail -gt 4 ] && { echo GIVEUP; exit 1; }; }
  sleep 130
done
