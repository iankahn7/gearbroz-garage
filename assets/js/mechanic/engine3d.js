// One engine: its solids, and the code that puts every moving part where the crank angle says it is. All positions here are engine millimetres.
import * as THREE from 'three';
import { createSim, D2R, mod, signed } from './sim.js';
import { makeMaterial, gasMaterial } from './materials.js';

const V3 = (a, b, c) => new THREE.Vector3(a, b, c), TAU = Math.PI * 2, ease = t => t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t);
// parts that turn or slide. In a section they can be left whole while the castings round them are cut
const MOVERS = /^(crank|rod|piston|rings|wristpin|valve_|retainer|spring|follower|roller|lash|cam_|phaser_|link|flex|fly|clutch|damper|pulley|wp_imp|alt_rotor|oilpump_(in|out)|sparkplug|inj_|coil|belt|throttleplate|startergear|rodb|rodcap|tensioners|guides_timing)/;
const FRONT = /^(piston|rings|valve_|sparkplug|inj_direct|wristpin|rod$)/;        // drawn after the gas so a coloured charge never tints them
export const FLUID = /^(water_|oil_gallery)/;

// models arrive packed into whole numbers with a scale on each node. Turn them back into plain millimetres
export function unpack(gltf) {
  const out = {}; gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse(o => { if (!o.isMesh) return; const g = o.geometry, a = g.attributes.position, m = o.matrixWorld, p = new Float32Array(a.count * 3), v = V3(); for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(m); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z; } const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(p, 3)); q.setAttribute('normal', g.attributes.normal); q.setIndex(g.index); q.computeBoundingSphere(); out[o.name || o.parent.name] = q; });
  return out;
}
export const cutUniforms = () => ({ uPl0: { value: new THREE.Vector4(1, 0, 0, -1e4) }, uPl1: { value: new THREE.Vector4(1, 0, 0, -1e4) }, uNP: { value: 0 }, uCamE: { value: V3() }, uPaint: { value: 0 }, uGhostK: { value: 1 }, uW2E: { value: new THREE.Matrix4() }, uE2W: { value: new THREE.Matrix3() } });

