// The website as a headset experience. Borrows the garage's own renderer, cars, engines and sounds for as long as the session lasts, and hands every one of them back.
import * as THREE from 'three';
import { pick, createGovernor, applyScale, headset, STEPS } from '/assets/js/xr/quality.js';
import { createInput } from '/assets/js/xr/input.js';
import { createPanels, createLabels, createPointers, createBodies } from '/assets/js/xr/ui3.js';
import { createDiag } from '/assets/js/xr/diag.js';

const V = () => new THREE.Vector3();
export const settings = () => { const d = { turn: 'snap', angle: 30, move: 'teleport', seated: false, left: false, haptics: true, vignette: true, diag: false, quality: 'auto' }; try { Object.assign(d, JSON.parse(localStorage.getItem('gb-xr') || '{}')); } catch (e) {} return d; };

export async function run(G, kind, session, { onEnd } = {}) {
  const R = G.renderer, xr = R.xr, ar = kind === 'ar', set = settings(), P = pick(kind, set.quality), rig = new THREE.Group(), world = new THREE.Group(), cam = new THREE.PerspectiveCamera(70, 1, P.near, P.far); cam.layers.enable(1); rig.add(cam); rig.name = 'xr-rig'; world.name = 'xr-world'; world.userData.xr = rig.userData.xr = true;
  const X = { THREE, G, R, kind, ar, session, P, set, rig, world, cam, scene: G.scene, head: { p: V(), q: new THREE.Quaternion(), f: V().set(0, 0, -1), lp: V(), lq: new THREE.Quaternion(), lyaw: 0, ok: false }, now: performance.now(), dt: 0, frame: null, ref: null, pedal: 0, pedals: { mustang: 0, brz: 0 }, seat: '', blocks: [], actions: {}, quiet: false, tracking: 'starting', visible: true, features: [...(session.enabledFeatures || [])], device: headset(), log: [], steps: STEPS, eye: null, dev: false };
  const has = f => X.features.includes(f); X.has = has;

  /* ================= borrow the garage ================= */
  const C = G.controls, keep = { pos: G.camera.position.clone(), quat: G.camera.quaternion.clone(), fov: G.camera.fov, tgt: C.target.clone(), spin: C.autoRotate, bg: G.scene.background, fog: G.scene.fog, vis: [], cars: {}, fov2: xr.getFoveation?.(), clear: R.getClearAlpha() };
  for (const o of G.scene.children) keep.vis.push([o, o.visible]); for (const id in G.CARS) { const c = G.CARS[id]; keep.cars[id] = { p: c.position.clone(), v: c.visible, r: c.rotation.x }; }
  G.takeover = () => {}; for (const id in G.ign?.E || {}) { G.ign.E[id].kill(); G.ign.SH[id].rest(); } G.ign?.free?.(false); G.ign?.V.clear(); G.mus?.suspend(true); G.brz?.suspend(true); document.body.classList.add('xr-on');
  G.scene.add(rig, world);

  /* ================= shared services ================= */
  const I = X.I = createInput(X), gov = X.gov = createGovernor(P, session, { preset: set.quality, foveate: v => { try { xr.setFoveation?.(v); } catch (e) {} } }), UI = X.UI = createPanels(X), LB = X.LB = createLabels(X), PT = createPointers(X); let bodies = null, mode = null, ended = false, bad = 0, last = 0, ready = false; I.haptics = set.haptics;
  const snd = () => G.mus?.snd; X.click = n => { try { snd()?.play(n === 'jump' ? 'slide' : 'click'); } catch (e) {} };
  X.act = (a, v, h) => { const f = X.actions[a] || mode?.actions?.[a]; if (f) { try { return f(v, h); } catch (e) { note('action ' + a, e); } } else note('no action ' + a); };
  X.save = () => { try { localStorage.setItem('gb-xr', JSON.stringify(set)); } catch (e) {} I.haptics = set.haptics; };
  function note(t, e) { X.log.push(t + (e ? ': ' + (e.message || e) : '')); if (X.log.length > 40) X.log.shift(); if (e) console.warn('[xr]', t, e); } X.note = note;
  X.end = () => { if (!ended) session.end().catch(() => finish()); };
  Object.assign(X.actions, { exit: X.end, diag: () => { set.diag = !set.diag; X.save(); X.diag.show(set.diag); }, copyDiag: () => X.diag.copy(), quality: v => { set.quality = v; X.save(); gov.preset = v; mode?.level?.(gov.level, gov.q); } });

  /* ================= the session ================= */
  session.addEventListener('end', () => finish(), { once: true });
  session.addEventListener('visibilitychange', () => { const s = session.visibilityState; X.visible = s === 'visible'; X.quiet = !X.visible; G.ign?.A.sleep?.(s === 'hidden'); for (const k in X.pedals) X.pedals[k] = 0; note('visibility ' + s); mode?.visibility?.(s); if (X.visible) gov.reset(); });
  xr.setReferenceSpaceType('local-floor'); xr.setFramebufferScaleFactor(P.scale); xr.enabled = true; R.setAnimationLoop(tick);
  try { await xr.setSession(session); } catch (e) { finish(); throw e; } xr.enabled = false; xr.setFoveation?.(P.foveation); X.ref = xr.getReferenceSpace(); X.origin = 0;
  // holding the headset's own recentre button moves the floor's origin. Everything tied to the real world has to know
  X.ref?.addEventListener?.('reset', e => { X.origin++; note('the headset moved its origin'); mode?.reset?.(e.transform || null); });

  X.syncHead = () => { rig.updateMatrixWorld(); X.head.p.copy(X.head.lp).applyMatrix4(rig.matrixWorld); X.head.q.copy(rig.quaternion).multiply(X.head.lq); X.head.f.set(0, 0, -1).applyQuaternion(X.head.q); };
  const eul = new THREE.Euler();
  function readHead(frame) { const pose = X.ref && frame.getViewerPose(X.ref); X.pose = pose; if (!pose) { if (X.tracking !== 'lost') { X.tracking = 'lost'; mode?.tracking?.('lost'); } X.head.ok = false; return; } const t = pose.transform, H = X.head; H.lp.set(t.position.x, t.position.y, t.position.z); H.lq.set(t.orientation.x, t.orientation.y, t.orientation.z, t.orientation.w); eul.setFromQuaternion(H.lq, 'YXZ'); H.lyaw = eul.y; const st = pose.emulatedPosition ? 'limited' : 'good'; if (st !== X.tracking) { X.tracking = st; mode?.tracking?.(st); } H.ok = true; X.syncHead(); }

  function tick(t, frame) { if (!frame || ended) return; const now = performance.now(), ms = last ? now - last : 0; last = now; const dt = Math.min(.1, ms / 1000); X.now = now; X.dt = dt; X.frame = frame; const eye = X.eye = R.getRenderTarget(), t0 = now;
    try { readHead(frame); if (!X.ref) return; if (X.quiet) { for (const k in I.H) I.H[k].tracked = false; } else { I.read(frame, X.ref, dt); if (ready) I.interact(dt); } X.pedal = 0; mode?.update(dt, now, frame); UI.tick(now, dt); LB.tick(dt); PT.tick(dt); bodies?.tick(dt); X.diag?.tick(now, dt); if (gov.tick(ms, X.cpuAll)) mode?.level?.(gov.level, gov.q); applyScale(X.pose, gov.scale); bad = 0; }
    catch (e) { note('frame', e); if (++bad > 60) { note('stopped after repeated errors'); return X.end(); } }
    X.cpu = performance.now() - t0; R.setRenderTarget(eye); xr.enabled = true; X.diag?.gpu.begin(); try { R.render(X.scene, cam); } catch (e) { note('draw', e); bad++; } finally { X.diag?.gpu.end(); xr.enabled = false; } X.cpuAll = performance.now() - t0; X.draws = R.info.render.calls; X.tris = R.info.render.triangles; }

  function finish() { if (ended) return; ended = true; R.setAnimationLoop(null); try { mode?.dispose(); } catch (e) { console.warn('[xr] closing', e); } try { X.diag?.dispose(); bodies?.dispose(); PT.dispose(); LB.dispose(); UI.dispose(); } catch (e) { console.warn('[xr] closing', e); }
    rig.removeFromParent(); world.removeFromParent(); xr.enabled = false; const S = G.scene; S.background = keep.bg; S.fog = keep.fog; for (const [o, v] of keep.vis) o.visible = v; for (const id in G.CARS) { const c = G.CARS[id], k = keep.cars[id]; if (k) { c.position.copy(k.p); c.visible = k.v; c.rotation.x = k.r; } }
    for (const id in G.ign?.E || {}) { G.ign.E[id].kill(); G.ign.SH[id].rest(); } G.ign?.V.clear(); G.camera.position.copy(keep.pos); G.camera.quaternion.copy(keep.quat); G.camera.fov = keep.fov; G.camera.updateProjectionMatrix(); C.target.copy(keep.tgt); C.autoRotate = keep.spin; C.enabled = true; G.takeover = null; document.body.classList.remove('xr-on'); G.mus?.suspend(false); G.brz?.suspend(false); G.shadows?.(); setTimeout(() => dispatchEvent(new Event('resize')), 60);   // once the session has fully let go of the canvas
    G.track?.('xr_exit', { mode: kind }); onEnd?.(); }

  X.diag = createDiag(X); if (X.dev && set.diag) X.diag.show(true); createBodies(X).then(b => { if (ended) b.dispose(); else bodies = b; }).catch(e => note('hands', e));
  const M = ar ? await import('/assets/js/xr/ar.js') : await import('/assets/js/xr/garage.js'); if (ended) return X; mode = X.mode = await M.create(X); if (ended) { mode.dispose(); return X; } ready = true; mode.start?.(); mode.level?.(gov.level, gov.q); if (/[?&]xrbench/.test(location.search)) setTimeout(() => X.diag.bench().catch(e => note('benchmark', e)), 4000); return X;
}
