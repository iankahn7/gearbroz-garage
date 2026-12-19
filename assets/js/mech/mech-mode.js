// MECH MODE: TransformationController for the GEAR BROZ garage.
// Loaded on demand. Plays a deterministic timeline forward (car -> mech) or backward (mech -> car),
// so the car always returns to exactly where it started.
import * as THREE from 'three';
import { VehicleRig } from './vehicle-rig.js';
import { classifyMustang, MUSTANG_CUTS } from './abyss-parts.js';
import { AbyssRig, abyssMaterials } from './abyss-rig.js';
import * as ABYSS from './abyss-choreo.js';
import { classifyBRZ, BRZ_CUTS } from './ronin-parts.js';
import { RoninRig, roninMaterials } from './ronin-rig.js';
import * as RONIN from './ronin-choreo.js';
import { MechAudio } from './mech-audio.js';
import { MechFX } from './mech-fx.js';
import { DualBlades } from './ronin-blades.js';
import { BLADE_COLORS } from './ronin-blade-choreo.js';

const EASE = {
  linear: t => t,
  smooth: t => t * t * t * (t * (t * 6 - 15) + 10),
  heavy: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  snap: t => 1 - Math.pow(1 - t, 4),
  lock: t => { const s = 1.5, u = t - 1; return 1 + (s + 1) * u * u * u + s * u * u; },
  settle: t => 1 - Math.exp(-5.5 * t) * Math.cos(9 * t) * (1 - t) - 0 * t
};
const clamp01 = x => Math.max(0, Math.min(1, x));
const seg = (segs, t) => { let w = segs[0][2]; for (const [t0, t1, w0, w1, e] of segs) { if (t <= t0) break; const u = t1 > t0 ? clamp01((t - t0) / (t1 - t0)) : 1; w = w0 + (w1 - w0) * EASE[e || 'smooth'](u); if (u < 1) break; } return w; };
const win = (t, a, b, e = 'smooth') => EASE[e](clamp01((t - a) / (b - a)));

const ROSTER = {
  mustang: { name: 'ABYSS', owner: "Ian's 2022 Mustang GT", classify: classifyMustang, cuts: MUSTANG_CUTS, Rig: AbyssRig, mats: abyssMaterials, C: ABYSS,
    style: 'Heavyweight · American muscle', core: 'V8 energy core', defaults: { core: 'Arc blue', eye: 'Ice white', frame: 'Black titanium' },
    paints: { 'Grabber blue': 0x0b63e8, 'Abyss navy': 0x0a1f4a, 'Race red': 0xb3080f, 'Shadow black': 0x0b0c0e, 'Oxford white': 0xe8eaec, 'Cyber orange': 0xe65a12 } },
  brz: { name: 'RONIN', owner: "Andre's 2023 Subaru BRZ", classify: classifyBRZ, cuts: BRZ_CUTS, Rig: RoninRig, mats: roninMaterials, C: RONIN,
    style: 'Lightweight · Japanese performance', core: 'Boxer core', defaults: { core: 'Ember', eye: 'Crimson', frame: 'Carbon' },
    paints: { 'Crystal white': 0xe9ebee, 'Ignition red': 0xb0121c, 'WR blue': 0x1d3fa8, 'Magnetite grey': 0x3c3f44, 'Crystal black': 0x0b0c0e, 'Neo yellow': 0xe2c41a } }
};
const COLORS = { core: { 'Arc blue': [.45, .75, 1], 'Ember': [1, .45, .12], 'Crimson': [1, .12, .16], 'Toxic': [.4, 1, .25], 'Violet': [.62, .35, 1] },
  eye: { 'Ice white': [.55, .82, 1], 'Ember': [1, .55, .2], 'Crimson': [1, .15, .15], 'Toxic': [.45, 1, .3] },
  frame: { 'Black titanium': [0x15171b, .85, .36], 'Carbon': [0xffffff, .25, .32], 'Gunmetal': [0x3a3f47, .9, .28], 'Chrome': [0xcfd4da, 1, .1], 'Matte black': [0x0c0c0d, .2, .75] } };

// one controller per car; sound and effects are shared
const CTRL = {}; let FX = null, AUDIO = null, hooked = false;
export async function prepare(G, id = 'mustang') {
  if (!FX) { FX = new MechFX(G); AUDIO = new MechAudio(); if (!AUDIO.ok) AUDIO = null; }
  if (!hooked) { hooked = true; G.onFrame((now, dt) => { const d = Math.min(dt, 50) / 1000; FX.step(d); for (const c of Object.values(CTRL)) c.frame(d); FX.applyShake(G.camera); }); }
  if (!CTRL[id]) { CTRL[id] = new Controller(G, id); await CTRL[id].warm(); }
  return CTRL[id];
}
export async function toggle(G, id, btn) {
  const c = await prepare(G, id); c.btn = btn; c.speed = 1; await c.audio?.resume();
  if (c.blades?.state === 'draw' || c.blades?.state === 'sheath') return; // let the cinematic finish
  if (c.state === 'robot' && c.blades?.active) await c.blades.sheath(1.6);
  if (c.state === 'car') return c.play(1); if (c.state === 'robot') return c.play(-1);
}