export function createEngine({ spec, meta, geos, mobile }) {
  const sim = createSim(spec), S = spec, N = sim.cyl.length, group = new THREE.Group(), U = cutUniforms(), parts = {}, B = meta.banks.map(b => ({ ...b, u: V3(...b.U), v: V3(...b.V) })), K = meta.K; group.name = 'engine-' + S.id;
  const byN = n => sim.byN[n], isV8 = N === 8, E = { spec, meta, sim, group, U, parts, th: 0, acc: 0, explode: 0, dirty: true, cutMoving: true, cyl: sim.cyl, banks: B, startK: 0, throttle: .06, sel: null };

  // ---- how many copies of each part, and where each copy belongs
  const valves = kind => { const L = []; for (const c of sim.cyl) for (const sx of [-1, 1]) L.push({ c, i: sim.byN[c.n], kind, sx }); return L; }, chainN = meta.chains.reduce((a, c) => a + c.n / 2, 0);
  const cyls = sim.cyl.map((c, i) => ({ c, i })), COPIES = { rod: cyls, rodcap: cyls, rodbolts: cyls, rodbearing: cyls, rodbush: cyls, piston: cyls, rings: cyls, wristpin: cyls, sparkplug: cyls, coil: cyls, inj_direct: cyls, inj_port: cyls, valve_in: valves('in'), valve_ex: valves('ex') };
  for (const k of ['retainer', 'spring', 'follower', 'roller', 'lash']) COPIES[k] = [...valves('in'), ...valves('ex')];
  let id = 0; for (const [name, g] of Object.entries(geos)) { const m = meta.parts[name]; if (!m || m.mat === 'gas') continue; const mat = makeMaterial(m.mat, U, { mobile }), list = COPIES[name] || (name.startsWith('link') ? Array.from({ length: chainN }, (_, i) => ({ link: i })) : null);
    const o = list ? new THREE.InstancedMesh(g, mat, list.length) : new THREE.Mesh(g, mat); o.name = name; o.frustumCulled = false; if (list) o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); else o.matrixAutoUpdate = false; const bank = /_L$/.test(name) ? 1 : /_R$/.test(name) ? 0 : -1;
    const p = parts[name] = { name, o, mat, m, list, bank, id: ++id, mover: MOVERS.test(name), x: m.x || [0, 0, 0, 0, 0, 12], ghost: 0, gT: 0, hide: false, k: 0, off: V3(), a: list ? o.instanceMatrix.array : null, C: V3(...m.c) }; o.userData.part = p; if (FRONT.test(name)) { mat.transparent = true; o.renderOrder = 10; } if (FLUID.test(name)) o.visible = false; group.add(o); }

  // ---- burning and breathing: two closed volumes per cylinder, the bore above the piston and the chamber in the head
  const gasM = gasMaterial(U), unit = new THREE.CylinderGeometry(S.bore / 2 - .5, S.bore / 2 - .5, 1, mobile ? 28 : 48, 1).rotateX(Math.PI / 2).translate(0, 0, .5); const gas = [unit, geos.gas_chamber].map(g0 => { const g = g0.clone(), o = new THREE.InstancedMesh(g, gasM, N); for (const [n, s] of [['iCol', 4], ['iPlug', 3], ['iFl', 3]]) g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(N * s), s).setUsage(THREE.DynamicDrawUsage)); o.frustumCulled = false; o.renderOrder = 5; group.add(o); return o; }); const plugAt = [];
  for (const c of sim.cyl) { const b = c.bank, k = B[b].xs.findIndex(x => Math.abs(x - c.x) < .6); plugAt[sim.byN[c.n]] = V3(...meta.plugs[b][k]); }
  // spark and fuel spray
  const spark = new THREE.InstancedMesh(new THREE.SphereGeometry(3.4, 12, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 6.5, 9), transparent: true, depthTest: false, toneMapped: true }), N); spark.renderOrder = 12; spark.frustumCulled = false; group.add(spark);
  const sprayM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uT: { value: 0 } }, vertexShader: `attribute float iK; varying float vK, vH; varying vec3 vq; void main() { vK = iK; vH = position.z; vq = position; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }`, fragmentShader: `varying float vK, vH; varying vec3 vq; uniform float uT; void main() { if (vK < .02) discard; float a = atan(vq.y, vq.x), s = .55 + .45 * sin(a * 12.); float d = .5 + .5 * sin(vH * 26. - uT * 30.); gl_FragColor = vec4(.16, .95, .38, vK * (1. - vH) * (.35 + .5 * s * d)); }` });
  const cone = new THREE.ConeGeometry(.34, 1, 24, 1, true).rotateX(-Math.PI / 2).translate(0, 0, .5), sprays = ['inj_direct', 'inj_port'].map((n, j) => { const g = cone.clone(); g.setAttribute('iK', new THREE.InstancedBufferAttribute(new Float32Array(N), 1).setUsage(THREE.DynamicDrawUsage)); const o = new THREE.InstancedMesh(g, sprayM, N); o.frustumCulled = false; o.renderOrder = 11; group.add(o); return { o, L: j ? 44 : 58 }; });

  // ---- small maths on flat arrays: nothing is allocated while the engine turns
  const put = (a, i, xx, xy, xz, yx, yy, yz, zx, zy, zz, px, py, pz) => { i *= 16; a[i] = xx; a[i + 1] = xy; a[i + 2] = xz; a[i + 3] = 0; a[i + 4] = yx; a[i + 5] = yy; a[i + 6] = yz; a[i + 7] = 0; a[i + 8] = zx; a[i + 9] = zy; a[i + 10] = zz; a[i + 11] = 0; a[i + 12] = px; a[i + 13] = py; a[i + 14] = pz; a[i + 15] = 1; };
  // a part whose own z axis points along (0,zy,zz) in the engine, turned so its x axis runs along the crank (h = -1 on the mirrored bank)
  const along = (a, i, h, zy, zz, x, y, z, s = 1) => put(a, i, h, 0, 0, 0, zz * h, -zy * h, 0, zy * s, zz * s, x, y, z);
  const lut = (L, l, max) => { const t = Math.min(63.999, Math.max(0, l / max * 64)), i = t | 0; return L[i] + (L[i + 1] - L[i]) * (t - i); };
  const spin = (o, ang, x, y, z) => { const c = Math.cos(ang), s = Math.sin(ang), e = o.matrix.elements; e[0] = 1; e[1] = e[2] = e[3] = e[4] = 0; e[5] = c; e[6] = s; e[7] = 0; e[8] = 0; e[9] = -s; e[10] = c; e[11] = 0; e[12] = x; e[13] = y; e[14] = z; e[15] = 1; o.matrixWorldNeedsUpdate = true; };
  const offs = (p, b) => { const x = p.x, k = p.k; if (b < 0) return p.off.set(x[0] * k, x[1] * k, x[2] * k); const q = B[b]; return p.off.set(x[0] * k + (q.U[0] * x[3] + q.V[0] * x[4]) * k, x[1] * k + (q.U[1] * x[3] + q.V[1] * x[4]) * k, x[2] * k + (q.U[2] * x[3] + q.V[2] * x[4]) * k); };
  E.offset = (name, b) => offs(parts[name], b ?? parts[name].bank).clone();

  // ---- chains and belts: links sit one pitch apart round the path and move by whole teeth of the crank sprocket
  const walk = path => { const n = path.length, s = new Float32Array(n + 1); for (let i = 0; i < n; i++) { const a = path[i], b = path[(i + 1) % n]; s[i + 1] = s[i] + Math.hypot(b[0] - a[0], b[1] - a[1]); } return { n, s, len: s[n], path, at(d, o) { d = mod(d, s[n]); let lo = 0, hi = n; while (hi - lo > 1) { const m = lo + hi >> 1; if (s[m] <= d) lo = m; else hi = m; } const a = path[lo], b = path[(lo + 1) % n], t = (d - s[lo]) / (s[lo + 1] - s[lo] || 1); o[0] = a[0] + (b[0] - a[0]) * t; o[1] = a[1] + (b[1] - a[1]) * t; return o; } }; };
  const rc = S.timing.pitch / (2 * Math.sin(Math.PI / S.timing.crankTeeth)), pq = [0, 0], pr = [0, 0], gearPh = {}; let li = 0;
  const chains = meta.chains.map(c => { const w = walk(c.path), pitch = w.len / c.n, r = { ...c, w, pitch, i0: li, ph: 0 }; li += c.n / 2; return r; });
  const camOf = i => meta.cams[i]; // sprocket teeth are set to the chain once, at assembly, like the timing marks on a real one
  const toothPhase = (c, cy, cz, teeth, ph0) => { let best = 1e9, a = 0; for (let i = 0; i < c.n; i++) { c.w.at(c.ph + i * c.pitch, pq); c.w.at(c.ph + (i + .5) * c.pitch, pr); const d = Math.abs(Math.hypot(pr[0] - cy, pr[1] - cz) - S.timing.pitch / (2 * Math.tan(Math.PI / teeth))); if (d < best) { best = d; a = Math.atan2(-(pr[1] - cz), pr[0] - cy); } } const st = TAU / teeth; return mod(a - ph0, st); };
  for (const c of chains) if (c.drive === 'crank') { // move the links until one gap lies exactly over a crank sprocket tooth
    let best = 1e9, bs = 0; for (let k = 0; k < 160; k++) { c.ph = k / 160 * c.pitch; const e = toothPhase(c, 0, 0, S.timing.crankTeeth, 0), d = Math.min(e, TAU / S.timing.crankTeeth - e); if (d < best) { best = d; bs = c.ph; } } c.ph = bs; }
  for (const c of chains) for (const m of meta.cams) { const ph = 'phaser_' + m.id.slice(4), sec = c.id.startsWith('secondary'); if (!parts[ph] || c.id.slice(-1) !== m.id.slice(-1)) continue; const teeth = sec ? 34 : S.timing.camTeeth; if (isV8 && !sec && !m.id.includes('_ex_')) continue; if (sec) { if (m.id.includes('_ex_')) { c.driver = m; continue; } } gearPh[ph] = -toothPhase(c, m.c[1], m.c[2], teeth, 0); }
  for (const c of chains) if (c.id.startsWith('secondary') && c.driver) { let best = 1e9, bs = 0; const own = -(gearPh['phaser_' + c.driver.id.slice(4)] || 0); for (let k = 0; k < 160; k++) { c.ph = k / 160 * c.pitch; const e = mod(toothPhase(c, c.driver.c[1], c.driver.c[2], 34, own), TAU / 34), d = Math.min(e, TAU / 34 - e); if (d < best) { best = d; bs = c.ph; } } c.ph = bs; const m = meta.cams.find(q => q.id === 'cam_in_' + c.id.slice(-1)); gearPh['phaser_in_' + c.id.slice(-1)] = -toothPhase(c, m.c[1], m.c[2], 34, 0); }
  const belts = meta.belts.map(b => ({ ...b, w: walk(b.path), n: Math.round(b.len / 46) })); const marks = new THREE.InstancedMesh(new THREE.BoxGeometry(1, .5, 3.4), makeMaterial('beltmark', U, { mobile }), belts.reduce((a, b) => a + b.n, 0)); marks.frustumCulled = false; group.add(marks); E.marks = marks;

  // ---- everything that depends on the crank angle
  const st = {}; let shownTh = null, shownX = null;
  function pose() {
    const th = E.th, a = th * D2R, P = parts, acc = E.acc * D2R; for (const n in P) P[n].k = ease(E.explode * 4.6 - P[n].x[5] * .3);
    let o = offs(P.crank, -1); spin(P.crank.o, -a, o.x, o.y, o.z);
    for (const n of ['flexplate', 'flywheel', 'clutchdisc', 'clutchcover', 'damper', 'damperbolt', 'cranksprocket', 'oilpump_inner']) if (P[n]) { o = offs(P[n], -1); spin(P[n].o, -a, o.x, o.y, o.z); }
    if (P.oilpump_outer) { o = offs(P.oilpump_outer, -1); const e = meta.oilpump.e; spin(P.oilpump_outer.o, -a * meta.oilpump.n / (meta.oilpump.n + 1), o.x, o.y + e, o.z); }
    for (const c of meta.cams) { let p = P[c.id]; o = offs(p, p.bank); spin(p.o, -a / 2, c.c[0] + o.x, c.c[1] + o.y, c.c[2] + o.z); p = P['phaser_' + c.id.slice(4)]; if (p) { o = offs(p, p.bank); spin(p.o, -a / 2 + (gearPh[p.name] || 0), o.x, c.c[1] + o.y, c.c[2] + o.z); } }
    for (let i = 0; i < N; i++) { const c = sim.cyl[i], b = B[c.bank], h = b.h; sim.cylinder(i, th, st); const x = c.x, wy = b.U[1] * st.wrist, wz = b.U[2] * st.wrist; let dy = wy - st.pinY, dz = wz - st.pinZ; const l = Math.hypot(dy, dz); dy /= l; dz /= l;
      for (const n of ['rod', 'rodcap', 'rodbolts', 'rodbearing', 'rodbush']) { const p = P[n]; o = offs(p, c.bank); along(p.a, i, h, dy, dz, x + o.x, st.pinY + o.y, st.pinZ + o.z); }
      for (const n of ['piston', 'rings', 'wristpin']) { const p = P[n]; o = offs(p, c.bank); along(p.a, i, h, b.U[1], b.U[2], x + o.x, wy + o.y, wz + o.z); }
      for (const n of ['sparkplug', 'coil']) { const p = P[n], q = plugAt[i]; o = offs(p, c.bank); along(p.a, i, h, b.U[1], b.U[2], q.x + o.x, q.y + o.y, q.z + o.z); }
      for (const n of ['inj_direct', 'inj_port']) { const p = P[n], q = injAt[n][i]; o = offs(p, c.bank); along(p.a, i, h, q[4], q[5], q[0] + o.x, q[1] + o.y, q[2] + o.z); }
      E.state[i].wrist = st.wrist; E.state[i].in = st.in; E.state[i].ex = st.ex; E.state[i].local = st.local; E.state[i].stroke = st.stroke; }
    for (const kind of ['in', 'ex']) { const q = K[kind], list = P['valve_' + kind].list, base = kind === 'in' ? 0 : list.length;
      for (let j = 0; j < list.length; j++) { const { c, i, sx } = list[j], b = B[c.bank], h = b.h, x = c.x + sx * q.x, L = kind === 'in' ? E.state[i].in : E.state[i].ex, ay = b.V[1] * q.a[0] + b.U[1] * q.a[1], az = b.V[2] * q.a[0] + b.U[2] * q.a[1], oy = b.V[1] * q.c[0] + b.U[1] * q.c[1], oz = b.V[2] * q.c[0] + b.U[2] * q.c[1]; let p = P['valve_' + kind], e = offs(p, c.bank);
        frameAny(p.a, j, ay, az, x + e.x, oy - ay * L + e.y, oz - az * L + e.z); const J = base + j, s1 = q.s0 + q.hs - L; p = P.retainer; e = offs(p, c.bank); frameAny(p.a, J, ay, az, x + e.x, oy + ay * s1 + e.y, oz + az * s1 + e.z); p = P.spring; e = offs(p, c.bank); frameAny(p.a, J, ay, az, x + e.x, oy + ay * q.s0 + e.y, oz + az * q.s0 + e.z, (q.hs - L) / q.hs);
        const w = lut(q.lut, L, q.lift), co = Math.cos(w), si = Math.sin(w), e1a = co * q.e1[0] - si * q.e1[1], e1b = si * q.e1[0] + co * q.e1[1], e2a = co * q.e2[0] - si * q.e2[1], e2b = si * q.e2[0] + co * q.e2[1], f1y = b.V[1] * e1a + b.U[1] * e1b, f1z = b.V[2] * e1a + b.U[2] * e1b, f2y = b.V[1] * e2a + b.U[1] * e2b, f2z = b.V[2] * e2a + b.U[2] * e2b, cx = f1y * f2z - f1z * f2y, py = b.V[1] * q.P[0] + b.U[1] * q.P[1], pz = b.V[2] * q.P[0] + b.U[2] * q.P[1];
        for (const n of ['follower', 'roller']) { p = P[n]; e = offs(p, c.bank); put(p.a, J, 0, f1y, f1z, 0, f2y, f2z, cx, 0, 0, x + e.x, py + e.y, pz + e.z); } p = P.lash; e = offs(p, c.bank); put(p.a, J, 0, b.U[2], -b.U[1], 0, b.U[1], b.U[2], 1, 0, 0, x + e.x, py + e.y, pz + e.z); } }
    // timing chains
    { const la = P.linkA.a, lb = P.linkB.a; o = offs(P.linkA, -1); for (const c of chains) { const move = c.ph + (c.drive === 'crank' ? a : a / 2) / TAU * c.teeth * c.pitch; for (let i = 0; i < c.n; i++) { c.w.at(move + i * c.pitch, pq); c.w.at(move + (i + 1) * c.pitch, pr); let ty = pr[0] - pq[0], tz = pr[1] - pq[1]; const l = Math.hypot(ty, tz) || 1; ty /= l; tz /= l; along(i & 1 ? lb : la, c.i0 + (i >> 1), 1, ty, tz, c.x + o.x, pq[0] + o.y, pq[1] + o.z); } } }
    // accessories follow the crank through the belt. These use the running total, because their ratios are not whole numbers
    let mi = 0; for (const b of belts) { const p = P['belt_' + b.id]; o = offs(p, -1); p.o.matrix.makeTranslation(o.x, o.y, o.z); const s = acc * (b.drive); for (let i = 0; i < b.n; i++) { b.w.at(s + i * b.w.len / b.n, pq); b.w.at(s + i * b.w.len / b.n + 1.5, pr); const ty = (pr[0] - pq[0]) / 1.5, tz = (pr[1] - pq[1]) / 1.5, w = b.x[1] - b.x[0] - 3; put(marks.instanceMatrix.array, mi++, w, 0, 0, 0, tz, -ty, 0, ty, tz, (b.x[0] + b.x[1]) / 2 + o.x, pq[0] + tz * 2 + o.y, pq[1] - ty * 2 + o.z); } } marks.instanceMatrix.needsUpdate = true; { const q = P.belt_main; marks.visible = q.o.visible && q.ghost < .5; }
    for (const n in meta.pulleys) { const q = meta.pulleys[n], p = P['pulley_' + n]; o = offs(p, -1); spin(p.o, -acc * q.ratio * q.turn, o.x, q.c[1] + o.y, q.c[2] + o.z); }
    o = offs(P.alt_rotor, -1); spin(P.alt_rotor.o, -acc * meta.pulleys.alternator.ratio, o.x, meta.spin_alt[0] + o.y, meta.spin_alt[1] + o.z); o = offs(P.wp_impeller, -1); { const q = meta.pulleys.waterpump; spin(P.wp_impeller.o, -acc * q.ratio * q.turn, o.x, meta.spin_wp[0] + o.y, meta.spin_wp[1] + o.z); }
    o = offs(P.startergear, -1); spin(P.startergear.o, E.startK > 0 ? acc * 12 : 0, o.x + (1 - E.startK) * 16 * (isV8 ? 1 : 1), meta.starter[0] + o.y, meta.starter[1] + o.z);
    { const p = P.throttleplate, t = (1 - E.throttle) * 0 + E.throttle * 82 * D2R, c = Math.cos(t), s = Math.sin(t), e = p.o.matrix.elements; o = offs(p, -1); e.fill(0); e[0] = c; e[1] = s; e[4] = -s; e[5] = c; e[10] = 1; e[15] = 1; e[12] = meta.throttle[0] + o.x; e[13] = meta.throttle[1] + o.y; e[14] = meta.throttle[2] + o.z; p.o.matrixWorldNeedsUpdate = true; }
    if (shownX !== E.explode) { for (const n in P) { const p = P[n]; if (p.list || p.m.move || p.m.spin || n.startsWith('belt_')) continue; o = offs(p, p.bank); p.o.matrix.makeTranslation(o.x, o.y, o.z); p.o.matrixWorldNeedsUpdate = true; } shownX = E.explode; }
    for (const n in P) if (P[n].list) P[n].o.instanceMatrix.needsUpdate = true;
  }
  const frameAny = (a, i, zy, zz, x, y, z, s = 1) => { // same axes as the generator picks when only a direction is given
    let xx, xy, xz; if (Math.abs(zy) < .9) { xx = zz; xy = 0; xz = 0; } else { xx = 0; xy = -zz; xz = zy; } const l = Math.hypot(xx, xy, xz) || 1; xx /= l; xy /= l; xz /= l; put(a, i, xx, xy, xz, zy * xz - zz * xy, zz * xx, -zy * xx, 0, zy * s, zz * s, x, y, z); };
  const injAt = {}; for (const n of ['inj_direct', 'inj_port']) { const L = meta[n]; injAt[n] = sim.cyl.map(c => { let i = 0; for (const b of B) for (const x of b.xs) { if (b === B[c.bank] && Math.abs(x - c.x) < .6) return L[i]; i++; } }); }
  E.state = sim.cyl.map(() => ({ wrist: 0, in: 0, ex: 0, local: 0, stroke: 0 }));

  // ---- the charge in each cylinder. Colours are the teaching colours: blue in, yellow squeezed, orange burning, red out
  const cIn = [.16, .52, 1], cCo = [1, .80, .16], cBu = [1, .42, .08], cEx = [.92, .13, .08], win = (l, a, b, s = 12) => ease((l - a) / s) * (1 - ease((l - b) / s)), F = E.fluidOn = { gas: true, spray: true }, EV = sim.events.real;
  function charge(dt) { const show = E.explode < .02 && F.gas; for (const g of gas) g.visible = show; spark.visible = show; sprays[0].o.visible = sprays[1].o.visible = show && F.spray; gasM.uniforms.uTime.value += dt; { const g = (parts.block || parts.block_R).ghost; gasM.uniforms.uAll.value = 1 + g * 2.2; } sprayM.uniforms.uT.value += dt; if (!show) return;
    for (let i = 0; i < N; i++) { const q = E.state[i], c = sim.cyl[i], b = B[c.bank], l = q.local, s = signed(l), top = q.wrist + meta.pistonTop, H = Math.max(.6, meta.deck - top), vr = sim.volume(i, E.th) / sim.volume(i, c.fire), dens = Math.min(1, 1 / vr * 1.15);
      // how far the flame has spread, how hot it still is
      const run = E.lit?.[i] ?? 1, burn = run * Math.max(0, Math.min(1, (s - EV.spark) / 50)), on = s > EV.spark && s < EV.eo ? 1 : 0, fr = on ? ease(burn) * 74 : 0, heat = on ? Math.max(.22, Math.min(1, burn * 2.2) * (1.12 - .72 * Math.max(0, s) / EV.eo)) : 0;
      let col, al; if (l < EV.eo) { const k = Math.min(1, Math.max(0, burn)); col = mixC(cCo, cBu, k); al = .30 + .42 * dens; if (!run) { col = cIn; al = .16; } } else if (l < EV.io) { col = mixC(cBu, cEx, ease((l - EV.eo) / 40)); al = .40 - .16 * ease((l - EV.eo) / 200); if (!run) { col = cIn; al = .14; } } else if (l < EV.ic) { col = mixC(run ? cEx : cIn, cIn, ease((l - EV.io) / 44)); al = .24 + .06 * ease((l - 420) / 80); } else { col = mixC(cIn, cCo, ease((l - EV.ic) / 60)); al = .26 + .34 * Math.min(1, dens * 1.1); }
      along(gas[0].instanceMatrix.array, i, b.h, b.U[1], b.U[2], c.x, b.U[1] * (top + .1), b.U[2] * (top + .1), H - .1); along(gas[1].instanceMatrix.array, i, b.h, b.U[1], b.U[2], c.x, b.U[1] * meta.deck, b.U[2] * meta.deck); const p = plugAt[i];
      for (const g of gas) { const A = g.geometry.attributes; A.iCol.setXYZW(i, col[0], col[1], col[2], al * (E.gasSolo == null || E.gasSolo === i ? 1 : .16)); A.iPlug.setXYZ(i, p.x, p.y, p.z); A.iFl.setXYZ(i, fr, heat, on * run * (1 - burn)); }
      const z = run && s > EV.spark - 1 && s < EV.spark + 9 ? 1 : 0; put(spark.instanceMatrix.array, i, z, 0, 0, 0, z, 0, 0, 0, z, p.x, p.y, p.z);
      // when each injector sprays is a teaching approximation: the real strategy is not published
      const kd = run * win(l, 392, 470, 8), kp = run * win(l, 300, 352, 8), J = [kd, kp]; for (let j = 0; j < 2; j++) { const d = injAt[j ? 'inj_port' : 'inj_direct'][i], L = sprays[j].L, a = sprays[j].o.instanceMatrix.array; frameAny(a, i, -d[4], -d[5], d[0], d[1], d[2], 1); for (let k = 0; k < 11; k++) if (k % 4 !== 3) a[i * 16 + k] *= L * (.35 + .65 * J[j]); sprays[j].o.geometry.attributes.iK.setX(i, J[j]); } }
    for (const g of gas) { g.instanceMatrix.needsUpdate = true; for (const n of ['iCol', 'iPlug', 'iFl']) g.geometry.attributes[n].needsUpdate = true; } spark.instanceMatrix.needsUpdate = true; for (const s of sprays) { s.o.instanceMatrix.needsUpdate = true; s.o.geometry.attributes.iK.needsUpdate = true; } }
  const mc = [0, 0, 0], mixC = (a, b, k) => { mc[0] = a[0] + (b[0] - a[0]) * k; mc[1] = a[1] + (b[1] - a[1]) * k; mc[2] = a[2] + (b[2] - a[2]) * k; return mc; };

  // ---- looks: solid, see-through or hidden, eased so nothing pops
  E.set = (name, { ghost, hide, cut, vis } = {}) => { const p = parts[name]; if (!p) return; if (ghost != null) p.gT = ghost; if (hide != null) { p.hide = hide; p.o.visible = !hide && (!FLUID.test(name) || p.fluid); } if (vis != null) { p.fluid = vis; p.o.visible = vis && !p.hide; } if (cut != null) p.mat.userData.u.uCut.value = cut ? 1 : 0; };
  E.each = f => { for (const n in parts) f(parts[n]); };
  E.hi = (name, col, k = 1, sel = -1) => { const u = parts[name]?.mat.userData.u; if (!u) return; if (!k) u.uHi.value.setRGB(0, 0, 0); else u.uHi.value.set(col).multiplyScalar(k); u.uSel.value = sel; };
  E.step = dt => { for (const n in parts) { const p = parts[n]; if (p.ghost !== p.gT) { const d = p.gT - p.ghost, m = dt * 2.6; p.ghost = Math.abs(d) <= m ? p.gT : p.ghost + Math.sign(d) * m; const g = p.ghost > .001; p.mat.userData.u.uGhost.value = p.ghost; p.mat.alphaToCoverage = !g; p.mat.transparent = g || FRONT.test(n); p.mat.depthWrite = p.ghost < .5; p.o.renderOrder = g ? 20 : FRONT.test(n) ? 10 : -500; } }
    if (E.dirty || shownTh !== E.th || shownX !== E.explode) { pose(); shownTh = E.th; E.dirty = false; } charge(dt); };
  // where a copy of a part is right now, in engine space
  const mm = new THREE.Matrix4(); E.at = (name, i = -1, out = V3()) => { const p = parts[name]; if (!p) return out; p.o.geometry.boundingSphere || p.o.geometry.computeBoundingSphere(); out.copy(p.o.geometry.boundingSphere.center); if (p.list) { p.o.getMatrixAt(Math.max(0, i), mm); return out.applyMatrix4(mm); } return out.applyMatrix4(p.o.matrix); };
  E.radius = name => parts[name].o.geometry.boundingSphere.radius; E.plugAt = plugAt; E.chains = chains; E.belts = belts; E.gas = gas; E.gasM = gasM; E.injAt = injAt; E.sprays = sprays;
  E.cutMovers = v => { E.cutMoving = v; for (const n in parts) parts[n].mat.userData.u.uCut.value = !v && parts[n].mover ? 0 : 1; };
  // inside faces are only worth drawing on parts a plane goes through
  E.faces = () => { const on = U.uNP.value > .5; for (const n in parts) { const m = parts[n].mat, s = on && m.userData.u.uCut.value > .5 ? THREE.DoubleSide : THREE.FrontSide; if (m.side !== s) { m.side = s; m.needsUpdate = true; } } const m = marks.material, s = on ? THREE.DoubleSide : THREE.FrontSide; if (m.side !== s) { m.side = s; m.needsUpdate = true; } };
  E.camera = cam => { group.updateWorldMatrix(true, false); U.uW2E.value.copy(group.matrixWorld).invert(); U.uCamE.value.copy(cam.position).applyMatrix4(U.uW2E.value); U.uE2W.value.setFromMatrix4(group.matrixWorld); };
  // near parts first, so the graphics card can skip what they cover. Everything shares one origin, which defeats the usual sorting
  const order = Object.values(parts); let ordered = 0; E.order = () => { if (ordered++ % 20) return; const c = U.uCamE.value; for (const p of order) p.d = Math.hypot(p.C.x - c.x, p.C.y - c.y, p.C.z - c.z) - Math.min(p.m.r, 260) * .8; order.sort((a, b) => a.d - b.d); order.forEach((p, i) => { if (p.ghost < .001 && !FRONT.test(p.name)) p.o.renderOrder = i - 1000; }); };
  E.dispose = () => { group.removeFromParent(); for (const n in parts) { parts[n].mat.dispose(); parts[n].o.geometry.dispose(); parts[n].o.dispose?.(); } for (const g of gas) { g.geometry.dispose(); g.dispose(); } gasM.dispose(); sprayM.dispose(); marks.dispose(); marks.material.dispose(); };
  pose(); return E;
}
