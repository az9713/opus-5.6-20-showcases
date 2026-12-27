#!/bin/sh
# tools/r.sh ROUND LIST N : build and take the fixed pictures
cd "$(dirname "$0")/.." && node build.mjs && node tools/shot.mjs "$1" "${2:-abcd}" "${4:-1280}" "${5:-720}" "&n=${3:-8}" 2>&1 | cut -c1-${6:-420}
