#!/bin/bash
# Builds libm64eng.dylib from the repo's unmodified US audio engine + harness.c, with the game's own compiler flags.
set -e
cd "$(dirname "$0")"
R=${GHOSTSHIP:-$(cd ../../.. && pwd)}
awk '/^build .*src\/audio\/seqplayer.c.o:/{f=1} f&&/^  (DEFINES|FLAGS|INCLUDES) =/{sub(/^[^=]*= /,"");print} f&&/^$/{exit}' "$R/build-cmake/build.ninja" | sed 's/\\"/\\\\"/g' > flags.txt
for f in seqplayer playback effects synthesis heap load data mixer globals_start; do ./cc.sh "$R/src/audio/$f.c" $f.o; done
./cc.sh "$R/lib/src/osAiSetFrequency.c" osai.o
./cc.sh "$PWD/harness.c" harness.o
cc -dynamiclib -arch arm64 -o libm64eng.dylib *.o
rm -f *.o
