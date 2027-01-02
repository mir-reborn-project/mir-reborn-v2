#!/usr/bin/env bash
# Runs every game test with the Godot binary in $GODOT and reports PASS/FAIL.
# Used by CI (.github/workflows/build.yml); also works locally:
#   GODOT=/path/to/godot tools/tests/run_all.sh
# Screenshots go to $SHOT_DIR (default ./shots). Writes a Markdown summary to
# $GITHUB_STEP_SUMMARY when set (shown on the run's page on GitHub).
set -u
cd "$(dirname "$0")/../.."
: "${GODOT:?set GODOT to the Godot binary}"
export SHOT_DIR="${SHOT_DIR:-$PWD/shots}"
mkdir -p "$SHOT_DIR" test_logs
rm -f "$HOME/.local/share/godot/app_userdata/Mir Reborn/save.json" "$HOME/.local/share/godot/app_userdata/Mir Reborn/quests.json" "$HOME/.local/share/godot/app_userdata/Mir Reborn/talents.json" "$HOME/.local/share/godot/app_userdata/Mir Reborn/skills.json"
XVFB=(xvfb-run -a -s "-screen 0 1280x720x24")
RENDER=(--rendering-driver opengl3 --resolution 1280x720)
failed=0
summary="## Game tests"$'\n\n'"| Test | Result | Details |"$'\n'"|---|---|---|"$'\n'

run() {   # name, timeout seconds, command...
  local name="$1" limit="$2"; shift 2
  local log="test_logs/$name.log"
  timeout "$limit" "$@" > "$log" 2>&1
  local code=$?
  local detail result
  detail=$(grep -E "^(PASS|FAIL) |back in Saltmere|trade panel|CLEARED|TIMEOUT|draw calls|walking" "$log" | tail -6 | sed 's/|/\\|/g' | paste -sd ';' -)
  if grep -q "SCRIPT ERROR" "$log"; then
    code=1
    detail="script error: $(grep -m1 -A1 'SCRIPT ERROR' "$log" | paste -sd ' ' - | sed 's/|/\\|/g')"
  fi
  if [ "$code" -eq 0 ]; then result="✅ pass"; else result="❌ fail"; failed=1; fi
  echo "== $name: $result"; cat "$log" | grep -vE "^(Godot Engine|$)" | tail -25
  summary+="| $name | $result | ${detail:-exit code $code} |"$'\n'
}

run playthrough 1200 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/playthrough.gd
run economy 60 "$GODOT" --headless --path . -s tools/tests/economy.gd
run levels 60 "$GODOT" --headless --path . -s tools/tests/levels.gd
run names 60 "$GODOT" --headless --path . -s tools/tests/names.gd
run load_size 60 "$GODOT" --headless --path . -s tools/tests/load_size.gd
run saves 60 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/saves.gd
run logbook 60 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/logbook.gd
run voice_note 60 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/voice_note.gd
run boat 200 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/boat.gd
run trade_road 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/trade_road.gd
run sectors 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/sectors.gd
run sheets 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/sheets.gd
run past 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/past.gd
run yard_leave 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/yard_leave.gd
run pace 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/pace.gd
run shop 300 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/shop.gd
run mana 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/mana.gd
run equipment 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/equipment.gd
run classes 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/classes.gd
run skills 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/skills.gd
run stones 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/stones.gd
run builds 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/builds.gd
run wildlife 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/wildlife.gd
run spawns 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/spawns.gd
run power 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/power.gd
run blow 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/blow.gd
run supply 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/supply.gd
run floors 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/floors.gd
run crystals 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/crystals.gd
run party 300 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/party.gd
run party_fight 200 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/party_fight.gd
run arms 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/arms.gd
run hud 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/hud.gd
run screen_fit 200 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/screen_fit.gd
run dungeon2 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/dungeon2.gd
run interior 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/interior.gd
run inside_view 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/inside_view.gd
run pianist 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/pianist.gd
run dev_menu 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/dev_menu.gd
run grounds12 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/grounds12.gd
run kit 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/kit.gd
run town_view 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/town_view.gd
run rocks 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/rocks.gd
run mill 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/mill.gd
run palette 60 "$GODOT" --headless --path . -s tools/tests/palette.gd
run sound 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/sound.gd
run start_screen 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/start_screen.gd
run daynight 120 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/daynight.gd
run ground_same 120 "${XVFB[@]}" "$GODOT" --path . "${RENDER[@]}" --fixed-fps 60 -s tools/tests/ground_same.gd
run logic_speed 300 "$GODOT" --headless --path . --fixed-fps 60 -s tools/tests/perf_logic.gd
run render_budget 300 "${XVFB[@]}" "$GODOT" --path . "${RENDER[@]}" -s tools/tests/perf_render.gd
# SKIP_SHOTS=1 leaves out the screenshot tour (about a minute); CI sets it unless asked for shots (2026-12-20).
if [ "${SKIP_SHOTS:-0}" = 1 ]; then
  echo "== screenshots: skipped (SKIP_SHOTS=1)"
  summary+="| screenshots | ⏭ skipped | not asked for: put [shots] in the commit message, or use Run workflow |"$'\n'
else
  run screenshots 300 "${XVFB[@]}" "$GODOT" --path . "${RENDER[@]}" -s tools/tests/screenshots.gd
fi
run fx 180 "${XVFB[@]}" "$GODOT" --path . "${RENDER[@]}" -s tools/tests/fx.gd

shots=$(ls "$SHOT_DIR"/*.png 2>/dev/null | wc -l)
summary+=$'\n'"$shots screenshots saved (download the \"screenshots\" artifact below)."$'\n'
if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then printf '%s' "$summary" >> "$GITHUB_STEP_SUMMARY"; fi
printf '%s' "$summary"
exit $failed
