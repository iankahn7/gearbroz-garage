// Andre's BRZ in the garage: loads the cabin when the car is first shown and wires it to the shared explore engine.
import * as THREE from 'three';
import { DATA, AREAS, GUIDE } from '/assets/js/explore/brz-data.js';
import { createCar } from '/assets/js/explore/brz-car.js';
import { createSounds } from '/assets/js/explore/sounds.js';
import { createExplorer } from '/assets/js/explore/explore.js';
import { Mirrors } from '/assets/js/explore/mirrors.js';
import { BAY } from '/assets/js/explore/brz-bay.js';
import { CL, CLUSTER_AREAS, starAreas } from '/assets/js/explore/brz-displays.js';

const V = (...a) => new THREE.Vector3(...a), EYE = [-.30, 1.068, -.366];
/* ---- screens: pixel regions in metres from the middle of the glass ---- */
const PAGES = ['home', 'radio', 'media', 'phone', 'apps', 'starlink', 'mysubaru', 'settings', 'car', 'sound', 'maintenance', 'climate'];
const pageOf = {}; for (const page of PAGES) for (const a of starAreas({ star: { page, band: 0, eq: [0, 0, 0, 0] } })) pageOf[a.id] ??= page;
const shape = (a, s) => a.r ? { screen: 'cluster', x: (a.x - CL.x - CL.w / 2) * s, y: -(a.y - CL.y - CL.h / 2) * s, w: a.r * 2 * s, h: a.r * 2 * s, disc: true } : { screen: 'cluster', x: (a.x - CL.x - CL.w / 2) * s, y: -(a.y - CL.y - CL.h / 2) * s, w: a.w * s, h: a.h * s };
function region(id, S, cab) { if (!cab) return null; if (id.startsWith('cl.') || id.startsWith('lamp.')) { const s = cab.meta.screens.cluster.w / CL.w, a = CLUSTER_AREAS.find(q => q.id === id && (!q.if || q.if(S))) || CLUSTER_AREAS.find(q => q.id === id); return a ? shape(a, s) : null; }
  if (id === 'st.screen') { const s = cab.meta.screens.star; return S.ign === 'off' || S.star.off ? { screen: 'star', x: 0, y: 0, w: s.w, h: s.h } : null; }
  if (id.startsWith('st.')) { if (S.ign === 'off' || S.star.off) return null; const a = starAreas(S).find(q => q.id === id), s = cab.meta.screens.star.w / 1024; return a ? { screen: 'star', x: (a.x + a.w / 2 - 512) * s, y: -(a.y + a.h / 2 - 307) * s, w: a.w * s, h: a.h * s } : null; } return null; }

const quick = [
  { name: 'Gauges', p: [.055, .950, -.366], pt: [-.16, 1.019, -.366], t: [.437, .840, -.366], f: 42 }, { name: 'Steering wheel', p: [-.24, .96, -.366], t: [.18, .80, -.366], f: 52 }, { name: 'Center stack', p: [-.02, .93, -.04], t: [.43, .715, 0], f: 48, pt: [-.10, .95, -.03] }, { name: 'Shifter and console', p: [-.17, .98, -.10], t: [.13, .54, -.01], f: 52 },
  { name: 'Driver’s door', p: [-.10, .97, -.40], t: [.09, .69, -.70], f: 54 }, { name: 'Passenger’s door', p: [-.08, .97, .38], t: [.10, .69, .70], f: 54 }, { name: 'Footwell', p: [-.02, .70, -.34], t: [.60, .40, -.35], f: 62 }, { name: 'Lower dash', p: [.02, .80, -.52], t: [.43, .70, -.58], f: 46 },
  { name: 'Seat adjustments', p: [.27, .62, -.44], t: [-.20, .36, -.60], f: 62 }, { name: 'Roof', p: [-.20, .98, -.10], t: [.03, 1.22, 0], f: 58 }, { name: 'Passenger area', p: [-.30, 1.06, .366], t: [.45, .80, .36], f: 60 }, { name: 'Rear seats', p: [-.16, 1.06, 0], t: [-1.0, .62, 0], f: 60 } ];

