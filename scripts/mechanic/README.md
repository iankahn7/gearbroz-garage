# Mechanic mode

The MECHANIC MODE button in `/garage` opens `assets/js/mechanic/`. Nothing in here loads until the button is pressed, apart from `entry.js` (4 KB).

| File | Job |
| --- | --- |
| `entry.js` | The button. Opens the hood, takes a still of the garage, hands the renderer over and gives it back on close |
| `app.js` | Modes, panels, timeline, lessons and quiz logic, keyboard, picking. One object `W` says what is shown; `apply()` turns it into looks |
| `sim.js` | The engine as a pure function of crank angle. No graphics, no memory between calls |
| `engine3d.js` | Places every part from that angle. No allocations while running |
| `materials.js` | Surfaces and the section cut |
| `flow.js`, `car3d.js`, `stage.js`, `sound.js` | Beads along passages, driveline for X-ray, camera/lights/picking, synthesised sound |
| `parts-data.js`, `lessons.js`, `quiz.js`, `accuracy.js` | All text. Every part has an accuracy grade and its sources |
| `assets/mechanic/<car>.glb`, `-lite.glb`, `-car.glb`, `.json` | Full model, phone model, driveline, and the measurements the code needs |

## How the section works
Every part is a closed solid. Where a cutting plane removes the near side, the far wall's inside comes into view, and the shader draws those pixels as the flat cut face. So there is no stencil pass and no pre-cut model: any plane works, on hundreds of moving copies, while the engine runs.

## Adding another engine
1. Copy `spec_<car>.json` and fill in the published numbers.
2. Add a function with its manifolds, timing drive and accessories to `build/cars.py`, and its running gear to `build/chassis.py`.
3. `build/build.sh <car>` writes the models and data. `build/check.py <car>` sweeps the cycle and reports parts that touch. `build/clash.py <car>` lists castings that share space.
4. Add its text to `parts-data.js` and `accuracy.js`.

The build scripts expect to run from `/home/claude/mech` (paths at the top of `core.py`, `build.sh` and `pack.mjs`) and need Python with `manifold3d`, `shapely`, `numpy`, plus Node with `@gltf-transform` and `meshoptimizer`.

## Tests
- `node scripts/mechanic/test_sim.mjs`: 42 checks on both engines. Displacement, dead centres, firing order and spacing, bank numbering, throw and rod length constant, compression ratio, cams at half speed, valve events, no drift.
- `python3 scripts/mechanic/test_ui.py mustang|brz desktop|phone`: real mouse, touch and keyboard input through every mode, all ten lessons and all three quiz levels.