// send a robot back to its car from any state (used when another car is picked mid-transform); resolves once it is a car again
export function revert(G, id, speed = 2.2) {
  const c = CTRL[id]; if (!c || c.state === 'car') return Promise.resolve();
  c.speed = speed;
  if (c.state === 'robot') { if (c.blades?.active) { if (c.blades.state === 'out') return c.blades.sheath(2.4).then(() => c.play(-1)); c.blades.abort(); } return c.play(-1); }
  if (c.state === 'reverse') { const prev = c.done; return new Promise(r => (c.done = () => { prev?.(); r(); })); }
  // mid-transform: unblock whoever awaited the forward run, then play back from where it is
  const prev = c.done; c.done = null; prev?.();
  c.dir = -1; c.state = 'reverse'; c.runId = (c.runId || 0) + 1;
  c.cues = [...c.def.C.CUES_REV, ...c.partCues(-1)].sort((a, b) => b.t - a.t);
  c.setButton(); return new Promise(r => (c.done = r));
}

class Controller {
  constructor(G, id) {
    this.G = G; this.id = id; this.def = ROSTER[id]; this.car = G.CARS[id]; this.state = 'car'; this.t = 0; this.speed = 1; this.dir = 0;
    // the car's own paint material, shared with the robot armour so paint changes carry across both modes
    let best = null, n = 0; this.car.traverse(o => { if (o.isMesh && o.material?.isMeshPhysicalMaterial && o.material.clearcoat > 0 && !o.material.transparent) { const c = o.geometry.attributes.position.count; if (c > n) { n = c; best = o.material; } } });
    this.paint = best;
    this.vrig = new VehicleRig(this.car, this.def.classify, this.def.cuts);
    this.mats = this.def.mats(this.paint);
    this.rig = new this.def.Rig(this.car, this.mats); this.rig.group.visible = false;
    this.attach = {}; for (const [pid, d] of Object.entries(this.def.C.DOCKS)) if (this.vrig.part(pid) && d.p)
      this.attach[pid] = new THREE.Matrix4().compose(new THREE.Vector3(...d.p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...d.r)), new THREE.Vector3(1, 1, 1));
    this.headlights = []; for (const pid of ['fasciaL', 'fasciaR']) this.vrig.part(pid)?.traverse(o => { const m = o.material; if (o.isMesh && m?.emissive && m.emissive.getHex() && !this.headlights.some(h => h.m === m)) this.headlights.push({ m, base: m.emissiveIntensity }); });
    this.fx = FX; this.audio = AUDIO; this.paints = this.def.paints;
    this.custom = this.load(); this.applyCustom();
    this.coreBase = this.mats.core.color.clone(); this.eyeBase = this.mats.eye.color.clone();
    if (id === 'brz') this.blades = new DualBlades(this);
    this.sides = new Map(); this.cueI = 0; this.frameN = 0; this.idleT = 0;
    this._m = new THREE.Matrix4(); this._inv = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._v = new THREE.Vector3();
    this.evaluate(0);
  }

  // compile every mech shader before the first transformation, so it never stutters mid-sequence
  async warm() {
    const G = this.G, vis = [this.vrig.group.visible, this.rig.group.visible]; this.vrig.group.visible = this.rig.group.visible = true; this.setDouble(true);
    try { await (G.renderer.compileAsync ? G.renderer.compileAsync(G.scene, G.camera) : G.renderer.compile(G.scene, G.camera)); } catch (e) {}
    this.setDouble(false); [this.vrig.group.visible, this.rig.group.visible] = vis;
  }
  /* ---------- playback ---------- */
  play(dir) {
    const G = this.G, D = this.def.C.DURATION;
    this.stopShowcase?.();
    this.dir = dir; this.state = dir > 0 ? 'forward' : 'reverse'; G.setMech(true);
    this.camFrom = { p: G.camera.position.clone(), t: G.controls.target.clone(), fov: G.camera.fov };
    if (dir > 0) { this.home = { fov: G.camera.fov, spin: G.controls.autoRotate }; const h = G.cams().single; this.homeCam = { p: new THREE.Vector3(...h[0]), t: new THREE.Vector3(...h[1]) }; }
    G.controls.enabled = false; G.controls.autoRotate = false;
    this.runId = (this.runId || 0) + 1; this.cues = [...(dir > 0 ? this.def.C.CUES : this.def.C.CUES_REV), ...this.partCues(dir)].sort((a, b) => dir > 0 ? a.t - b.t : b.t - a.t);
    if (dir > 0) { this.t = 0; this.setDouble(true); this.vrig.setActive(true); this.rig.group.visible = false; this.closePanel(); }
    else { this.t = D; this.closePanel(); }
    this.audio?.ui(); this.setButton(); this.blades?.ui();
    return new Promise(r => (this.done = r));
  }
  frame(dt) {
    if (this.state === 'forward' || this.state === 'reverse') {
      const D = this.def.C.DURATION, prev = this.t; this.t = Math.max(0, Math.min(D, this.t + dt * this.dir * this.speed));
      this.runCues(prev, this.t); this.evaluate(this.t); this.camera(this.t);
      if ((this.frameN++ & 1) === 0) this.G.shadows();
      if (this.dir > 0 && this.t >= D) this.finishForward(); else if (this.dir < 0 && this.t <= 0) this.finishReverse();
    } else if (this.state === 'robot') { this.idle(dt); if (this.showcase) this.orbitShowcase(dt); if ((this.frameN++ % 6) === 0) this.G.shadows(); }
  }
  finishForward() {
    const G = this.G; this.state = 'robot'; this.idleT = 0;
    G.controls.target.set(0, 2.3, 0); G.controls.minDistance = 4; G.controls.maxDistance = 16; G.controls.enabled = true; G.controls.update();
    this.setButton(); this.openPanel(); this.blades?.ui(); this.done?.();
    // RONIN goes straight into the dual-blade draw; ABYSS gets one slow 360 to show it off (any drag or zoom hands the camera straight back)
    if (this.blades && !this.capture) { this.blades.play(); return; }
    if (!this.capture) { const p = G.camera.position; this.showcase = { T: 0, dur: 7, a0: Math.atan2(p.z, p.x), r: Math.hypot(p.x, p.z), h: p.y };
      const stop = () => { this.showcase = null; G.controls.removeEventListener('start', stop); }; G.controls.addEventListener('start', stop); this.stopShowcase = stop; }
  }
  orbitShowcase(dt) {
    const s = this.showcase, G = this.G; s.T += dt; const u = Math.min(1, s.T / s.dur), e = EASE.smooth(u), a = s.a0 + e * Math.PI * 2;
    G.camera.position.set(Math.cos(a) * s.r, s.h + .7 * Math.sin(Math.PI * u), Math.sin(a) * s.r); G.camera.lookAt(G.controls.target);
    if (u >= 1) this.stopShowcase();
  }
  finishReverse() {
    const G = this.G; this.state = 'car'; this.evaluate(0);
    this.vrig.setActive(false); this.rig.group.visible = false; this.setDouble(false); this.fx.mood(1); this.fx.gapGlow(0);
    for (const h of this.headlights) h.m.emissiveIntensity = h.base;
    G.camera.fov = this.home.fov; G.camera.updateProjectionMatrix(); G.controls.target.copy(this.homeCam.t); G.controls.minDistance = 0; G.controls.maxDistance = Infinity;
    G.controls.enabled = true; G.controls.autoRotate = this.home.spin; G.setMech(false); G.shadows();
    this.setButton(); this.done?.();
  }
  // every flying panel gets a whoosh when it launches and a panned clang + ratchet when it locks
  partCues(dir) {
    const out = [];
    for (const [pid, d] of Object.entries(this.def.C.DOCKS)) { if (!d.travel || !this.vrig.part(pid)) continue;
      const big = /cabin|trunk|door|hood/.test(pid) ? 1.3 : /wheel/.test(pid) ? 1.1 : .9, len = d.travel[1] - d.travel[0];
      if (dir > 0) out.push({ t: d.travel[0] + .05, part: pid, a: 'whooshPart', o: [Math.min(1.1, len * .8), big] }, { t: d.travel[1] - .02, part: pid, a: 'dockPart', o: [big] });
      else out.push({ t: d.travel[1] - .05, part: pid, a: 'whooshPart', o: [Math.min(1.1, len * .8), big] }, { t: d.travel[0] + .1, part: pid, a: 'dockPart', o: [big * .8] }); }
    return out;
  }
  pan(pid) { const p = this.vrig.part(pid); if (!p) return 0; const v = p.getWorldPosition(new THREE.Vector3()).project(this.G.camera); return Math.max(-.9, Math.min(.9, v.x)); }
  runCues(a, b) {
    const lo = Math.min(a, b), hi = Math.max(a, b), A = this.audio;
    for (const c of this.cues) {
      const hit = this.dir > 0 ? c.t >= lo && c.t < hi : c.t <= hi && c.t > lo;
      if (!hit || c._run === this.runId) continue; c._run = this.runId;
      if (c.a === 'whooshPart') { A?.whoosh(0, c.o[0], { gain: .2 * c.o[1], pan: this.pan(c.part) }); continue; }
      if (c.a === 'dockPart') { A?.dock(0, this.pan(c.part), c.o[0]); if (this.dir > 0 && c.o[0] >= 1.1) { const p = this.vrig.part(c.part); if (p) this.fx.burst(p.getWorldPosition(new THREE.Vector3()), 14, 2.4); } continue; }
      if (c.a && A) { const o = c.o; if (Array.isArray(o)) A[c.a](0, ...o); else if (o) A[c.a](0, o.dur, o); else A[c.a](0); }
      if (c.fx) this.cueFX(c);
    }
  }
  cueFX(c) {
    const F = this.fx;
    if (c.fx === 'sparks') { const p = this.vrig.part(c.at); if (p) { const v = p.getWorldPosition(new THREE.Vector3()); F.burst(v, 30, 3.4); } }
    if (c.fx === 'stomp') { const ps = ['footL', 'footR'].map(n => this.rig.bones[n].getWorldPosition(new THREE.Vector3())); ps.forEach(p => F.dustRing(p, 70, 2.2)); F.shake(1.0); }
    if (c.fx === 'touch') { ['footL', 'footR'].forEach(n => F.dustRing(this.rig.bones[n].getWorldPosition(new THREE.Vector3()), 20, 1)); F.shake(.35); }
  }

  /* ---------- the transformation as a pure function of time ---------- */
  evaluate(t) {
    const C = this.def.C, rig = this.rig, D = C.DURATION;
    // skeleton
    const w = {}; for (const [b, s] of Object.entries(C.BONES)) w[b] = seg(s, t);
    rig.pose(w); rig.curl('L', seg(C.CURL.L, t)); rig.curl('R', seg(C.CURL.R, t));
    rig.root.position.y += this.stomp(t);
    if (C.SPIN) rig.root.quaternion.premultiply(this._q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), C.SPIN.turns * Math.PI * 2 * win(t, C.SPIN.t0, C.SPIN.t1, 'heavy')));
    rig.group.visible = t > .85; rig.update();
    const f = rig.footFloor(); if (f < 0) { rig.root.position.y -= f; rig.update(); }
    // car parts
    this._inv.copy(this.car.matrixWorld).invert();
    for (const [pid, d] of Object.entries(C.DOCKS)) this.placePart(pid, d, t);
    // suspension dip as the car arms itself
    this.vrig.group.position.y = -.035 * Math.sin(Math.PI * win(t, .2, 1.0)) ;
    // lights and energy
    const glow = win(t, .15, .5) * (1 - win(t, 1.4, 2.2)); for (const h of this.headlights) h.m.emissiveIntensity = h.base + glow * 9 + win(t, 5.8, 6.4) * 1.1;
    this.fx.mood(1 - win(t, .2, 1.2) + .45 * win(t, 7.0, D));
    this.fx.gapGlow(win(t, .9, 1.6) * (1 - win(t, 3.6, 4.6)), this._v.set(.9, .6, 0).applyMatrix4(this.car.matrixWorld).clone(), this._v.set(-1.0, .6, 0).applyMatrix4(this.car.matrixWorld).clone());
    this.mats.core.color.copy(this.coreBase).multiplyScalar(win(t, 2.2, 4.9) + .25 * Math.sin(t * 9) * win(t, 4.9, 6.0) * (1 - win(t, 6.0, 6.6)));
    this.mats.eye.color.copy(this.eyeBase).multiplyScalar(win(t, 6.0, 6.35, 'snap'));
  }
  stomp(t) { const S = this.def.C.STOMP; if (t <= S.t0 || t >= S.settle) return 0;
    if (t < S.peak) return S.up * EASE.smooth((t - S.t0) / (S.peak - S.t0));
    if (t < S.hit) { const u = (t - S.peak) / (S.hit - S.peak); return S.up * (1 - u * u); }
    const u = (t - S.hit) / (S.settle - S.hit); return -.08 * Math.sin(Math.PI * Math.min(1, u * 2.2)) * Math.exp(-2.5 * u); }
  placePart(pid, d, t) {
    const part = this.vrig.part(pid); if (!part) return; const rest = part.userData.rest;
    if (d.stow != null) { part.visible = t < d.stow; part.position.copy(rest.position); if (d.sink) part.position.y -= d.sink[2] * win(t, d.sink[0], d.sink[1], 'heavy'); part.quaternion.identity(); return; }
    // 1. release: pop and hinge in car space
    const pos = this._v.copy(rest.position); if (d.pop) pos.add(new THREE.Vector3(...d.pop).multiplyScalar(win(t, d.popT[0], d.popT[1], 'lock')));
    const q = new THREE.Quaternion();
    if (d.hinge) { const h = d.hinge, a = THREE.MathUtils.degToRad(h.deg) * win(t, h.t[0], h.t[1], 'heavy'); const qh = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(...h.axis).normalize(), a), hp = new THREE.Vector3(...h.p); pos.sub(hp).applyQuaternion(qh).add(hp); q.premultiply(qh); }
    if (d.spin) q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), d.spin.turns * Math.PI * 2 * win(t, d.spin.t[0], d.spin.t[1], 'heavy')));
    const u = win(t, d.travel[0], d.travel[1], 'heavy');
    if (u <= 0) { part.position.copy(pos); part.quaternion.copy(q); return; }
    // 2. dock: ride the bone it locks onto
    const bone = this.rig.bones[d.bone], m = this._m.multiplyMatrices(this._inv, bone.matrixWorld);
    if (d.close) { const c = 1 - win(t, d.close.t[0], d.close.t[1], 'lock'); m.multiply(new THREE.Matrix4().makeTranslation(d.close.off[0] * c, d.close.off[1] * c, d.close.off[2] * c)); }
    m.multiply(this.attach[pid]);
    const dp = new THREE.Vector3(), dq = new THREE.Quaternion(), ds = new THREE.Vector3(); m.decompose(dp, dq, ds);
    if (u >= 1) { part.position.copy(dp); part.quaternion.copy(dq); return; }
    const mid = pos.clone().lerp(dp, .5); mid.y += d.lift || .4;
    const a = (1 - u) * (1 - u), b = 2 * u * (1 - u), c = u * u;
    part.position.set(pos.x * a + mid.x * b + dp.x * c, pos.y * a + mid.y * b + dp.y * c, pos.z * a + mid.z * b + dp.z * c);
    part.quaternion.slerpQuaternions(q, dq, EASE.smooth(u));
  }
  setDouble(on) { // separated panels show their inner faces; bright trim is calmed so it doesn't bloom on the mech
    if (on) { this.env = new Map(); this.vrig.group.traverse(o => { const m = o.material; if (o.isMesh && m && (m.name === 'Silver' || m.name === 'Chrome') && !this.env.has(m)) { this.env.set(m, m.envMapIntensity); m.envMapIntensity = .45; } }); }
    else if (this.env) { for (const [m, v] of this.env) m.envMapIntensity = v; this.env = null; }
    if (on) { this.sides.clear(); this.vrig.group.traverse(o => { if (o.isMesh && !this.sides.has(o.material)) { this.sides.set(o.material, o.material.side); o.material.side = THREE.DoubleSide; o.material.needsUpdate = true; } }); }
    else { for (const [m, s] of this.sides) { m.side = s; m.needsUpdate = true; } this.sides.clear(); }
  }

  /* ---------- camera direction ---------- */
  camera(t) {
    const G = this.G, keys = (this.dir > 0 ? this.def.C.CAM_FWD : this.def.C.CAM_REV).map(k => {
      const [kt, p, tg, f] = k;
      return { t: kt, p: p === null ? this.camFrom.p : p === 'home' ? this.homeCam.p : new THREE.Vector3(...p), tg: tg === null ? this.camFrom.t : tg === 'home' ? this.homeCam.t : new THREE.Vector3(...tg), f: f === null ? this.camFrom.fov : f === 'home' ? this.home.fov : f };
    });
    const asc = this.dir > 0, n = keys.length; let i = 0;
    while (i < n - 2 && (asc ? t > keys[i + 1].t : t < keys[i + 1].t)) i++;
    const k1 = keys[i], k2 = keys[i + 1], k0 = keys[Math.max(0, i - 1)], k3 = keys[Math.min(n - 1, i + 2)];
    const u = EASE.smooth(clamp01((t - k1.t) / (k2.t - k1.t)));
    const cr = (a, b, c, d) => new THREE.Vector3(
      .5 * (2 * b.x + (-a.x + c.x) * u + (2 * a.x - 5 * b.x + 4 * c.x - d.x) * u * u + (-a.x + 3 * b.x - 3 * c.x + d.x) * u * u * u),
      .5 * (2 * b.y + (-a.y + c.y) * u + (2 * a.y - 5 * b.y + 4 * c.y - d.y) * u * u + (-a.y + 3 * b.y - 3 * c.y + d.y) * u * u * u),
      .5 * (2 * b.z + (-a.z + c.z) * u + (2 * a.z - 5 * b.z + 4 * c.z - d.z) * u * u + (-a.z + 3 * b.z - 3 * c.z + d.z) * u * u * u));
    const p = cr(k0.p, k1.p, k2.p, k3.p); p.y = Math.max(.25, p.y);
    G.camera.position.copy(p); G.controls.target.copy(cr(k0.tg, k1.tg, k2.tg, k3.tg));
    G.camera.fov = k1.f + (k2.f - k1.f) * u; G.camera.updateProjectionMatrix(); G.camera.lookAt(G.controls.target);
  }

  /* ---------- alive when idle ---------- */
  idle(dt) {
    const C = this.def.C, rig = this.rig, T = this.idleT += dt;
    if (this.blades?.active) { this.blades.update(dt); this._inv.copy(this.car.matrixWorld).invert(); for (const [pid, d] of Object.entries(C.DOCKS)) this.placePart(pid, d, C.DURATION); return; }
    const w = {}; for (const b of Object.keys(C.BONES)) w[b] = 2; rig.pose(w);
    const br = Math.sin(T * 1.6);
    rig.root.position.y += .012 * br; rig.root.position.z += .03 * Math.sin(T * .45); rig.root.rotation.x += .012 * Math.sin(T * .45);
    rig.bones.chest.rotation.z += .012 * br; rig.bones.upperArmL.rotation.x += .02 * Math.sin(T * .7); rig.bones.upperArmR.rotation.x -= .02 * Math.sin(T * .7 + 1);
    rig.bones.shoulderL.position.y += .006 * br; rig.bones.shoulderR.position.y += .006 * br;
    rig.curl('L', .82 + .06 * Math.sin(T * .9)); rig.curl('R', .82 + .06 * Math.sin(T * .8 + 2));
    rig.update(); const f = rig.footFloor(); if (f < 0) { rig.root.position.y -= f; } rig.update();
    // head tracks the camera, with an occasional glance
    const head = rig.bones.head, cam = this.G.camera.position, hp = head.getWorldPosition(new THREE.Vector3());
    const dir = cam.clone().sub(hp); const yaw = Math.atan2(-dir.z, dir.x) + .25 * Math.sin(T * .23) * (Math.sin(T * .11) > .6 ? 1 : 0), pitch = Math.atan2(dir.y, Math.hypot(dir.x, dir.z));
    const parentYaw = new THREE.Euler().setFromQuaternion(rig.bones.neck.getWorldQuaternion(new THREE.Quaternion()), 'YXZ').y;
    this.look = this.look || { y: 0, p: 0 }; this.look.y += (THREE.MathUtils.clamp(yaw - parentYaw, -.9, .9) - this.look.y) * Math.min(1, dt * 2.5); this.look.p += (THREE.MathUtils.clamp(pitch, -.35, .35) - this.look.p) * Math.min(1, dt * 2.5);
    head.rotation.y += this.look.y; head.rotation.z += this.look.p * .6; rig.update();
    this._inv.copy(this.car.matrixWorld).invert(); for (const [pid, d] of Object.entries(C.DOCKS)) this.placePart(pid, d, C.DURATION);
    this.mats.core.color.copy(this.coreBase).multiplyScalar(1 + .18 * Math.sin(T * 2.2)); this.mats.eye.color.copy(this.eyeBase).multiplyScalar(.95 + .05 * Math.sin(T * 7.3));
    if (this.anim) this.anim(dt);
  }

  /* ---------- UI ---------- */
  setButton() { const b = this.btn || document.getElementById('mechBtn'); if (!b) return;
    const robot = this.state === 'robot' || this.state === 'forward'; b.classList.toggle('robot', robot);
    b.querySelector('b').textContent = robot ? 'Return to vehicle' : 'Transform'; b.querySelector('small').textContent = robot ? `GB · ${this.def.name}` : 'GB · Mech mode'; }
  // mech cosmetics persist; armour paint is shared with the car, so it lasts only for this visit
  load() { let c = {}; try { c = JSON.parse(localStorage.getItem('gb_mech_' + this.id)) || {}; } catch (e) {} delete c.paint; return c; }
  save() { try { const { paint, ...keep } = this.custom; localStorage.setItem('gb_mech_' + this.id, JSON.stringify(keep)); } catch (e) {} }
  applyCustom() {
    const c = this.custom, M = this.mats;
    const D = this.def.defaults;
    const core = COLORS.core[c.core] || COLORS.core[D.core]; M.core.color.setRGB(...core).multiplyScalar(1.5); this.coreBase = M.core.color.clone();
    const eye = COLORS.eye[c.eye] || COLORS.eye[D.eye]; M.eye.color.setRGB(...eye).multiplyScalar(7); this.eyeBase = M.eye.color.clone();
    const fname = c.frame || D.frame, fr = COLORS.frame[fname]; M.titan.color.setHex(fr[0]); M.titan.metalness = fr[1]; M.titan.roughness = fr[2];
    if (M.titan.map) { if (!this.carbonMap) this.carbonMap = M.titan.map; M.titan.map = fname === 'Carbon' ? this.carbonMap : null; M.titan.needsUpdate = true; } else if (fname === 'Carbon') M.titan.color.setHex(0x1a1c20);
    if (c.paint && this.paints[c.paint] != null) this.paint.color.setHex(this.paints[c.paint]);
    this.blades?.setColor(c.blade);
  }
  openPanel() {
    if (!document.getElementById('mechCss')) { const st = document.createElement('style'); st.id = 'mechCss'; st.textContent = CSS; document.head.appendChild(st); }
    document.getElementById('spec')?.classList.add('hide');
    let p = document.getElementById('mechPanel'); if (!p) { p = document.createElement('div'); p.id = 'mechPanel'; document.body.appendChild(p); }
    const sw = (group, names, cur, swatch) => `<div class="mg-row"><div class="hud">${group}</div><div class="mg-sw">${names.map(n => `<button data-g="${group}" data-v="${n}" class="${n === cur ? 'on' : ''}" title="${n}" style="--c:${swatch(n)}"></button>`).join('')}</div></div>`;
    const css = a => `rgb(${a.map(v => Math.round(Math.min(1, v) * 255)).join(',')})`;
    const c = this.custom;
    p.innerHTML = `<div class="hud mg-k">Mech garage</div><h2 class="chrome">${this.def.name}</h2><div class="mg-sub">${this.def.owner} · ${this.def.style}</div>
      ${sw('Armor paint', Object.keys(this.paints), c.paint || '', n => '#' + this.paints[n].toString(16).padStart(6, '0'))}
      ${sw('Energy core', Object.keys(COLORS.core), c.core || this.def.defaults.core, n => css(COLORS.core[n]))}
      ${sw('Eyes', Object.keys(COLORS.eye), c.eye || this.def.defaults.eye, n => css(COLORS.eye[n]))}
      ${this.blades ? sw('Blade energy', Object.keys(BLADE_COLORS), c.blade || 'Electric blue', n => css(BLADE_COLORS[n])) : ''}
      ${sw('Skeleton', Object.keys(COLORS.frame), c.frame || this.def.defaults.frame, n => n === 'Carbon' ? 'repeating-linear-gradient(45deg,#26292e 0 4px,#121316 4px 8px)' : '#' + COLORS.frame[n][0].toString(16).padStart(6, '0'))}
      <div class="mg-row"><div class="hud">Moves</div><div class="mg-moves">${['Power-up', 'Ground impact', 'Defensive stance', 'Mechanical roar'].map(m => `<button data-move="${m}">${m}</button>`).join('')}</div></div>
      <div class="mg-row mg-vol"><div class="hud">Sound</div><input type="range" min="0" max="1" step=".05" value="${this.audio ? this.audio.vol : 0}" ${this.audio ? '' : 'disabled'}><button class="mg-mute">${this.audio?.muted ? 'Unmute' : 'Mute'}</button></div>`;
    p.querySelectorAll('.mg-sw button').forEach(b => b.onclick = () => { const key = { 'Armor paint': 'paint', 'Energy core': 'core', 'Eyes': 'eye', 'Skeleton': 'frame', 'Blade energy': 'blade' }[b.dataset.g];
      this.custom[key] = b.dataset.v; this.save(); this.applyCustom(); b.parentElement.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); this.audio?.ui(); });
    p.querySelectorAll('[data-move]').forEach(b => b.onclick = () => this.move(b.dataset.move));
    const r = p.querySelector('input[type=range]'); if (r) r.oninput = () => this.audio?.setVolume(+r.value);
    p.querySelector('.mg-mute').onclick = e => { if (!this.audio) return; this.audio.setMuted(!this.audio.muted); e.target.textContent = this.audio.muted ? 'Unmute' : 'Mute'; };
    if (this.blades) p.querySelectorAll('[data-move]').forEach(b => (b.disabled = this.blades.active));
    requestAnimationFrame(() => p.classList.add('open'));
  }
  closePanel() { const p = document.getElementById('mechPanel'); if (p) p.classList.remove('open'); if (this.dir < 0 || this.state === 'car') setTimeout(() => { if (this.state !== 'robot') document.getElementById('spec')?.classList.remove('hide'); }, 300); }
  move(name) { // short additive performances on top of the idle
    if (this.blades?.active) return;
    const A = this.audio, F = this.fx, rig = this.rig; let t = 0; const dur = { 'Power-up': 2.2, 'Ground impact': 1.8, 'Defensive stance': 2.6, 'Mechanical roar': 2.4 }[name];
    if (name === 'Power-up') { A?.charge(0, 1.4, .14); A?.servo(.2, 1.0, 520); }
    if (name === 'Ground impact') { A?.hydraulic(0, .5, .3); setTimeout(() => { A?.impact(0, .9); ['footL', 'footR'].forEach(n => F.dustRing(rig.bones[n].getWorldPosition(new THREE.Vector3()), 60, 2)); F.shake(.9); }, 650); }
    if (name === 'Defensive stance') { A?.servo(0, .8, 300); A?.lock(.7, .3); }
    if (name === 'Mechanical roar') { A?.engine(0, 1.8, { low: 34, high: 160, gain: .6 }); A?.vent(.3, 1.4, .16); }
    this.anim = dt => { t += dt; const k = Math.sin(Math.PI * clamp01(t / dur)), B = rig.bones;
      if (name === 'Power-up') { this.mats.core.color.copy(this.coreBase).multiplyScalar(1 + 2.5 * k); B.chest.rotation.z -= .1 * k; B.upperArmL.rotation.x -= .25 * k; B.upperArmR.rotation.x += .25 * k; rig.curl('L', .85 + .15 * k); rig.curl('R', .85 + .15 * k); }
      if (name === 'Ground impact') { const u = clamp01(t / .65); const up = t < .65 ? Math.sin(Math.PI * u * .5) * .25 : Math.max(0, .25 * (1 - (t - .65) * 6)); B.root.position.y += up - (t > .65 ? .08 * Math.exp(-(t - .65) * 4) : 0); }
      if (name === 'Defensive stance') { B.forearmL.rotation.z += 1.0 * k; B.forearmR.rotation.z += 1.0 * k; B.upperArmL.rotation.z += .5 * k; B.upperArmR.rotation.z += .5 * k; B.root.position.y -= .15 * k; B.thighL.rotation.z += .2 * k; B.thighR.rotation.z += .2 * k; B.shinL.rotation.z -= .35 * k; B.shinR.rotation.z -= .35 * k; }
      if (name === 'Mechanical roar') { B.head.rotation.z += .35 * k; B.chest.rotation.z += .12 * k; B.upperArmL.rotation.x -= .5 * k; B.upperArmR.rotation.x += .5 * k; rig.curl('L', .3); rig.curl('R', .3); this.mats.eye.color.copy(this.eyeBase).multiplyScalar(1 + 1.5 * k); }
      rig.update(); const f = rig.footFloor(); if (f < 0) { B.root.position.y -= f; rig.update(); }
      this._inv.copy(this.car.matrixWorld).invert(); for (const [pid, d] of Object.entries(this.def.C.DOCKS)) this.placePart(pid, d, this.def.C.DURATION);
      if (t >= dur) this.anim = null; };
  }
  // testing hooks
  seek(t) { this.t = t; this.dir = 1; this.vrig.setActive(true); this.setDouble(true); this.evaluate(t); this.G.shadows(); }
}

