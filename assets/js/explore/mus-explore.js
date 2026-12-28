// Ian's Mustang in the garage: opening doors, the pony projection, the cabin and every control, wired to the shared explore engine.
import * as THREE from 'three';
import { DATA, AREAS, GUIDE, cite } from '/assets/js/explore/mus-data.js';
import { createCar } from '/assets/js/explore/mus-car.js';
import { createSounds } from '/assets/js/explore/sounds.js';
import { createEngine } from '/assets/js/explore/mus-engine.js';
import { createExplorer } from '/assets/js/explore/explore.js';
import { Mirrors } from '/assets/js/explore/mirrors.js';
import { load as loadCabin } from '/assets/js/explore/mus-cabin.js';
import { BAY } from '/assets/js/explore/mus-bay.js';
import { INFO, STRIP, LAMPS, DIAL, SY, syncAreas, node, pathTo } from '/assets/js/explore/mus-displays.js';

const V = (...a) => new THREE.Vector3(...a), EYE = [-.265, 1.140, -.385];
const PAGES = ['home', 'audio', 'sources', 'climate', 'phone', 'apps', 'settings', 'sound', 'display', 'ambient', 'vehicle'], pageOf = {};
for (const page of PAGES) for (const a of syncAreas({ sync: { page } })) if (!/^sy\.(tab|back|homebtn)/.test(a.id)) pageOf[a.id] ??= page; pageOf['sy.back'] = 'sources';
// a control that lives on a screen: its rectangle in metres from the middle of the glass
function region(id, S, cab) { if (!cab) return null; const sc = cab.meta.screens, on = S.ign !== 'off'; const px = (k, W, H, x, y, w, h) => { const m = sc[k].w / W; return { screen: k, x: (x + w / 2 - W / 2) * m, y: -(y + h / 2 - H / 2) * m, w: w * m, h: h * m }; };
  if (id === 'sy.screen') return on && !S.sync.off ? null : px('sync', SY.w, SY.h, 0, 0, SY.w, SY.h); if (id.startsWith('sy.')) { if (!on || S.sync.off) return null; const a = syncAreas(S).find(q => q.id === id); return a ? px('sync', SY.w, SY.h, a.x, a.y, a.w, a.h) : null; }
  if (id === 'g.info') return px('info', INFO.w, INFO.h, 0, 0, INFO.w, 280); if (id === 'g.odo') return px('info', INFO.w, INFO.h, 10, 284, 250, 36); if (id === 'g.gear') return px('prnds', STRIP.w, STRIP.h, 90, 8, 444, 78);
  if (id.startsWith('gd.')) return on && node(S.info.path).id === id ? px('info', INFO.w, INFO.h, 0, 0, INFO.w, 280) : null;
  if (id.startsWith('lamp.')) { const l = LAMPS[id.slice(5)]; return l?.[0] === 'S' ? px('prnds', STRIP.w, STRIP.h, l[1] - 30, l[2] - 26, 60, 52) : null; } return null; }

const views = [
  { name: 'Gauges', p: [.13, 1.045, -.385], pt: [-.08, 1.09, -.385], t: [.588, .895, -.385], f: 40 }, { name: 'Steering wheel', p: [-.17, 1.03, -.385], t: [.35, .865, -.385], f: 52 }, { name: 'Center stack', p: [-.06, 1.02, -.05], t: [.52, .745, 0], f: 47, pt: [-.16, 1.05, -.04] }, { name: 'Silver toggles', p: [.31, .74, 0], t: [.405, .605, -.005], f: 50 },
  { name: 'Center console', p: [-.25, 1.10, -.10], t: [.12, .56, 0], f: 58 }, { name: 'Driver’s door', p: [-.12, 1.04, -.36], t: [.14, .74, -.76], f: 60 }, { name: 'Passenger seat', p: [-.02, 1.13, -.12], t: [-.20, .66, .42], f: 62 }, { name: 'Footwell', p: [.02, .78, -.36], t: [.64, .40, -.36], f: 62 },
  { name: 'Lower dash', p: [.06, .92, -.56], t: [.52, .77, -.62], f: 50 }, { name: 'Overhead', p: [-.36, 1.10, -.10], t: [-.05, 1.35, 0], f: 58 }, { name: 'Seat controls', p: [.33, .72, -.50], t: [.02, .38, -.64], f: 56, }, { name: 'Rear seats', p: [-.16, 1.13, 0], t: [-1.05, .70, 0], f: 62 } ];
