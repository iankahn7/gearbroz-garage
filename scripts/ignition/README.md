# Ignition

- `assets/js/ignition/sim.js` one engine per car: state, speed, crank angle, temperatures, gas flow. Everything else reads it
- `audio.js` plays the library, `vapor.js` and `drips.js` draw the exhaust, `shake.js` moves the car, `ui.js` the controls, `battle.js` both cars, `index.js` ties it together
- Cabins follow through `car.link(engine)`; Mechanic mode through `G.ign`
- Tests: `node scripts/ignition/test_sim.mjs`, `python3 scripts/ignition/test_ui.py`
