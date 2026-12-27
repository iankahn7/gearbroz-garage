# Ian's 2022 Mustang GT Premium: doors, pony projection, cabin and controls
Python + Blender (`bpy`) generators and the browser tests. Metres in car space: x forward, y up, z passenger side.

**Body** `ext.py` reads the licensed source model, `mbody.py` builds door structure, jambs, seals and latches, `pack_body.mjs` splits doors, handles, mirrors, glass and the three-bar tail lamps into moving nodes and writes `assets/mustang.glb`.

**Cabin** `dash.py`, `wheel.py`, `console.py`, `seats.py`, `shell.py`, `art.py`. `finish.py` bakes daylight, left and right map lamp, and ambient light per vertex. `SPP=120 python3 build.py seats,dash,wheel,console,shell,export`, then `node pack_cab.mjs .62`. `views.py` measures a close-up for every control.

**Runtime** `assets/js/explore/mus-*.js` on the shared engine (`explore.js`, `ui.js`, `picker.js`, `mirrors.js`, `sounds.js`).
- `mus-data.js` every explanation, with printed page numbers from Ford's 2022 manual. Edit copy here.
- `mus-car.js` the one shared state and every action. `mus-displays.js` the 4.2-inch display, lamps and SYNC 3 pages.
- `mus-engine.js` simulated V8. Set `RECORDING` to a loopable file of Ian's own car to replace it.

**Tests** `test/` drives the real page with real mouse and touch events: `flow.py` (includes the 20-step demo), `reach.py` (every control and every button), `regress.py`, `gauges.py`, `perf.py`.

Sample values, not Ian's: tires 32/32/32/31, 238 miles range, trip data, stations, 72 °F, fuel. The odometer is left blank on purpose. Reference photos are not stored here and are never used as textures.