const lensIds = Object.keys(LAMPS).filter(k => LAMPS[k][0] !== 'S');

export const cfg = {
  car: 'mustang', data: DATA, areas: AREAS, guide: GUIDE, cite, eye: EYE, pitch0: -.17, driverZ: -1, polar: Math.PI / 2 - .06, ghost: o => /^(Cube002|Cube003|Cube004|Circle)_/.test(o.name), clear: /decal|stitch|lens|tell|sill|halo/, plainScreens: ['dialL', 'dialR'], mid: [-.12, 1.04], clearX: 3.2, clearZ: 1.95, clearR: 3.5,
  sitLabel: 'Sit in driver’s seat', outsideHint: 'Tap the hood, a door handle, a mirror for the pony light, or the exhaust', tryText: 'cool my seats', handsOn: true,
  bay: BAY, tools: [{ id: 'hood', where: 'o', label: () => cfg.hoodApi?.wanted ? 'Close hood' : 'Open hood', icon: () => 'hood', aria: () => cfg.hoodApi?.wanted ? 'Close the hood' : 'Open the hood and look at the engine', run: (car, x) => x.hoodToggle() }, { id: 'night', label: S => S.night ? 'Day' : 'Night', icon: S => S.night ? 'day' : 'night', aria: S => S.night ? 'Switch the garage to day' : 'Switch the garage to night', run: car => car.do('night') }],
  order: Object.keys(DATA), views, region, isRegion: id => /^(sy|gd)\./.test(id),
  ext: { hood: 'ext.hood', handle_L: 'ext.handleL', handle_R: 'ext.handleR', mirror_L: 'ext.ponyL', mirror_R: 'ext.ponyR', Coloured002_Silver_0: 'ext.exhaust' },
  tapOutside(id, X) { if (id === 'ext.handleL' || id === 'ext.handleR') { const q = id.slice(-1), c = this.carRef; c.do('door', q); if (c.S.door[q] && q === 'L') X.ui.showHint('Tap the white driver’s seat to get in.'); return true; } return false; },
  quick: { 'lights.knob': () => ['lights'], 'tg.tcoff': () => ['tcShort'], 'tg.steer': () => ['steer'], 'tg.mode': () => ['drive'], 'wheel.up': () => ['nav', -1], 'wheel.down': () => ['nav', 1], start: S => S.ign === 'run' ? ['stop'] : ['startSeq'], 'shifter.knob': () => ['gears'] },
  regionAt(screen, x, y, S, grow) { const m = this.S[screen]; if (screen === 'sync') { if (S.ign === 'off' || S.sync.off) return 'sy.screen'; const s = SY.w / m.w, px = x * s + SY.w / 2, py = SY.h / 2 - y * s; let best = null, bd = 1e9; for (const a of syncAreas(S)) { const d = Math.hypot(Math.max(a.x - px, 0, px - a.x - a.w), Math.max(a.y - py, 0, py - a.y - a.h)); if (d < bd) { bd = d; best = a; } } return bd < 14 * grow ? best.id : null; }
    if (screen === 'info') { const s = INFO.w / m.w, px = x * s + INFO.w / 2, py = INFO.h / 2 - y * s; if (py > 282) return px < 270 ? 'g.odo' : 'g.info'; const n = S.ign !== 'off' && node(S.info.path); return n && n.id && DATA[n.id] ? n.id : 'g.info'; }
    const s = STRIP.w / m.w, px = x * s + STRIP.w / 2, py = STRIP.h / 2 - y * s; for (const [k, l] of Object.entries(LAMPS)) if (l[0] === 'S' && this.lampOn(k) && Math.abs(px - l[1]) < 32 * grow && Math.abs(py - l[2]) < 28 * grow) return 'lamp.' + k; return py < 92 && px > 80 && px < 544 ? 'g.gear' : null; },
  extras(cab) { this.S = cab.meta.screens; const out = [], X = V(0, 0, 1); for (const [q, s] of [['L', -1], ['R', 1]]) out.push({ id: 'rear.' + q, node: cab.group, o: V(-1.10, .66, s * .335), X, Y: V(-.32, .95, 0).normalize(), w: .44, h: .50, d: .12, b: .10, shape: 'box' });
    for (const k of lensIds) { const l = LAMPS[k], d = cab.meta.screens['dial' + l[0]], Xx = V(...d.X), Y = V(...d.Y), o = V(...d.o).addScaledVector(Xx, d.w / 2 * (1 + l[1])).addScaledVector(Y, d.h / 2 * (1 - l[2])); out.push({ id: 'lamp.' + k, node: cab.group, o, X: Xx, Y, w: .0125, h: .0095, d: .0135, b: .001, shape: 'box', when: () => this.lampOn(k) }); } return out; },
  reachable: (id, S) => /^door[LR]\.sill/.test(id) ? S.door[id[4]] : /^seat[LR]\.(recline|slide|lumbar)/.test(id) ? S.door[id[4]] : id.startsWith('bin.') ? S.armrest : /^roof\.vanity/.test(id) ? S.visor[id.slice(-1)] : true,
  reveal(id, car) { if (id.startsWith('sy.') && id !== 'sy.screen' && !region(id, car.S, car.cab)) car.do('page', pageOf[id] || (/^sy\.tab/.test(id) ? 'audio' : id === 'sy.homebtn' ? 'audio' : 'home')); if (id === 'sy.back' && !region(id, car.S, car.cab)) car.do('page', 'sources'); if (id.startsWith('gd.')) { if (!region(id, car.S, car.cab)) car.do('view', id); } else if (/^(g|lamp)\./.test(id) && car.S.ign === 'off') car.do('mainMenu', 0); },
  viewFor(id, cab, car, tall) { const at = a => V(...a), sc = cab.meta.screens; if (id.startsWith('sy.')) return { eye: V(.02, .955, -.03), at: V(.455, .775, 0), fov: tall ? 36 : 40 };
    if (id === 'g.info' || id === 'g.odo' || id === 'g.gear' || id.startsWith('gd.') || (id.startsWith('lamp.') && LAMPS[id.slice(5)][0] === 'S')) return { eye: V(.13, 1.045, -.385), at: V(.585, id === 'g.gear' || id.startsWith('lamp.') ? .882 : .912, -.385), fov: 17 }; if (/^g\./.test(id) || id.startsWith('lamp.')) { const q = /tach|cool|redl/.test(id) || LAMPS[id.slice(5)]?.[0] === 'L' ? -.505 : -.265; return { eye: V(.13, 1.045, -.385), at: V(.60, .892, q), fov: 17 }; }
    const v = cab.meta.views?.[id]; if (!v) return null; const out = { eye: at(v.slice(0, 3)), at: at(v.slice(3, 6)), fov: v[6] }; const q = /^doorR|\.Rp$/.test(id) ? 'R' : 'L'; if (/^(door[LR]|window|mirror)\./.test(id) && !/sill/.test(id) && car.D[q].ang > 0) { const n = car.D[q].node, p = n.position; for (const k of ['eye', 'at']) out[k].sub(p).applyQuaternion(n.quaternion).add(p); } return out; },
  // getting in: beside the open door, through it, under the roof, into the seat
  entry: [{ p: [-.66, 1.50, -2.70], l: [.10, .92, -.50] }, { p: [-.44, 1.27, -1.58], l: [.24, .92, -.42], dt: .78 }, { p: [-.33, 1.095, -.84], l: [.46, .90, -.40], dt: .72 }], exitLook: [.30, .86, -1.7],
  doorView: { p: [-.62, 1.66, -5.0], pt: [-.75, 2.0, -7.0], t: [.10, .60, -.95] },
  extView: { 'ext.ponyL': { p: [-.35, 1.85, -4.3], t: [.05, .35, -1.35], f: 34, far: 1.5 }, 'ext.ponyR': { p: [-.35, 1.85, 4.3], t: [.05, .35, 1.35], f: 34, far: 1.5 }, 'ext.exhaust': { p: [-4.0, .62, -1.55], t: [-2.25, .34, -.55], f: 28, far: 1.5 }, under: { p: [-4, .7, -2], t: [-2, .35, 0], f: 30 } },
  joint: [-2, .3, 0], xray: () => [],
};

