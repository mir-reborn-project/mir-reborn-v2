#!/usr/bin/env bash
# Plays the browser build (play.js says what it checks). Exports a second one with bot.gd in it beside the build that is published.
#   GODOT=<binary> tools/tests/web/run.sh <web project, as "Export web build" made it> <the build> [folder for pictures]
# Needs node with playwright-core (or playwright) and a Chrome; CHROME is its path if playwright has none of its own.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
project="${1:?web project}"; build="${2:?build}"; shots="${3:-shots}"
with_bot="$(mktemp -d)"
trap 'rm -rf "$with_bot" "$project/zz_bot.gd"' EXIT
cp "$here/bot.gd" "$project/zz_bot.gd"
cp "$project/project.godot" "$with_bot/project.godot.was"
if grep -q '^\[autoload\]' "$project/project.godot"; then
  sed -i 's#^\[autoload\]#[autoload]\nZzBot="*res://zz_bot.gd"#' "$project/project.godot"
else
  printf '\n[autoload]\nZzBot="*res://zz_bot.gd"\n' >> "$project/project.godot"
fi
mkdir "$with_bot/web"
timeout 5m "$GODOT" --headless --path "$project" --export-release "Web" "$with_bot/web/index.html" > "$with_bot/export.log" 2>&1 \
  || { tail -n 30 "$with_bot/export.log"; echo "FAIL the bot's build did not export"; exit 1; }
cp "$with_bot/project.godot.was" "$project/project.godot"
timeout 12m node "$here/play.js" "$build" "$with_bot/web" "$shots"
