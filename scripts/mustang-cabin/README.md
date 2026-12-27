# Mustang GT Premium cabin source
Python + Blender (`bpy`) generators. Units are metres in car space: x forward, y up, z passenger side.

- `art.py` draws the gauge faces, control labels and tiling surface maps as vectors (cairo). The dial calibration (`CAL`) lives here and drives both the printed ticks and the needles.
- `seats.py`, `dash.py`, `wheel.py`, `console.py`, `shell.py` model the parts; `lib.py` is the toolkit.
- `finish.py` adds labels and needles, bakes window light into vertex colours and exports; `pack.mjs` simplifies and compresses to `assets/mustang-cabin.glb`.
- `all.sh 220` runs everything. `bench.py` is the needle test (local only).
- Paths inside the scripts point at the original working folder `/home/claude/cabin`; `car.glb` there is an uncompressed copy of `assets/mustang.glb`.

Runtime: `(replaced by assets/js/explore/mus-*.js, see scripts/mustang)`. Set instruments with `GBG.cabin.set({ power, rpm, mph, coolant, fuel, gear, odometer })`.
