// One engine per car. Everything that turns, sounds, shakes, steams or shows a number reads this and nothing else:
// the start button, the rev meter, both dashboards, the exhaust sound, the vapour, the vibration and Mechanic mode.
// No graphics and no sound in here, so it runs in a plain test (scripts/ignition/test_sim.mjs).
//
// Units: seconds, rpm, degrees Celsius. The crank angle is degrees over a full 720 degree cycle, 0 = cylinder 1 firing.
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t, sm = (v, a, b) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

// Where the numbers come from is listed in scripts/ignition/SOURCES.md. "limit" is how far each engine revs standing still.
export const SPECS = {
  mustang: { id: 'mustang', name: 'Mustang GT', cyl: 8, litres: 5.038, idle: 700, coldIdle: 1230, limit: 4500, redline: 7500, tach: 8, soft: true,
    A: 12500, B0: 1050, B1: .40, dash: .55, ripple: 11, crankN: 215,
    start: { cold: { crank: .72, rpm: 215, peak: 1820, tp: .42, to: 1230, ts: 2.6 }, warm: { crank: .48, rpm: 230, peak: 1620, tp: .34, to: 720, ts: 2.4 } }, stop: .78, coldCap: 2600,
    tips: 4, tipD: .092, gas: 1 },
  brz: { id: 'brz', name: 'Subaru BRZ', cyl: 4, litres: 2.387, idle: 750, coldIdle: 1720, limit: 7000, redline: 7000, tach: 9, soft: false,
    A: 13800, B0: 980, B1: .33, dash: .95, ripple: 16, crankN: 245,
    start: { cold: { crank: .94, rpm: 245, peak: 2080, tp: .50, to: 1720, ts: 2.2 }, warm: { crank: .62, rpm: 260, peak: 1700, tp: .40, to: 780, ts: 2.6 } }, stop: .60, coldCap: 3000,
    tips: 2, tipD: .112, gas: .92 },
};
export const HOT = 91, WARM_START = 48, READY = 62;   // running temperature, the coolant temperature above which a start counts as warm, and where the cold rev limit ends
export const QUICK = 7;                               // the warm-up runs this many times faster than a real one. The page says so

// the same curve the start recordings were made on, so needle, pistons, vapour and sound agree to the millisecond
export function startCurve(k, t) { if (t < k.crank) return k.rpm * (1 - Math.exp(-14 * t)); const u = t - k.crank, up = sm(u, 0, k.tp); return u < k.tp ? k.rpm + (k.peak - k.rpm) * up : k.to + (k.peak - k.to) * Math.exp(-2.1 * (u - k.tp)); }

