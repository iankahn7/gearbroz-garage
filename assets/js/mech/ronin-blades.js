// RONIN · DUAL BLADE — twin energy katanas for Andre's BRZ robot, and the cinematic that draws, spins and sheathes them.
// The whole performance is a pure function of story time s (see ronin-blade-choreo.js), played through a speed ramp.
// Body: cubic curves layered on the hero pose with quaternion slerps. Arms: two-bone IK solved from where each sword
// must be, so the hands always close on the handles. Legs: IK onto planted ankle targets, so the feet stay put while
// the weight moves. Trails are rebuilt each frame from the choreography itself, so they follow the blades exactly.
import * as THREE from 'three';
import { plate, profile, drum, ring, rod, Kit } from './mech-geo.js';
import { Pool, pointMat, softDot } from './mech-fx.js';
import { DRAW, SHEATH, BLADE_COLORS, POSES } from './ronin-blade-choreo.js';

const PI = Math.PI, clamp01 = x => Math.max(0, Math.min(1, x)), clampR = x => Math.max(-1, Math.min(1, x));
const BLADE_L = 2.15, EMIT_Y = .1, GRIP_C = new THREE.Vector3(0, -.3, 0), HIDE = .44;
const SIDES = { R: -1, L: 1 };

/* ---------- curves ---------- */
// cubic Hermite through the keys with Catmull-Rom tangents scaled for uneven spacing; 'h' keys and the end keys ease to rest
class Track {
  constructor(keys) {
    this.scalar = !Array.isArray(keys[0][1]); this.t = keys.map(k => k[0]); this.v = keys.map(k => this.scalar ? [k[1]] : k[1].slice());
    const N = keys.length, n = this.v[0].length; this.m = [];
    for (let i = 0; i < N; i++) {
      if (keys[i][2] === 'h' || i === 0 || i === N - 1) { this.m.push(new Array(n).fill(0)); continue; }
      const dt = this.t[i + 1] - this.t[i - 1]; this.m.push(this.v[i].map((_, j) => dt > 0 ? (this.v[i + 1][j] - this.v[i - 1][j]) / dt : 0));
    }
    this.out = new Array(n).fill(0);
  }
  at(s) {
    const T = this.t, N = T.length, o = this.out, n = o.length;
    if (s <= T[0] || N === 1) { for (let j = 0; j < n; j++) o[j] = this.v[0][j]; return this.scalar ? o[0] : o; }
    if (s >= T[N - 1]) { for (let j = 0; j < n; j++) o[j] = this.v[N - 1][j]; return this.scalar ? o[0] : o; }
    let i = 0; while (i < N - 2 && s >= T[i + 1]) i++;
    const h = T[i + 1] - T[i], u = (s - T[i]) / h, u2 = u * u, u3 = u2 * u;
    const a = 2 * u3 - 3 * u2 + 1, b = u3 - 2 * u2 + u, c = -2 * u3 + 3 * u2, d = u3 - u2, v0 = this.v[i], v1 = this.v[i + 1], m0 = this.m[i], m1 = this.m[i + 1];
    for (let j = 0; j < n; j++) o[j] = a * v0[j] + b * h * m0[j] + c * v1[j] + d * h * m1[j];
    return this.scalar ? o[0] : o;
  }
}
function compile(seq) {
  const C = { src: seq, end: seq.end, cam: seq.cam, grab: seq.grab, release: seq.release, cues: seq.cues.slice().sort((a, b) => a.t - b.t), tr: {}, R: {}, L: {} };
  for (const [k, keys] of Object.entries(seq.tracks)) C.tr[k] = new Track(keys);
  for (const s of ['R', 'L']) for (const [k, keys] of Object.entries(seq[s])) C[s][k] = new Track(keys);
  C.rate = new Track(seq.rate); if (seq.camera) C.camKeys = seq.camera;
  return C;
}

