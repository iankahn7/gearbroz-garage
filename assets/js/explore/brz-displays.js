// BRZ live displays: 7-inch cluster (Normal and TRACK), 8-inch touchscreen and the three climate dials.
// Everything is drawn from the shared car state and only when something it shows has changed.
import * as THREE from 'three';

const F = '"Barlow","Helvetica Neue",Arial,sans-serif', H = '"Chakra Petch","Barlow",Arial,sans-serif', TAU = Math.PI * 2;
function surface(w, h, scale, aniso) {
  const c = document.createElement('canvas'); c.width = Math.round(w * scale); c.height = Math.round(h * scale); const g = c.getContext('2d'); g.scale(scale, scale);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.flipY = false; return { c, g, t, w, h };
}

/* ---------------- cluster geometry, in the pixel grid of the guide's drawing (page 12 and 13) ---------------- */
export const TACH = { cx: 744, cy: 380, redline: 7500, max: 9000,
  angle: r => 180 + Math.min(9000, Math.max(0, r)) * .03,                      // clock degrees: 0 at the bottom, 6 at the top, 9 at three o'clock
  track: { rpm: [0, 2000, 4000, 5000, 6000, 7000, 8000, 9000], x: [583, 605, 627, 690, 754, 815, 878, 906], y0: 430, yl: 370, yr: 313 } };
export function trackX(r) { const { rpm, x } = TACH.track; r = Math.min(9000, Math.max(0, r)); let i = 0; while (i < rpm.length - 2 && r > rpm[i + 1]) i++; return x[i] + (x[i + 1] - x[i]) * (r - rpm[i]) / (rpm[i + 1] - rpm[i]); }
const trackTop = x => TACH.track.yl + (TACH.track.yr - TACH.track.yl) * (x - 583) / 323;
export const CL = { x: 194, y: 145, w: 1100, h: 440 };
const LAMPS = { // id: [x, y, colour, kind]
  high: [591, 181, '#4b8dff'], turnL: [637, 183, '#38e060'], brake: [701, 178, '#ff3b30'], skid: [831, 181, '#ffb020'], turnR: [871, 183, '#38e060'], park: [917, 184, '#38e060'],
  master: [1003, 233, '#ffb020'], belt: [1041, 233, '#ff3b30'], abs: [291, 356, '#ffb020'], check: [277, 444, '#ffb020'], battery: [276, 517, '#ff3b30'], oil: [276, 545, '#ff3b30'],
  immob: [1009, 534, '#ff3b30'], lowfuel: [1058, 533, '#ffb020'], trac: [1100, 533, '#ffb020'], vsc: [1136, 533, '#ffb020'], airbag: [1172, 533, '#ff3b30'], steer: [1225, 452, '#ffb020'], coolant: [1217, 361, '#4b8dff'], cruise: [900, 233, '#e8ecf2'] };
