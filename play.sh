#!/usr/bin/env bash
# Builds the game from your own copy of Super Mario 64 (US) and starts it. For macOS and Linux.
#
#   ./play.sh                      uses the ROM you put in this folder, whatever its name
#   ./play.sh path/to/rom.z64      uses that one; .z64, .n64 and .v64 all work
#
# The first run takes a few minutes. After that it rebuilds only what changed, and starts the game.
#
#   --no-run     build, but don't start the game
#   -y, --yes    install missing packages without asking
#   -h, --help   show this
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1
# How to run this again, from where the command was typed.
if [ "${OLDPWD:-$PWD}" = "$PWD" ]; then me=./play.sh; else me="$(printf '%q' "$PWD/play.sh")"; fi

BUILD=build-cmake
ROM=baserom.us.z64
US_SHA1=9bef1128717f958171a4afac3ed78ee2bb4e86ce
JP_SHA1=8a20a5c83d6ceb0f0506cfc9fa20d8f438cafe51

say() { printf '\033[1m==>\033[0m %s\n' "$*"; }
die() { printf '\n\033[1;31mStopped:\033[0m %s\n' "$1" >&2; shift; [ $# -eq 0 ] || printf '%s\n' "$@" >&2; exit 1; }
have() { command -v "$1" > /dev/null 2>&1; }

given="" run=1 yes=0
while [ $# -gt 0 ]; do
    case "$1" in
        --no-run) run=0 ;;
        -y|--yes) yes=1 ;;
        -h|--help) sed -n '2,/^set /p' "$0" | sed -e '$d' -e 's/^# \{0,1\}//'; exit 0 ;;
        -*) die "I don't know the option $1." "See $me --help" ;;
        *) [ -z "$given" ] || die "Give me one ROM, not several." "If its path has spaces, put it in quotes."
           given="$1" ;;
    esac
    shift