export function createEngine(id, { ambient = 0 } = {}) {
  const K = SPECS[id], hear = new Set(); let t = 0, wob = 0, area = 0, bias = 0, cut = false, stopFrom = 0, stopT = 0, stopSaid = false, seed = id === 'brz' ? 77 : 13; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const E = { id, spec: K, state: 'off', th: 0, rpm: 0, target: 0, throttle: 0, plate: 0, map: 1, load: 0, coolant: ambient, pipe: ambient, gas: ambient, wet: 1, flow: 0, ambient, held: false, limiting: false, since: 0, kind: 'cold', starts: 0, turns: 0, hold: null, accel: 0, jolt: 0 };
  const say = (e, d) => { for (const f of hear) f(e, E, d); }, go = s => { E.state = s; E.since = 0; };
  E.on = f => { hear.add(f); return () => hear.delete(f); };
  Object.defineProperties(E, { fired: { get: () => E.state === 'flare' || E.state === 'run' }, alive: { get: () => E.state !== 'off' }, turning: { get: () => E.rpm > 1 }, coldness: { get: () => 1 - sm(E.coolant, 15, 74) }, ready: { get: () => E.coolant >= READY },
    cap: { get: () => mix(Math.min(K.coldCap, K.limit), K.limit, sm(E.coolant, 26, READY)) }, idle: { get: () => mix(K.idle, K.coldIdle, E.coldness) } });
  // ignition first, then the starter. skipKey: a driver already in the seat has the ignition on
  E.start = ({ skipKey = false } = {}) => { if (E.state !== 'off' && E.state !== 'stopping') return false; E.kind = E.coolant < WARM_START ? 'cold' : 'warm'; E.starts++; cut = false; area = bias = 0; go(skipKey ? 'crank' : 'key'); say('key', { skipKey }); if (skipKey) say('crank'); return true; };
  E.stop = () => { if (E.state === 'off' || E.state === 'stopping') return false; const was = E.state; stopFrom = E.rpm; stopT = 0; stopSaid = false; E.throttle = 0; E.hold = null; go(E.rpm > 1 ? 'stopping' : 'off'); say('stop', { was }); if (E.state === 'off') say('off'); return true; };
  E.kill = () => { if (E.state === 'off') return; E.rpm = 0; E.throttle = E.plate = 0; E.flow = E.load = 0; E.hold = null; go('off'); say('kill'); };
  E.cool = () => { E.coolant = E.ambient; E.pipe = E.gas = E.ambient; E.wet = 1; };                 // overnight in the cold
  E.warmUp = () => { E.coolant = HOT; E.pipe = 72; E.wet = 0; };                                     // the drive that warms it through
  E.weather = v => { const d = v - E.ambient; E.ambient = v; if (E.state === 'off' && E.starts === 0) E.cool(); return d; };

  function step(dt) { t += dt; E.since += dt; const r0 = E.rpm; E.limiting = false; E.held = false;
    // throttle plate, then the air behind it
    const want = E.state === 'run' ? clamp(E.throttle, 0, 1) : 0; E.plate += (want - E.plate) * (1 - Math.exp(-dt / (id === 'brz' ? .040 : .055)));
    if (E.state === 'key' && E.since >= .62) { go('crank'); say('crank'); }
    if (E.state === 'crank' || E.state === 'flare') { const k = K.start[E.kind]; E.rpm = startCurve(k, E.state === 'crank' ? E.since : k.crank + E.since); E.map = E.state === 'crank' ? .9 : E.since < k.tp ? .85 : .42;
      if (E.state === 'crank' && E.since >= k.crank) { go('flare'); say('fire'); } else if (E.state === 'flare' && (E.since > k.ts || (E.throttle > .04 && E.since > k.tp * .8))) { go('run'); area = .30 * E.rpm / 9000; bias = 0; say('run'); } }
    else if (E.state === 'run') { const idle = E.hold ?? E.idle, cap = E.cap, driven = E.plate > .015 && E.hold == null, max = driven || E.hold ? K.limit : 1e9; E.target = idle;
      // the engine computer: holds the idle, eases the air shut when the pedal is let go
      const err = idle - E.rpm; wob += (rnd() - .5) * dt * 26; wob *= Math.exp(-dt * 2.2); const base = (.2 + .8 * (K.B0 + K.B1 * E.rpm) * (1 + .45 * E.coldness) / K.A) * idle / 9000; if (!driven && Math.abs(err) < (E.hold == null ? 240 : 120)) bias = clamp(bias + err * dt * 2.4e-5, -.008, .03); const gov = E.hold == null ? clamp(base + bias + err * (err > 0 ? 1.5e-4 : 5e-5) + wob * 2.4e-3, .006, .09) : clamp(base + bias + err * 6.5e-5 - E.accel * 4.5e-5, .004, 1);
      area = driven ? Math.max(gov, E.plate * E.plate * .98 + .02) : Math.max(gov, area - dt * (area - gov) / (K.dash * .28)); let a = area;
      if (driven && cap < K.limit - 1) { const s = clamp((cap - 150 - E.rpm) / 420, 0, 1); if (s < 1) { a = gov + (a - gov) * s; E.held = true; } }          // a cold engine is not allowed to rev out
      E.map += (clamp(a * 9000 / Math.max(300, E.rpm), .12, 1) - E.map) * (1 - Math.exp(-dt / .060)); if (cut ? E.rpm < max - (K.soft ? 190 : 230) : E.rpm > max) { cut = !cut; if (cut) say('limit'); } E.limiting = cut;
      const ve = .82 + .18 * Math.sin(Math.PI * clamp(E.rpm / (K.redline * 1.15), 0, 1)), acc = cut ? -(K.B0 + K.B1 * E.rpm) * (K.soft ? 1.35 : 1.7) : K.A * ve * Math.max(0, E.map - .2) / .8 - (K.B0 + K.B1 * E.rpm) * (1 + .45 * E.coldness); E.rpm = Math.max(300, E.rpm + acc * dt); }
    else if (E.state === 'stopping') { const rate = Math.max(K.idle / K.stop, (K.B0 + K.B1 * E.rpm) * 1.15); stopT += dt; E.map = .5; if (!stopSaid && E.rpm <= K.idle * 1.04) { stopSaid = true; say('rundown'); } E.rpm -= (E.rpm > K.idle ? rate : K.idle / K.stop) * dt; if (E.rpm <= 0) { E.rpm = 0; go('off'); say('off'); } }
    else { E.rpm = 0; E.map = 1; }
    E.accel = dt > 0 ? (E.rpm - r0) / dt : 0; const d = (r0 + E.rpm) / 2 * 6 * dt; E.th = (E.th + d) % 720; E.turns += d / 360;
    // how hard it is working: 0 coasting, about .2 idling, 1 floor to the boards
    const fired = E.fired && !cut; E.load += ((fired ? clamp((E.map - .16) / .84, 0, 1) : 0) - E.load) * (1 - Math.exp(-dt / .045));
    // grams of gas a second leaving the car, from displacement, speed and how full the cylinders are. 84 kPa: Albuquerque sits at 1,600 m
    const air = K.litres * E.rpm / 120 * 1.08 * (E.state === 'crank' || E.state === 'stopping' ? .55 : clamp(E.map, .12, 1) * .92); E.flow += (air - E.flow) * (1 - Math.exp(-dt / .05));
    heat(dt, fired); return E; }

  function heat(dt, fired) { const q = dt * QUICK, r = E.rpm / 1000; if (fired) E.coolant += (HOT + 3 - E.coolant) / (HOT + 3 - E.ambient) * (.135 + .055 * r + .16 * E.load * r) * q * 1.25; E.coolant += (E.ambient - E.coolant) * dt / 1500; if (E.coolant > HOT) E.coolant = HOT;
    // A cold exhaust sweats. While there is water lying in the pipes the end of them sits at about the dew point, 45 degrees or so, however hot the engine: that is why the
    // first minute steams the most. Once it has boiled dry the metal climbs to its running temperature
    if (fired) E.wet = Math.max(0, E.wet - q * E.flow * .00036 * sm(E.pipe, 20, 44)); else if (E.pipe < 30) E.wet = Math.min(1, E.wet + dt / 240);
    const inn = fired ? 250 + 62 * r + 190 * E.load : E.pipe, damp = sm(E.wet, 0, .12), aim = mix(inn * .24, Math.min(46, inn * .24), damp), pull = fired ? .0030 + .0021 * E.flow / 10 + .055 * damp * (aim > E.pipe ? 1 : 0) : 0; E.pipe += (aim - E.pipe) * Math.min(1, pull * q) + (E.ambient - E.pipe) * dt / (fired ? 420 : 300);
    // the faster it flows, the less of its heat the pipe takes
    const left = Math.exp(-2.9 / Math.pow(Math.max(.4, E.flow / 5.5), .32)) * (1 - .72 * damp), g = fired ? E.pipe + (inn - E.pipe) * left : E.pipe; E.gas += (g - E.gas) * (1 - Math.exp(-dt / .15)); }

  // fixed small steps: the same result at 30, 60 or 240 frames a second
  let left = 0; const H = 1 / 240;
  E.tick = dt => { left += Math.min(dt, .25); while (left >= H - 1e-9) { step(H); left -= H; } return E; };
  E.asleep = () => E.state === 'off' && Math.abs(E.coolant - E.ambient) < .5 && Math.abs(E.pipe - E.ambient) < .5;
  E.rest = dt => { E.coolant += (E.ambient - E.coolant) * Math.min(1, dt / 1500); E.pipe += (E.ambient - E.pipe) * Math.min(1, dt / 300); E.gas = E.pipe; };   // time spent on another tab or in the other car
  return E;
}
