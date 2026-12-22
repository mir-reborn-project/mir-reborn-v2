#!/usr/bin/env bash
# run.sh [processes]: photographs a whole map on a grid into $WORK/shots (MAP, ZOOM, TIME and FRAMES pass through to sweep.gd),
# then writes where the hero can walk to $WORK/solid.json. Needs GODOT; see README.md.
: "${GODOT:?set GODOT to the Godot 4.7.2 binary}"; export WORK=${WORK:-/tmp/seam_sweep}; n=${1:-4}
here=$(cd "$(dirname "$0")" && pwd); cd "${PROJ:-$here/../..}" || exit 1; o=$WORK/shots; mkdir -p "$o"
for i in $(seq 0 $((n - 1))); do mkdir -p "$WORK/home$i"
	(XDG_DATA_HOME=$WORK/home$i SHARD=$i OF=$n SHOT_DIR=$o timeout 2400 xvfb-run -a -s "-screen 0 1920x1080x24" "$GODOT" --rendering-driver opengl3 --resolution 1920x1080 --path . --fixed-fps 10 -s "$here/sweep.gd" > "$o/log$i.txt" 2>&1) & sleep 1
done; wait
grep -h "^SHOT" "$o"/log?.txt | sort > "$o/shots.txt"; wc -l "$o/shots.txt"; grep -h "^DOOR\|SCRIPT ERROR" "$o"/log?.txt | sort | uniq -c | head
XDG_DATA_HOME=$WORK/home0 SHOT_DIR=$WORK "$GODOT" --headless --path . -s "$here/solid.gd" > "$WORK/solid.txt" 2>&1
