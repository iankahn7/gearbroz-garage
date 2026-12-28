# ENTER VR and AR MECHANIC

The garage page itself becomes the headset experience. There is no app, no build and nothing to install: `assets/js/xr/entry.js` draws two buttons, and everything else is fetched when one is pressed.

## Files (`assets/js/xr/`)

| File | Job |
|---|---|
| `entry.js` | Buttons, feature check, asking for the session inside the tap, help card. The only file a normal visitor loads |
| `app.js` | Session, head, frame loop, borrowing the page's renderer and scene and giving them back |
| `quality.js` | Profiles (Quest 3S VR, Quest 3S mixed reality, faster headsets) and the governor that trades resolution for frame rate |
| `input.js` | Controllers and hands as one thing: ray, pinch, fingertip press, grab, haptics |
| `ui3.js` | Panels, labels with lines, pointers |
| `cars.js` | True-size calibration, merging and simplifying the cars at load (meshoptimizer, MIT, in `lib/`) |
| `garage.js`, `room.js`, `move.js`, `puffs.js` | The VR garage |
| `bench.js` | Mechanic mode in space: the same `open()` as the page, so the engine simulation, lessons and quiz are the same code |
| `replica.js` | See-through copy of a car |
| `ar.js` | AR Mechanic: stages, X-ray, engine bay labels, hiding overlays |
| `align/landmarks.js` | Places both the model and the real car have |
| `align/solver.js` | Rigid fit from sight lines. Never scales the car |
| `align/track.js` | Tracking providers: manual, anchor, landmarks, marker, camera, native. The last three are empty slots with the same interface |
| `diag.js` | Diagnostics panel (Settings, Diagnostics) with a report that can be copied |

## How the alignment works

A controller ray gives a direction, not a distance. Each mark is therefore aimed at from two places at least 12 degrees apart. The solver finds the position and rotation that bring the model's marks closest to all sight lines, with the four tires held to the floor. Marks that sit less exactly on a real car count less. It reports the typical miss and a likely error at the engine. Then two marks that were not used are aimed at as a check, and the outline has to be confirmed by eye before anything is drawn inside the car.

If tracking is lost, the anchor jumps, or the headset was off for a while, the overlay is hidden first and the question comes after.

What is stored: one anchor id and the car's offset from it, in the headset's own browser. No pictures, maps or positions are sent anywhere.

## Tests

- `node scripts/xr/test_solver.mjs`: the alignment maths, with simulated shaky aims.
- `scripts/xr/test/t_vr.py`, `t_mech.py mustang|brz`, `t_ar.py mustang|brz`, `t_hands.py`, `t_page.py`: the real page in Meta's Immersive Web Emulator runtime (`iwer`), on a stepped clock. They need the local rig.

| | Emulator | Quest 3S |
|---|---|---|
| Entering VR and AR, leaving, entering again | yes | not yet |
| Controllers, hands, haptics calls | yes | not yet |
| Car sizes against published figures | yes | not yet |
| Alignment, second check, nudging, engine bay | yes, against a simulated car | not yet |
| Saving, restoring, deleting a position | yes | not yet |
| Tracking loss and interruption | yes | not yet |
| Frame rate, heat, comfort | cannot be tested there | not yet |
| Fit on the real cars | cannot be tested there | not yet |

Numbers from the emulator are never headset performance or real-world accuracy.

## Drawing cost, both eyes together, counted in the emulator

| View | Draw calls | Triangles |
|---|---|---|
| Garage, both cars | 312 | 375k |
| Beside the Mustang | 188 | 275k |
| Open hood | 256 | 455k |
| Driver's seat | 454 | 207k |
| Workbench, whole engine | 288 | 399k |
| Workbench, running engine through clear castings | 366 | 804k |
| Workbench, cross section | 394 | 839k |
| X-ray in the car | 420 | 581k |

## Known limits

- three.js r170 has no multiview, so each eye is drawn separately.
- Textures are the page's own pictures, not KTX2.
- The Quest Browser gives web pages no camera pictures. Nothing here recognizes a car or a part by sight.
- three.js discards multisampled buffers after each pass in the Quest Browser, which left the normal page black there. `garage.html` and `mechanic/stage.js` use plain buffers in that browser.

## Later, only if a native app is ever wanted

These need Meta's Passthrough Camera API in an installed app: finding the car from the camera picture, object tracking against a 3D model, reading markers. They would plug in as another provider in `align/track.js`. The website works without them.