export const cfg = {
  car: 'brz', data: DATA, areas: AREAS, guide: GUIDE, eye: EYE, pitch0: -.17, driverZ: -1, polar: Math.PI / 2 - .06, placeholder: 'gb_light_grey', sitLabel: 'Sit in driver’s seat', outsideHint: 'Tap the hood, a carbon part, an exhaust tip or a door handle',
  bay: BAY, tools: [{ id: 'hood', where: 'o', label: () => cfg.hoodApi?.wanted ? 'Close hood' : 'Open hood', icon: () => 'hood', aria: () => cfg.hoodApi?.wanted ? 'Close the hood' : 'Open the hood and look at the engine', run: (car, x) => x.hoodToggle() }],
  order: Object.keys(DATA), views: quick, region,
  ext: { hood: 'ext.hood', splitter: 'ext.splitter', skirt_L: 'ext.skirtL', skirt_R: 'ext.skirtR', diffuser: 'ext.diffuser', spoiler: 'ext.duckbill', tip_L: 'ext.tipL', tip_R: 'ext.tipR', exhaust: 'ext.tipL', handle_L: 'ext.handleL', handle_R: 'ext.handleR' },
  regionAt(screen, x, y, S, grow) { if (screen === 'star') { const s = 1024 / this.S.star.w, px = x * s + 512, py = 307 - y * s; let best = null, bd = 1e9; for (const a of starAreas(S)) { const dx = Math.max(a.x - px, 0, px - a.x - a.w), dy = Math.max(a.y - py, 0, py - a.y - a.h), d = Math.hypot(dx, dy); if (d < bd) { bd = d; best = a; } } return S.ign === 'off' || S.star.off ? 'st.screen' : bd < 14 * grow ? best.id : null; }
    const s = CL.w / this.S.cluster.w, px = x * s + CL.w / 2 + CL.x, py = CL.h / 2 - y * s + CL.y; let best = null, ba = 1e9; for (const a of CLUSTER_AREAS) { if (a.if && !a.if(S)) continue; if (a.lamp && !this.lampOn(a.lamp)) continue; const dx = Math.abs(px - a.x), dy = Math.abs(py - a.y), g = a.lamp ? 1.15 * grow : 1; if (a.r ? Math.hypot(dx, dy) < a.r : dx < a.w / 2 * g && dy < a.h / 2 * g) { const area = a.r ? a.r * a.r * 4 : a.w * a.h; if (area < ba) { ba = area; best = a.id; } } } return best; },
  extras(cab, body) { this.S = cab.meta.screens; const X = V(0, 0, 1), out = []; for (const [q, s] of [['L', -1], ['R', 1]]) out.push({ id: 'rear.' + q, node: cab.group, o: V(-1.02, .60, s * .30), X, Y: V(-.35, .94, 0).normalize(), w: .40, h: .46, d: .10, b: .10, shape: 'box' });
    for (const q of ['L', 'R']) { const b = cab.bsd[q]; out.push({ id: 'bsd.' + q, node: b.node, o: b.o.clone(), X: b.X.clone(), Y: b.Y.clone(), w: .034, h: .034, d: .012, b: .004, shape: 'box' }); } return out; },
  reachable: (id, S) => !/^console\.(cup|aux|usb)/.test(id) && !/^glovebox\.(outlet|tpms)/.test(id) && !/^roof\.vanity/.test(id) ? true : id.startsWith('console') ? S.lid.L || S.lid.R : id.startsWith('glovebox') ? S.glove : S.visor[id.slice(-1)],
  reveal(id, car) { if (id.startsWith('st.') && id !== 'st.screen') { const p = pageOf[id]; if (car.S.ign !== 'on' && car.S.ign !== 'run') car.do('page', p || 'home'); else if (!region(id, car.S, car.cab)) car.do('page', p); } if (id.startsWith('cl.') || id.startsWith('lamp.')) { if (!car.on()) car.do('info', 0); if ((id === 'cl.track' || id === 'cl.gear') && !car.S.track) car.do('track'); } },
  viewFor(id, cab, car, tall) { const v = cab.meta.views?.[id]; const at = a => V(...a); if (id.startsWith('st.')) return { eye: V(.03, .885, -.02), at: V(.395, .782, 0), fov: tall ? 34 : 38 }; if (id.startsWith('lamp.')) { const r = region(id, car.S, cab), c = cab.meta.screens.cluster, X = at(c.X), Y = at(c.Y); return { eye: V(.10, .945, -.366), at: at(c.o).addScaledVector(X, c.w / 2 + r.x).addScaledVector(Y, c.h / 2 + r.y), fov: 22 }; }
    if (id.startsWith('bsd.')) { const b = cab.bsd[id.slice(-1)]; return { eye: id === 'bsd.L' ? V(...EYE) : V(-.30, 1.068, .10), at: b.o.clone().add(b.node.position), fov: 13 }; }
    if (id.startsWith('cl.')) return tall ? { eye: V(-.16, 1.019, -.366), at: V(.437, .838, -.366), fov: 41 } : { eye: V(.055, .950, -.366), at: V(.437, .838, -.366), fov: 42 };
    if (!v) return null; const out = { eye: at(v.slice(0, 3)), at: at(v.slice(3, 6)), fov: v[6] }; const q = /^(door|window|mirror|bsd)/.test(id) && /R(p)?$|^doorR/.test(id) && !/^(window\.R$|mirror\.R$)/.test(id) ? 'R' : 'L'; if (/^(door[LR]|window|mirror)\./.test(id) && car.D[q].ang > 0) { const n = car.D[q].node, p = n.position; for (const k of ['eye', 'at']) out[k].sub(p).applyQuaternion(n.quaternion).add(p); } return out; },
  // getting in: beside the open door, through it, under the roof, into the seat
  entry: [{ p: [-.62, 1.42, -2.35], l: [.10, .86, -.50] }, { p: [-.42, 1.20, -1.40], l: [.22, .84, -.42], dt: .75 }, { p: [-.33, 1.035, -.74], l: [.42, .82, -.40], dt: .70 }], exitLook: [.30, .80, -1.5],
  doorView: { p: [-1.55, 1.48, -4.7], pt: [-1.7, 1.75, -6.4], t: [-.05, .72, -.35] },
  extView: { 'ext.splitter': { p: [3.25, .36, -1.35], t: [1.90, .24, -.18], f: 28 }, 'ext.skirtL': { p: [1.75, .46, -2.75], t: [.02, .26, -.82], f: 30, far: 1.7 }, 'ext.skirtR': { p: [1.75, .46, 2.75], t: [.02, .26, .82], f: 30, far: 1.7 }, 'ext.diffuser': { p: [-3.75, .40, -.85], t: [-1.95, .36, 0], f: 28, far: 1.6 }, 'ext.duckbill': { p: [-3.35, 1.16, -1.75], t: [-1.86, .98, 0], f: 28, far: 1.6 }, 'ext.tipL': { p: [-2.95, .47, -1.02], t: [-2.02, .31, -.42], f: 26, far: 1.2 }, 'ext.tipR': { p: [-2.95, .47, 1.02], t: [-2.02, .31, .42], f: 26, far: 1.2 }, under: { p: [-4.1, .74, -1.95], t: [-1.55, .36, 0], f: 28, far: 1.4 } },
  joint: [-1.02, .27, -.02], xray: body => { const r = []; for (const n of ['exhaust', 'tip_L', 'tip_R']) body.getObjectByName(n).traverse(o => o.isMesh && !o.userData.hi && r.push(o)); return r; },
};

