#!/usr/bin/env bash
# Redraws every effects mock-up (EFFECTS.md) into tools/mockups/, or into the folder given.
# Needs python3 with numpy and Pillow; fetches the CC0 packs on first use. About a minute.
set -euo pipefail
FX="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$FX/../.." && pwd)"
OUT="${1:-$REPO/tools/mockups}"
DL="$REPO/tools/.cache/fx"
mkdir -p "$OUT"
python3 -I "$FX/fetch.py"
run() { python3 -I "$FX/$1" "$REPO" "$DL" "${@:2}"; }
run ladder.py "$OUT/effects_ladder.png"      # Firebolt (Ashcaller, Cinders)
run cleave2.py "$OUT"                         # Cleave (Sellsword, Fury), the thunder strike
run ladders2.py "$OUT" charm                  # Salt Charm (Saltbinder, Tithe)
run flash.py "$OUT"                           # Flashfire's storyboard
run others.py "$OUT" others                   # Shoulder Rush, Flashfire's reach, Bind the Drowned
run buffs2.py "$OUT"                          # the self-buffs
run keeper.py "$OUT"                          # the Crypt Keeper (designed, not built)
run compare.py "$OUT"                         # the power moves' colours, before and after