done
# A relative path is meant from where the command was typed.
case "$given" in ""|/*) ;; *) given="${OLDPWD:-$PWD}/$given" ;; esac

case "$(uname -s)" in
    Darwin|Linux) ;;
    *) die "This script is for macOS and Linux." "On Windows, follow the Windows section of docs/building.md." ;;
esac

[ -e .git ] || die "This folder was downloaded as a ZIP, which leaves out two parts of the source." \
    "Get it with git instead:" "  git clone --recurse-submodules https://github.com/bigmah/Ghostship.git"

# --- the ROM ----------------------------------------------------------------------------------------------------------

sha1() { if have sha1sum; then sha1sum < "$1"; else shasum < "$1"; fi | cut -d' ' -f1; }

# Copies a ROM and puts its bytes in .z64 order. Goes by what's inside: file extensions are often wrong.
to_z64() {
    case "$(od -An -tx1 -N4 < "$1" | tr -d ' \n')" in
        80371240) cat < "$1" > "$2" ;;
        37804012) perl -C0 -0777 -ne 'print pack("v*", unpack("n*", $_))' < "$1" > "$2" ;;
        40123780) perl -C0 -0777 -ne 'print pack("V*", unpack("N*", $_))' < "$1" > "$2" ;;
        *) return 1 ;;
    esac
}

# Makes baserom.us.z64 from the file $1, or says in $why what's wrong with it.
why=""
use_rom() {
    local tmp sum
    [ -f "$1" ] || { why="There is no such file."; return 1; }
    tmp="$BUILD/rom.tmp"
    if ! mkdir -p "$BUILD" || ! : > "$tmp"; then die "I can't write to this folder: $PWD"; fi
    if ! to_z64 "$1" "$tmp"; then
        rm -f "$tmp"; why="It isn't a Nintendo 64 ROM. (If it's a .zip or .7z, unpack it first.)"; return 1
    fi
    sum="$(sha1 "$tmp")"
    if [ "$sum" != "$US_SHA1" ]; then
        rm -f "$tmp"
        if [ "$sum" = "$JP_SHA1" ]; then why="It's the Japanese version. The added courses need the US one."
        else why="It isn't the unmodified US version (its SHA-1 is $sum)."; fi
        return 1
    fi
    # Something else by that name? It's yours, so keep it.
    if [ -f "$ROM" ] && ! cmp -s "$ROM" "$tmp"; then mv "$ROM" "replaced-$(date +%Y%m%d-%H%M%S)-$ROM"; fi
    mv -f "$tmp" "$ROM"
}

# A dragged file arrives as '/a/b c.z64' or /a/b\ c.z64, with a space behind it.
typed_path() {
    local p="$1" sq="'"
    p="${p#"${p%%[![:space:]]*}"}"; p="${p%"${p##*[![:space:]]}"}"
    case "$p" in
        \'*\') p="${p#?}"; p="${p%?}"; p="${p//$sq\\$sq$sq/$sq}" ;;
        \"*\") p="${p#?}"; p="${p%?}" ;;
        *) [ -f "$p" ] || p="$(printf '%s' "$p" | sed 's/\\\(.\)/\1/g')" ;;
    esac
    case "$p" in \~/*) p="$HOME/${p#??}" ;; ""|/*) ;; *) p="${OLDPWD:-$PWD}/$p" ;; esac
    printf '%s' "$p"
}

ask_rom() {
    local answer
    say "Where is your Super Mario 64 ROM (US version)?"
    printf '    Drag the file into this window and press Enter. (Ctrl+C stops.)\n'
    while :; do
        printf '    ROM: '
        IFS= read -r answer || { echo; exit 1; }
        answer="$(typed_path "$answer")"
        [ -n "$answer" ] || continue
        use_rom "$answer" && return
        printf '    %s\n' "$why"
    done
}

if [ -n "$given" ]; then
    use_rom "$given" || die "I can't use $given" "$why" "" \
        "You need Super Mario 64 (US), SHA-1 $US_SHA1"
elif [ ! -s "$BUILD/sm64.o2r" ] && ! { [ -f "$ROM" ] && [ "$(sha1 "$ROM")" = "$US_SHA1" ]; }; then
    shopt -s nullglob nocaseglob
    found=(*.z64 *.n64 *.v64)
    shopt -u nullglob nocaseglob
    ok=0 problems=()
    for f in ${found[@]+"${found[@]}"}; do
        if use_rom "$f"; then ok=1; say "Using $f"; break; fi
        problems+=("  $f: $why")
    done
    if [ $ok = 0 ] && [ -t 0 ]; then
        [ ${#problems[@]} -eq 0 ] || { say "None of the ROMs in this folder will do:"; printf '%s\n' "${problems[@]}"; }
        ask_rom
    elif [ $ok = 0 ]; then
        [ ${#problems[@]} -eq 0 ] || die "None of the ROMs in this folder will do:" "${problems[@]}" "" \
            "You need Super Mario 64 (US), SHA-1 $US_SHA1"
        die "I need your copy of Super Mario 64 (US)." "Put the ROM in this folder and run $me again:" "  $PWD" "" \
            "Or tell me where it is:  $me path/to/rom.z64"
    fi
fi

# --- tools and libraries ------------------------------------------------------------------------------------------------

# install <command...> -- <packages...>: asks first
install() {
    local cmd=()
    while [ "$1" != "--" ]; do cmd+=("$1"); shift; done
    shift
    say "These packages are missing: $*"
    if [ $yes = 0 ]; then
        [ -t 0 ] || die "Install them, then run $me again:" "  ${cmd[*]} $*"
        printf '    Install them now with "%s"? [Y/n] ' "${cmd[*]}"
        read -r answer
        case "$answer" in ""|[Yy]*) ;; *) die "Install them yourself, then run $me again:" "  ${cmd[*]} $*" ;; esac
    fi
    "${cmd[@]}" "$@" || die "The packages couldn't be installed. The reason is above."
}

SUDO=""
[ "$(id -u)" = 0 ] || SUDO=sudo
missing=()
flags=()
if [ "$(uname -s)" = Darwin ]; then
    xcode-select -p > /dev/null 2>&1 || die "Apple's command line tools are missing." \
        "Run this, wait until it's done, then run $me again:" "  xcode-select --install"
    # Just installed, it isn't in this terminal's path yet.
    for p in /opt/homebrew /usr/local; do
        if ! have brew && [ -x "$p/bin/brew" ]; then eval "$("$p/bin/brew" shellenv)"; fi
    done
    have brew || die "Homebrew is missing. It installs the libraries the game needs." \
        "Get it from https://brew.sh, then run $me again."
    prefix="$(brew --prefix)"
    # mbedtls@3: version 4, which plain "mbedtls" is by now, lacks something the game uses.
    for p in cmake ninja sdl2 libpng glew nlohmann-json tinyxml2 libzip vorbis-tools mbedtls@3; do
        [ -e "$prefix/opt/$p" ] || missing+=("$p")
    done
    [ ${#missing[@]} -eq 0 ] || install brew install -- "${missing[@]}"
elif have apt-get; then
    for p in gcc g++ git cmake ninja-build lsb-release curl ca-certificates perl python3 libsdl2-dev libpng-dev libsdl2-net-dev \
             libzip-dev zipcmp zipmerge ziptool nlohmann-json3-dev libtinyxml2-dev libspdlog-dev libboost-dev libopengl-dev \
             libogg-dev libvorbis-dev libmbedtls-dev; do
        dpkg-query -W -f '${Status}' "$p" 2> /dev/null | grep -q 'ok installed' || missing+=("$p")
    done
    if [ ${#missing[@]} -gt 0 ]; then
        # A new system has no package lists yet.
        [ -n "$(ls /var/lib/apt/lists/*Packages* 2> /dev/null)" ] || $SUDO apt-get update
        install $SUDO apt-get install -y -- "${missing[@]}"
    fi
elif have dnf; then
    for p in gcc gcc-c++ git cmake ninja-build curl perl-interpreter python3 SDL2-devel libpng-devel libzip-devel libzip-tools \
             nlohmann-json-devel tinyxml2-devel spdlog-devel boost-devel libogg-devel libvorbis-devel mbedtls-devel; do
        rpm -q --whatprovides "$p" > /dev/null 2>&1 || missing+=("$p")
    done
    [ ${#missing[@]} -eq 0 ] || install $SUDO dnf install -y -- "${missing[@]}"
elif have pacman; then
    for p in gcc git cmake ninja make lsb-release curl perl python sdl2-compat libpng libzip nlohmann-json tinyxml2 spdlog boost \
             libogg libvorbis mbedtls; do
        pacman -Qq "$p" > /dev/null 2>&1 || missing+=("$p")
    done
    [ ${#missing[@]} -eq 0 ] || install $SUDO pacman -S --needed --noconfirm -- "${missing[@]}"
elif ! { have cmake && have ninja && have git; }; then
    die "I don't know this Linux distribution's package manager." \
        "Install the libraries listed in docs/building.md, then run $me again."
fi
if [ "$(uname -s)" = Linux ] && [ ! -e /usr/include/mbedtls/ctr_drbg.h ]; then
    flags+=(-DUSE_SATELLA=OFF)  # mbedTLS 4: play without the online features
fi

# --- the rest of the source ----------------------------------------------------------------------------------------------

fetch=()
while read -r line; do
    path="$(printf '%s' "$line" | sed -E 's/^[-+U]?[0-9a-f]+ ([^ ]+).*/\1/')"
    case "$line" in
        -*) fetch+=("$path") ;;
        # Out of date after a git pull. If you're on a branch in there, you're working on it: leave it alone.
        +*) if git -C "$path" symbolic-ref -q HEAD > /dev/null; then say "$path is on a branch of yours, so I'm not updating it"
            else fetch+=("$path"); fi ;;
    esac
