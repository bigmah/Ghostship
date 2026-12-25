#!/usr/bin/env bash
# Gets the game's source, builds it from your own copy of Super Mario 64 (US) and starts it. For macOS and Linux.
#
#   curl -fsSL https://raw.githubusercontent.com/bigmah/Ghostship/main/install.sh | bash
#
# It asks for your ROM. To give it right away, add this to the line above:  -s -- path/to/rom.z64
# Everything goes to ~/Ghostship, or to the folder in GHOSTSHIP_DIR. Run it again to update. play.sh does the building.
set -uo pipefail

REPO=https://github.com/bigmah/Ghostship.git

say() { printf '\033[1m==>\033[0m %s\n' "$*"; }
die() { printf '\n\033[1;31mStopped:\033[0m %s\n' "$1" >&2; shift; [ $# -eq 0 ] || printf '%s\n' "$@" >&2; exit 1; }
have() { command -v "$1" > /dev/null 2>&1; }

get_git() {
    local cmd=() sudo=() shown answer=""
    if [ "$(uname -s)" = Darwin ]; then
        # Without the command line tools, "git" is only a stand-in that asks for them.
        xcode-select -p > /dev/null 2>&1 && return
        xcode-select --install > /dev/null 2>&1
        die "Apple's command line tools are missing." "A window should be asking to install them. When that's done, run the same line again."
    fi
    have git && return
    if have apt-get; then cmd=(apt-get install -y git)
    elif have dnf; then cmd=(dnf install -y git)
    elif have pacman; then cmd=(pacman -S --needed --noconfirm git)
    else die "Git is missing." "Install it, then run the same line again."; fi
    shown="${cmd[*]}"
    [ "$(id -u)" = 0 ] || { sudo=(sudo); shown="sudo $shown"; }
    [ $tty = 1 ] || [ $yes = 1 ] || die "Git is missing." "Install it, then run the same line again:" "  $shown"
    if [ $yes = 0 ]; then
        printf 'Git is missing. Install it now with "%s"? [Y/n] ' "$shown"
        read -r answer < /dev/tty
        case "$answer" in ""|[Yy]*) ;; *) die "Install git, then run the same line again." ;; esac
    fi
    # A new system has no package lists yet.
    if have apt-get; then ${sudo[@]+"${sudo[@]}"} apt-get update; fi
    ${sudo[@]+"${sudo[@]}"} "${cmd[@]}" < /dev/null || die "Git couldn't be installed. The reason is above."
}

# All of it is in a function, so that nothing runs when the download breaks off halfway.
main() {
    local dir="${GHOSTSHIP_DIR:-$HOME/Ghostship}" arg
    tty=0 yes=0
    # The script itself comes in through stdin, so questions go to the terminal.
    if { : < /dev/tty; } 2> /dev/null; then tty=1; fi
    for arg in "$@"; do case "$arg" in -y|--yes) yes=1 ;; esac; done
    case "$(uname -s)" in
        Darwin|Linux) ;;
        *) die "This is for macOS and Linux." "For Windows, see https://github.com/bigmah/Ghostship/blob/main/docs/building.md" ;;
    esac
    get_git

    if [ -e "$dir/.git" ] && [ -f "$dir/play.sh" ]; then
        say "Updating $dir"
        git -C "$dir" pull -q --ff-only < /dev/null || say "It couldn't be updated, so I'm using what's there"
    elif [ -e "$dir" ] && [ -n "$(ls -A "$dir" 2> /dev/null)" ]; then
        die "There is something else in $dir" "Choose another folder:" \
            "  curl -fsSL https://raw.githubusercontent.com/bigmah/Ghostship/main/install.sh | GHOSTSHIP_DIR=~/games/Ghostship bash"
    else
        say "Downloading to $dir"
        git clone -q --depth 1 --recurse-submodules --shallow-submodules "$REPO" "$dir" < /dev/null \
            || die "The download failed. Are you online? Run the same line again."
    fi

    if [ $tty = 1 ]; then exec "$dir/play.sh" "$@" < /dev/tty; fi
    exec "$dir/play.sh" "$@" < /dev/null
}

main "$@"
