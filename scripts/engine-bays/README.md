# Hoods and engine bays

How the opening hoods and the two engine bays in `/garage` are made. Everything here is generated from code; no photo is used as a texture.

| File | What it does |
|---|---|
| `bay.py` | Modelling kit: panels with raised features, hoses, clamps, bolts, connectors, text, palette of materials |
| `mbay.py`, `mhoodin.py` | Ian's Mustang bay and hood underside, laid out from his own photo |
| `bbay.py`, `bhoodin.py` | Stock 2023 BRZ bay and hood underside |
| `mhood.py` | Finds the hood triangles in the existing Mustang body so the hood can be its own node |
| `labels.py` | Small printed labels and caps, drawn as vectors into one sheet |
| `bake.py` | Solves the light inside the bay by ray tracing (hood open) and stores it per vertex |
| `pack_bay.mjs` | Simplifies, quantizes and compresses to `assets/bay/<car>.glb` |
| `ship.sh m 160 .42` / `ship.sh b 160 .42` | Full build of one car into `assets/bay` |
| `refcmp.py` | Renders from the solved camera of the reference photo, side by side with it |
| `clear.py` | Sweeps the hood and the prop rod through their travel and lists anything that touches |
| `probe.py` | Names the part behind a pixel |
| `test_hood.py` | Interaction test with real mouse or touch input (`CAR=mus` or `CAR=brz`, `TOUCH=1`) |

Paths in the scripts point at the build workspace (`/home/claude/eng`, `/home/claude/mus`, `/home/claude/brz`).

## At runtime

- `assets/js/explore/hood.js`: loading, hinge path, prop rod, materials. No car knowledge.
- `assets/js/explore/bay-ui.js`: buttons, camera presets, markers and cards. No car knowledge.
- `assets/js/explore/mus-bay.js`, `brz-bay.js`: everything about one car: hinge, opening angle, timing, cameras, parts and their text.
- `assets/js/explore/ceiling.js`: extra ceiling light on the paint, only while a bay is being looked at.

A third car needs a body GLB with a `hood` node whose origin is the hinge, a bay GLB, and one more `*-bay.js`.

## Adding a real product to a part

Fill the `mod` block of the part in `mus-bay.js` or `brz-bay.js` (`brand`, `model`, `links.product`, `links.affiliate`, `links.video`, `price`, `sponsor`, `before`, `after`). Empty fields never show. Only use links, prices and sponsors that have been checked and approved.
