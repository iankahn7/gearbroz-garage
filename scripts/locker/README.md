# THE LOCKER

A clothes rack beside the cars. Click it, the jeans slide forward on their hanger, and the denim can be turned, zoomed and tugged.

## Files (`assets/js/locker/`)
| File | Job | Loaded |
|---|---|---|
| `entry.js` | Rack, light still pair, button, clicking the rack | after the garage has settled |
| `rack.js`, `light.js` | Steel rack and hanger. The Locker's own light and shadow, so no car material is rebuilt | with it |
| `jeans.js` | The sewing pattern: sizes, panels, how they join | with it |
| `garment.js`, `materials.js`, `textures.js` | Turns the cloth points into jeans: shell, seams, pockets, stitching, hardware | with it |
| `cloth.js` | The solver (XPBD, fixed 1/60 s, 6 to 10 small steps). No browser code | on opening |
| `stage.js` | One live pair: hanger, cloth, surface, shadow | on opening |
| `view.js` | Camera, pointer, buttons, keys | on opening |
| `xr.js` | The same pair for controllers and hands in VR | in VR |

Hooks elsewhere: one line in `garage.html`, the Back button in `garage-phone.js`, four short edits in `xr/garage.js`.

## Add the next item
1. Add an entry to `assets/locker/catalog.json`: `id`, `brand`, `product`, `url`, `linkLabel`.
2. Another pair of jeans: write its sizes as a second `FIT`, pass it to `createPattern`, run `node scripts/locker/bake.mjs`, and place `art` and `hardware` in meters from the center line (`x`) and down from the waist edge (`y`).
3. A shoe: it needs no cloth. Load a GLB onto the shelf (`RACK.shelf` in `rack.js`). `entry.js` shows `items[0]` today, so a second item also needs a pick list on the rack screen. That part is not built.
4. `python3 scripts/stamp.py` before pushing.

## Put the real artwork in
Save each PNG under `assets/locker/ace-jeans/`, set `file` to its path and `approved` to `true` in the catalog. Thread relief is worked out from the picture. When all three are approved, the "stand-in" line disappears by itself. Never set `approved` without written permission.

If the brand pays, gifts or gives a commission, set `partnershipType` (`paid`, `recurring`, `gifted`, `affiliate`): the disclosure then shows by itself.

## Tests
- `node scripts/locker/test_cloth.mjs`: the cloth alone.
- `python3 scripts/locker/test_ui.py [desk guard life phone fail calm]`: the real page with mouse and touch, on a stepped clock.
- `python3 scripts/locker/test_xr.py`: VR in Meta's emulator runtime (`npm i iwer`, set `IWER`).
- `python3 scripts/locker/record.py out_dir`: the continuous demo take.