const CSS = `
#mechPanel{position:fixed;left:26px;bottom:26px;z-index:5;width:340px;padding:18px 18px 14px;background:linear-gradient(180deg,rgba(14,16,20,.86),rgba(6,7,9,.9));border:1px solid rgba(160,180,220,.16);
  clip-path:polygon(14px 0,100% 0,100% calc(100% - 14px),calc(100% - 14px) 100%,0 100%,0 14px);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);color:#e8eef8;pointer-events:auto;opacity:0;transform:translateY(12px);transition:opacity .4s,transform .4s}
#mechPanel.open{opacity:1;transform:none}
#mechPanel .mg-k{color:#ffb347}#mechPanel h2{font-family:var(--display);font-style:italic;font-weight:800;font-size:2.4rem;line-height:.95;text-transform:uppercase;margin:4px 0 2px}
#mechPanel .mg-sub{color:#8b96ab;font-size:.78rem;margin-bottom:10px}
#mechPanel .mg-row{margin-top:10px}#mechPanel .mg-row .hud{color:#8b96ab;margin-bottom:6px}
#mechPanel .mg-sw{display:flex;gap:7px;flex-wrap:wrap}#mechPanel .mg-sw button{width:26px;height:26px;border:1px solid rgba(255,255,255,.25);background:var(--c);cursor:pointer;clip-path:polygon(5px 0,100% 0,100% calc(100% - 5px),calc(100% - 5px) 100%,0 100%,0 5px)}
#mechPanel .mg-sw button.on{outline:2px solid #ffb347;outline-offset:2px}
#mechPanel .mg-moves{display:grid;grid-template-columns:1fr 1fr;gap:6px}#mechPanel .mg-moves button,#mechPanel .mg-mute{font-family:var(--hud);font-size:.6rem;letter-spacing:.12em;text-transform:uppercase;color:#d8e0ee;background:rgba(255,255,255,.05);border:1px solid rgba(160,180,220,.2);padding:8px 6px;cursor:pointer}
#mechPanel .mg-moves button:hover{border-color:#ffb347;color:#fff}#mechPanel .mg-moves button:disabled{opacity:.35;pointer-events:none}
#mechPanel .mg-vol{display:flex;align-items:center;gap:10px}#mechPanel .mg-vol .hud{margin:0}#mechPanel input[type=range]{flex:1;accent-color:#ffb347}
@media (max-width:820px){#mechPanel{left:10px;right:10px;width:auto;bottom:10px;padding:12px}#mechPanel h2{font-size:1.8rem}#mechPanel .mg-moves{grid-template-columns:1fr 1fr 1fr 1fr}}
`;