/* ---- welcome lighting: a real projection from under each mirror onto the garage floor. It lights the floor's own texture, so nothing floats. ---- */
function ponyLight(G, body) {
  const mat = G.floorOver.material, tex = new THREE.TextureLoader().load('/assets/cabin-mus/pony_light.webp?v=2'); tex.anisotropy = 8; const U = { uPony: { value: tex }, uPj: { value: [new THREE.Matrix4(), new THREE.Matrix4()] }, uPk: { value: new THREE.Vector2() } };
  mat.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vFw;').replace('#include <project_vertex>', '#include <project_vertex>\nvFw = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vFw; uniform sampler2D uPony; uniform mat4 uPj[2]; uniform vec2 uPk; float ph(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float pn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(ph(i), ph(i + vec2(1., 0.)), f.x), mix(ph(i + vec2(0., 1.)), ph(i + vec2(1., 1.)), f.x), f.y); }').replace('#include <opaque_fragment>', `
      for (int i = 0; i < 2; i++) { float k = i == 0 ? uPk.x : uPk.y; if (k > 0.) { vec4 q = i == 0 ? uPj[0] * vec4(vFw, 1.) : uPj[1] * vec4(vFw, 1.); vec2 u = q.xy / q.w + .5; if (q.w > 0. && u.x > 0. && u.x < 1. && u.y > 0. && u.y < 1.) { vec3 m = texture2D(uPony, u).rgb; float edge = smoothstep(0., .16, u.x) * smoothstep(1., .84, u.x) * smoothstep(0., .16, u.y) * smoothstep(1., .84, u.y);
        // the light is brightest under the lens axis and picks up the floor's own grain
        vec2 f = vFw.xz; float grain = .50 + .34 * pn(f * 70.) + .22 * pn(f * 210.) + .20 * clamp(diffuseColor.g * 260., 0., 1.4), hot = 1. - .55 * smoothstep(.04, .42, length((u - .5) * vec2(1., .8)));
        outgoingLight += vec3(.96, .98, 1.) * k * (m.r * m.r * .40 * grain * hot + m.g * .016 * edge) * (1. / (.50 + .50 * q.w * q.w)); } } }\n#include <opaque_fragment>`); }; mat.customProgramCacheKey = () => 'ponyfloor'; mat.needsUpdate = true;
  const P = V(), T = V(), d = V(), r = V(), u = V(), q = new THREE.Quaternion(), F = 1.27, M4 = new THREE.Matrix4();
  // lens position and aim are fixed to the mirror, so the picture swings with the door
  const L = { L: { p: V(.02, -.055, -.10), aim: V(-.40, -.94, -.47), r: V(-1, 0, 0) }, R: { p: V(.02, -.055, .10), aim: V(-.40, -.94, .47), r: V(1, 0, 0) } };
  return { U, set(k) { U.uPk.value.set(k, k); }, update() { for (const [i, s] of ['L', 'R'].entries()) { const n = body.getObjectByName('mirror_' + s); n.updateWorldMatrix(true, false); P.copy(L[s].p).applyMatrix4(n.matrixWorld); n.getWorldQuaternion(q); d.copy(L[s].aim).normalize().applyQuaternion(q); r.copy(L[s].r).applyQuaternion(q); r.addScaledVector(d, -r.dot(d)).normalize(); u.copy(r).cross(d).normalize(); if (T.set(0, 0, s === 'L' ? 1 : -1).applyQuaternion(q).dot(u) < 0) u.negate();
      const e = U.uPj.value[i].elements, a = F, b = F * 1.5; for (const [row, v, k] of [[0, r, a], [1, u, b], [2, d, 0], [3, d, 1]]) { e[row] = v.x * k; e[row + 4] = v.y * k; e[row + 8] = v.z * k; e[row + 12] = -v.dot(P) * k; } } }, centre(s) { const n = body.getObjectByName('mirror_' + s); P.copy(L[s].p).applyMatrix4(n.matrixWorld); n.getWorldQuaternion(q); d.copy(L[s].aim).normalize().applyQuaternion(q); return P.clone().addScaledVector(d, -P.y / d.y); }, M4 };
}

