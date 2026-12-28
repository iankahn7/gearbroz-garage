// node scripts/ignition/test_sim.mjs   checks the shared engine for both cars: starts, idle, revs, limits, warm-up, shutdown, frame rate independence
import { createEngine, SPECS, startCurve, HOT, WARM_START } from '../../assets/js/ignition/sim.js';
let n = 0, bad = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('FAIL', m); } }, near = (a, b, e, m) => ok(Math.abs(a - b) <= e, `${m}: ${a} should be ${b} ±${e}`);
const rig = (id, amb = -9, fps = 60) => { const E = createEngine(id, { ambient: amb }), ev = []; let T = 0; E.on(e => ev.push([e, T, E.rpm])); return { E, ev, get T() { return T; }, run(s, f) { const k = Math.round(s * fps); for (let i = 0; i < k; i++) { f?.(E); E.tick(1 / fps); T += 1 / fps; } }, at: e => ev.find(q => q[0] === e) }; };
for (const id of ['mustang', 'brz']) { const K = SPECS[id];
  { const r = rig(id), { E } = r; ok(E.state === 'off' && E.rpm === 0, id + ' begins off'); E.throttle = 1; r.run(1); ok(E.rpm === 0, id + ' pedal does nothing while off'); E.throttle = 0;
    ok(E.start(), id + ' starts'); ok(!E.start(), id + ' second press while starting does nothing'); ok(E.kind === 'cold', id + ' cold start in the cold'); let pk = 0; r.run(6, e => pk = Math.max(pk, e.rpm)); ok(E.state === 'run', id + ' runs'); near(pk, K.start.cold.peak, 30, id + ' flare peak'); near(r.at('fire')[1] - r.at('crank')[1], K.start.cold.crank, .02, id + ' crank time');
    let lo = 1e9, hi = 0; r.run(3, e => { lo = Math.min(lo, e.rpm); hi = Math.max(hi, e.rpm); }); near((lo + hi) / 2, E.idle, 45, id + ' cold idle'); ok(hi - lo < 90, id + ` cold idle steady, spread ${(hi - lo).toFixed(0)}`);
    // cold limit
    E.throttle = 1; pk = 0; r.run(2.5, e => pk = Math.max(pk, e.rpm)); ok(pk < K.coldCap + 260, `${id} cold engine held down, reached ${pk.toFixed(0)}`); ok(E.held, id + ' says it is holding'); ok(!r.at('limit'), id + ' does not hit the limiter cold'); E.throttle = 0; r.run(3);
    // warm-up
    r.run(100); ok(E.coolant > 70, id + ' warms up, ' + E.coolant.toFixed(0)); lo = 1e9; hi = 0; r.run(6, e => { lo = Math.min(lo, e.rpm); hi = Math.max(hi, e.rpm); }); near((lo + hi) / 2, K.idle, 25, id + ' warm idle'); ok(hi - lo < 60 && hi - lo > 2, id + ` idle breathes a little, ${(hi - lo).toFixed(0)}`);
    // rev, limiter, fall
    E.throttle = 1; pk = 0; let t0 = r.T, tt = 0; r.run(2.5, e => { pk = Math.max(pk, e.rpm); if (!tt && e.rpm > K.limit * .97) tt = r.T - t0; }); near(pk, K.limit, 60, id + ' standing limit'); ok(tt > .35 && tt < 1.1, `${id} takes ${tt.toFixed(2)} s to the limit`); E.throttle = 0; lo = 1e9; let back = 0; t0 = r.T; r.run(6, e => { lo = Math.min(lo, e.rpm); if (!back && e.rpm < K.idle * 1.15) back = r.T - t0; }); ok(back > 1 && back < 3.6, `${id} falls back in ${back.toFixed(2)} s`); ok(lo > K.idle * .80, `${id} does not nearly stall after a rev, low ${lo.toFixed(0)}`); near(E.rpm, K.idle, 40, id + ' back at idle');
    // the pedal is adjustable
    const s = []; for (const u of [.15, .3, .45]) { E.throttle = u; r.run(4); s.push(E.rpm); } ok(s[0] > K.idle + 100 && s[1] > s[0] + 400 && s[2] > s[1] + 400, id + ' more pedal, more speed: ' + s.map(Math.round)); E.throttle = 0; r.run(4);
    // held at a speed from Mechanic mode
    for (const h of [1500, 2600, 4000]) { E.hold = h; pk = 0; r.run(4, e => pk = Math.max(pk, e.rpm)); near(E.rpm, h, 60, `${id} holds ${h}`); ok(pk < h + 220, `${id} eases into ${h}, peak ${pk.toFixed(0)}`); E.hold = null; r.run(4); } near(E.rpm, K.idle, 40, id + ' idles again after a hold');
    // shutdown and warm restart
    ok(E.stop(), id + ' stops'); ok(!E.stop(), id + ' second stop does nothing'); t0 = r.T; r.run(2); ok(E.state === 'off' && E.rpm === 0, id + ' off'); near(r.at('off')[1] - t0, K.stop, .12, id + ' run-down time'); const c = E.coolant; r.run(20); ok(E.coolant > c - 3, id + ' keeps its heat'); E.start(); ok(E.kind === 'warm', id + ' warm restart'); pk = 0; r.run(5, e => pk = Math.max(pk, e.rpm)); near(pk, K.start.warm.peak, 30, id + ' warm flare'); near(E.rpm, K.idle, 60, id + ' settles straight to warm idle');
    // weather does not touch a warm engine
    E.weather(29); ok(E.coolant > c - 8, id + ' engine temperature is its own'); E.stop(); r.run(2); E.weather(-9); E.cool(); E.start(); ok(E.kind === 'cold', id + ' cold again after a reset'); r.run(1); E.stop(); r.run(2); ok(E.state === 'off', id + ' can be stopped while starting'); E.start(); r.run(.3); E.stop(); ok(E.state === 'off', id + ' can be stopped at the key'); E.start(); r.run(2); E.kill(); ok(E.state === 'off' && E.rpm === 0 && E.flow === 0, id + ' kill is immediate'); }
  // stop from high revs
  { const r = rig(id, 20), { E } = r; E.warmUp(); E.start(); r.run(4); E.throttle = 1; r.run(1.5); E.stop(); r.run(5); ok(E.state === 'off', id + ' stops from high revs'); ok(r.ev.filter(e => e[0] === 'rundown').length === 1, id + ' one run-down'); }
  // a summer engine idles high for less long
  { const a = rig(id, -9), b = rig(id, 29); a.E.start(); b.E.start(); a.run(12); b.run(12); ok(b.E.rpm < a.E.rpm - 60, `${id} hot day ${b.E.rpm.toFixed(0)} below freezing day ${a.E.rpm.toFixed(0)}`); }
  // same story at any frame rate, and crank angle matches speed
  { const ends = [30, 60, 144].map(f => { const r = rig(id, -9, f); r.E.start(); r.run(6); r.E.throttle = .3; r.run(1); return [r.E.rpm, r.E.turns]; }); ok(Math.max(...ends.map(e => e[0])) - Math.min(...ends.map(e => e[0])) < 60, id + ' same at 30/60/144 fps ' + ends.map(e => e[0].toFixed(0))); const r = rig(id); r.E.start(); let sum = 0, last = 0; r.run(8, e => { sum += (last + e.rpm) / 2 / 60 / 60; last = e.rpm; }); near(r.E.turns, sum, sum * .006, id + ' turns = area under the needle'); }
  // the start curve has no steps in it
  for (const k of ['cold', 'warm']) { const c = K.start[k]; let j = 0; for (let t = .002; t < 5; t += .002) j = Math.max(j, Math.abs(startCurve(c, t) - startCurve(c, t - .002))); ok(j < 20, `${id} ${k} curve is smooth, ${j.toFixed(1)}`); }
}
{ const a = rig('mustang'), b = rig('brz'); a.E.start(); b.E.start(); a.run(5); b.run(5); ok(b.E.rpm > a.E.rpm + 300, 'the boxer idles higher cold than the V8'); ok(a.at('fire')[1] < b.at('fire')[1] - .15, 'the V8 catches sooner'); }
console.log(bad ? `${bad} of ${n} checks failed` : `all ${n} checks passed`); process.exit(bad ? 1 : 0);