done < <(git submodule status)
if [ ${#fetch[@]} -gt 0 ]; then
    say "Downloading ${fetch[*]}"
    git submodule update --init --recursive -- "${fetch[@]}" || die "The download failed. Are you online?"
fi

# --- build ----------------------------------------------------------------------------------------------------------------

mkdir -p "$BUILD/logs"

# step <log name> <what it does> <command...>: shows progress on one line, keeps the full output in a log
step() {
    local log="$BUILD/logs/play-$1.log" what="$2" status
    shift 2
    say "$what"
    "$@" 2>&1 | tee "$log" | if [ -t 1 ]; then
        while IFS= read -r line; do
            case "$line" in \[*/*\]*) printf '\r    %s ' "${line%%]*}]" ;; esac
        done
        printf '\r\033[K'
    else cat > /dev/null; fi
    status=${PIPESTATUS[0]}
    [ "$status" = 0 ] && return
    { grep -E 'error:|Error|undefined reference|Undefined symbols|ld: |Killed' "$log" || tail -n 20 "$log"; } | cut -c1-300 | head -n 20 >&2
    if grep -qE 'Killed|out of memory' "$log"; then
        die "The computer ran out of memory." "Close other programs, or build fewer files at once:" "  CMAKE_BUILD_PARALLEL_LEVEL=2 $me"
    fi
    die "That didn't work." "The full output is in $PWD/$log"
}

# Is $1 missing, or older than something in the other folders?
outdated() {
    local target="$1"; shift
    [ ! -s "$target" ] || [ -n "$(find "$@" -type f ! -name .DS_Store -newer "$target" 2> /dev/null | head -n 1)" ]
}

if [ -f "$BUILD/CMakeCache.txt" ]; then
    was="$(sed -n 's/^CMAKE_HOME_DIRECTORY:INTERNAL=//p' "$BUILD/CMakeCache.txt")"
    [ "$was" -ef "$PWD" ] || die "This folder was moved or copied after it was built (from $was)." \
        "Your saves are in $BUILD/saves and your mods in $BUILD/mods. Move them somewhere safe," \
        "delete the $BUILD folder, run $me --no-run, and put them back."
fi

configure() { cmake -S . -B "$BUILD" -G Ninja -DCMAKE_BUILD_TYPE=Release ${flags[@]+"${flags[@]}"}; }
# This downloads a dozen libraries, so one hiccup shouldn't end it.
configure_twice() { configure || { echo "Trying again"; sleep 5; configure; }; }
[ -f "$BUILD/build.ninja" ] || step configure "Setting up the build" configure_twice
if [ -x "$BUILD/Ghostship" ]; then step build "Checking for changes" cmake --build "$BUILD" --target Ghostship
else step build "Building the game (a few minutes, only this once)" cmake --build "$BUILD" --target Ghostship; fi

if outdated "$BUILD/sm64.o2r" assets config.yml; then
    [ -f "$ROM" ] || die "The game's data has to be extracted again, and $ROM is gone." "Run $me path/to/rom.z64"
    step extract "Extracting art and sound from your ROM" cmake --build "$BUILD" --target ExtractAssets
    touch "$BUILD/sm64.o2r"
fi
if outdated "$BUILD/ghostship.o2r" port libultraship/src/fast/shaders; then
    step port "Packing the port's own files" cmake --build "$BUILD" --target GeneratePortO2R
    touch "$BUILD/ghostship.o2r"
fi

# --- play -----------------------------------------------------------------------------------------------------------------

if [ $run = 0 ]; then
    say "Done. Start the game with $me"
    exit 0
fi
say "Next time, start it with $me"
say "Starting. Move with WASD; X jumps, C punches, Z crouches, Space is Start, Esc opens the menu."
cd "$BUILD" && exec ./Ghostship
