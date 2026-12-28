// The mechanical state of a piston engine as a pure function of one number: the crank angle.
// No graphics in here and nothing is remembered between calls, so any angle always gives the same engine, at any frame rate.
//
// Space: millimetres, crank centreline on the x axis. +x toward the front of the car, +y up, +z toward the passenger side.
// Angles: degrees. 0 is cylinder 1 at top dead centre starting its power stroke. The crank turns clockwise seen from the front, so a crankpin at the
// top moves toward the driver side (-z).
export const CYCLE = 720, D2R = Math.PI / 180;
export const mod = (a, n) => { const r = a % n; return r < 0 ? r + n : r; };
export const signed = a => { const r = mod(a, CYCLE); return r > CYCLE / 2 ? r - CYCLE : r; };

// lift curve: rises and falls smoothly, zero speed at both ends and at the top. x runs -1..1 over the opening
const bump = x => { if (x <= -1 || x >= 1) return 0; const u = 1 - x * x; return u * u * (1 + .55 * x * x); };

export function createSim(spec) {
  const throwR = spec.stroke / 2, L = spec.rod, n = spec.cyl.length, gap = CYCLE / n, a1 = -spec.banks[spec.cyl[0].bank].axis;
  const fire = {}; spec.order.forEach((c, i) => { fire[c] = i * gap; });
  // bank axis direction in the y-z plane, and the pin angle that points at it
  const banks = spec.banks.map(b => ({ ...b, y: Math.cos(b.axis * D2R), z: Math.sin(b.axis * D2R), pinAt: -b.axis }));
  const cyl = spec.cyl.map(c => { const b = banks[c.bank], p = spec.pins[c.pin], side = spec.type.startsWith('90') ? (c.bank === 0 ? 1 : -1) * spec.bankOffset / 2 : 0; return { ...c, x: p.x + side, b, fire: fire[c.n], phase: p.phase }; });
  const byN = {}; cyl.forEach((c, i) => { byN[c.n] = i; });
  // valve events measured from each cylinder's own firing top dead centre. Intake opens before the gas-exchange TDC at 360, exhaust opens before BDC at 180.
  const real = { io: 360 - spec.cam.in.open, eo: 180 - spec.cam.ex.open }; real.ic = real.io + spec.cam.in.dur; real.ec = real.eo + spec.cam.ex.dur;
  const EV = { real: { ...real, spark: -spec.spark }, ideal: { io: 360, ic: 540, eo: 180, ec: 360, spark: 0 } };

  const S = { spec, throwR, rodL: L, banks, cyl, byN, gap, events: EV, timing: 'real',
    // piston pin distance from the crank centreline, exact crank-slider. a: angle after top dead centre
    slider(a) { const s = throwR * Math.sin(a * D2R); return throwR * Math.cos(a * D2R) + Math.sqrt(L * L - s * s); },
    travel(a) { return throwR + L - S.slider(a); },                       // 0 at TDC, stroke at BDC
    pinAngle(p, th) { return a1 + spec.pins[p].phase + th; },              // measured from +y toward -z
    local(i, th) { return mod(th - cyl[i].fire, CYCLE); },                 // 0 firing TDC, 180 BDC, 360 gas-exchange TDC, 540 BDC
    stroke(i, th) { return ['power', 'exhaust', 'intake', 'compression'][Math.floor(S.local(i, th) / 180) % 4]; },
    camAngle: th => th / 2,
    lift(i, kind, th) { const e = EV[S.timing], o = kind === 'in' ? e.io : e.eo, c = kind === 'in' ? e.ic : e.ec, mid = (o + c) / 2, half = (c - o) / 2; return spec.valve[kind].lift * bump(signed(S.local(i, th) - mid) / half); },
    // lift as a function of cam angle away from the lobe tip; this is what the lobes were cut from
    lobe(kind, camDeg) { const half = spec.cam[kind].dur / 4; return spec.valve[kind].lift * bump(camDeg / half); },
    peak(i, kind) { const e = EV.real; return mod(cyl[i].fire + (kind === 'in' ? (e.io + e.ic) / 2 : (e.eo + e.ec) / 2), CYCLE); }, // crank angle at full lift
    volume(i, th) { const A = Math.PI / 4 * spec.bore ** 2 / 1000, vd = A * spec.stroke; return vd / (spec.cr - 1) + A * S.travel(S.local(i, th)); }, // cc
    active(th) { let b = null, m = 1e9; cyl.forEach((c, i) => { const l = S.local(i, th); if (l < 180 && l < m) { m = l; b = i; } }); return b; },
    // everything one cylinder is doing. out is reused so nothing is allocated while the engine runs
    cylinder(i, th, out = {}) { const c = cyl[i], l = S.local(i, th), a = S.pinAngle(c.pin, th) * D2R, py = throwR * Math.cos(a), pz = -throwR * Math.sin(a), along = py * c.b.y + pz * c.b.z, side = py * -c.b.z + pz * c.b.y, w = along + Math.sqrt(L * L - side * side);
      out.local = l; out.pinY = py; out.pinZ = pz; out.wrist = w; out.side = side; out.rodAngle = Math.asin(side / L); out.travel = throwR + L - w; out.stroke = Math.floor(l / 180) % 4; out.in = S.lift(i, 'in', th); out.ex = S.lift(i, 'ex', th); out.x = c.x; return out; } };
  return S;
}

// Keeps the crank angle. Speed changes never move the engine by themselves, and the angle is wrapped once per cycle so it cannot drift.
export function createClock(spec) {
  const C = { th: 0, rpm: 0, target: 0, scale: 1, running: false, paused: false, turns: 0,
    set(th) { C.th = mod(th, CYCLE); }, step(d) { C.set(C.th + d); },
    start(rpm = spec.idle) { C.running = true; C.paused = false; C.target = rpm; }, stop() { C.running = false; C.target = 0; },
    // dt in seconds. rpm eases toward its target; the angle moves by the exact integral of that easing, so two half steps equal one whole step
    tick(dt) { if (C.paused) return 0; const k = C.running ? 5 : 1.9, e = Math.exp(-k * dt), r0 = C.rpm, r1 = C.target + (r0 - C.target) * e; let turn = C.target * dt + (r0 - C.target) * (1 - e) / k; C.rpm = r1; if (!C.running && r1 < 12) { C.rpm = 0; if (r0 < 12) turn = 0; } const d = turn * 6 * C.scale; C.set(C.th + d); return d; } };
  return C;
}
