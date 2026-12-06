#!/usr/bin/env bash
# Prepares run/ for the 1.21.1 screenshot client: mods, options.txt and a world. Safe to re-run.
#   ./setup.sh <save folder>      a 1.21.1 world to copy in as the save "probe"
# CITYWORLD_LIBS / CITYWORLD_RUNMODS: where CityWorld's 1.21.1 jar and its test mods are (default: a CityWorld
# ReForged checkout beside this repo, its mc1.21.1 worktree in CityWorld-ReForged-worktrees/).
# Jars and the world are copied, never moved; nothing is written outside run/.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
run="$here/run"
# the folder that holds this checkout (one more up when it is a worktree in a folder of its own)
repos="$(cd "$here/../../.." && pwd)"
[ -d "$repos/CityWorld-ReForged-worktrees" ] || repos="$(cd "$repos/.." && pwd)"
cw_libs="${CITYWORLD_LIBS:-$repos/CityWorld-ReForged-worktrees/mc1.21.1/build/libs}"
cw_mods="${CITYWORLD_RUNMODS:-$repos/CityWorld-ReForged-worktrees/mc1.21.1/run/mods}"
save="${1:?give a 1.21.1 save folder to copy in}"

mkdir -p "$run/mods" "$run/saves" "$run/screenshots"

# CityWorld: the newest 1.21.1 jar by time (the file name's version is not bumped between releases).
rm -f "$run"/mods/cityworld-*.jar
cw="$(ls -t "$cw_libs"/cityworld-*+mc1.21.1.jar | head -1)"
cp "$cw" "$run/mods/"
echo "CityWorld: $(basename "$cw") ($(date -r "$cw" '+%F %T'))"
for jar in yuushya-2.3.0-neoforge-1.21.1.jar architectury-13.0.12-neoforge.jar; do
    cp "$cw_mods/$jar" "$run/mods/"
    echo "copied $jar"
done

# Options: no first-launch accessibility screen, no pause when the window loses focus (no tick would run),
# every sound off, a short view distance (software GL under WSLg is slow).
opts="$run/options.txt"
set_opt() { # key value: replace the line or add it
    if [ -f "$opts" ] && grep -q "^$1:" "$opts"; then
        sed -i "s|^$1:.*|$1:$2|" "$opts"
    else
        echo "$1:$2" >> "$opts"
    fi
}
set_opt version 3955   # 1.21.1 data version: no options upgrade pass
set_opt onboardAccessibility false
set_opt pauseOnLostFocus false
set_opt skipMultiplayerWarning true
set_opt joinedFirstServer true
set_opt tutorialStep none
set_opt narrator 0
set_opt realmsNotifications false
set_opt renderDistance 8
set_opt simulationDistance 8
set_opt fov 0.0
for c in master music record weather block hostile neutral player ambient voice; do
    set_opt "soundCategory_$c" 0.0
done
echo "options.txt written"

# The world, copied once (delete run/saves/probe to take a fresh copy).
if [ ! -d "$run/saves/probe" ]; then
    if [ ! -d "$save" ]; then
        echo "no save at $save: copy a 1.21.1 CityWorld save to $run/saves/probe yourself" >&2
        exit 1
    fi
    cp -r "$save" "$run/saves/probe"
    rm -f "$run/saves/probe/session.lock"
    echo "world copied from $save"
else
    echo "world: run/saves/probe already there"
fi
