#!/bin/bash
# Makes an independent copy of the repo with its own build, for working on something in parallel.
# Usage: tools/harness/clone.sh <new folder> [branch]
# Merge it back with: git fetch <new folder> <branch> && git merge FETCH_HEAD
set -e
SRC="$(cd "$(dirname "$0")/../.." && pwd)"
[ -n "$1" ] || { sed -n 2,5p "$0"; exit 1; }
[ -e "$1" ] && { echo "$1 exists already"; exit 1; }
mkdir -p "$(dirname "$1")"
DST="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
mkdir "$DST"
# Copy-on-write, so it takes no space until files change. The repo is a submodule: its git data lives elsewhere.
for f in "$SRC"/* "$SRC"/.[!.]*; do
    case "$(basename "$f")" in .git) ;; *) cp -Rc "$f" "$DST/" ;; esac
done
GITDIR="$(git -C "$SRC" rev-parse --absolute-git-dir)"
cp -Rc "$GITDIR" "$DST/.git"
git -C "$DST" config --unset core.worktree || true
git -C "$DST" checkout -q -B "${2:-work}"
# The build folder has the old location in it.
cd "$DST"
grep -rlIF --exclude-dir=.git "$SRC" build-cmake --include='*.txt' --include='*.ninja' --include='*.cmake' --include='*.json' --include='*.pc' --include='*.in' \
    | tr '\n' '\0' | xargs -0 sed -i '' "s|$SRC|$DST|g"
rm -f build-cmake/.ninja_deps build-cmake/.ninja_log
RECONFIGURE=1 tools/harness/build.sh
