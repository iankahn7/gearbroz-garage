# Andre's 2023 BRZ Limited: doors, carbon parts, cabin and controls
Python + Blender (`bpy`) generators and the browser tests. Metres in car space: x forward, y up, z passenger side.

**Body** `srcn.py`, `comps2.py`, `grow.py` split the licensed source model into components. `body.py` builds real doors, jambs, seals, the trunk, the carbon parts and the axle-back, and `pack_body.mjs` compresses to `assets/brz.glb`. Part sizes are plain numbers near the top of each section, so they are easy to revise once real measurements exist. `carbon.py` draws the 2x2 twill.

**Cabin** `dash.py`, `wheel.py`, `console.py`, `seats.py`, `doors.py`, `roof.py` model the parts with `lib.py` and `cab.py`. `art_brz.py` draws every legend as vectors. `finish.py` bakes three light answers per vertex (daylight, left map light, right map light). `SPP=160 python3 build.py dash,wheel,console,seats,doors,roof,export`, then `sync.sh`. `views.py` measures a close-up viewpoint for every control.

**Runtime** `assets/js/explore/`
- `explore.js`, `ui.js`, `picker.js`, `mirrors.js`, `sounds.js`: car-independent engine.
- `brz-explore.js` (setup and viewpoints), `brz-car.js` (the one shared state), `brz-data.js` (every explanation), `brz-displays.js` (gauges, touchscreen, climate dials), `brz-cabin.js`, `brz-materials.js`.
- A second car needs its own data, state, displays and cabin files plus a config like the one in `brz-explore.js`.

**Tests** `test/` drives the real page in a browser with real mouse and touch events. `capture_page.py` makes a local copy of the page with a virtual clock. `daemon.py` keeps it open, `reach.py` reaches for every control, `flow.py` and `regress.py` walk through whole visits, `gauges.py` checks the rev scale, `count.py` compares with `reference_inventory.py`, which is kept apart from the page's own list so a forgotten control shows up.

Sample values, not Andre's real ones: 28,640 miles, trips 84.2 and 311.7, 68 °F outside, 9:43, fuel level, 24.6 MPG, 268 miles range, stations, tracks and contacts.
Paths in the scripts point at the working folder `/home/claude/brz`. Reference photos are not stored here and are never used as textures.
