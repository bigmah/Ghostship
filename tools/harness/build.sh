#!/bin/bash
# Builds the game and prints only errors. Usage: tools/harness/build.sh [build dir]
cd "$(dirname "$0")/../.." || exit 1
BUILD="${1:-build-cmake}"
LOG="$BUILD/harness-build.log"
if [ -n "$RECONFIGURE" ] || [ ! -f "$BUILD/build.ninja" ]; then
    # libultraship downloads stb_image.h on every configure and leaves an empty file when that fails: keep the last good copy.
    STB="$BUILD/_deps/stb/stb_image.h"
    [ -s "$STB" ] && cp -p "$STB" "$BUILD/stb_image.h.good"
    cmake -B "$BUILD" -GNinja -DCMAKE_BUILD_TYPE=Release > "$LOG" 2>&1 || { tail -30 "$LOG"; exit 1; }
    if [ -s "$BUILD/stb_image.h.good" ] && ! cmp -s "$STB" "$BUILD/stb_image.h.good"; then
        [ -s "$STB" ] || cp "$BUILD/stb_image.h.good" "$STB"
    fi
    [ -s "$STB" ] || { echo "stb_image.h could not be downloaded; configure again with a network connection"; exit 1; }
fi
if cmake --build "$BUILD" --target Ghostship > "$LOG" 2>&1; then
    echo "BUILD OK"
else
    grep -E "error:|Undefined symbols|referenced from|duplicate symbol|ld: " "$LOG" | cut -c1-400 | grep -v '^/usr/bin/c' | head -60
    echo "BUILD FAILED (full log: $LOG)"
    exit 1
fi
