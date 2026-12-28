// Hands and controllers, read once per frame into two plain records, and everything that can be pointed at, pinched, pressed or held.
// Nothing here allocates while a session runs: vectors are kept, joints are read in one call.
import * as THREE from 'three';

const V = () => new THREE.Vector3(), TMP = V(), TM = new THREE.Matrix4(), TQ = new THREE.Quaternion();
export const JOINTS = ['wrist', 'thumb-metacarpal', 'thumb-phalanx-proximal', 'thumb-phalanx-distal', 'thumb-tip', ...['index', 'middle', 'ring', 'pinky'].flatMap(f => ['metacarpal', 'phalanx-proximal', 'phalanx-intermediate', 'phalanx-distal', 'tip'].map(p => `${f}-finger-${p}`))];
const J = Object.fromEntries(JOINTS.map((n, i) => [n, i])), CURL = ['middle-finger-tip', 'ring-finger-tip', 'pinky-finger-tip'].map(n => J[n]);

export function createInput(X) {
  const { rig, session } = X, targets = [], panels = [], H = {}; let floor = null;
  for (const side of ['left', 'right']) H[side] = { side, src: null, kind: null, tracked: false, ray: { o: V(), d: V(), q: new THREE.Quaternion(), ok: false }, grip: { p: V(), q: new THREE.Quaternion(), ok: false }, tip: V(), tipWas: V(), thumb: V(), wrist: { p: V(), q: new THREE.Quaternion() }, palmN: V(), sel: false, down: false, up: false, val: 0, held: false, grab: false, grabDown: false, grabUp: false, stick: { x: 0, y: 0 }, a: 0, b: 0, aDown: false, bDown: false, menu: false, hover: null, hoverT: 0, hit: V(), hitN: V(), t: 0, hold: null, poke: null, pokeArm: null, pads: new Float32Array(16 * 25), rad: new Float32Array(25), joints: new Float32Array(16 * 25), pend: { down: false, up: false, sq: false, squ: false }, lost: 0 };
  // presses arrive as events between frames; they are kept until the next frame reads them
  const of = e => H[e.inputSource?.handedness] || null, on = (n, f) => session.addEventListener(n, f);
  on('selectstart', e => { const h = of(e); if (h) { h.pend.down = true; h.held = true; } }); on('selectend', e => { const h = of(e); if (h) { h.pend.up = true; h.held = false; } }); on('squeezestart', e => { const h = of(e); if (h) h.pend.sq = true; }); on('squeezeend', e => { const h = of(e); if (h) h.pend.squ = true; });

  const world = new THREE.Matrix4();   // reference space to world: the rig
  const readPose = (frame, space, ref, p, q) => { const o = space && frame.getPose(space, ref); if (!o) return false; const t = o.transform; p.set(t.position.x, t.position.y, t.position.z).applyMatrix4(world); q.set(t.orientation.x, t.orientation.y, t.orientation.z, t.orientation.w).premultiply(TQ.setFromRotationMatrix(world)); return true; };
  const jw = (h, i, out) => out.set(h.joints[i * 16 + 12], h.joints[i * 16 + 13], h.joints[i * 16 + 14]).applyMatrix4(world);

  function read(frame, ref, dt) {
    rig.updateMatrixWorld(); world.copy(rig.matrixWorld); for (const k in H) { H[k].src = null; }
    for (const s of session.inputSources) { const h = H[s.handedness]; if (h) h.src = s; }
    for (const k in H) { const h = H[k], s = h.src; h.down = h.up = h.aDown = h.bDown = h.grabDown = h.grabUp = false; h.tipWas.copy(h.tip); if (!s) { h.tracked = false; h.kind = null; if (h.held) { h.held = false; h.up = true; h.sel = false; } h.pend.down = h.pend.up = false; h.ray.ok = h.grip.ok = false; continue; }
      h.kind = s.hand ? 'hand' : 'controller'; h.ray.ok = readPose(frame, s.targetRaySpace, ref, h.ray.o, h.ray.q); if (h.ray.ok) h.ray.d.set(0, 0, -1).applyQuaternion(h.ray.q); h.grip.ok = s.gripSpace ? readPose(frame, s.gripSpace, ref, h.grip.p, h.grip.q) : false; h.tracked = h.ray.ok;
      if (h.pend.down) { h.down = true; h.sel = true; h.pend.down = false; } if (h.pend.up) { if (h.down) { /* a tap shorter than one frame: report the press now and the release next frame */ } else { h.up = true; h.sel = false; h.pend.up = false; } }
      const g = s.gamepad; let grab = false; h.val = g?.buttons[0]?.value ?? (h.sel ? 1 : 0);
      if (s.hand) { let ok = false; if (frame.fillPoses && ref) { if (!h.spaces || h.spacesOf !== s.hand) { h.spaces = [...s.hand.values()]; h.spacesOf = s.hand; } ok = frame.fillPoses(h.spaces, ref, h.joints); if (ok && frame.fillJointRadii) frame.fillJointRadii(h.spaces, h.rad); if (ok && !Number.isFinite(h.joints[12])) ok = false; }
        h.jointsOk = ok; if (ok) { jw(h, J['index-finger-tip'], h.tip); jw(h, J['thumb-tip'], h.thumb); jw(h, 0, h.wrist.p); TM.fromArray(h.joints, 0).premultiply(world); h.wrist.q.setFromRotationMatrix(TM); h.palmN.set(0, -1, 0).applyQuaternion(h.wrist.q);
          let c = 0; const k = J['middle-finger-phalanx-proximal'] * 16, a = h.joints; for (const j of CURL) if (Math.hypot(a[j * 16 + 12] - a[k + 12], a[j * 16 + 13] - a[k + 13], a[j * 16 + 14] - a[k + 14]) < .058) c++; grab = c >= 3; }
        h.stick.x = h.stick.y = 0; h.a = h.b = 0; if (h.grab !== grab) { h.curl = (h.curl || 0) + dt; if (h.curl > .06) { h.grab = grab; h[grab ? 'grabDown' : 'grabUp'] = true; h.curl = 0; } } else h.curl = 0; }
      else { h.tip.set(0, 0, -.012).applyQuaternion(h.ray.q).add(h.ray.o); h.wrist.p.copy(h.grip.p); h.wrist.q.copy(h.grip.q); const ax = g?.axes || [], b = g?.buttons || []; const sx = ax.length > 2 ? ax[2] : ax[0] || 0, sy = ax.length > 2 ? ax[3] : ax[1] || 0; h.stick.x = Math.abs(sx) > .14 ? sx : 0; h.stick.y = Math.abs(sy) > .14 ? sy : 0; const A = b[4]?.pressed ? 1 : 0, B = b[5]?.pressed ? 1 : 0; h.aDown = A && !h.a; h.bDown = B && !h.b; h.a = A; h.b = B; if (h.pend.sq) { h.grab = h.grabDown = true; h.pend.sq = false; } else if (h.pend.squ) { h.grab = false; h.grabUp = true; h.pend.squ = false; } }
    } }

  /* ================= what can be touched =================
     target: { id, m (world matrix) or at(out) , h:[hx,hy,hz], near, ray, prio, when(), select(h), grab(h) -> {move,end}, enter, leave, tip } */
  const add = t => { t.m ??= new THREE.Matrix4(); t.h ??= [.05, .05, .05]; t.ray ??= true; t.near ??= .06; t.prio ??= 0; targets.push(t); return t; }, remove = t => { const i = targets.indexOf(t); if (i >= 0) targets.splice(i, 1); for (const k in H) if (H[k].hover === t) H[k].hover = null; };
  const addPanel = p => { panels.push(p); return p; }, removePanel = p => { const i = panels.indexOf(p); if (i >= 0) panels.splice(i, 1); };
  const inv = new THREE.Matrix4(), lo = V(), ld = V();
  // ray against a box that grows with distance, so far things are as easy to hit as near ones
  function box(t, o, d, max) { inv.copy(t.m).invert(); lo.copy(o).applyMatrix4(inv); ld.copy(d).transformDirection(inv); const s = Math.cbrt(Math.abs(t.m.determinant())) || 1, far = Math.min(max, lo.length() * s), pad = (.004 + far * (t.soft ?? .012)) / s; let a = -1e9, b = 1e9; for (let i = 0; i < 3; i++) { const p = lo.getComponent(i), q = ld.getComponent(i), e = t.h[i] + pad; if (Math.abs(q) < 1e-7) { if (Math.abs(p) > e) return -1; continue; } let u = (-e - p) / q, w = (e - p) / q; if (u > w) { const x = u; u = w; w = x; } if (u > a) a = u; if (w < b) b = w; if (a > b) return -1; } if (b < 0 || a <= 0) return -1; return a * s; }   // a hand already inside a shape is not pointing at it
  function inside(t, p, pad) { inv.copy(t.m).invert(); lo.copy(p).applyMatrix4(inv); const s = Math.cbrt(Math.abs(t.m.determinant())) || 1, k = pad / s; const dx = Math.max(0, Math.abs(lo.x) - t.h[0]), dy = Math.max(0, Math.abs(lo.y) - t.h[1]), dz = Math.max(0, Math.abs(lo.z) - t.h[2]), d = Math.hypot(dx, dy, dz); return d <= k ? d * s : -1; }

  function interact(dt) {
    for (const k in H) { const h = H[k]; h.near = false; h.panel = null; h.floor = false; if (!h.tracked) { if (h.hold) { h.lost += dt; if (h.lost > .6) { h.hold.end?.(h, true); h.hold = null; } } setHover(h, null, 0); if (h.pokeArm) h.pokeArm = null; continue; } h.lost = 0;
      if (h.hold) { h.hold.move?.(h, dt); if (h.holdBy === 'grab' ? h.grabUp || !h.grab && h.kind === 'hand' && !h.sel : h.up) { const x = h.hold; h.hold = null; x.end?.(h, false); } continue; }
      if (poke(h)) { setHover(h, null, 0); continue; }
      // reach: something close to the fingers or the controller wins over anything the ray sees
      if (jab(h)) continue; const at = h.kind === 'hand' ? TMP.copy(h.tip).lerp(h.thumb, .5) : h.grip.ok ? TMP.copy(h.tip).lerp(h.grip.p, .35) : h.tip; let best = null, bd = 1e9; for (const t of targets) { if (!t.near || (t.when && !t.when(h))) continue; const d = inside(t, t.jab ? h.tip : at, t.near); if (d >= 0 && d - t.prio * .02 < bd) { bd = d - t.prio * .02; best = t; } }
      if (best) { h.near = true; h.hit.copy(at); h.t = 0; } else { let max = 12; for (const p of panels) { const q = p.ray(h.ray.o, h.ray.d, h); if (q >= 0 && q < max) { max = q; h.panel = p; } } for (const t of targets) { if (!t.ray || (t.when && !t.when(h))) continue; const q = box(t, h.ray.o, h.ray.d, max + 1); if (q >= 0 && q - t.prio * .15 < max) { max = Math.max(0, q - t.prio * .15); best = t; h.panel = null; } }
        h.t = max; h.hit.copy(h.ray.o).addScaledVector(h.ray.d, best ? max + best.prio * .15 : max); if (!best && !h.panel && floor) { const f = floor.ray(h, max); if (f >= 0) { h.floor = true; h.t = f; h.hit.copy(h.ray.o).addScaledVector(h.ray.d, f); } } }
      if (h.panel) { setHover(h, null, dt); h.panel.over(h, h.hit); if (h.down) { const g = h.panel.press(h, h.hit); if (g) { h.hold = g; h.holdBy = 'sel'; } } else if (h.grabDown && h.panel.grab) { const g = h.panel.grab(h, true); if (g) { h.hold = g; h.holdBy = 'grab'; } } continue; }
      setHover(h, best, dt); if (h.floor) { if (h.down) floor.down(h); if (h.up) floor.up(h); }
      // a press only counts on something the hand had already settled on: 70 ms with a hand, two frames with a controller
      if (best && h.hoverT >= (h.kind === 'hand' ? .07 : .02)) { const viaGrab = h.grabDown, viaSel = h.down; if ((viaGrab || viaSel) && best.grab && (h.near || best.farGrab)) { const g = best.grab(h); if (g) { h.hold = g; h.holdBy = viaGrab ? 'grab' : 'sel'; buzz(h, .5, 18); continue; } } if (viaSel && best.select) { buzz(h, .45, 14); best.select(h); } else if (viaGrab && best.select && h.near) { buzz(h, .45, 14); best.select(h); } } }
  }
  function setHover(h, t, dt) { if (h.hover === t) { h.hoverT += dt; return; } const was = h.hover; h.hover = t; h.hoverT = 0; if (was) { was.hot = Object.values(H).some(o => o.hover === was); if (!was.hot) was.leave?.(h); } if (t) { const first = !t.hot; t.hot = true; if (first) t.enter?.(h); buzz(h, .12, 6); } }
  /* switches and knobs in the car: a fingertip that goes in through the face, more forward than sideways, presses once. It has to come out again before it can press twice */
  const was = V(), now = V(); function jab(h) { if (h.jabbed) { if (inside(h.jabbed, h.tip, .006) >= 0) { setHover(h, h.jabbed, 0); h.near = true; h.hit.copy(h.tip); return true; } h.jabbed = null; } if (h.sel || h.tip.distanceToSquared(h.tipWas) < 1e-9) return false;
    for (const t of targets) { if (!t.jab || (t.when && !t.when(h))) continue; inv.copy(t.m).invert(); now.copy(h.tip).applyMatrix4(inv); if (Math.abs(now.x) > t.h[0] + .003 || Math.abs(now.y) > t.h[1] + .003 || now.z > t.h[2] || now.z < -t.h[2] - .02) continue; was.copy(h.tipWas).applyMatrix4(inv); if (was.z <= t.h[2]) continue; const dz = was.z - now.z; if (dz < .8 * Math.hypot(was.x - now.x, was.y - now.y) || dz > .12) continue; h.jabbed = t; h.near = true; h.hit.copy(h.tip); setHover(h, t, 0); t.select?.(h); return true; } return false; }
  /* pressing with a fingertip: the tip must start in front of the button and travel through its face. Coming from behind, or sliding in sideways, does nothing */
  function poke(h) { let busy = false; for (const p of panels) { if (!p.shown) continue; const z = p.depth(h.tip); if (z.d === undefined || !z.in) { if (h.pokeArm?.p === p && (z.d === undefined || Math.abs(z.d) > .06 || !z.in)) { p.unpress?.(h); h.pokeArm = null; } continue; } if (z.d > .055 || z.d < -.05) { if (h.pokeArm?.p === p) { p.unpress?.(h); h.pokeArm = null; } continue; } busy = true; h.panel = p; h.hit.copy(h.tip); p.over(h, h.tip); if (!h.pokeArm || h.pokeArm.p !== p) { if (z.d > .006) h.pokeArm = { p, ready: true, fired: false, x: z.x, y: z.y }; else h.pokeArm = { p, ready: false, fired: true, x: z.x, y: z.y }; }
      const A = h.pokeArm; if (!A.fired && z.d <= 0) { if (Math.hypot(z.x - A.x, z.y - A.y) < .05 || A.fresh) { A.fired = true; const g = p.press(h, h.tip); buzz(h, .7, 16); if (g) A.g = g; } else A.fired = true; } else if (A.fired && z.d > .010) { A.g?.end?.(h); A.g = null; A.fired = false; A.ready = true; p.unpress?.(h); A.x = z.x; A.y = z.y; } if (!A.fired) { A.x += (z.x - A.x) * .35; A.y += (z.y - A.y) * .35; } if (A.g?.move) A.g.move(h, 0); break; } return busy; }

  let haptics = true; function buzz(h, k, ms) { if (!haptics) return; const g = h.src?.gamepad, a = g?.hapticActuators?.[0]; try { if (a?.pulse) a.pulse(k, ms); else if (g?.vibrationActuator?.playEffect) g.vibrationActuator.playEffect('dual-rumble', { duration: ms, strongMagnitude: k, weakMagnitude: k }); } catch (e) {} }
  return { H, targets, panels, add, remove, addPanel, removePanel, read, interact, buzz, J, jw, set floor(f) { floor = f; }, set haptics(v) { haptics = v; }, get haptics() { return haptics; }, inside, box };
}
