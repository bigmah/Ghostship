#!/bin/bash
# Builds the game and prints only errors. Usage: tools/harness/build.sh [build dir]
cd "$(dirname "$0")/../.." || exit 1
BUILD="${1:-build-cmake}"
LOG="$BUILD/harness-build.log"
if [ -n "$RECONFIGURE" ] || [ ! -f "$BUILD/build.ninja" ]; then
    cmake -B "$BUILD" -GNinja -DCMAKE_BUILD_TYPE=Release > "$LOG" 2>&1 || { tail -30 "$LOG"; exit 1; }
fi
if cmake --build "$BUILD" --target Ghostship > "$LOG" 2>&1; then
    echo "BUILD OK"
else
    grep -E "error:|Undefined symbols|referenced from|duplicate symbol|ld: " "$LOG" | cut -c1-400 | head -60
    echo "BUILD FAILED (full log: $LOG)"
    exit 1
fi
