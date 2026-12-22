#!/usr/bin/env bash
# shoot.sh <name> "<id>:<x>,<y>[@zoom];..."  photographs the game with the hero on each tile, into $WORK/<name>/<id>.png.
# Zoom 1 (the default) is what a player sees; 0.6667 is run.sh's. PROJ=<dir> photographs another copy of the project.
: "${GODOT:?set GODOT to the Godot 4.7.2 binary}"; WORK=${WORK:-/tmp/seam_sweep}
here=$(cd "$(dirname "$0")" && pwd); d=$WORK/$1; mkdir -p "$d" "$WORK/homes/$1"; cd "${PROJ:-$here/../..}" || exit 1
XDG_DATA_HOME=$WORK/homes/$1 LIST="$2" SHOT_DIR=$d timeout 280 xvfb-run -a -s "-screen 0 1920x1080x24" "$GODOT" --rendering-driver opengl3 --resolution 1920x1080 --path . --fixed-fps 10 -s "$here/sweep.gd" > "$d/log_$$.txt" 2>&1
grep -h "^SHOT" "$d"/log_*.txt | sort -u > "$d/shots.txt"; grep "^SHOT\|^DOOR\|SCRIPT ERROR" "$d/log_$$.txt" | sed "s#^SHOT \([^ ]*\)#$d/\1.png hero#"