export function init(G) {
  const snd = createSounds(), car = createCar(G, snd), root = G.CARS.brz, body = root.children[0]; cfg.lampOn = k => car.lampOn(k); let X = null, cab = null, loading = null, gone = 0, awaySince = 0, mirrors = null, sceneKey = '';
  // blind-spot lights live in the outer edge of each door mirror
  const bsd = {}; for (const [q, s] of [['L', -1], ['R', 1]]) { const door = body.getObjectByName('door_' + q); let glass = null; door.traverse(o => { if (o.isMesh && o.material.name === 'gb_mirror') glass = o; }); glass.updateWorldMatrix(true, false); const inv = door.matrixWorld.clone().invert().multiply(glass.matrixWorld), P = glass.geometry.attributes.position, N = glass.geometry.attributes.normal, n = V(0, 0, 0), lo = V(9, 9, 9), hi = V(-9, -9, -9), v = V(0, 0, 0); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(inv); lo.min(v); hi.max(v); n.add(v.clone().fromBufferAttribute(N, i).transformDirection(inv)); } n.normalize(); if (n.x > 0) n.negate();
    const Y = V(0, 1, 0).addScaledVector(n, -n.y).normalize(), Xx = Y.clone().cross(n).normalize(), c = lo.clone().add(hi).multiplyScalar(.5), o = c.clone().addScaledVector(Xx, (s < 0 ? -1 : 1) * .070).addScaledVector(Y, .030); const cv = document.createElement('canvas'); cv.width = cv.height = 64; const g = cv.getContext('2d'); g.strokeStyle = g.fillStyle = '#ffa21a'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(14, 46); g.lineTo(18, 32); g.lineTo(44, 32); g.lineTo(50, 46); g.closePath(); g.stroke(); for (const r of [10, 19]) { g.beginPath(); g.arc(32, 28, r, -2.5, -.6); g.stroke(); } const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(.020, .020), new THREE.MeshBasicMaterial({ map: t, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); m.matrixAutoUpdate = false; m.userData.cabin = m.userData.car = true; m.visible = false; bsd[q] = { node: door, o, X: Xx, Y, light: m, n, glass, aim: new THREE.Quaternion().setFromUnitVectors(n, V(-.99, -.035, s * .13).normalize().sub(c.clone().add(door.position).sub(V(...EYE)).normalize()).normalize()), c, base: inv.clone(), up: door.matrixWorld.clone().invert().multiply(glass.parent.matrixWorld).invert() }; door.add(m); m.matrix.makeBasis(Xx, Y, n).setPosition(o.clone().addScaledVector(n, .0022)); }
  car.listeners.add(S => { for (const q of ['L', 'R']) bsd[q].light.visible = !!S.bsd[q]; mirrorAim(); });

  async function ensure() { if (cab || loading) return loading; loading = (async () => { const m = await import('/assets/js/explore/brz-cabin.js'); const c = await m.load(G, { quality: G.isMobile ? .6 : 1 }); if (gone) { c.dispose(); return; } cab = c; cab.bsd = bsd; car.attach(cab); X?.attach(cab); makeMirrors(); })().catch(e => console.warn('[brz cabin]', e)).finally(() => { loading = null; }); return loading; }
  // inside mirror, vanity mirrors and both door mirrors show the garage behind the car while someone is sitting in it
  function makeMirrors() { mirrors = new Mirrors(G); const inner = []; cab.group.traverse(o => { if (o.isMesh && o.material.name === 'cabin_mirror') inner.push(o); }); mirrors.add(inner, cab.group, V(.10, 1.10, 0), { fov: 74, size: G.isMobile ? 420 : 840 }); for (const q of ['L', 'R']) mirrors.add([bsd[q].glass], body, V(.18, .96, q === 'L' ? -.96 : .96), { fov: 58, size: G.isMobile ? 320 : 640, yaw: q === 'L' ? -.20 : .20 }); }
  function mirrorAim() { for (const q of ['L', 'R']) { const b = bsd[q], m = car.S.mir[q], k = m.join(); if (b.k === k) continue; b.k = k; const T = (v, s) => new THREE.Matrix4().makeTranslation(v.x * s, v.y * s, v.z * s); b.glass.matrixAutoUpdate = false; b.glass.matrix.copy(b.up).multiply(T(b.c, 1)).multiply(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, -m[0] * .035, m[1] * .030)).multiply(b.aim))).multiply(T(b.c, -1)).multiply(b.base); b.glass.matrixWorldNeedsUpdate = true; } }
  function show() { gone = 0; awaySince = 0; if (!X) { X = createExplorer(G, cfg, car, snd); api.explorer = X; setTimeout(() => (window.requestIdleCallback || (f => f()))(() => X.live && X.hood?.load()), G.isMobile ? 6000 : 3000); } if (cab && X.cab !== cab) X.attach(cab); X.arrive(); ensure(); }
  function hide() { if (X) X.leave(); awaySince = performance.now(); }
  function unload() { if (!cab) return; mirrors?.dispose(); mirrors = null; X?.detach(); car.detach(); cab.dispose(); cab = null; }
  G.onPre((now, dt) => { if (X?.live && G.getMode() === 'brz') { X.frame(now, dt); if (mirrors) { const seated = X.inCar, S = car.S; mirrors.set(seated); if (seated) { const k = [S.trunk, S.door.L, S.door.R, S.lights, S.hazard, car.blink, S.dome, S.map.L, S.map.R, S.seat.L.fold, S.seat.R.fold, G.lightsOn()].join(); mirrors.step(now, k !== sceneKey); sceneKey = k; } } } else { X?.hood?.step(Math.min(dt, 100) / 1000); if (root.visible) car.tick(now, Math.min(dt, 100) / 1000); }
    // a minute after the visitor has moved on, the cabin gives its memory back
    if (awaySince && now - awaySince > 2600 && !root.visible) { if (X) X.setLive(false); if (now - awaySince > 60000) { awaySince = 0; unload(); X?.hood?.snap(0); X?.bayDrop(); X?.hood?.unload(); } else if (!hide.done) { hide.done = true; car.settle(); X?.hood?.snap(0); } } if (!awaySince) hide.done = false; });
  addEventListener('gb:lights', e => { car.lights(e.detail); });
  mirrorAim(); const api = { car, cfg, explorer: null, get cab() { return cab; }, ensure, unload, snd, bsd, get mirrors() { return mirrors; },
    // called by the garage when the picked car changes, before the camera starts to move
    mode(m) { if (m === 'brz') show(); else if (X?.live && awaySince === 0) hide(); if (m === 'both') { ensure(); } },
    // everything shut and still, for MECH MODE
    suspend(v) { if (v) { X?.leave(); X?.hood?.snap(0); car.settle(); } else if (G.getMode() === 'brz' && X && !X.live) X.arrive(); } };
  G.track = (e, p) => window.GB?.track?.(e, p);
  api.exploring = () => !!X?.live && (X.mode !== 'orbit' || !!X.hover || performance.now() - (G.tapTaken || 0) < 60);
  if (G.getMode() !== 'mustang') api.mode(G.getMode()); return api;
}
