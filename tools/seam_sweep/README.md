# The seam sweep's photo tools

Made for `plan/seam_sweep.md` (2026-12-22): photographs of a whole map from the game camera, at noon, with no HUD. They change
nothing in the game. Set `GODOT` to the 4.7.2 binary and `WORK` to a scratch folder (default `/tmp/seam_sweep`), and import first.

| Tool | What it does |
|---|---|
| `run.sh [processes]` | the whole map on a grid into `$WORK/shots` (Saltmere: about 160 shots), and where he can walk. `MAP`, `ZOOM`, `TIME` (0.5 is noon), `FRAMES` |
| `shoot.sh <name> "<id>:<x>,<y>[@zoom];..."` | the hero on each tile, into `$WORK/<name>/<id>.png`. Zoom 1 is what a player sees. `FRAMES=5` is quicker; ask for about 20 at a time |
| `locate.py <shot> <px> <py>` | which tile is under a pixel; `--tile <x> <y>` the other way round |
| `reach.py <x> <y>` | the nearest tile he can walk to, and how far that is from Saltmere's plaza |
| `tried.patch` | the two fixes tried in a scratch copy: the holes (`ground.gdshader`) and the gaps above the blocks (`world.gd`). `git apply` it. Never tested, its speed never measured |

Before and after a fix: run `shoot.sh` with the fault's place from `plan/seam_sweep.md`, once with `PROJ=<the changed copy>`.