// which lamps are lit for a state (the lamp check at switch-on lights the ones the car tests)
export function lampState(s, blink) {
  const L = {}, on = s.ign === 'on' || s.ign === 'run', chk = on && s.check; const run = s.ign === 'run';
  if (!on) { if (s.hazard) { L.turnL = L.turnR = blink; } if (s.lights !== 'off' && s.lights !== 'auto') L.park = true; return L; }
  L.turnL = (s.hazard || s.turn === 'L') && blink; L.turnR = (s.hazard || s.turn === 'R') && blink;
  L.high = s.lamps?.high; L.park = s.lamps?.park; L.brake = s.handbrake || chk; L.trac = s.tracOff || s.vscOff || chk; L.vsc = s.vscOff || s.track || chk; L.skid = chk;
  L.belt = !s.belt.L; L.master = s.door.L || s.door.R || s.trunk; L.abs = chk; L.airbag = chk; L.steer = chk; L.immob = false; L.lowfuel = false;
  L.check = !run || chk; L.battery = !run || chk; L.oil = !run || chk; L.coolant = run && s.coolant < .25; L.cruise = s.cruise.on; return L;
}
export function clusterDisplay(quality, aniso) {
  const S = surface(CL.w, CL.h, quality, aniso), g = S.g; let key = '';
  const T = (s, x, y, sz, o = {}) => { g.font = `${o.i ? 'italic ' : ''}${o.b || 600} ${sz}px ${o.f || F}`; g.textAlign = o.a || 'center'; g.textBaseline = 'middle'; g.fillStyle = o.c || '#eef2f8'; g.fillText(s, x, y); };
  const line = (P, w, c, close) => { g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); if (close) g.closePath(); g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
  const fill = (P, c) => { g.beginPath(); P.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fillStyle = c; g.fill(); };
  const pol = (r, a) => { const t = a * Math.PI / 180; return [TACH.cx + r * Math.sin(t), TACH.cy - r * Math.cos(t)]; };
  function car(x, y, k, c) { fill([[-.34, -.02], [-.24, -.34], [.24, -.34], [.34, -.02], [.38, .02], [.38, .24], [-.38, .24], [-.38, .02]].map(([a, b]) => [x + a * k, y + b * k]), c); g.fillStyle = '#060708'; g.fillRect(x - .20 * k, y - .27 * k, .40 * k, .20 * k); }
  function wig(x, y, k, c) { for (const q of [-1, 1]) { g.beginPath(); for (let i = 0; i <= 12; i++) { const X = x + q * .2 * k + .06 * k * Math.sin(i * .55), Y = y + .34 * k + i * .028 * k; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.lineWidth = .07 * k; g.strokeStyle = c; g.stroke(); } }
  function pump(x, y, k, c) { g.fillStyle = c; g.fillRect(x - .32 * k, y - .42 * k, .42 * k, .84 * k); g.fillStyle = '#060708'; g.fillRect(x - .24 * k, y - .33 * k, .26 * k, .22 * k); line([[x + .10 * k, y - .28 * k], [x + .28 * k, y - .12 * k], [x + .28 * k, y + .26 * k], [x + .18 * k, y + .30 * k], [x + .14 * k, y]], .07 * k, c); }
  function temp(x, y, k, c) { line([[x, y - .45 * k], [x, y + .12 * k]], .10 * k, c); g.beginPath(); g.arc(x, y + .16 * k, .13 * k, 0, TAU); g.fillStyle = c; g.fill(); for (const q of [-.34, -.16]) line([[x, y + q * k], [x + .22 * k, y + q * k]], .07 * k, c); g.beginPath(); for (let i = -10; i <= 10; i++) { const X = x + i * .055 * k, Y = y + .40 * k + .05 * k * Math.sin(i * 1.1); i > -10 ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.lineWidth = .07 * k; g.strokeStyle = c; g.stroke(); }
  const ICON = {
    high: (x, y, c) => { g.beginPath(); g.arc(x + 2, y, 9, -Math.PI / 2, Math.PI / 2); g.closePath(); g.fillStyle = c; g.fill(); for (const q of [-7, -2.4, 2.4, 7]) line([[x - 3, y + q], [x - 15, y + q]], 2.4, c); },
    turnL: (x, y, c) => fill([[x - 21, y], [x, y - 20], [x, y - 9], [x + 20, y - 9], [x + 20, y + 9], [x, y + 9], [x, y + 20]], c), turnR: (x, y, c) => fill([[x + 21, y], [x, y - 20], [x, y - 9], [x - 20, y - 9], [x - 20, y + 9], [x, y + 9], [x, y + 20]], c),
    brake: (x, y, c) => T('BRAKE', x, y, 19, { b: 700, c }), skid: (x, y, c) => { car(x, y - 5, 26, c); wig(x, y - 7, 26, c); },
    park: (x, y, c) => { for (const q of [-1, 1]) { g.beginPath(); g.arc(x + q * 4, y, 6, q > 0 ? -Math.PI / 2 : Math.PI / 2, q > 0 ? Math.PI / 2 : Math.PI * 1.5); g.closePath(); g.lineWidth = 2.2; g.strokeStyle = c; g.stroke(); for (const d of [-1, 0, 1]) line([[x + q * 12, y + d * 4], [x + q * 17, y + d * 6.5]], 2, c); } },
    master: (x, y, c) => { fill([[x, y - 15], [x + 17, y + 13], [x - 17, y + 13]], c); T('!', x, y + 4, 19, { b: 800, c: '#060708' }); },
    belt: (x, y, c) => { g.beginPath(); g.arc(x, y - 11, 4.4, 0, TAU); g.fillStyle = c; g.fill(); fill([[x - 7, y - 4], [x + 7, y - 4], [x + 8, y + 8], [x - 8, y + 8]], c); line([[x - 7, y - 4], [x - 11, y + 8]], 3, c); line([[x + 7, y - 4], [x + 11, y + 8]], 3, c); line([[x - 6, y + 8], [x - 8, y + 15], [x + 8, y + 15], [x + 6, y + 8]], 3, c); line([[x - 7, y - 5], [x + 9, y + 9]], 2.6, '#060708'); },
    abs: (x, y, c) => T('ABS', x, y, 22, { b: 600, c }), check: (x, y, c) => { line([[x - 17, y - 2], [x - 17, y - 9], [x - 11, y - 9], [x - 11, y - 13], [x + 10, y - 13], [x + 10, y - 8], [x + 17, y - 8], [x + 17, y + 6], [x + 10, y + 6], [x + 6, y + 10], [x - 8, y + 10], [x - 12, y + 5], [x - 17, y + 5]], 2.6, c, true); T('CHECK', x, y + 20, 13, { b: 700, c }); },
    battery: (x, y, c) => { g.lineWidth = 2.5; g.strokeStyle = c; g.strokeRect(x - 14, y - 7, 28, 16); g.fillStyle = c; g.fillRect(x - 10, y - 11, 6, 4); g.fillRect(x + 4, y - 11, 6, 4); line([[x - 9, y], [x - 3, y]], 2.4, c); line([[x + 3, y], [x + 9, y]], 2.4, c); line([[x + 6, y - 3], [x + 6, y + 3]], 2.4, c); },
    oil: (x, y, c) => { line([[x - 13, y - 3], [x - 5, y - 3], [x - 3, y - 6], [x + 4, y - 6], [x + 4, y - 3], [x + 12, y - 5], [x + 5, y + 6], [x - 9, y + 6], [x - 13, y - 3]], 2.4, c); g.beginPath(); g.arc(x + 15, y + 2, 2.2, 0, TAU); g.fillStyle = c; g.fill(); },
    immob: (x, y, c) => { fill([[x - 20, y + 9], [x - 20, y - 1], [x - 10, y - 11], [x + 6, y - 11], [x + 10, y + 9]], c); g.fillStyle = c; g.fillRect(x + 6, y - 2, 13, 12); }, lowfuel: (x, y, c) => pump(x, y, 34, c),
    trac: (x, y, c) => { T('TRAC', x, y - 7, 16, { b: 600, c }); T('OFF', x, y + 8, 16, { b: 600, c }); }, vsc: (x, y, c) => { car(x, y - 9, 22, c); wig(x, y - 11, 22, c); T('OFF', x, y + 14, 11, { b: 800, c }); },
    airbag: (x, y, c) => { g.beginPath(); g.arc(x - 4, y - 10, 5, 0, TAU); g.fillStyle = c; g.fill(); g.beginPath(); g.arc(x + 8, y - 1, 8, 0, TAU); g.fill(); line([[x - 6, y - 2], [x - 10, y + 9], [x - 2, y + 9], [x + 4, y + 14]], 4.5, c); },
    steer: (x, y, c) => { g.beginPath(); g.arc(x - 6, y, 13, 0, TAU); g.lineWidth = 3; g.strokeStyle = c; g.stroke(); line([[x - 18, y], [x + 6, y]], 5, c); line([[x - 6, y], [x - 6, y + 12]], 4, c); T('!', x + 17, y, 32, { b: 800, c }); }, coolant: (x, y, c) => temp(x, y, 26, c),
    cruise: (x, y, c) => { g.beginPath(); g.arc(x, y + 2, 9, Math.PI * .8, Math.PI * 2.2); g.lineWidth = 2.4; g.strokeStyle = c; g.stroke(); line([[x, y + 3], [x + 5, y - 3]], 2.4, c); line([[x - 15, y - 9], [x - 9, y - 4]], 2.4, c); } };
  function frame(lit) { // chrome-like divider lines that wrap round the ring
    const a = lit ? '#cfd8e6' : '#2b2e34', q = Math.asin(111 / 190); g.lineWidth = 4; g.strokeStyle = a;
    g.beginPath(); g.moveTo(308, 269); g.lineTo(TACH.cx - 190 * Math.cos(q), 269); g.arc(TACH.cx, TACH.cy, 190, Math.PI + q, -q); g.lineTo(1178, 269); g.stroke();
    g.beginPath(); g.moveTo(222, 494); g.lineTo(TACH.cx - 190 * Math.cos(Math.asin(114 / 190)), 494); g.arc(TACH.cx, TACH.cy, 190, Math.PI - Math.asin(114 / 190), Math.asin(114 / 190), true); g.lineTo(1266, 494); g.stroke();
    if (lit) { g.lineWidth = 1.2; g.strokeStyle = 'rgba(255,255,255,.35)'; g.beginPath(); g.moveTo(308, 274); g.lineTo(584, 274); g.moveTo(904, 274); g.lineTo(1178, 274); g.stroke(); }
  }
  function normal(s) {
    const a = TACH.angle(s.rpm);
    // trail behind the pointer, brightening toward the current speed
    const n = 90; for (let i = 0; i < n; i++) { const p = 180 + (a - 180) * i / n, q = 180 + (a - 180) * (i + 1.15) / n, k = (i + 1) / n; g.beginPath(); g.arc(TACH.cx, TACH.cy, 133.5, (p - 90) * Math.PI / 180, (q - 90) * Math.PI / 180); g.lineWidth = 27; g.strokeStyle = `rgba(238,243,252,${(.05 + .90 * k * k) * (a > 180.5 ? 1 : 0)})`; g.stroke(); }
    if (a > 180.5) line([pol(118, a), pol(168, a)], 4.5, '#fff');
    for (let r = 0; r <= 9000; r += 100) { const t = TACH.angle(r), red = r >= TACH.redline; line([pol(149, t), pol(167, t)], r % 500 ? 2.3 : 3.6, red ? '#ff3a24' : '#dfe6f1'); }
    g.beginPath(); g.arc(TACH.cx, TACH.cy, 119, 0, TAU); g.lineWidth = 2.4; g.strokeStyle = '#dfe6f1'; g.stroke();
    for (let k = 0; k <= 9; k++) { const t = TACH.angle(k * 1000), [x, y] = pol(99, t); line([pol(119, t), pol(111, t)], 3, '#eef2f8'); T(String(k), x, y, 28, { b: 600, f: H }); }
    line([[690, 340], [798, 340]], 1.6, 'rgba(200,210,226,.75)'); line([[690, 424], [798, 424]], 1.6, 'rgba(200,210,226,.75)');
    T(String(Math.round(s.mph)), TACH.cx, 373, 62, { b: 600, f: H }); T('MPH', 777, 410, 19, { b: 600 });
    g.save(); g.translate(793, 527); g.rotate(-.42); T('×1000RPM', 0, 0, 15, { b: 600 }); g.restore();
  }
  function track(s) {
    const X = trackX(s.rpm), t = TACH.track, n = 58; g.save();
    for (let i = 0; i < n; i++) { const x0 = 583 + 323 * i / n, x1 = 583 + 323 * (i + 1) / n - 1.3, m = (x0 + x1) / 2, on = m <= X && s.rpm > 20, red = m >= trackX(TACH.redline); fill([[x0, t.y0 - 3], [x1, t.y0 - 3], [x1, trackTop(x1) + 7], [x0, trackTop(x0) + 7]], on ? (red ? '#ff3a24' : `rgba(240,245,252,${.55 + .45 * Math.min(1, (m - 583) / Math.max(20, X - 583))})`) : (red ? '#5a0d0a' : '#3d4147')); }
    const xr = trackX(TACH.redline); line([[583, trackTop(583)], [xr, trackTop(xr)]], 5, '#eef2f8'); line([[xr, trackTop(xr)], [906, trackTop(906)]], 5, '#ff3a24'); line([[583, t.y0], [xr, t.y0]], 2.4, '#eef2f8'); line([[xr, t.y0], [906, t.y0]], 2.4, '#ff3a24');
    for (const [i, r] of t.rpm.entries()) { const x = t.x[i]; line([[x, trackTop(x) - 3], [x, trackTop(x) + 6]], 3, '#0a0b0d'); T(String(r / 1000), x, trackTop(x) - 18, 25, { b: 600, f: H }); }
    T('×1000RPM', 578, 442, 14, { b: 600, a: 'left' }); T(String(Math.round(s.mph)), 742, 463, 50, { b: 600, f: H }); T('MPH', 812, 474, 20, { b: 600 }); g.restore();
    g.save(); g.beginPath(); g.arc(TACH.cx, TACH.cy, 184, 0, TAU); g.clip(); const gr = g.createLinearGradient(0, 494, 0, 562); gr.addColorStop(0, '#e01c14'); gr.addColorStop(1, '#8d0d09'); fill([[560, 494], [928, 494], [928, 570], [560, 570]], gr); g.restore(); T('TRACK', TACH.cx, 517, 23, { b: 700, i: 1 });
  }
  function left(s, L) { // information area
    const cx = 455, cy = 382;
    if (s.door.L || s.door.R || s.trunk) { // plan view with the open panel in red
      g.save(); g.translate(cx, cy); g.fillStyle = '#aeb6c2'; g.beginPath(); g.roundRect(-34, -66, 68, 132, 24); g.fill(); g.fillStyle = '#14171b'; g.beginPath(); g.roundRect(-25, -30, 50, 26, 8); g.fill(); g.beginPath(); g.roundRect(-24, 26, 48, 18, 7); g.fill(); g.fillStyle = '#c7ced8'; g.fillRect(-24, -4, 48, 30);
      g.fillStyle = '#ff3226'; if (s.door.L) { g.save(); g.translate(-33, -28); g.rotate(.75); g.fillRect(-7, 0, 7, 46); g.restore(); } if (s.door.R) { g.save(); g.translate(33, -28); g.rotate(-.75); g.fillRect(0, 0, 7, 46); g.restore(); } if (s.trunk) { g.beginPath(); g.roundRect(-26, 48, 52, 15, 6); g.fill(); } g.restore();
      T(s.trunk && !s.door.L && !s.door.R ? 'Trunk open' : 'Door open', cx, 466, 18, { b: 600 }); return; }
    if (s.page === 0) { // G meter
      for (const r of [22, 44, 66]) { g.beginPath(); g.arc(cx, cy, r, 0, TAU); g.lineWidth = 2; g.strokeStyle = '#9aa4b4'; g.stroke(); } line([[cx - 72, cy], [cx + 72, cy]], 2, '#9aa4b4'); line([[cx, cy - 72], [cx, cy + 72]], 2, '#9aa4b4'); g.beginPath(); g.arc(cx, cy, 6.5, 0, TAU); g.fillStyle = '#fff'; g.fill();
      for (const [x, y] of [[0, -84], [0, 84], [-100, 0], [100, 0]]) T('0.0', cx + x, cy + y, 22, { b: 600 }); T('LEFT', cx - 72, cy - 62, 12); T('RIGHT', cx + 72, cy - 62, 12); T('BRAKE', cx - 78, cy + 64, 12, { c: '#ff6a5c' }); T('ACCEL', cx + 78, cy + 64, 12); g.strokeStyle = '#cfd8e6'; g.lineWidth = 1.5; g.strokeRect(cx + 104, cy + 78, 40, 18); T('0.5G', cx + 124, cy + 87, 14);
    } else if (s.page === 1) { // temperatures and charge
      const row = (y, lab, v, unit, k, lo, hi) => { T(lab, cx - 118, y - 20, 16, { a: 'left' }); T(v, cx + 92, y - 20, 24, { a: 'right', f: H }); T(unit, cx + 98, y - 18, 14, { a: 'left' }); g.fillStyle = '#24272c'; g.fillRect(cx - 118, y - 4, 240, 13); g.fillStyle = '#eef2f8'; g.fillRect(cx - 118, y - 4, 240 * k, 13); T(lo, cx - 118, y + 20, 12, { a: 'left' }); T(hi, cx + 122, y + 20, 12, { a: 'right' }); };
      const run = s.ign === 'run', w = s.waterF ?? Math.round(104 + s.coolant * 180); row(336, 'WATER', String(w), '°F', Math.min(1, s.coolant * 1.1), 'C', 'H'); row(396, 'OIL', String(Math.round(98 + s.coolant * 190)), '°F', Math.min(1, s.coolant), 'C', 'H'); row(456, 'BATTERY', run ? '+6' : '-4', 'A', run ? .58 : .44, '−', '+');
    } else if (s.page === 2) { const R = (y, a, b, u) => { T(a, cx - 126, y, 19, { a: 'left', b: 400 }); T(b, cx + 88, y, 27, { a: 'right', f: H }); T(u, cx + 94, y + 2, 15, { a: 'left' }); line([[cx - 126, y + 22], [cx + 134, y + 22]], 1.2, '#3a3f47'); }; T('Drive info', cx - 126, 302, 18, { a: 'left', c: '#8fb6ff' }); R(340, 'Average', '24.6', 'MPG'); R(388, 'Range', '268', 'miles'); R(436, 'Trip time', '0:42', ''); }
    else { T('Screen Settings', cx - 126, 302, 18, { a: 'left', c: '#8fb6ff' }); ['REV alarm', 'Gauge content', 'Units'].forEach((t, i) => { if (i === s.sel) { g.fillStyle = 'rgba(80,130,255,.32)'; g.fillRect(cx - 134, 324 + i * 42, 272, 36); } T(t, cx - 122, 342 + i * 42, 21, { a: 'left', b: 400 }); T(i === 0 ? (s.revAlarm ? 'ON' : 'OFF') : '›', cx + 126, 342 + i * 42, 20, { a: 'right' }); }); }
    // page dots
    for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(cx - 18 + i * 12, 485, 2.4, 0, TAU); g.fillStyle = i === s.page ? '#fff' : '#454b55'; g.fill(); }
  }
  function right(s) { // the separate liquid-crystal panel
    T('OUT TEMP', 1034, 296, 18, { b: 600 }); T('AM', 1122, 296, 17, { b: 600 }); T('68', 1024, 318, 25, { f: H }); T('°F', 1048, 319, 14); T('9:43', 1137, 318, 25, { f: H });
    const box = y => line([[1011, y - 38], [1011, y], [1187, y], [1187, y - 38]], 3, '#dfe6f1'); box(379); box(440); T('C', 997, 361, 23); T('H', 1170 + 31, 361, 23); T('E', 997, 422, 23); T('F', 1200, 422, 23); temp(1078, 326, 17, '#dfe6f1');
    g.fillStyle = '#eef2f8'; const c = Math.round(s.coolant * 9); g.fillRect(1018 + c * 16.5, 344, 11, 32); for (let i = 0; i < 10; i++) { g.fillStyle = i < Math.round(s.fuel * 10) ? '#eef2f8' : '#17191d'; g.fillRect(1017 + i * 16.8, 405, 13.5, 32); } pump(1087, 460, 17, '#dfe6f1'); fill([[1099, 455], [1110, 460], [1099, 465]], '#dfe6f1');
  }
  return { tex: S.t, canvas: S.c, lamps: lampState, draw(s, blink) {
    const on = s.ign === 'on' || s.ign === 'run', L = lampState(s, blink), k = JSON.stringify([s.ign, Math.round(s.rpm / 20), Math.round(s.mph), s.track, s.page, s.sel, s.door, s.trunk, s.coolant.toFixed(2), s.fuel, s.trip, s.check, s.intro, s.dim, s.revAlarm, s.ign === 'off' && s.wake, L]); if (k === key) return false; key = k;
    g.save(); g.translate(-CL.x, -CL.y); g.fillStyle = '#020203'; g.fillRect(CL.x, CL.y, CL.w, CL.h);
    if (on) { const b = g.createRadialGradient(744, 380, 60, 744, 380, 560); b.addColorStop(0, '#0c0e12'); b.addColorStop(1, '#030405'); g.fillStyle = b; g.fillRect(CL.x, CL.y, CL.w, CL.h); fill([[498, 181], [548, 216], [610, 216], [640, 206], [560, 200], [512, 178]], '#1b1e23'); fill([[990, 181], [940, 216], [878, 216], [848, 206], [928, 200], [976, 178]], '#1b1e23'); }
    frame(on);
    if (on) { (s.track ? track : normal)(s); left(s, L); right(s); T(['ODO', 'TRIP A', 'TRIP B'][s.trip], 336, 536, 20, { a: 'left' }); T(['28,640', '84.2', '311.7'][s.trip], 506, 533, 26, { f: H, a: 'right' }); T('miles', 512, 537, 15, { a: 'left' }); }
    else if (s.door.L || s.door.R || s.wake) { T('ODO', 336, 536, 20, { a: 'left', c: '#aab3c0' }); T('28,640', 506, 533, 26, { f: H, a: 'right', c: '#c9d1dd' }); T('miles', 512, 537, 15, { a: 'left', c: '#aab3c0' }); }
    for (const [id, [x, y, c]] of Object.entries(LAMPS)) if (L[id]) ICON[id](x, y, c);
    if (on && s.dim < 1) { g.fillStyle = `rgba(0,0,0,${(1 - s.dim) * .62})`; g.fillRect(CL.x, CL.y, CL.w, CL.h); }
    g.restore(); S.t.needsUpdate = true; return true; } };
}
// tap regions on the cluster, same pixel grid
export const CLUSTER_AREAS = [
  { id: 'cl.tach', x: 744, y: 380, r: 190, if: s => !s.track }, { id: 'cl.tach', x: 744, y: 372, w: 350, h: 160, if: s => s.track },
  { id: 'cl.speed', x: 744, y: 382, w: 104, h: 80, if: s => !s.track }, { id: 'cl.speed', x: 755, y: 464, w: 150, h: 46, if: s => s.track }, { id: 'cl.track', x: 744, y: 520, w: 170, h: 44, if: s => s.track }, { id: 'cl.gear', x: 744, y: 292, w: 90, h: 44, if: s => s.track },
  { id: 'cl.info', x: 455, y: 384, w: 292, h: 208 }, { id: 'cl.trip', x: 452, y: 534, w: 200, h: 46 }, { id: 'cl.temp', x: 1034, y: 307, w: 84, h: 46 }, { id: 'cl.clock', x: 1137, y: 307, w: 84, h: 46 }, { id: 'cl.coolant', x: 1100, y: 361, w: 218, h: 44 }, { id: 'cl.fuel', x: 1100, y: 432, w: 218, h: 70 },
  ...Object.entries(LAMPS).map(([id, [x, y]]) => ({ id: 'lamp.' + id, x, y, w: id === 'brake' ? 66 : 36, h: 36, lamp: id })) ];

/* ---------------- climate dials ---------------- */
export function climateDisplay(aniso) {
  const D = [0, 1, 2].map(() => surface(256, 256, 1, aniso)), keys = ['', '', '']; const RED = '#ff2a1e';
  const seg = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', H: 'fegbc', I: 'ef', L: 'fed', O: 'abcdef' };
  function digit(g, ch, x, y, w, h) { const t = 11, S = seg[ch] || ''; g.fillStyle = RED; const R = (a, b, c, d) => { g.beginPath(); g.roundRect(a, b, c, d, 4); g.fill(); }; for (const s of S) ({ a: () => R(x + 5, y, w - 10, t), g: () => R(x + 5, y + h / 2 - t / 2, w - 10, t), d: () => R(x + 5, y + h - t, w - 10, t), f: () => R(x, y + 4, t, h / 2 - 7), e: () => R(x, y + h / 2 + 3, t, h / 2 - 7), b: () => R(x + w - t, y + 4, t, h / 2 - 7), c: () => R(x + w - t, y + h / 2 + 3, t, h / 2 - 7) })[s](); }
  const temp = (i, v, on) => { const k = `${v}|${on}`; if (keys[i] === k) return; keys[i] = k; const { g, t } = D[i]; g.fillStyle = '#040404'; g.fillRect(0, 0, 256, 256); if (on) { g.font = `700 30px ${F}`; g.fillStyle = RED; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TEMP', 146, 66); const s = v <= 60 ? 'LO' : v >= 85 ? 'HI' : String(v); [...s].forEach((c, j) => digit(g, c, 72 + j * 62, 92, 50, 92)); } t.needsUpdate = true; };
  function fan(s, on) {
    const c = s.clim, k = JSON.stringify([on && c.on, c.auto, c.full, c.fan, c.mode, c.def, c.maxac]); if (keys[1] === k) return; keys[1] = k; const { g, t } = D[1]; g.fillStyle = '#040404'; g.fillRect(0, 0, 256, 256);
    if (on && c.on) { g.fillStyle = g.strokeStyle = RED; g.textBaseline = 'middle'; g.textAlign = 'left'; g.font = `700 25px ${F}`; if (c.auto) g.fillText((c.full ? 'FULL ' : '') + 'AUTO', c.full ? 28 : 40, 92);
      // fan blades and bars
      for (let i = 0; i < 4; i++) { g.save(); g.translate(56, 162); g.rotate(i * Math.PI / 2); g.beginPath(); g.ellipse(7, -11, 6, 12, .5, 0, TAU); g.fill(); g.restore(); } const n = Math.round(c.fan); for (let i = 0; i < 7; i++) if (i < n) g.fillRect(84 + i * 13, 174 - i * 4.2, 9, 8 + i * 4.2);
      // seated figure and air arrows
      const X = 176, Y = 96; const face = c.def ? 0 : [0, 1, 2].includes(c.mode), feet = !c.def && [1, 2, 3, 4].includes(c.mode), wind = c.def || c.mode === 4; g.beginPath(); g.arc(X + 16, Y - 30, 9, 0, TAU); g.fill(); g.lineWidth = 11; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(X + 12, Y - 12); g.lineTo(X + 4, Y + 14); g.lineTo(X - 20, Y + 16); g.lineTo(X - 30, Y + 38); g.stroke();
      const ar = (x, y, a, l) => { g.save(); g.translate(x, y); g.rotate(a); g.lineWidth = 6; g.beginPath(); g.moveTo(-l, 0); g.lineTo(0, 0); g.stroke(); g.beginPath(); g.moveTo(-2, -9); g.lineTo(11, 0); g.lineTo(-2, 9); g.fill(); g.restore(); }; if (face) ar(X - 8, Y - 26, 0, 16); if (feet) ar(X - 46, Y + 20, Math.PI / 2, c.mode === 1 ? 8 : 18); if (wind) { g.lineWidth = 5; g.beginPath(); g.moveTo(X - 62, Y - 24); g.quadraticCurveTo(X - 34, Y - 44, X - 10, Y - 40); g.stroke(); for (const q of [0, 1, 2]) ar(X - 52 + q * 16, Y - 36 - q * 4, -Math.PI / 2, 10); } }
    t.needsUpdate = true; }
  return { tex: D.map(d => d.t), draw(s) { const on = s.ign === 'on' || s.ign === 'run'; temp(0, s.clim.tL, on && s.clim.on); temp(2, s.clim.tR, on && s.clim.on); fan(s, on); } };
}

/* ---------------- touchscreen ---------------- */
const TILES = [['radio', 'Radio', '#8f7bd6'], ['media', 'Media', '#f0663a'], ['phone', 'Phone', '#35c26a'], ['apps', 'Apps', '#f3b42e'], ['starlink', 'SUBARU\nSTARLINK', '#3f66d8'], ['mysubaru', 'MySubaru', '#2f8fe0'], ['settings', 'Settings', '#6d7787'], ['maintenance', 'Maintenance', '#27a5de']];
const B = (id, x, y, w, h, label, o = {}) => ({ id, x, y, w, h, label, ...o });
export function starAreas(s) { // every tappable region on the current page (1024 x 614)
  const p = s.star, L = [B('st.car', 0, 0, 78, 74, 'car'), B('st.temp', 82, 0, 170, 74, ''), B('st.clock', 400, 0, 230, 74, '')];
  if (p.page === 'home') { TILES.forEach(([k, t, c], i) => L.push(B('st.' + k, 74 + (i % 4) * 226, 96 + (i >> 2) * 228, 202, 206, t, { tile: c, icon: k }))); return L; }
  L.push(B('st.back', 18, 92, 96, 64, '‹', { kind: 'back' }));
  if (p.page === 'radio') { ['FM', 'AM', 'SiriusXM'].forEach((t, i) => L.push(B('st.band' + i, 132 + i * 200, 92, 190, 60, t, { tab: p.band === i }))); L.push(B('st.scan', 800, 92, 190, 60, 'Scan', { on: p.scan }), B('st.tunedn', 470, 330, 100, 84, '◀◀'), B('st.tuneup', 590, 330, 100, 84, '▶▶'), B('st.sound', 800, 176, 190, 60, 'Sound'), B('st.browse', 800, 250, 190, 60, 'Browse')); for (let i = 0; i < 6; i++) L.push(B('st.preset' + (i + 1), 34 + i * 160, 476, 150, 92, [['91.7', '94.1', '96.3', '100.3', '104.7', 'Hold'], ['610', '770', '1080', '1350', 'Hold', 'Hold'], ['Ch 2', 'Ch 34', 'Ch 51', 'Ch 76', 'Hold', 'Hold']][p.band][i], { on: p.preset === i, sub: String(i + 1) })); }
  if (p.page === 'media') { ['Bluetooth', 'USB 1', 'USB 2', 'AUX'].forEach((t, i) => L.push(B('st.src' + i, 132 + i * 216, 92, 206, 60, t, { tab: p.src === i }))); L.push(B('st.prev', 330, 440, 110, 96, '|◀'), B('st.play', 457, 440, 110, 96, p.play ? '❚❚' : '▶'), B('st.next', 584, 440, 110, 96, '▶|'), B('st.shuffle', 760, 440, 110, 96, 'Shuffle', { on: p.shuffle })); }
  if (p.page === 'phone') ['Contacts', 'Recents', 'Keypad', 'Messages'].forEach((t, i) => L.push(B('st.ph' + i, 132 + i * 216, 92, 206, 60, t, { tab: p.ph === i }))), L.push(B('st.pair', 700, 500, 290, 76, '+ Pair a phone'));
  if (p.page === 'apps') [['carplay', 'Apple CarPlay'], ['auto', 'Android Auto'], ['weather', 'Weather'], ['news', 'News']].forEach(([k, t], i) => L.push(B('st.app_' + k, 132 + (i % 2) * 420, 200 + (i >> 1) * 170, 390, 140, t)));
  if (p.page === 'starlink') [['sos', 'Emergency assistance'], ['road', 'Roadside assistance'], ['health', 'Vehicle health report']].forEach(([k, t], i) => L.push(B('st.sl_' + k, 132, 190 + i * 124, 810, 104, t)));
  if (p.page === 'mysubaru') L.push(B('st.ms_info', 132, 200, 810, 120, 'Owner resources'), B('st.ms_retailer', 132, 340, 810, 120, 'Find a retailer'));
  if (p.page === 'settings') ['General', 'Car', 'Sound', 'Display', 'Phone', 'Factory reset'].forEach((t, i) => L.push(B('st.set' + i, 132 + (i % 2) * 420, 180 + (i >> 1) * 134, 390, 114, t)));
  if (p.page === 'car') [['srh', 'Steering responsive headlights'], ['defog', 'Rear defogger: continuous'], ['autolight', 'Auto headlight sensitivity']].forEach(([k, t], i) => L.push(B('st.car_' + k, 132, 180 + i * 134, 810, 114, t, { toggle: p[k] })));
  if (p.page === 'sound') [['bass', 'Bass'], ['mid', 'Mid'], ['treble', 'Treble'], ['bal', 'Balance / Fader']].forEach(([k, t], i) => L.push(B('st.snd_' + k, 132, 176 + i * 104, 810, 90, t, { bar: p.eq[i] })));
  if (p.page === 'maintenance') [['oil', 'Engine oil'], ['filter', 'Oil filter'], ['tires', 'Tire rotation']].forEach(([k, t], i) => L.push(B('st.mt_' + k, 132, 180 + i * 134, 810, 114, t)));
  if (p.page === 'climate') L.push(B('st.cl_close', 760, 480, 230, 80, 'Close'));
  return L;
}
export function starDisplay(quality, aniso) {
  const S = surface(1024, 614, quality, aniso), g = S.g; let key = '';
  const T = (s, x, y, sz, o = {}) => { g.font = `${o.b || 500} ${sz}px ${F}`; g.textAlign = o.a || 'center'; g.textBaseline = 'middle'; g.fillStyle = o.c || '#eef3fb'; g.fillText(s, x, y); };
  const R = (x, y, w, h, r, f, st, lw = 2) => { g.beginPath(); g.roundRect(x, y, w, h, r); if (f) { g.fillStyle = f; g.fill(); } if (st) { g.lineWidth = lw; g.strokeStyle = st; g.stroke(); } };
  function icon(k, x, y, c) { g.beginPath(); g.arc(x, y, 47, 0, TAU); const q = g.createLinearGradient(0, y - 47, 0, y + 47); q.addColorStop(0, c); q.addColorStop(1, '#0d1626'); g.fillStyle = c; g.fill(); g.save(); g.translate(x, y); g.strokeStyle = g.fillStyle = '#fff'; g.lineWidth = 6; g.lineCap = g.lineJoin = 'round';
    ({ radio: () => { g.strokeRect(-25, -12, 50, 30); g.beginPath(); g.arc(-10, 3, 6, 0, TAU); g.stroke(); g.beginPath(); g.moveTo(-18, -14); g.lineTo(16, -28); g.moveTo(8, -3); g.lineTo(18, -3); g.moveTo(8, 8); g.lineTo(18, 8); g.stroke(); }, media: () => { g.beginPath(); g.moveTo(-10, 16); g.lineTo(-10, -20); g.lineTo(18, -26); g.lineTo(18, 10); g.stroke(); g.beginPath(); g.ellipse(-17, 17, 9, 7, 0, 0, TAU); g.ellipse(11, 11, 9, 7, 0, 0, TAU); g.fill(); },
      phone: () => { g.lineWidth = 12; g.beginPath(); g.arc(12, -12, 32, Math.PI * .62, Math.PI * .95); g.stroke(); g.beginPath(); g.arc(-17, -14, 9, 0, TAU); g.arc(8, 20, 9, 0, TAU); g.fill(); }, apps: () => { for (const [a, b] of [[-20, -20], [3, -20], [-20, 3], [3, 3]]) g.fillRect(a, b, 17, 17); }, starlink: () => { for (const [a, b, r] of [[-12, -4, 15], [14, -12, 8], [18, 8, 7], [4, 16, 7]]) { g.beginPath(); for (let i = 0; i < 8; i++) { const q = i * Math.PI / 4, rr = i % 2 ? r * .28 : r; i ? g.lineTo(a + rr * Math.cos(q), b + rr * Math.sin(q)) : g.moveTo(a + rr * Math.cos(q), b + rr * Math.sin(q)); } g.fill(); } }, mysubaru: () => { g.beginPath(); g.moveTo(-26, 8); g.lineTo(-20, -4); g.lineTo(-8, -14); g.lineTo(10, -14); g.lineTo(20, -3); g.lineTo(27, 0); g.lineTo(27, 10); g.closePath(); g.stroke(); g.beginPath(); g.arc(-13, 12, 6, 0, TAU); g.arc(15, 12, 6, 0, TAU); g.fill(); },
      settings: () => { g.beginPath(); g.arc(0, 0, 14, 0, TAU); g.stroke(); for (let i = 0; i < 8; i++) { g.save(); g.rotate(i * Math.PI / 4); g.fillRect(-5, -28, 10, 11); g.restore(); } }, maintenance: () => { g.lineWidth = 11; g.beginPath(); g.moveTo(-18, 19); g.lineTo(8, -7); g.stroke(); g.lineWidth = 8; g.beginPath(); g.arc(14, -13, 13, -.2, Math.PI * 1.25); g.stroke(); } }[k] || (() => {}))(); g.restore(); }
  function button(b) {
    if (!b.label && !b.tile) return;
    if (b.tile) { const q = g.createLinearGradient(0, b.y, 0, b.y + b.h); q.addColorStop(0, '#182a4c'); q.addColorStop(1, '#070f20'); R(b.x, b.y, b.w, b.h, 24, q, '#5d7fb8', 3); icon(b.icon, b.x + b.w / 2, b.y + 78, b.tile); const L = b.label.split('\n'); L.forEach((t, i) => T(t, b.x + b.w / 2, b.y + b.h - 40 + (i - (L.length - 1) / 2) * 27, L.length > 1 ? 24 : 29)); return; }
    if (b.kind === 'back') { R(b.x, b.y, b.w, b.h, 14, '#17253f', '#4a659a'); g.beginPath(); g.moveTo(b.x + 58, b.y + 14); g.lineTo(b.x + 36, b.y + 32); g.lineTo(b.x + 58, b.y + 50); g.lineWidth = 6; g.strokeStyle = '#fff'; g.stroke(); return; }
    if (b.label === 'car') { g.strokeStyle = '#cfe0ff'; g.lineWidth = 4; g.beginPath(); g.moveTo(18, 46); g.lineTo(22, 34); g.lineTo(34, 24); g.lineTo(50, 24); g.lineTo(60, 35); g.lineTo(66, 37); g.lineTo(66, 47); g.closePath(); g.stroke(); return; }
    R(b.x, b.y, b.w, b.h, 14, b.tab || b.on ? '#2a55b8' : '#142137', b.tab || b.on ? '#9dbcff' : '#3a5180'); const big = b.w > 700;
    T(b.label, big ? b.x + 34 : b.x + b.w / 2, b.y + b.h / 2, b.w < 130 ? 28 : 30, { a: big ? 'left' : 'center' }); if (b.sub) T(b.sub, b.x + 18, b.y + 18, 17, { c: '#8fa6cf' }); if ('toggle' in b) { R(b.x + b.w - 120, b.y + b.h / 2 - 20, 80, 40, 20, b.toggle ? '#2f74ff' : '#29354d'); g.beginPath(); g.arc(b.x + b.w - (b.toggle ? 60 : 100), b.y + b.h / 2, 16, 0, TAU); g.fillStyle = '#fff'; g.fill(); }
    if ('bar' in b) { g.fillStyle = '#26334d'; g.fillRect(b.x + 300, b.y + b.h / 2 - 5, 460, 10); g.fillStyle = '#7fa6ff'; g.beginPath(); g.arc(b.x + 530 + b.bar * 46, b.y + b.h / 2, 17, 0, TAU); g.fill(); } }
  return { tex: S.t, canvas: S.c, draw(s) {
    const on = s.ign !== 'off' && !s.star.off, k = on ? JSON.stringify([s.star, s.ign === 'off', s.press]) : 'off'; if (k === key) return false; key = k; const p = s.star;
    g.fillStyle = '#010102'; g.fillRect(0, 0, 1024, 614);
    if (on) { const q = g.createLinearGradient(0, 0, 0, 614); q.addColorStop(0, '#040b1c'); q.addColorStop(1, '#0a1730'); g.fillStyle = q; g.fillRect(0, 0, 1024, 614); for (let i = 0; i < 46; i++) { g.fillStyle = `rgba(150,190,255,${.10 + (i * 37 % 10) / 60})`; g.fillRect(i * 197 % 1024, i * 131 % 614, 2, 2); }
      g.fillStyle = 'rgba(0,0,0,.35)'; g.fillRect(0, 0, 1024, 74); g.fillStyle = '#5d7fb8'; g.fillRect(0, 74, 1024, 2); T('OUT TEMP', 100, 24, 18, { a: 'left' }); T('68°F', 100, 50, 28, { a: 'left' }); T('9:43', 505, 38, 42, { b: 600 }); T('AM', 568, 45, 20); T(p.mute ? 'MUTE' : 'VOL ' + p.vol, 830, 38, 22, { c: p.mute ? '#ffb14a' : '#aac2ef' }); g.lineWidth = 3; g.strokeStyle = '#dfe9ff'; g.beginPath(); g.moveTo(928, 26); g.lineTo(944, 46); g.lineTo(936, 54); g.lineTo(936, 20); g.lineTo(944, 28); g.lineTo(928, 48); g.stroke(); for (let i = 0; i < 4; i++) { g.fillStyle = i < 3 ? '#dfe9ff' : '#4a5a7a'; g.fillRect(966 + i * 9, 46 - i * 6, 6, 8 + i * 6); }
      const name = { radio: '', media: '', phone: '', apps: 'Apps', starlink: 'SUBARU STARLINK', mysubaru: 'MySubaru', settings: 'Settings', car: 'Settings · Car', sound: 'Sound', maintenance: 'Maintenance', climate: 'Climate' }[p.page]; if (name) T(name, 512, 124, 34, { b: 600 });
      if (p.page === 'radio') { R(60, 186, 210, 210, 16, '#1b2c4e', '#4a659a'); icon('radio', 165, 291, '#8f7bd6'); T(['FM', 'AM', 'SiriusXM'][p.band], 310, 206, 26, { a: 'left', c: '#9db6e6' }); T([p.freq.toFixed(1), '770', 'Ch 34'][p.band], 310, 262, 72, { a: 'left', b: 600 }); T(p.scan ? 'Scanning stations…' : 'Sample station', 310, 316, 26, { a: 'left', c: '#b9c8e6' }); }
      if (p.page === 'media') { R(70, 186, 230, 230, 16, '#1b2c4e', '#4a659a'); icon('media', 185, 301, '#f0663a'); T(p.src === 3 ? 'AUX input' : 'Sample track ' + (p.track + 1), 340, 240, 46, { a: 'left', b: 600 }); T('Demo content, nothing is playing', 340, 296, 26, { a: 'left', c: '#b9c8e6' }); g.fillStyle = '#26334d'; g.fillRect(340, 372, 600, 8); g.fillStyle = '#7fa6ff'; g.fillRect(340, 372, p.play ? 260 : 120, 8); }
      if (p.page === 'phone') { if (p.ph === 2) '123456789*0#'.split('').forEach((c, i) => { R(180 + (i % 3) * 140, 182 + (i / 3 | 0) * 92, 124, 78, 12, '#142137', '#3a5180'); T(c, 242 + (i % 3) * 140, 221 + (i / 3 | 0) * 92, 36); }); else [['Sample contact A', 'Mobile'], ['Sample contact B', 'Work'], ['Sample contact C', 'Mobile']].forEach(([a, b], i) => { R(132, 178 + i * 98, 858, 84, 12, '#101c33', '#2c4270'); T(a, 170, 220 + i * 98, 30, { a: 'left' }); T(b, 950, 220 + i * 98, 24, { a: 'right', c: '#9db6e6' }); }); }
      if (p.page === 'maintenance') ['6,000 mi / 6 months', 'with engine oil', '6,000 mi / 6 months'].forEach((t, i) => 0);
      if (p.page === 'climate') { T(`Driver ${s.clim.tL}°   Passenger ${s.clim.tR}°`, 512, 270, 46, { b: 600 }); T(s.clim.auto ? 'Automatic climate control' : 'Manual climate control', 512, 340, 30, { c: '#b9c8e6' }); }
      for (const b of starAreas(s)) button(b); if (p.page === 'home') { R(486, 566, 26, 7, 3, '#fff'); R(520, 566, 26, 7, 3, '#4c6190'); }
      if (s.press) { const b = starAreas(s).find(a => a.id === s.press); if (b) R(b.x, b.y, b.w, b.h, 20, 'rgba(120,170,255,.28)'); } }
    S.t.needsUpdate = true; return true; } };
}
