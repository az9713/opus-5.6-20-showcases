#!/bin/bash
# ./withlock.sh command... : waits for the GPU lock, runs the command, gives the lock back
cd "$(dirname "$0")"; L=../.gpu-lock
until mkdir $L 2>/dev/null; do o=$(awk '{print $NF}' $L/owner 2>/dev/null); [ -n "$o" ] && [ $(( $(date +%s)-o )) -gt 6000 ] && rm -r $L; sleep 5; done
echo "02 $(date +%s)" > $L/owner; trap 'rm -r $L' EXIT; "$@"