export async function init(G) {
  const root = G.CARS.mustang, body = root.children[0]; const snd = createSounds(), engine = createEngine(snd), car = createCar(G, snd, engine), pony = ponyLight(G, body); cfg.lampOn = k => car.lampOn(k); cfg.carRef = car; let X = null, cab = null, mirrors = null, awaySince = 0, sceneKey = '';
  const glass = {}; for (const [q, s] of [['L', -1], ['R', 1]]) { const n = body.getObjectByName('mglass_' + q); n.updateWorldMatrix(true, true); let m = null; n.traverse(o => { if (o.isMesh) m = o; }); glass[q] = { node: n, mesh: m, s }; }
  function mirrorAim() { for (const q of ['L', 'R']) { const m = car.S.mir[q], g = glass[q], k = m.join(); if (g.k === k) continue; g.k = k; g.node.rotation.set(0, -m[0] * .035 + g.s * .0, m[1] * .030); } } car.listeners.add(mirrorAim);
  cab = await loadCabin(G, { quality: G.isMobile ? .6 : 1 }); car.attach(cab);
  // inside mirror and both door mirrors show the garage behind the car while someone is sitting in it
  function makeMirrors() { mirrors = new Mirrors(G); const inner = []; cab.group.traverse(o => { if (o.isMesh && o.material.name === 'cabin_mirror') inner.push(o); }); mirrors.add(inner, cab.group, V(.10, 1.19, 0), { fov: 74, size: G.isMobile ? 420 : 840 }); for (const q of ['L', 'R']) mirrors.add([glass[q].mesh], body, V(.18, 1.01, q === 'L' ? -1.10 : 1.10), { fov: 58, size: G.isMobile ? 320 : 640, yaw: q === 'L' ? -.20 : .20 }); } makeMirrors();
  // night: the showroom lighting comes down so the dash, the ambient colour and the pony take over
  const strips = []; G.scene.traverse(o => { if (o.isMesh && !o.userData.car && o.material?.isMeshBasicMaterial && !o.material.map) strips.push([o.material, o.material.color.clone()]); }); const env0 = G.scene.environmentIntensity; let nightWas = 0; const applyNight = k => { if (k === nightWas) return; nightWas = k; G.scene.environmentIntensity = env0 * (1 - .80 * k); for (const [m, c] of strips) m.color.copy(c).multiplyScalar(1 - .76 * k); };
  function show() { awaySince = 0; if (!X) { X = createExplorer(G, cfg, car, snd); api.explorer = X; X.attach(cab); setTimeout(() => (window.requestIdleCallback || (f => f()))(() => X.live && X.hood?.load()), G.isMobile ? 6000 : 3000); } X.arrive(); }
  function hide() { if (X) X.leave(); car.S.night = false; awaySince = performance.now(); }
  G.onPre((now, dt) => { if (X?.live && G.getMode() === 'mustang') { X.frame(now, dt); const seated = X.inCar, S = car.S; mirrors.set(seated); if (seated) { const k = [S.door.L, S.door.R, S.lights, S.hazard, car.blink, S.map.L, S.map.R, S.seat.L.recline, S.seat.R.recline, S.night, Math.round(nightWas * 4), G.lightsOn()].join(); mirrors.step(now, k !== sceneKey); sceneKey = k; } } else { mirrors.set(false); if (X) X.hood?.step(Math.min(dt, 100) / 1000); if (root.visible) car.tick(now, Math.min(dt, 100) / 1000); else car.nightK = Math.max(0, (car.nightK || 0) - dt / 900); }
    const k = root.visible && !api.held ? car.pony : 0; pony.set(k); if (k > 0) pony.update(); applyNight(car.nightK || 0); if (awaySince && now - awaySince > 2600 && !root.visible && !hide.done) { hide.done = true; X?.setLive(false); car.settle(); X?.hood?.snap(0); } if (!awaySince) hide.done = false; });
  addEventListener('gb:lights', e => { car.lights(e.detail); });
  const api = { car, cfg, explorer: null, get cab() { return cab; }, snd, engine, pony, glass, get mirrors() { return mirrors; }, held: false, applyNight,
    mode(m) { if (m === 'mustang') show(); else if (X?.live && awaySince === 0) hide(); }, suspend(v) { api.held = v; if (v) { X?.leave(); X?.hood?.snap(0); car.settle(); } else if (G.getMode() === 'mustang' && X && !X.live) X.arrive(); },
    exploring: () => !!X?.live && (X.mode !== 'orbit' || !!X.hover || performance.now() - (G.tapTaken || 0) < 60) };
  G.track ??= (e, p) => window.GB?.track?.(e, p);
  return api;
}