/* ---------- the energy katana ---------- */
// blade body swept along a gentle katana curve: elliptical sections, rounded point; 'along' runs 0 at the emitter to 1 at the tip
function bladeGeo(L, w0, w1, t0, t1, curve, segs = 56, rad = 14, tip = .2) {
  const pos = [], nrm = [], al = [], idx = [];
  for (let i = 0; i <= segs; i++) {
    const v = i / segs, y = v * L, cx = -curve * v * v; let w = w0 + (w1 - w0) * v, t = t0 + (t1 - t0) * v;
    if (y > L - tip) { const q = (y - (L - tip)) / tip, k = Math.sqrt(Math.max(0, 1 - q * q)); w *= Math.max(.02, k); t *= Math.max(.04, k); }
    for (let j = 0; j < rad; j++) { const a = j / rad * PI * 2, c = Math.cos(a), s = Math.sin(a);
      // the cutting edge (+x) is sharper than the spine
      const ex = c > 0 ? w * .62 * c : w * .38 * c;
      pos.push(cx + ex, y, t * .5 * s); const n = new THREE.Vector3(c / Math.max(w, 1e-3), 0, s / Math.max(t, 1e-3)).normalize(); nrm.push(n.x, n.y, n.z); al.push(v); }
  }
  for (let i = 0; i < segs; i++) for (let j = 0; j < rad; j++) { const a = i * rad + j, b = i * rad + (j + 1) % rad, c = a + rad, d = b + rad; idx.push(a, c, b, b, c, d); }
  // close the emitter end
  const base = pos.length / 3; pos.push(0, 0, 0); nrm.push(0, -1, 0); al.push(0); for (let j = 0; j < rad; j++) idx.push(base, j, (j + 1) % rad);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  g.setAttribute('along', new THREE.Float32BufferAttribute(al, 1)); g.setIndex(idx); g.computeBoundingSphere(); return g;
}
const VERT = `attribute float along; varying float vA; varying vec3 vN; varying vec3 vV;
void main(){ vA = along; vec4 mv = modelViewMatrix * vec4(position, 1.); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`;
function coreMat(U) {
  return new THREE.ShaderMaterial({ uniforms: U, vertexShader: VERT, fragmentShader: `uniform vec3 uColor; uniform float uExt, uTime, uInt, uSeed; varying float vA; varying vec3 vN; varying vec3 vV;
    void main(){ if (vA > uExt + .001) discard; float f = abs(dot(vN, vV));
      float front = smoothstep(uExt - .07, uExt, vA) * (1. - step(.999, uExt));
      float flick = .9 + .06 * sin(uTime * 73. + vA * 31. + uSeed) + .04 * sin(uTime * 151. - vA * 57.);
      vec3 hot = mix(uColor * 2.2, vec3(1.), smoothstep(.15, .85, f));
      gl_FragColor = vec4(hot * uInt * flick * (1. + front * 2.5), 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
}
function glowMat(U, pw, gain) {
  return new THREE.ShaderMaterial({ uniforms: { ...U, uPow: { value: pw }, uGain: { value: gain } }, vertexShader: VERT, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    fragmentShader: `uniform vec3 uColor; uniform float uExt, uTime, uInt, uPow, uGain, uSeed; varying float vA; varying vec3 vN; varying vec3 vV;
    void main(){ if (vA > uExt + .001) discard; float f = abs(dot(vN, vV)); float a = pow(f, uPow) * uGain;
      a *= .86 + .14 * sin(uTime * 41. + vA * 23. + uSeed) * sin(uTime * 17. + uSeed);
      a *= smoothstep(0., .04, vA) * (1. + 1.6 * smoothstep(uExt - .07, uExt, vA) * (1. - step(.999, uExt)));
      gl_FragColor = vec4(uColor * uInt, a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
}

function buildHandle(M) {
  const k = new Kit(), PI2 = PI / 2;
  // emitter: machined collar with a glowing port and twin vent fins
  k.add('chrome', drum(.062, .12, 20), { p: [0, .03, 0] }).add('emit', ring(.05, .014, .02, 20), { p: [0, .092, 0] })
    .add('gun', ring(.07, .016, .03, 20), { p: [0, -.02, 0] });
  for (const z of [1, -1]) k.add('gun', profile([[0, 0], [.05, .02], [.04, .1], [0, .08]], .012, .003), { p: [-.07, -.01, z * .035] });
  // guard: an angular, asymmetric tsuba with a swept prong toward the edge and a red inlay
  const guard = [[-.11, -.075], [.06, -.08], [.15, -.02], [.17, .03], [.1, .075], [-.09, .08], [-.14, .02]];
  k.add('gun', profile(guard, .035, .006), { p: [0, -.045, 0], r: [PI2, 0, 0] })
    .add('accent', profile(guard.map(([x, z]) => [x * .78, z * .7]), .04, .004), { p: [0, -.045, 0], r: [PI2, 0, 0] })
    .add('chrome', profile([[.1, -.02], [.2, -.005], [.21, .01], [.1, .02]], .03, .004), { p: [0, -.045, 0], r: [PI2, 0, 0] });
  // grip: carbon core, wrapped bands, twin chrome spine rails
  k.add('titan', rod(.04, .46, 14), { p: [0, -.31, 0] });
  for (let i = 0; i < 7; i++) k.add(i % 2 ? 'accent' : 'gun', ring(.046, .012, .026, 14), { p: [0, -.11 - i * .062, 0] });
  for (const z of [1, -1]) k.add('chrome', plate(.014, .44, .012, { cut: .004 }), { p: [-.035, -.31, z * .03] });
  // pommel with a small energy cell
  k.add('chrome', drum(.05, .07, 16), { p: [0, -.575, 0] }).add('gun', plate(.07, .05, .07, { cut: .015 }), { p: [0, -.63, 0] }).add('emit', rod(.018, .03, 10), { p: [0, -.665, 0] });
  const g = new THREE.Group(); k.build(M, g); g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.userData.mech = 'katana'; } }); return g;
}

class Katana {
  constructor(M, U, seed) {
    this.group = new THREE.Group(); this.group.matrixAutoUpdate = false; this.group.name = 'katana';
    this.group.add(buildHandle(M));
    this.U = { uColor: U.uColor, uTime: U.uTime, uExt: { value: 0 }, uInt: { value: 1 }, uSeed: { value: seed } };
    this.blade = new THREE.Group(); this.blade.position.y = EMIT_Y; this.group.add(this.blade);
    const curve = .12;
    const core = new THREE.Mesh(bladeGeo(BLADE_L, .05, .03, .024, .016, curve), coreMat(this.U));
    const glow = new THREE.Mesh(bladeGeo(BLADE_L + .02, .13, .085, .09, .06, curve, 48, 16, .22), glowMat(this.U, 2.0, .8));
    const haze = new THREE.Mesh(bladeGeo(BLADE_L + .05, .3, .2, .22, .15, curve, 40, 16, .3), glowMat(this.U, 3.0, .16));
    for (const m of [core, glow, haze]) { m.frustumCulled = false; m.renderOrder = 5; this.blade.add(m); }
    glow.renderOrder = 6; haze.renderOrder = 7; this.meshes = [core, glow, haze];
    // unstable energy: a few short arcs crawling along the edge, re-struck many times a second
    const ag = new THREE.BufferGeometry(); ag.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * 10 * 2 * 3), 3));
    this.arcs = new THREE.LineSegments(ag, new THREE.LineBasicMaterial({ color: U.arcColor, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.arcs.frustumCulled = false; this.arcs.renderOrder = 8; this.blade.add(this.arcs); this.arcT = 0;
    this.tipLocal = new THREE.Vector3(-curve, EMIT_Y + BLADE_L, 0); this.baseLocal = new THREE.Vector3(-.03, EMIT_Y + BLADE_L * .5, 0);
  }
  setExt(e) { this.U.uExt.value = e; this.blade.visible = e > .002; }
  strike(dt) { // regenerate the arcs
    this.arcT -= dt; if (this.arcT > 0) return; this.arcT = .035 + Math.random() * .04;
    const p = this.arcs.geometry.attributes.position, a = p.array, ext = this.U.uExt.value; let n = 0;
    for (let k = 0; k < 3; k++) { if (Math.random() < .35 || ext < .2) { for (let i = 0; i < 10; i++) for (let j = 0; j < 6; j++) a[n++] = 0; continue; }
      const v0 = Math.random() * (ext - .3) + .05, len = .18 + Math.random() * .3, side = Math.random() < .6 ? 1 : -1; let px = 0, py = 0, pz = 0;
      for (let i = 0; i <= 10; i++) { const v = v0 + len * i / 10, y = v * BLADE_L, cx = -.12 * v * v, w = .05 + Math.random() * .07;
        const x = cx + side * w, z = (Math.random() - .5) * .1;
        if (i) { a[n++] = px; a[n++] = py; a[n++] = pz; a[n++] = x; a[n++] = y; a[n++] = z; } px = x; py = y; pz = z; } }
    p.needsUpdate = true;
  }
}

/* ---------- trails: ribbons rebuilt from the choreography each frame ---------- */
class Ribbon {
  constructor(parent, n, U, gain) {
    this.n = n; const g = new THREE.BufferGeometry();
    this.pos = new Float32Array((n + 1) * 2 * 3); this.a = new Float32Array((n + 1) * 2);
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('alpha', new THREE.BufferAttribute(this.a, 1));
    const idx = []; for (let i = 0; i < n; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setIndex(idx);
    this.mat = new THREE.ShaderMaterial({ uniforms: { uColor: U.uColor, uGain: { value: gain } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'attribute float alpha; varying float vA; void main(){ vA = alpha; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `uniform vec3 uColor; uniform float uGain; varying float vA; void main(){ float a = vA * vA * uGain; gl_FragColor = vec4(mix(uColor * 1.8, vec3(1.4), .3 * vA), a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 9; parent.add(this.mesh);
  }
  set(i, base, tip, k) { const p = this.pos, o = i * 6; p[o] = base.x; p[o + 1] = base.y; p[o + 2] = base.z; p[o + 3] = tip.x; p[o + 4] = tip.y; p[o + 5] = tip.z; this.a[i * 2] = 0; this.a[i * 2 + 1] = k; }
  done() { const g = this.mesh.geometry; g.attributes.position.needsUpdate = g.attributes.alpha.needsUpdate = true; }
}

/* ---------- sound: hum, velocity swing, ignition, the finisher ---------- */
class BladeVoice {
  constructor(A) {
    const c = A.ctx; this.A = A; this.c = c;
    this.out = c.createGain(); this.out.gain.value = 0; this.pan = c.createStereoPanner ? c.createStereoPanner() : null;
    const dry = c.createGain(), wet = c.createGain(); wet.gain.value = .25; (this.pan || this.out).connect(dry); (this.pan || this.out).connect(wet); if (this.pan) this.out.connect(this.pan);
    dry.connect(A.master); wet.connect(A.verb);
    // hum: detuned saws under a low-pass, a little buzz on top
    this.lp = c.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 420; this.lp.Q.value = 2;
    this.hum = c.createGain(); this.hum.gain.value = .16; this.lp.connect(this.hum); this.hum.connect(this.out);
    this.osc = [[61, 'sawtooth', .5], [91.7, 'sawtooth', .35], [30.5, 'sine', .9]].map(([f, t, v]) => { const o = c.createOscillator(), g = c.createGain(); o.type = t; o.frequency.value = f; g.gain.value = v; o.connect(g); g.connect(this.lp); o.start(); return { o, f }; });
    const bz = c.createOscillator(), bp = c.createBiquadFilter(), bg = c.createGain(); bz.type = 'square'; bz.frequency.value = 122; bp.type = 'bandpass'; bp.frequency.value = 1500; bp.Q.value = 5; bg.gain.value = .035;
    bz.connect(bp); bp.connect(bg); bg.connect(this.out); bz.start(); this.bz = bz;
    // swing: looping noise through a band-pass that rises with blade speed
    const n = c.createBufferSource(); n.buffer = A.noiseBuf; n.loop = true; this.sbp = c.createBiquadFilter(); this.sbp.type = 'bandpass'; this.sbp.Q.value = 1.6; this.sbp.frequency.value = 300;
    this.swing = c.createGain(); this.swing.gain.value = 0; n.connect(this.sbp); this.sbp.connect(this.swing); this.swing.connect(this.out); n.start(); this.noise = n;
  }
  set(level, speed, pan) {
    const t = this.A.now(), k = Math.min(1, speed / 26);
    this.out.gain.setTargetAtTime(level, t, .03); if (this.pan) this.pan.pan.setTargetAtTime(Math.max(-.85, Math.min(.85, pan)), t, .05);
    this.swing.gain.setTargetAtTime(level * (.7 * k * k), t, .02); this.sbp.frequency.setTargetAtTime(240 + speed * 42, t, .02);
    this.lp.frequency.setTargetAtTime(420 + speed * 55, t, .03); for (const { o, f } of this.osc) o.frequency.setTargetAtTime(f * (1 + Math.min(.3, speed * .012)), t, .03);
  }
  stop() { const t = this.A.now(); this.out.gain.setTargetAtTime(0, t, .05); setTimeout(() => { try { this.osc.forEach(x => x.o.stop()); this.bz.stop(); this.noise.stop(); this.out.disconnect(); } catch (e) {} }, 400); }
}
function ignite(A, pan, down = false) { if (!A?.ok) return; const c = A.ctx, t = A.now();
  // a rising (or falling) saw through an opening filter, a noise snap, crackle and a sub thump
  const o = c.createOscillator(), lp = c.createBiquadFilter(), g = c.createGain(); o.type = 'sawtooth'; lp.type = 'lowpass';
  if (!down) { o.frequency.setValueAtTime(55, t); o.frequency.exponentialRampToValueAtTime(420, t + .32); o.frequency.exponentialRampToValueAtTime(140, t + .7); lp.frequency.setValueAtTime(300, t); lp.frequency.exponentialRampToValueAtTime(5200, t + .3); lp.frequency.exponentialRampToValueAtTime(900, t + .8); }
  else { o.frequency.setValueAtTime(260, t); o.frequency.exponentialRampToValueAtTime(40, t + .45); lp.frequency.setValueAtTime(3000, t); lp.frequency.exponentialRampToValueAtTime(200, t + .5); }
  o.connect(lp); lp.connect(g); A.env(g, t, .02, down ? .18 : .26, down ? .5 : .8); o.start(t); o.stop(t + 1); A.out(g, .35, pan);
  const s = A.src(t, .4), hp = c.createBiquadFilter(), ng = c.createGain(); hp.type = 'highpass'; hp.frequency.value = down ? 900 : 2200; s.connect(hp); hp.connect(ng); A.env(ng, t, .005, down ? .12 : .3, down ? .3 : .22); A.out(ng, .3, pan);
  if (!down) { A.cascade(.04, .45, { gain: .16, from: 2.6, to: 3.6, rate: 48, pan }); A.impact(0, .45); }
  else A.cascade(0, .3, { gain: .08, from: 3, to: 2, rate: 40, pan });
}
function finisher(A) { if (!A?.ok) return; const c = A.ctx, t = A.now();
  A.impact(0, 1.0); A.clang(0, .38, .5, 0); A.clang(.02, .22, 1.9, 0);
  // the bass hit: a pitched-down sine boom with a filtered noise blast
  const o = c.createOscillator(), g = c.createGain(); o.type = 'sine'; o.frequency.setValueAtTime(78, t); o.frequency.exponentialRampToValueAtTime(34, t + .9); o.connect(g); A.env(g, t, .006, 1.1, 1.6); o.start(t); o.stop(t + 1.8); A.out(g, .2);
  const s = A.src(t, 1.0), lp = c.createBiquadFilter(), ng = c.createGain(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(1600, t); lp.frequency.exponentialRampToValueAtTime(120, t + .7); s.connect(lp); lp.connect(ng); A.env(ng, t, .004, .6, .9); A.out(ng, .45);
  A.cascade(.03, .6, { gain: .14, from: 3.2, to: 1.6, rate: 40 });
}

/* ---------- the performer ---------- */
const _v = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(() => new THREE.Vector3()), _q = [0, 1, 2, 3, 4, 5].map(() => new THREE.Quaternion()), _m = [0, 1, 2, 3].map(() => new THREE.Matrix4());
const Y = new THREE.Vector3(0, 1, 0), Zax = new THREE.Vector3(0, 0, 1), ONE = new THREE.Vector3(1, 1, 1);
const qE = (a, q = new THREE.Quaternion()) => q.setFromEuler(new THREE.Euler(a[0], a[1], a[2], 'XYZ'));

export class DualBlades {
  constructor(ctrl) {
    this.c = ctrl; this.G = ctrl.G; this.rig = ctrl.rig; this.M = ctrl.mats; this.fx = ctrl.fx; this.state = 'stowed'; this.s = 0;
    this.D = compile(DRAW); this.S = compile(SHEATH);
    const rig = this.rig, T = rig.T;
    this.yaw = new THREE.Euler().setFromQuaternion(T.root.hero[1], 'YXZ').y; this.yawQ = new THREE.Quaternion().setFromAxisAngle(Y, this.yaw);
    this.hero = {}; for (const [n, b] of Object.entries(T)) this.hero[n] = { p: b.hero[0].clone(), q: b.hero[1].clone() };
    // colour shared by every energy element
    this.U = { uColor: { value: new THREE.Color(.3, .62, 1) }, uTime: { value: 0 }, arcColor: new THREE.Color(1, 1, 1) };
    this.M.emit = new THREE.MeshBasicMaterial({ color: 0xffffff });
    this.swords = { R: new Katana(this.M, this.U, 1.3), L: new Katana(this.M, this.U, 4.1) };
    for (const k of Object.values(this.swords)) { rig.group.add(k.group); k.group.visible = false; }
    this.buildHousings();
    // lights and particles live at scene level so the light count never changes (no shader recompiles mid-show)
    const fxg = this.fx.group;
    this.lights = { R: new THREE.PointLight(0x4f9dff, 0, 6, 1), L: new THREE.PointLight(0x4f9dff, 0, 6, 1) }; Object.values(this.lights).forEach(l => fxg.add(l));
    this.sparks = new Pool(fxg, 360, pointMat(softDot('#ffffff'), new THREE.Color(1, 1, 1), true));
    this.trails = { R: new Ribbon(fxg, 36, this.U, .34), L: new Ribbon(fxg, 36, this.U, .34) };
    this.after = { R: new Ribbon(fxg, 40, this.U, 0), L: new Ribbon(fxg, 40, this.U, 0) }; this.afterK = 0;
    Object.values(this.trails).concat(Object.values(this.after)).forEach(r => (r.mesh.visible = false));
    // shockwave: a camera-facing ring and a floor ring
    const ringMat = () => new THREE.ShaderMaterial({ uniforms: { uColor: this.U.uColor, uA: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `uniform vec3 uColor; uniform float uA; varying vec2 vU; void main(){ float r = length(vU - .5) * 2.; float a = smoothstep(.62, .9, r) * (1. - smoothstep(.9, 1., r)) * uA; gl_FragColor = vec4(mix(uColor * 3., vec3(2.), .4), a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    this.wave = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), ringMat()); this.floorWave = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), ringMat()); this.floorWave.rotation.x = -PI / 2;
    for (const w of [this.wave, this.floorWave]) { w.visible = false; w.frustumCulled = false; w.renderOrder = 10; fxg.add(w); } this.waveT = -1;
    this.voice = {}; this.flash = { R: 0, L: 0 };
    this.setColor(ctrl.custom.blade);
  }
  get active() { return this.state !== 'stowed'; }
  setColor(name) {
    const c = BLADE_COLORS[name] || BLADE_COLORS['Electric blue']; this.U.uColor.value.setRGB(...c);
    this.M.emit.color.setRGB(...c).multiplyScalar(4); this.U.arcColor.setRGB(c[0] * .6 + .7, c[1] * .6 + .7, c[2] * .6 + .7).multiplyScalar(2.2);
    for (const k of Object.values(this.swords)) k.arcs.material.color.copy(this.U.arcColor);
    for (const l of Object.values(this.lights)) l.color.setRGB(...c);
    this.sparks.points.material.uniforms.color.value.setRGB(c[0] * 2 + .6, c[1] * 2 + .6, c[2] * 2 + .6);
  }
  // twin launch cases on the back that the handles ride out of
  buildHousings() {
    const rig = this.rig, k = new Kit();
    for (const [s, sg] of Object.entries(SIDES)) {
      const p = s === 'R' ? POSES.mount : { grip: [POSES.mount.grip[0], POSES.mount.grip[1], -POSES.mount.grip[2]], dir: [POSES.mount.dir[0], POSES.mount.dir[1], -POSES.mount.dir[2]], up: [-POSES.mount.up[0], -POSES.mount.up[1], POSES.mount.up[2]] };
      const q = this.basis(p.dir, p.up, new THREE.Quaternion()), e = new THREE.Euler().setFromQuaternion(q), Yd = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
      const at = d => new THREE.Vector3(...p.grip).addScaledVector(Yd, d).toArray(), r = [e.x, e.y, e.z];
      k.add('gun', plate(.34, .86, .19, { cut: .06, bevel: .012 }), { p: at(.43), r }).add('titan', plate(.36, .5, .21, { cut: .05 }), { p: at(.58), r })
        .add('accent', plate(.05, .7, .215, { cut: .015 }), { p: at(.45), r }).add('chrome', plate(.38, .05, .2, { cut: .015 }), { p: at(.03), r })
        .add('emit', plate(.24, .018, .2, { cut: .006 }), { p: at(.06), r });
    }
    k.build(this.M, rig.bones.chest);
  }
  basis(dir, up, q) { const Yv = _v[0].set(dir[0], dir[1], dir[2]).normalize(), Z = _v[1].set(up[0], up[1], up[2]); Z.addScaledVector(Yv, -Z.dot(Yv)).normalize();
    const X = _v[2].crossVectors(Yv, Z); return q.setFromRotationMatrix(_m[0].makeBasis(X, Yv, Z)); }
  // where the sword sits inside a closed fist (grip centre at G), forward or reverse grip
  inHand(side, rev, m) {
    const H = this._ih || (this._ih = { R: new THREE.Matrix4(), q: new THREE.Quaternion(), f: new THREE.Quaternion(), p: new THREE.Vector3(), c: new THREE.Vector3(), X: new THREE.Vector3(1, 0, 0) });
    const k = SIDES[side]; H.R.makeBasis(H.p.set(0, -1, 0), H.c.set(0, 0, -k), new THREE.Vector3(k, 0, 0));
    const q = H.q.setFromRotationMatrix(H.R); q.premultiply(H.f.setFromAxisAngle(H.X, PI * rev));
    const p = H.p.set(-.05, -.33, 0).sub(H.c.copy(GRIP_C).applyQuaternion(q)); return m.compose(p, q, ONE);
  }
  // the sword's transform in chest space at story time s
  swordLocal(C, side, s, m) {
    const K = C[side], k = SIDES[side], grip = K.grip.at(s), g0 = grip[0], g1 = grip[1], g2 = grip[2];
    const q = this.basis(K.dir.at(s), K.up.at(s), _q[2]), Yd = _v[9].set(0, 1, 0).applyQuaternion(q);
    q.multiply(_q[3].setFromAxisAngle(Zax, K.psi.at(s) + k * PI * clampR(K.rev.at(s))));
    const hide = (1 - clamp01(K.emerge.at(s))) * HIDE;
    const p = _v[10].set(g0, g1, g2).addScaledVector(Yd, hide).sub(_v[11].copy(GRIP_C).applyQuaternion(q));
    return m.compose(p, q, ONE);
  }
  // chest world matrix at story time s, straight from the curves (used for trails)
  chestAt(C, s, out) {
    const tr = C.tr, mix = clamp01(tr.mix.at(s)), H = this.hero, g = this.rig.group.matrixWorld, m = _m[2];
    const rp = tr['root.p'].at(s), off = _v[0].set(rp[0], rp[1], rp[2]).applyQuaternion(this.yawQ).multiplyScalar(mix);
    out.copy(g).multiply(m.compose(_v[1].copy(H.root.p).add(off), _q[4].slerpQuaternions(H.root.q, qE(tr['root.r'].at(s), _q[5]), mix), ONE));
    out.multiply(m.compose(H.spine.p, _q[4].slerpQuaternions(H.spine.q, qE(tr.spine.at(s), _q[5]), mix), ONE));
    return out.multiply(m.compose(H.chest.p, _q[4].slerpQuaternions(H.chest.q, qE(tr.chest.at(s), _q[5]), mix), ONE));
  }

  /* ---------- playback ---------- */
  async play() {
    if (this.state === 'draw' || this.state === 'sheath') return;
    if (this.state === 'out') await this.sheath(2.4);
    const G = this.G; this.c.stopShowcase?.(); this.prepareRun(this.D);
    this.camFrom = { p: G.camera.position.clone(), t: G.controls.target.clone(), fov: G.camera.fov };
    G.controls.enabled = false; G.controls.autoRotate = false; this.buildCam();
    this.state = 'draw'; this.c.audio?.resume(); this.ui();
    return new Promise(r => (this.done = r));
  }
  sheath(speed = 1) {
    if (this.state !== 'out') return Promise.resolve();
    this.prepareRun(this.S); this.speed = speed; this.state = 'sheath'; this.ui();
    return new Promise(r => (this.done = r));
  }
  // jump straight to a stowed robot (used if the car is switched mid-cinematic)
  abort() { if (!this.active) return; this.state = 'stowed'; this.finishFX(); this.rig.pose(Object.fromEntries(Object.keys(this.rig.T).map(k => [k, 2]))); this.G.controls.enabled = true; this.ui(); this.done?.(); }
  prepareRun(C) { this.C = C; this.s = 0; this.speed = 1; this.cueI = 0; this.frameN = 0;
    // planted-foot references, measured on the hero pose
    if (!this.footRef) { const rig = this.rig; rig.pose(Object.fromEntries(Object.keys(rig.T).map(k => [k, 2]))); rig.update(); const gi = _m[3].copy(rig.group.matrixWorld).invert(), gq = rig.group.getWorldQuaternion(new THREE.Quaternion()).invert();
      this.footRef = {}; for (const s of ['L', 'R']) { const q = rig.bones['foot' + s].getWorldQuaternion(new THREE.Quaternion()).premultiply(gq); this.footRef[s] = { hero: q }; }
      const qb = this.yawQ.clone().invert().multiply(this.footRef.L.hero); this.footRef.L.flat = qb; this.footRef.R.flat = new THREE.Quaternion(-qb.x, -qb.y, qb.z, qb.w); }
  }
  buildCam() {
    const keys = this.D.camKeys, G = this.G, gi = _m[3].copy(this.rig.group.matrixWorld).invert(), iy = this.yawQ.clone().invert();
    const p = G.camera.position.clone().applyMatrix4(gi).applyQuaternion(iy), t = G.controls.target.clone().applyMatrix4(gi).applyQuaternion(iy);
    let a = Math.atan2(p.z, p.x) * 180 / PI; const a1 = keys[1][1]; while (a - a1 > 180) a -= 360; while (a1 - a > 180) a += 360;
    const k0 = [keys[0][0], [a, Math.hypot(p.x, p.z), p.y, t.y, t.z, G.camera.fov]];
    this.cam = new Track([k0, ...keys.slice(1).map(k => [k[0], k.slice(1), k[0] > 7.5 ? 'h' : undefined])]);
  }
  camera(s) {
    const G = this.G, v = this.cam.at(s), a = v[0] * PI / 180, gm = this.rig.group.matrixWorld, far = G.camera.aspect < 1 ? 1.6 : 1; // portrait screens pull back to keep both blades in frame
    G.camera.position.set(Math.cos(a) * v[1] * far, Math.max(.25, v[2]), Math.sin(a) * v[1] * far).applyQuaternion(this.yawQ).applyMatrix4(gm);
    G.controls.target.set(0, v[3], v[4]).applyQuaternion(this.yawQ).applyMatrix4(gm);
    G.camera.fov = v[5]; G.camera.updateProjectionMatrix(); G.camera.lookAt(G.controls.target);
  }

  update(dt) {
    this.U.uTime.value += dt; const C = this.C;
    if (this.state === 'draw' || this.state === 'sheath') {
      const prev = this.s; this.s = Math.min(C.end, this.s + dt * this.speed * Math.max(.05, C.rate.at(this.s)));
      // the sheath eases the combat-idle sway out over its first moments, so it starts without a pop
      this.pose(C, this.s, this.state === 'sheath' ? this.idleT + this.s : null, this.state === 'sheath' ? clamp01(1 - this.s / .35) : 1); this.cues(prev, this.s);
      if (C.cam) this.camera(this.s);
      if ((this.frameN++ & 1) === 0) this.G.shadows();
      if (this.s >= C.end) this.finish();
    } else if (this.state === 'out') { this.idleT += dt; this.pose(this.D, this.D.end, this.idleT); if ((this.frameN++ % 4) === 0) this.G.shadows(); }
    this.effects(dt);
  }
  finish() {
    const G = this.G;
    if (this.state === 'draw') {
      this.state = 'out'; this.idleT = 0; G.controls.minDistance = 4; G.controls.maxDistance = 16; G.controls.enabled = true; G.controls.update();
    } else { this.state = 'stowed'; this.finishFX(); for (const k of Object.values(this.swords)) k.group.visible = false; this.rig.update(); }
    this.ui(); const d = this.done; this.done = null; d?.();
  }
  finishFX() { for (const s of ['R', 'L']) { this.lights[s].intensity = 0; this.trails[s].mesh.visible = false; this.voice[s]?.stop(); this.voice[s] = null; } }

  cues(a, b) {
    const C = this.C, A = this.c.audio, F = this.fx;
    for (; this.cueI < C.cues.length && C.cues[this.cueI].t < b; this.cueI++) { const c = C.cues[this.cueI]; if (c.t < a) continue;
      if (c.a === 'ignite') { ignite(A, this.panOf(c.side)); this.flash[c.side] = 1; this.burst(this.emitterPos(c.side), 46, 3.2); }
      else if (c.a === 'extinguish') ignite(A, this.panOf(c.side), true);
      else if (c.a === 'grip') { A?.clank(0, .32, 1.7); A?.clank(.03, .24, 1.9); }
      else if (c.a === 'flip') { A?.tick(0, .12, 3, 0); A?.whoosh(0, .25, { gain: .16 }); }
      else if (c.a === 'clash') { A?.clang(0, .26, 2.6, 0); A?.cascade(0, .35, { gain: .14, from: 3.2, to: 2.2, rate: 55 }); this.burst(this.tipMid(), 40, 2.6); }
      else if (c.a === 'finisher') { finisher(A); this.impact(); }
      else if (c.a && A?.[c.a]) A[c.a](0, ...(c.o || []));
      if (c.fx === 'dust') { for (const s of c.side === 'both' ? ['L', 'R'] : [c.side]) F.dustRing(this.rig.bones['foot' + s].getWorldPosition(new THREE.Vector3()), 26, 1.1); F.shake(c.side === 'both' ? .5 : .2); }
      if (c.fx === 'eyes') { const h = this.rig.bones.head.localToWorld(new THREE.Vector3(.2, .21, 0)); this.burst(h, 10, .8); }
    }
  }
  panOf(side) { const v = this.emitterPos(side).project(this.G.camera); return Math.max(-.9, Math.min(.9, v.x)); }
  emitterPos(side) { return new THREE.Vector3(0, EMIT_Y, 0).applyMatrix4(this.swords[side].group.matrixWorld); }
  tipMid() { const a = this.swords.R.tipLocal.clone().applyMatrix4(this.swords.R.group.matrixWorld), b = this.swords.L.tipLocal.clone().applyMatrix4(this.swords.L.group.matrixWorld); return a.lerp(b, .5); }
  burst(p, n, sp) { for (let i = 0; i < n; i++) { const u = new THREE.Vector3(Math.random() - .5, Math.random() - .3, Math.random() - .5).normalize().multiplyScalar(sp * (.3 + Math.random() * .8));
    this.sparks.spawn([p.x, p.y, p.z], [u.x, u.y, u.z], .25 + Math.random() * .45, .02 + Math.random() * .025); } }
  impact() {
    const F = this.fx, rig = this.rig, center = this.chestAt(this.D, 6.4, _m[3]); const p = new THREE.Vector3(1.9, -.2, 0).applyMatrix4(center);
    this.waveAt = p; this.waveT = 0; this.burst(p, 110, 4.5); F.burst(p, 40, 3.6); F.shake(1.15);
    ['footL', 'footR'].forEach(n => F.dustRing(rig.bones[n].getWorldPosition(new THREE.Vector3()), 14, 1.4));
    // freeze the X in the air for a moment: the last stretch of both slashes as long ribbons
    this.afterK = 1; for (const s of ['R', 'L']) this.ribbon(this.after[s], s, this.D, 6.24, 6.4, 1);
  }

  /* ---------- the pose ---------- */
  pose(C, s, idleT, fade = 1) {
    const rig = this.rig, B = rig.bones, H = this.hero, tr = C.tr, mix = clamp01(tr.mix.at(s));
    const all = {}; for (const k of Object.keys(rig.T)) all[k] = 2; rig.pose(all);
    // combat idle: breathing, a slow weight shift and the blades drifting, eased in after the final hold
    const ia = idleT == null ? 0 : clamp01(idleT / 1.2) * fade, it = idleT || 0;
    // torso chain
    const rp = tr['root.p'].at(s); const off = _v[0].set(rp[0], rp[1] + ia * .025 * Math.sin(it * 1.5), rp[2] + ia * .03 * Math.sin(it * .55)).applyQuaternion(this.yawQ);
    B.root.position.copy(H.root.p).addScaledVector(off, mix);
    B.root.quaternion.slerpQuaternions(H.root.q, qE(tr['root.r'].at(s), _q[0]), mix);
    for (const n of ['spine', 'chest', 'neck', 'head']) { const e = tr[n].at(s); if (ia && n === 'chest') { e[0] += ia * .02 * Math.sin(it * .9); e[2] += ia * .018 * Math.sin(it * 1.5 + .6); }
      B[n].quaternion.slerpQuaternions(H[n].q, qE(e, _q[0]), mix); }
    const sp = tr['sh.p'].at(s).slice(), sr = tr['sh.r'].at(s).slice();
    for (const [side, k] of Object.entries(SIDES)) { const b = B['shoulder' + side]; b.position.copy(H['shoulder' + side].p).add(_v[1].set(sp[0], sp[1], sp[2] * k).multiplyScalar(mix));
      b.quaternion.copy(H['shoulder' + side].q).multiply(qE([sr[0] * k, sr[1] * k, sr[2]], _q[0])); }
    rig.root.updateWorldMatrix(true, false);
    // legs onto planted ankles
    const legW = clamp01(tr.legIK.at(s)), gm = rig.group.matrixWorld, gq = rig.group.getWorldQuaternion(_q[1]);
    for (const [side, k] of Object.entries(SIDES)) { const f = tr['foot' + side].at(s);
      const target = _v[2].set(f[0], f[1], f[2]).applyQuaternion(this.yawQ).applyMatrix4(gm);
      const fq = _q[2].copy(this.yawQ).multiply(_q[3].setFromAxisAngle(Y, f[3])).multiply(this.footRef[side].flat); fq.slerpQuaternions(this.footRef[side].hero, fq.clone(), clamp01(f[4])).premultiply(gq);
      const pole = _v[3].set(1, 0, .35 * k).applyQuaternion(this.yawQ).transformDirection(gm);
      this.ik(B['thigh' + side], B['shin' + side], B['foot' + side], target, pole, -1, legW, fq); }
    // arms from the swords
    B.chest.updateWorldMatrix(true, false); const chestM = B.chest.matrixWorld, chestQ = B.chest.getWorldQuaternion(_q[4]).clone();
    const held = side => C.grab ? s >= C.grab[side] : s < C.release[side];
    this.ikErr = 0;
    for (const side of ['R', 'L']) {
      const K = C[side], sw = this.swords[side], ext = clamp01(K.ext.at(s)), w = clamp01(K.ik.at(s)), rev = clampR(K.rev.at(s));
      const local = this.swordLocal(C, side, s, _m[0]);
      if (ia) { const sway = _m[1].makeRotationAxis(_v[4].set(0, 0, 1), ia * .05 * Math.sin(it * 1.1 + (side === 'L' ? 1.7 : 0))); local.multiply(sway); }
      const world = _m[1].multiplyMatrices(chestM, local);
      const handW = _m[2].copy(world).multiply(this.inHand(side, rev, _m[3]).invert());
      const hp = _v[5].setFromMatrixPosition(handW), hq = _q[5].setFromRotationMatrix(handW);
      const pole = _v[6].set(...K.pole.at(s)).applyQuaternion(chestQ);
      this.ik(B['upperArm' + side], B['forearm' + side], B['hand' + side], hp, pole, 1, w, hq);
      if (w > .99) { B['hand' + side].updateWorldMatrix(true, false); this.ikErr = Math.max(this.ikErr, B['hand' + side].getWorldPosition(_v[7]).distanceTo(hp)); }
      // a held sword rides the hand (never floats); a stowed one rides the back
      if (held(side)) { B['hand' + side].updateWorldMatrix(true, false); world.multiplyMatrices(B['hand' + side].matrixWorld, this.inHand(side, rev, _m[3])); }
      sw.group.matrix.multiplyMatrices(_m[3].copy(rig.group.matrixWorld).invert(), world); sw.group.matrixWorldNeedsUpdate = true;
      sw.group.visible = clamp01(K.emerge.at(s)) > .01 || held(side); sw.setExt(ext); this.ext = this.ext || {}; this.ext[side] = ext;
      // fingers: individual flexes while it wakes, then a grip
      const curl = tr['curl' + side].at(s), flex = tr.flex.at(s);
      rig.fingers[side].forEach((f, i) => { const v = curl + flex * .55 * (.5 + .5 * Math.sin(s * 11 - i * 1.25 + (side === 'L' ? .8 : 0)));
        f.joints.forEach((j, n) => { j.rotation.z = -v * (n === 0 ? .9 : 1.25) * f.k; }); });
    }
    rig.update();
    // energy: eyes, core
    const eye = tr.eye.at(s), core = tr.core.at(s); this.c.mats.eye.color.copy(this.c.eyeBase).multiplyScalar(eye * (.95 + .05 * Math.sin(this.U.uTime.value * 7.3)));
    this.c.mats.core.color.copy(this.c.coreBase).multiplyScalar(core * (1 + .12 * Math.sin(this.U.uTime.value * 2.2)));
    this.lightK = tr.light.at(s); this.trailK = tr.trail.at(s); this.ps = s;
  }
  ik(upper, lower, end, T, pole, sign, w, endQ) {
    if (w <= 0) return;
    upper.updateWorldMatrix(true, false); const sc = this.scale || (this.scale = new THREE.Vector3().setFromMatrixScale(this.rig.group.matrixWorld).x);
    const S = _v[7].setFromMatrixPosition(upper.matrixWorld), a = lower.position.length() * sc, b = end.position.length() * sc;
    const u = _v[8].subVectors(T, S); let c = u.length(); u.divideScalar(c || 1); c = Math.max(Math.abs(a - b) + 1e-3, Math.min(a + b - 1e-3, c));
    const pw = _v[9].copy(pole).addScaledVector(u, -pole.dot(u)); if (pw.lengthSq() < 1e-8) pw.set(0, 1, 0).addScaledVector(u, -u.y); pw.normalize();
    const ca = (a * a + c * c - b * b) / (2 * a * c), sa = Math.sqrt(Math.max(0, 1 - ca * ca));
    const E = _v[10].copy(S).addScaledVector(u, a * ca).addScaledVector(pw, a * sa), d = _v[11].subVectors(E, S).normalize();
    const v = new THREE.Vector3().copy(S).addScaledVector(u, c).sub(E), f = v.clone().addScaledVector(d, -v.dot(d)); if (f.lengthSq() < 1e-10) f.copy(pw); f.normalize();
    const X = f.clone().multiplyScalar(sign), Yb = d.clone().negate(), Z = new THREE.Vector3().crossVectors(X, Yb);
    const qw = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Yb, Z)), pq = upper.parent.getWorldQuaternion(new THREE.Quaternion());
    upper.quaternion.slerp(pq.invert().multiply(qw), w);
    const th = Math.atan2(v.dot(f), v.dot(d)); lower.quaternion.slerp(new THREE.Quaternion().setFromAxisAngle(Zax, sign * th), w);
    if (endQ) { lower.updateWorldMatrix(true, false); const lq = lower.getWorldQuaternion(new THREE.Quaternion()).invert(); end.quaternion.slerp(lq.multiply(endQ), w); }
  }
  // fill a ribbon with the blade's sweep between story times s0 and s1
  ribbon(rb, side, C, s0, s1, gain) {
    const n = rb.n, sw = this.swords[side], m = new THREE.Matrix4(), cm = new THREE.Matrix4(), base = new THREE.Vector3(), tip = new THREE.Vector3();
    for (let i = 0; i <= n; i++) { const s = s1 - (s1 - s0) * i / n; this.chestAt(C, s, cm); m.multiplyMatrices(cm, this.swordLocal(C, side, s, _m[0]));
      base.copy(sw.baseLocal).applyMatrix4(m); tip.copy(sw.tipLocal).applyMatrix4(m); rb.set(i, base, tip, gain * Math.pow(1 - i / n, 1.5)); }
    rb.done(); rb.mesh.visible = true;
  }
  effects(dt) {
    const C = this.C, A = this.c.audio, playing = this.state === 'draw' || this.state === 'sheath', s = this.ps;
    this.sparks.step(dt, 5, 1.6, 0);
    for (const side of ['R', 'L']) {
      const sw = this.swords[side], ext = this.ext?.[side] || 0, on = sw.group.visible && ext > .01;
      // light: steady glow plus an ignition flash
      this.flash[side] = Math.max(0, this.flash[side] - dt * 2.2);
      const L = this.lights[side]; L.intensity = on ? (ext * 2.2 * (this.lightK ?? 1) + this.flash[side] * 6) : 0;
      if (on) L.position.set(-.04, EMIT_Y + BLADE_L * .42, 0).applyMatrix4(sw.group.matrixWorld);
      if (on) sw.strike(dt);
      // trails, rebuilt from the curves over the last ~0.15 s of real time
      const tk = playing ? clamp01(this.trailK ?? 0) * ext : 0, rb = this.trails[side];
      if (tk > .01) { const look = .1 * Math.max(.3, C.rate.at(s)) * this.speed * Math.min(1.6, this.trailK); this.ribbon(rb, side, C, Math.max(0, s - look), s, Math.min(1, tk)); }
      else rb.mesh.visible = false;
      // sound: the hum follows the blade, the swing follows its tip speed
      if (A?.ok && on && !this.voice[side]) this.voice[side] = new BladeVoice(A);
      if (this.voice[side]) {
        const tip = sw.tipLocal.clone().applyMatrix4(sw.group.matrixWorld), last = this.lastTip?.[side]; this.lastTip = this.lastTip || {};
        const sp = last && dt > 0 ? tip.distanceTo(last) / dt : 0; this.lastTip[side] = tip; this.spd = this.spd || {}; this.spd[side] = (this.spd[side] || 0) * .6 + Math.min(40, sp) * .4;
        this.voice[side].set(on ? ext * (this.state === 'out' ? .7 : 1) : 0, this.spd[side], this.panOf(side));
        if (!on && this.state === 'stowed') { this.voice[side].stop(); this.voice[side] = null; }
      }
    }
    // the X afterimage and the shockwave
    if (this.afterK > 0) { this.afterK = Math.max(0, this.afterK - dt * 1.1); for (const r of Object.values(this.after)) { r.mat.uniforms.uGain.value = .9 * this.afterK * this.afterK; r.mesh.visible = this.afterK > 0; } }
    if (this.waveT >= 0) { this.waveT += dt; const u = this.waveT / .55;
      if (u >= 1) { this.waveT = -1; this.wave.visible = this.floorWave.visible = false; }
      else { const e = 1 - Math.pow(1 - u, 3); this.wave.visible = this.floorWave.visible = true; this.wave.position.copy(this.waveAt); this.wave.quaternion.copy(this.G.camera.quaternion); this.wave.scale.setScalar(.3 + 2.1 * e);
        this.wave.material.uniforms.uA.value = (1 - u) * (1 - u) * .55; const fp = this.rig.bones.root.getWorldPosition(_v[0]); this.floorWave.position.set(fp.x, .03, fp.z); this.floorWave.scale.setScalar(.5 + 4.2 * e); this.floorWave.material.uniforms.uA.value = (1 - u) * .6; } }
  }

  /* ---------- buttons ---------- */
  ui() {
    let bar = document.getElementById('bladeBar');
    const show = this.c.state === 'robot';
    if (!bar) { if (!show) return; if (!document.getElementById('bladeCss')) { const st = document.createElement('style'); st.id = 'bladeCss'; st.textContent = CSS; document.head.appendChild(st); }
      bar = document.createElement('div'); bar.id = 'bladeBar'; document.body.appendChild(bar);
      bar.innerHTML = `<button class="bb-main"><svg viewBox="0 0 32 32" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M5 27 21 11M27 27 11 11"/><path d="M21 11l4-6M11 11 7 5" stroke-width="2.6"/><path d="M3 24l5 5M29 24l-5 5"/></svg><span><b>Dual blade</b><small>RONIN · cinematic</small></span></button><button class="bb-sheath"><b>Sheath</b></button>`;
      bar.querySelector('.bb-main').onclick = () => this.play(); bar.querySelector('.bb-sheath').onclick = () => this.sheath(); }
    bar.classList.toggle('on', show); const busy = this.state === 'draw' || this.state === 'sheath';
    bar.classList.toggle('busy', busy); bar.classList.toggle('out', this.state === 'out');
    bar.querySelector('.bb-main b').textContent = this.state === 'out' ? 'Replay' : 'Dual blade';
    document.querySelectorAll('#mechPanel [data-move]').forEach(b => (b.disabled = this.active));
  }
}

const CSS = `
#bladeBar{position:fixed;right:26px;bottom:166px;z-index:5;display:flex;gap:8px;opacity:0;transform:translateY(10px);pointer-events:none;transition:opacity .4s,transform .4s}
#bladeBar.on{opacity:1;transform:none;pointer-events:auto}#bladeBar.busy{opacity:.45;pointer-events:none}
#bladeBar button{position:relative;display:flex;align-items:center;gap:10px;height:52px;padding:0 16px 0 10px;border:0;cursor:pointer;color:#eaf4ff;background:none;
  clip-path:polygon(12px 0,100% 0,100% calc(100% - 12px),calc(100% - 12px) 100%,0 100%,0 12px)}
#bladeBar button::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,#14243c,#060a12);box-shadow:inset 0 0 0 1px rgba(90,170,255,.45)}
#bladeBar button::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(100deg,transparent 30%,rgba(80,170,255,.35) 48%,rgba(255,255,255,.6) 50%,rgba(80,170,255,.35) 52%,transparent 70%) -160% 0/250% 100% no-repeat;animation:bladeSheen 2.8s ease-in-out infinite}
@keyframes bladeSheen{0%,40%{background-position:-160% 0}100%{background-position:160% 0}}
#bladeBar svg{width:30px;height:30px;color:#7cc4ff;filter:drop-shadow(0 0 6px rgba(80,170,255,.9))}
#bladeBar span{display:flex;flex-direction:column;align-items:flex-start;line-height:1}
#bladeBar b{font-family:var(--display);font-style:italic;font-weight:800;font-size:1.3rem;text-transform:uppercase;letter-spacing:.02em}
#bladeBar small{font-family:var(--hud);font-size:.55rem;letter-spacing:.16em;text-transform:uppercase;color:#7cc4ff;margin-top:4px}
#bladeBar .bb-sheath{display:none;padding:0 16px}#bladeBar.out .bb-sheath{display:flex}
#bladeBar button:hover::before{background:linear-gradient(180deg,#1b3354,#08101c)}
@media (max-width:820px){#bladeBar{bottom:auto;top:124px;right:12px}#bladeBar button{height:42px}#bladeBar b{font-size:1rem}#bladeBar small{display:none}#bladeBar svg{width:24px;height:24px}}
`;
