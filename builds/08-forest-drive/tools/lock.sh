#!/bin/sh
# tools/lock.sh COMMAND... : waits for ../.gpu-lock, runs the command, gives the lock back
cd "$(dirname "$0")/.."; until mkdir ../.gpu-lock 2>/dev/null; do o=$(cut -d' ' -f2 ../.gpu-lock/owner 2>/dev/null || echo 0); [ "${o:-0}" -gt 0 ] && [ $(( $(date +%s) - o )) -gt 6000 ] && rm -r ../.gpu-lock; sleep 5; done
echo "08 $(date +%s)" > ../.gpu-lock/owner; trap 'rm -r ../.gpu-lock' EXIT INT TERM; "$@"
