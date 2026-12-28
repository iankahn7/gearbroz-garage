// Ignition: start either car in the garage, hear it, rev it and watch the winter exhaust. This file owns the one engine state per car and hands it to everything else:
// sound, vapour, vibration, both cabins, the open hood and Mechanic mode. See scripts/ignition/README.md.
import * as THREE from 'three';
import { createEngine } from '/assets/js/ignition/sim.js';
import { createAudio } from '/assets/js/ignition/audio.js';
import { createVapor } from '/assets/js/ignition/vapor.js';
import { createDrips } from '/assets/js/ignition/drips.js';
import { createShake } from '/assets/js/ignition/shake.js';
import { createUI, F2C } from '/assets/js/ignition/ui.js';
import { CARS, perspective } from '/assets/js/ignition/cars.js';

const clamp = (v, a, b) => v < a ? a : v > b ? b : v, ez = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, D2R = Math.PI / 180;
export function init(G) {
  const light = G.isMobile, calm = matchMedia('(prefers-reduced-motion:reduce)').matches, cam = G.camera, C = G.controls, cv = G.renderer.domElement, A = createAudio({ light }), V = createVapor(G, { light }), DR = createDrips(G), E = {}, SH = {}, W = { T: F2C(15), rh: .55, speed: .4, dir: 150 }, now0 = performance.now();
  try { const s = JSON.parse(localStorage.getItem('gb-ignition') || '{}'); if (s.vol) for (const k of ['master', 'exhaust', 'mech']) if (s.vol[k] >= 0) A.vol[k] = clamp(s.vol[k], 0, 1); if (s.wx && s.wx.T > -31 && s.wx.T < 45) Object.assign(W, s.wx); } catch (e) {}
  let ui = null, battle = null, busy = '', arm = 0, key = 0, pad = 0, mode = G.getMode(), last = 0, camId = '', path = null, film = false, robotWas = false, mech = null, waitStart = null, env0 = 0; const kept = { min: C.minDistance, max: C.maxDistance, pol: C.maxPolarAngle };
  const track = (e, p) => window.GB?.track?.(e, p), car = id => id === 'brz' ? G.brz : G.mus, X = () => car(mode === 'both' ? 'mustang' : mode)?.explorer, main = () => mode === 'both' ? null : mode, save = () => { try { localStorage.setItem('gb-ignition', JSON.stringify({ vol: { master: A.vol.master, exhaust: A.vol.exhaust, mech: A.vol.mech }, wx: W })); } catch (e) {} };
  for (const id in CARS) { const e = E[id] = createEngine(id, { ambient: W.T }); SH[id] = createShake(G, id, e, { calm }); e.on((n, _, d) => { A.event(n, e); const c = car(id)?.car; if (!(n === 'key' && d?.skipKey)) c?.engineSays?.(n); if (n === 'fire') track('engine_start', { car: id, kind: e.kind }); if (n === 'crank' || n === 'run' || n === 'off') ui?.say(n === 'crank' ? CARS[id].name + ' starting' : n === 'run' ? CARS[id].name + ' running' : CARS[id].name + ' off'); }); }

  /* ================= weather ================= */
  function weather() { V.W.T = W.T; V.W.rh = W.rh; const a = W.dir * D2R; V.W.wind[0] = Math.cos(a) * W.speed; V.W.wind[2] = -Math.sin(a) * W.speed; for (const id in E) E[id].weather(W.T); }   // told standing behind the car: 0 comes from behind, 90 from the right, 180 from the front
  weather();

  /* ================= the button ================= */
  // everything that can be ready before the first press is: the sounds that open a start, the noise and the shader
  let primed = {}; function prime(id) { if (primed[id]) return; primed[id] = true; const go = () => { V.prepare(); if (G.CARS[id].visible) SH[id].prepare(); A.load(id, 0).catch(() => { primed[id] = false; }); }; (window.requestIdleCallback || (f => setTimeout(f, 200)))(go, { timeout: 4000 }); }
  function press(id) { A.unlock(); prime(id); A.press(id); navigator.vibrate?.(9); }
  async function start(id, opt = {}) { const e = E[id]; if (e.fired || e.state === 'key' || e.state === 'crank') return false; A.unlock(); V.prepare(); if (!A.ready(id)) { const k = ++arm; busy = id; await Promise.race([A.load(id, 0).catch(() => {}), new Promise(r => setTimeout(r, 4500))]); if (k !== arm) return false; busy = ''; } if (!opt.any && G.getMode() !== id && G.getMode() !== 'both') return false; A.load(id, 1).catch(() => {}); return e.start(opt); }
  const stop = id => { arm++; busy = ''; E[id].stop(); if (E[id].kind) track('engine_stop', { car: id }); };
  const toggle = id => { if (busy === id) { arm++; busy = ''; return; } const e = E[id]; if (e.alive && e.state !== 'stopping') stop(id); else start(id); };
  const pedalOf = () => Math.max(pad, key);

  /* ================= cameras ================= */
  const LIST = [{ id: 'rear34', n: 'Low rear three-quarter' }, { id: 'rear', n: 'Direct rear' }, { id: 'tip', n: 'Exhaust tip close-up' }, { id: 'ground', n: 'Ground level' }, { id: 'orbit', n: 'Slow orbit' }, { id: 'bay', n: 'Engine bay' }, { id: 'seat', n: 'Driver’s seat' }];
  const tall = () => innerHeight > innerWidth, off = id => G.CARS[id].position;
  function pose(id, k) { const c = CARS[id].cams[k], o = off(id), p = new THREE.Vector3(...c[0]), t = new THREE.Vector3(...c[1]); let f = c[2]; if (tall()) { const s = k === 'tip' ? 1.12 : k === 'ground' ? 1.2 : 1.42; p.sub(t).multiplyScalar(s).add(t); f = k === 'tip' ? 44 : 50; } return { p: p.add(o), t: t.add(o), f }; }
  // an exhaust camera may come closer and lower than the ordinary view allows. The usual limits return as soon as the visitor goes back
  function free(v) { if (v) { C.minDistance = .55; C.maxPolarAngle = 1.70; } else { C.minDistance = kept.min; C.maxPolarAngle = kept.pol; } }
  function fly(keys, done) { C.autoRotate = false; path = { keys, t: 0, done, f0: cam.fov, p0: cam.position.clone(), t0: C.target.clone() }; }
  function halt() { if (!path) return; path = null; }
  function step(dt) { if (!path) return; const q = path; q.t += dt; let i = 0, t = q.t; while (i < q.keys.length && t >= q.keys[i].d) { t -= q.keys[i].d; i++; } const end = i >= q.keys.length, b = q.keys[end ? q.keys.length - 1 : i], a = end ? b : i ? q.keys[i - 1] : { p: q.p0, t: q.t0, f: q.f0 }, u = end ? 1 : (b.soft ? sine : ez)(t / b.d);
    // swing round the car instead of cutting through it
    const o = b.t, r0 = a.p.clone().sub(o), r1 = b.p.clone().sub(o), A0 = Math.atan2(r0.z, r0.x), A1 = Math.atan2(r1.z, r1.x), da = Math.atan2(Math.sin(A1 - A0), Math.cos(A1 - A0)), d0 = Math.hypot(r0.x, r0.z), d1 = Math.hypot(r1.x, r1.z), an = A0 + da * u, out = Math.abs(da) > .7 ? Math.sin(u * Math.PI) * Math.max(0, 4.4 - Math.min(d0, d1)) : 0, d = d0 + (d1 - d0) * u + out;
    cam.position.set(o.x + Math.cos(an) * d, o.y + r0.y + (r1.y - r0.y) * u + out * .12, o.z + Math.sin(an) * d); C.target.lerpVectors(a.t, b.t, u); cam.fov = a.f + (b.f - a.f) * u; cam.updateProjectionMatrix(); cam.lookAt(C.target); if (end) { path = null; q.done?.(); } }
  const sine = t => .5 - .5 * Math.cos(Math.PI * t);
  function home() { camId = ''; halt(); const c = G.cams()[mode === 'both' ? 'both' : 'single']; const k = { p: new THREE.Vector3(...c[0]), t: new THREE.Vector3(...c[1]), f: G.baseFov(), d: calm ? .01 : 1.5 }; fly([k], () => free(false)); }
  // back to the plain view first if the visitor is in the seat or over the engine
  async function outside() { const x = X(); if (!x || x.mode === 'orbit') return true; if (x.mode === 'bay' || x.staging) x.bayShut(); else x.exit(); for (let i = 0; i < 90 && x.mode !== 'orbit'; i++) { await new Promise(r => setTimeout(r, 60)); if (x.mode === 'close') x.exit(); } return x.mode === 'orbit'; }
  async function go(k) { const id = main(); if (!id) return; if (k === 'seat') { camId = ''; halt(); free(false); await outside(); X()?.enter(); return; } if (k === 'bay') { camId = ''; halt(); free(false); if (X()?.mode === 'seat') await outside(); X()?.bayOpen(); return; } if (!await outside()) return; camId = k; free(true); track('exhaust_camera', { view: k }); if (k === 'orbit') { const b = pose(id, 'rear34'); fly([{ ...b, d: calm ? .01 : 1.6 }], () => { C.autoRotate = !calm; C.autoRotateSpeed = .9; }); return; } fly([{ ...pose(id, k), d: calm ? .01 : 1.6 }]); }
  // the whole show: cool it down, stand behind it, start it, drift round to the side as the plume builds
  async function watch() { const id = main(); if (!id) return; const e = E[id]; A.unlock(); prime(id); V.prepare(); const load = A.load(id, 0).catch(() => {}); if (!await outside()) return; const k = ++arm; busy = id; if (e.alive) { e.stop(); while (e.alive && k === arm) await new Promise(r => setTimeout(r, 60)); } if (k !== arm) return; e.cool(); camId = 'watch'; free(true); const a = pose(id, 'watch'), b = pose(id, 'rear34'); let there = false; fly([{ ...a, d: calm ? .01 : 1.7 }], () => { there = true; }); track('watch_cold_start', { car: id });
    await Promise.race([load, new Promise(r => setTimeout(r, 6000))]); while (!there && camId === 'watch' && k === arm) await new Promise(r => setTimeout(r, 40)); if (k !== arm) return; busy = ''; if (camId === 'watch' && there && !calm) { waitStart = { id, at: () => { if (camId === 'watch') fly([{ ...a, d: .01 }, { ...a, d: 2.6, soft: true }, { ...b, d: 11, soft: true }], () => { if (camId === 'watch') { C.autoRotate = true; C.autoRotateSpeed = .35; } }); } }; } A.load(id, 1).catch(() => {}); e.start(); }
  // the visitor always wins: any drag, pinch or wheel takes the camera at once
  for (const n of ['pointerdown', 'wheel', 'touchstart']) cv.addEventListener(n, () => { if (path || camId === 'watch' || camId === 'orbit') { halt(); if (camId === 'watch' || camId === 'orbit') { camId = 'free'; C.autoRotate = false; } waitStart = null; } }, { capture: true, passive: true });
  // leaving through one of the garage's own buttons puts the ordinary camera limits back first
  addEventListener('click', e => { if (camId && e.target.closest?.('.gx-bar button,#gmBtn,#mechBtn,#select button,#select .arrow')) { halt(); camId = ''; free(false); } }, true);

  /* ================= page ================= */
  const H = { press: () => press(main()), toggle: () => toggle(main()), pedal: v => { pad = v; }, nudge: d => { pad = clamp(pad + d, 0, 1); clearTimeout(H.t); H.t = setTimeout(() => { pad = 0; }, 1400); }, cams: () => LIST, cam: () => camId, go, watch, wx: () => W, setWx: v => { Object.assign(W, v); weather(); save(); }, vol: () => ({ ...A.vol, muted: A.muted }), setVol: (k, v) => { A.volume(k, v); if (k === 'master' && A.muted) A.muted = false; save(); }, mute: () => { A.muted = !A.muted; },
    soundNote: () => main() === 'brz' ? 'Modelled from the FA24D’s firing order and exhaust layout. It is not a recording of Andre’s car.' : 'Modelled from the Coyote’s firing order. The balance of its tones is tuned to Ian’s own drive video, but it is not a recording of his car.',
    reset: () => { const id = main(); if (!id) return; const e = E[id]; if (e.alive) { e.stop(); const o = e.on(n => { if (n === 'off' || n === 'kill') { o(); e.cool(); } }); } else e.cool(); ui.say('The engine is cold again'); }, warm: () => { const id = main(); if (id) E[id].warmUp(); }, replay: async () => { const id = main(), e = E[id]; ui.close(); A.unlock(); const k = ++arm; busy = id; e.stop(); while (e.alive && k === arm) await new Promise(r => setTimeout(r, 60)); if (k !== arm) return; e.cool(); await new Promise(r => setTimeout(r, 350)); if (k !== arm) return; busy = ''; start(id); }, filmOff: () => { film = false; ui.film(false); } };
  ui = createUI(H);
  // hold the space bar to rev, unless something on the page needs it for itself
  const typing = t => /^(input|textarea|select)$/i.test(t?.tagName) && t.type !== 'range', mine = t => !t || t === document.body || t === cv || t.closest?.('.ig,.ig-pop,.eb') || (t.closest?.('#select') && true);
  addEventListener('keydown', e => { if (e.code !== 'Space' || e.metaKey || e.ctrlKey || e.altKey || typing(e.target) || mech || !mine(document.activeElement)) return; const on = Object.values(E).some(x => x.state === 'run' || x.state === 'flare'); if (!on) return; e.preventDefault(); if (!e.repeat) key = 1e-3; }, true);
  addEventListener('keyup', e => { if (e.code === 'Space' && key) { e.preventDefault(); key = 0; } }, true); addEventListener('blur', () => { key = pad = 0; });
  document.addEventListener('visibilitychange', () => { A.sleep(document.hidden); key = pad = 0; for (const id in E) E[id].throttle = 0; }); addEventListener('pagehide', () => A.sleep(true)); addEventListener('pageshow', () => A.sleep(document.hidden));

  /* ================= every frame ================= */
  const v3 = new THREE.Vector3(), f3 = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), shown = [];
  const robot = () => !!document.querySelector('#mechBtn')?.matches('.robot,.busy');
  function frame(now, dt0, M) { const dt = Math.min(dt0, 120) / 1000, m = G.getMode(); mech = M || null; const bot = !M && robot(); if (bot && !robotWas) for (const id in E) E[id].kill(); robotWas = bot;
    if (m !== mode) { const was = mode; mode = m; arm++; busy = ''; waitStart = null; if (camId) { camId = ''; halt(); free(false); } ui.release(); key = pad = 0; for (const id in E) if (m !== 'both' && m !== id) E[id].stop(); if (battle) battle.mode(m === 'both'); else if (m === 'both') openBattle(); if (m !== 'both') prime.t = now; ui.close(); void was; }
    if (now - now0 > 2500 && !primed[mode] && mode !== 'both' && !document.hidden && !(light && !A.ctx)) prime(mode);
    for (const id in E) { const c = car(id)?.car; if (c && c.link && !c.linked) { c.linked = true; c.link(E[id]); if (E[id].alive) { c.engineSays('key'); if (E[id].fired) c.engineSays('fire'); } } }
    // the pedal
    key = key ? Math.min(1, key + dt * 3.2) : 0; const one = main(); if (one && !M) { const e = E[one]; e.throttle = pedalOf(); } if (battle?.on && !M) battle.pedals(key); if (M) for (const id in E) E[id].throttle = 0;
    shown.length = 0; for (const id in E) { const e = E[id], root = G.CARS[id]; if (!e.asleep()) e.tick(dt); if (!root.visible && !M && e.alive && m !== 'both' && m !== id) e.kill(); if (waitStart?.id === id && e.state === 'crank') { waitStart.at(); waitStart = null; } const em = V.emit[id]; em.on = !M && root.visible; em.solid = root.visible; em.off[0] = root.position.x; em.off[2] = root.position.z; if (e.alive) shown.push(e); if (!M && root.visible) SH[id].step(dt, car(id)?.explorer?.hood); else SH[id].rest(); }
    if (!M) { step(dt); if (V.count || shown.length) { V.step(dt, shown); lamps(); } DR.step(dt, shown, V.emit); if (V.ready && !G.quality.gtao.enabled && (V.count || shown.length)) V.keepDepth(); V.pass.enabled = V.ready && V.count > 0; }
    if (A.ctx) sound(now / 1000, M); hud(bot, M); }
  function lamps() { const L = []; for (const id in CARS) { const c = car(id)?.car, r = G.CARS[id]; if (!r.visible) continue; const s = c?.S, k = s ? (s.ped?.brake > .5 ? 1 : s.lamps?.park || G.lightsOn() ? .16 : 0) : 0; if (k) for (const l of CARS[id].lamps) L.push([l[0] + r.position.x - .06, l[1], l[2] + r.position.z, l[3] * k * .15]); } V.lamps(L); env0 ||= G.scene.environmentIntensity; V.light(clamp(G.scene.environmentIntensity / env0, .22, 1.1)); }
  function sound(t, M) { if (M) { A.listen({ x: 2.6, y: 1.5, z: .5 }, { x: -.83, y: -.5, z: -.25 }, up); for (const id in E) A.update(E[id], { front: .72, tip: 5, hood: 1, seat: 0, open: 0, fade: M.car === id && M.real ? 1 : 0, tips: CARS[id].tips.slice(0, 1).concat(CARS[id].tips.slice(-1)).map(q => q.p), engine: CARS[id].engine, airbox: CARS[id].airbox }, t); return; }
    cam.updateMatrixWorld(); v3.setFromMatrixPosition(cam.matrixWorld); cam.getWorldDirection(f3); A.listen(v3, f3, up); for (const id in E) { const c = car(id), o = off(id), x = c?.explorer, r = G.CARS[id]; sound.seat ??= {}; const inside = x?.inCar && mode === id && Math.abs(v3.z - o.z) < .95 && Math.abs(v3.x - o.x) < 1.6 ? 1 : 0; const s = sound.seat[id] = (sound.seat[id] ?? inside) + (inside - (sound.seat[id] ?? inside)) * .08; if (s > .02) A.load(id, 2).catch(() => {}); A.update(E[id], perspective(id, { x: v3.x - o.x, y: v3.y, z: v3.z - o.z }, { hood: x?.hood?.s || 0, seat: s < .01 ? 0 : s, open: c?.car?.openness?.() || 0, off: [o.x, 0, o.z], fade: c?.snd?.muted ? 0 : r.visible ? 1 : 0 }), t); } }
  function hud(bot, M) { const id = main(), ok = !!id && !bot && !M && !!G.CARS[id]?.visible; ui.show(ok && !film); if (ok) ui.update(E[id], W, busy === id); else document.body.classList.remove('ig-run'); battle?.frame(bot || !!M); }

  // Inside a headset the garage draws its own picture and either engine, or both, may run. The headset says where the listener is and how far each pedal is down.
  // o: { p, f, u: listener, pedal: {id: 0..1}, seat: id or '', wide: how far this car is from the floor's middle }
  const lp = new THREE.Vector3(); function headset(now, dt0, o) { const dt = Math.min(dt0, 120) / 1000; shown.length = 0;
    for (const id in E) { const c = car(id)?.car; if (c && c.link && !c.linked) { c.linked = true; c.link(E[id]); } }
    for (const id in E) { const e = E[id], root = G.CARS[id], em = V.emit[id]; e.throttle = o.pedal[id] || 0; if (!e.asleep()) e.tick(dt); em.on = root.visible && !o.dry; em.solid = root.visible; em.off[0] = root.position.x; em.off[2] = root.position.z; if (e.alive) shown.push(e); if (root.visible && !o.still) SH[id].step(dt, car(id)?.explorer?.hood); else SH[id].rest(); }
    if (V.count || shown.length) V.step(dt, shown); if (!A.ctx) return; A.listen(o.p, o.f, o.u);
    for (const id in E) { const r = G.CARS[id], c = car(id); lp.copy(o.p); r.worldToLocal(lp); A.update(E[id], perspective(id, lp, { hood: c?.explorer?.hood?.s || 0, seat: o.seat === id ? 1 : 0, open: c?.car?.openness?.() || 0, off: [r.position.x, 0, r.position.z], fade: c?.snd?.muted ? 0 : r.visible ? 1 : 0 }), now / 1000); if (o.seat === id) A.load(id, 2).catch(() => {}); } }

  /* ================= both cars: exhaust battle ================= */
  let battleP = null; const openBattle = () => battleP ??= import('/assets/js/ignition/battle.js').then(b => { battle = b.init(api); battle.mode(mode === 'both'); }).catch(e => { battleP = null; console.warn('[battle]', e); });
  const api = { calm, G, E, A, V, SH, W, ui, H, frame, headset, start, stop, press, toggle, go, watch, home, fly, free, halt, prime, robot, weather, track, get busy() { return busy; }, get camera() { return camId; }, set camera(v) { camId = v; }, get key() { return key; }, get battle() { return battle; }, get path() { return path; }, engine: id => E[id], film(v) { film = v; ui.film(v); } };
  G.onPre((now, dt) => frame(now, dt)); if (mode === 'both') openBattle();
  // seat and bay buttons in the page can be told apart from the garage's own by asking here
  return api;
}
