// The two cars as a headset needs them: true size, fewer triangles, fewer draw calls. Nothing here changes the cars the website shows.
// apply() hides the originals behind merged copies that share their materials, so lamps, gauges, doors and hoods keep working. release() puts everything back.
import * as THREE from 'three';
import { MeshoptSimplifier as MS } from '/assets/js/xr/lib/meshopt_simplifier.js';

/* ================= real sizes, in metres =================
   Published figures. The garage models came close but not exact, so each car carries its own correction. A car is never stretched to hide an alignment error. */
export const SPEC = {
  mustang: { name: '2022 Ford Mustang GT Premium', length: 4.784, width: 1.916, height: 1.381, wheelbase: 2.720, track: [1.582, 1.648], tyre: .687, tyreSpec: '255/40R19', body: { length: 4.790, width: 2.068, height: 1.398, tyre: .722, hubs: [1.351, -1.379] }, scale: [1, 1, .9265], drop: -.0175, wheel: .9515, hubY: .361 },
  brz: { name: '2023 Subaru BRZ Limited', length: 4.265, width: 1.775, height: 1.311, wheelbase: 2.575, track: [1.519, 1.549], tyre: .629, tyreSpec: '215/40R18', body: { length: 4.275, width: 1.810, height: 1.311, tyre: .689, hubs: [1.312, -1.263] }, scale: [1, 1, .9807], drop: 0, wheel: 1, hubY: .3145 },
};

const MOVE = /^(door_[LR]|hood|trunk|handle_[LR]|mirror_[LR]|mglass_[LR]|glass_[LR])$/, SMALL = 200;
// how far, in metres, the simplified surface may sit from the real one: close enough to touch, across the aisle, across the room
const LODS = [.0007, .0028, .010];
const GLOSS = [.00012, .0005, .0022], TURN = [.006, .018, .06];   // painted panels: metres off the surface, radians of turn
const pause = () => new Promise(r => setTimeout(r, 0));
const LIVE = /tail|amber|brake|turn|drl|lamp|lens|light|material\b|Material\.00|led|dial|info|prnds|sync|screen|cluster|star|clim|decal|tell|halo/i;   // finishes the car changes while it is on

/* Plain finishes (one colour, one roughness, no picture) can share a single draw call: each corner of each triangle carries its own colour, metalness and roughness. */
const plain = m => m.isMeshStandardMaterial && !(/paint/i.test(m.name) && !/door/i.test(m.name)) && !m.map && !m.normalMap && !m.roughnessMap && !m.metalnessMap && !m.aoMap && !m.alphaMap && !m.emissiveMap && !m.transparent && m.opacity === 1 && !(m.emissive && m.emissive.getHex() && m.emissiveIntensity > 0) && !/vOP|uCabin|cabinLight/.test(String(m.onBeforeCompile)) && !m.customProgramCacheKey().startsWith('muscab') && !/cab/.test(m.customProgramCacheKey());
// one for panels seen from both sides, one for panels that only face outward: merged together, the black band round a windshield would close it from inside
const PALS = {}; function palette(side) { if (PALS[side]) return PALS[side]; const PAL = PALS[side] = new THREE.MeshStandardMaterial({ vertexColors: true, side }); PAL.name = 'xr_palette'; PAL.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aM; varying vec2 vMR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvMR = aM;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vMR;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vMR.y;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vMR.x;'); }; PAL.customProgramCacheKey = () => 'xrpal'; return PAL; }

export async function slim(id, root, cab, { hide = null, bay = null, onStep = null, only = null } = {}) {
  await MS.ready; const body = root.children[0], S = SPEC[id], nodes = new Set(Object.values(cab?.nodes || {})), src = [], M = new THREE.Matrix4(), inv = new THREE.Matrix4(); root.updateWorldMatrix(true, true);
  const loose = new Set([...Object.values(cab?.leds || {}), ...Object.values(cab?.straps || {})]);   // little lamps and belts that come and go on their own
  const baySet = new Set(bay?.meshes || []), all = [], inCab = o => !!o.userData.cabin;
  root.traverse(o => { if (!o.isMesh || o.userData.xr || o.userData.hi) return; if (o.layers.mask === 4) { src.push([o, o.layers.mask]); return; }   // stand-ins meant only for the floor mirror
    if (!o.geometry.index || (hide && hide.test(o.name)) || baySet.has(o) || o.isInstancedMesh || loose.has(o) || !o.visible) return; all.push(o); src.push([o, o.layers.mask]); });
  // the same car sorted four ways. shut: nothing outside can move, fewest draws. open: every door, lid and mirror on its own hinge. near: every knob and pedal moves. far: the cabin as one still life
  const door = o => { for (let p = o; p && p !== root; p = p.parent) if (/^door_[LR]$/.test(p.name)) return p; return null; }, moving = o => { for (let p = o; p && p !== root; p = p.parent) if (MOVE.test(p.name) || nodes.has(p) || p.userData.axis) return p; return null; };
  const SETS = { shut: { of: o => !inCab(o), own: () => body, pal: true, lods: [0, 1, 2] }, open: { of: o => !inCab(o), own: o => moving(o) || body, pal: true, lods: [0, 1] }, near: { of: inCab, own: o => moving(o) || cab.group, lods: [0, 1] }, far: { of: inCab, own: o => door(o) || cab.group, lods: [1, 2] } };
  const made = []; let tri0 = 0, n = 0, total = 0; const jobs = [];
  for (const [set, q] of Object.entries(SETS)) { if (only && !only.includes(set)) continue; const groups = new Map(); for (const o of all) { if (!q.of(o)) continue; const m = o.material, own = q.own(o), P = q.pal && plain(m) && !LIVE.test(m.name), wheel = !inCab(o) && own === body && /tire|gum|wheel|rim|disc|caliper/i.test(m.name + o.name); if (set === 'shut' && /^gb_(jamb|inner)$/.test(m.name)) continue; const raw = /vOP/.test(String(m.onBeforeCompile)) ? o.matrixWorld.elements.map(v => v.toFixed(4)).join() : '';
      const key = [own.uuid, P ? 'palette' + m.side : m.uuid, P ? '' : Object.keys(o.geometry.attributes).sort().join(), o.layers.mask, wheel, raw, P ? 0 : o.renderOrder].join('|'); const g = groups.get(key) || { set, own, m: P ? palette(m.side) : m, pal: P, list: [], layers: o.layers.mask, wheel, raw: !!raw, cabin: inCab(o), order: P ? 0 : o.renderOrder, lods: q.lods }; g.list.push(o); groups.set(key, g); } jobs.push(...groups.values()); }
  // the engine bay keeps its pieces apart (its shader needs them that way) and only loses triangles
  if (bay) { for (const t of [bay.group, bay.hood]) t.updateWorldMatrix(true, true); for (const o of bay.meshes) { src.push([o, o.layers.mask]); jobs.push({ set: 'bay', own: o.parent, m: o.material, list: [o], layers: o.layers.mask, cabin: false, order: o.renderOrder, lods: [0, 1, 2] }); } } total = jobs.length;
  for (const g of jobs) { const mesh = build(g); made.push(mesh); if (g.set === 'shut' || g.set === 'near') tri0 += mesh.userData.full; if (++n % 4 === 0) { onStep?.(n / total); await pause(); } }

  function build(g) {
    const first = g.list[0], names = g.pal ? ['position', 'normal'] : Object.keys(first.geometry.attributes), geo = new THREE.BufferGeometry(); let nv = 0, ni = 0; for (const o of g.list) { nv += o.geometry.attributes.position.count; ni += o.geometry.index.count; }
    // positions in the moving part's own space, unless the paint shader reads them in the mesh's space
    const base = g.raw ? first.matrixWorld : g.own.matrixWorld; inv.copy(base).invert(); const idx = new Uint32Array(ni), v = new THREE.Vector3(), nm = new THREE.Matrix3();
    for (const a of names) { const A0 = first.geometry.attributes[a], sz = A0.itemSize; let out = null, at = 0, norm = false;
      if (a === 'normal') { out = new Int16Array(nv * 4); norm = true; } else if (a === 'tangent') out = new Float32Array(nv * 4); else if (a === 'position') out = new Float32Array(nv * 3); else { const T = g.list.every(o => o.geometry.attributes[a].array.constructor === A0.array.constructor && o.geometry.attributes[a].normalized === A0.normalized && o.geometry.attributes[a].itemSize === sz) ? A0.array.constructor : Float32Array; out = new T(nv * sz); norm = T !== Float32Array && A0.normalized; }
      for (const o of g.list) { const A = o.geometry.attributes[a], c = A.count; M.multiplyMatrices(inv, o.matrixWorld);
        if (a === 'position') for (let i = 0; i < c; i++) { v.fromBufferAttribute(A, i).applyMatrix4(M); if (g.wheel) wheelFit(v); out[at++] = v.x; out[at++] = v.y; out[at++] = v.z; }
        else if (a === 'normal') { nm.getNormalMatrix(M); for (let i = 0; i < c; i++) { v.fromBufferAttribute(A, i).applyMatrix3(nm).normalize(); out[at++] = Math.round(v.x * 32767); out[at++] = Math.round(v.y * 32767); out[at++] = Math.round(v.z * 32767); out[at++] = 0; } }
        else if (a === 'tangent') for (let i = 0; i < c; i++) { v.fromBufferAttribute(A, i).transformDirection(M); out[at++] = v.x; out[at++] = v.y; out[at++] = v.z; out[at++] = A.getW(i); }
        else if (out.constructor === A.array.constructor && !A.isInterleavedBufferAttribute) { out.set(A.array.subarray(0, c * sz), at); at += c * sz; } else for (let i = 0; i < c; i++) for (let k = 0; k < sz; k++) out[at++] = A.getComponent(i, k); }
      geo.setAttribute(a, a === 'normal' ? new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(out, 4), 3, 0, true) : new THREE.BufferAttribute(out, a === 'tangent' ? 4 : sz, norm)); }
    if (g.pal) { const C = new Uint16Array(nv * 4), Q = new Uint8Array(nv * 4); let k = 0; for (const o of g.list) { const m = o.material, c = m.color, dark = g.set === 'shut' && /seal/.test(m.name) ? .12 : 1; for (let i = 0; i < o.geometry.attributes.position.count; i++, k++) { C[k * 4] = Math.min(1, c.r * dark) * 65535; C[k * 4 + 1] = Math.min(1, c.g * dark) * 65535; C[k * 4 + 2] = Math.min(1, c.b * dark) * 65535; C[k * 4 + 3] = 65535; Q[k * 4] = m.metalness * 255; Q[k * 4 + 1] = Math.max(.05, m.roughness) * 255; } } geo.setAttribute('color', new THREE.BufferAttribute(C, 4, true)); geo.setAttribute('aM', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(Q, 4), 2, 0, true)); }
    let vi = 0, ii = 0; for (const o of g.list) { const I = o.geometry.index; M.multiplyMatrices(inv, o.matrixWorld); const flip = M.determinant() < 0; for (let i = 0; i < I.count; i += 3) { idx[ii] = I.getX(i) + vi; idx[ii + 1] = I.getX(i + (flip ? 2 : 1)) + vi; idx[ii + 2] = I.getX(i + (flip ? 1 : 2)) + vi; ii += 3; } vi += o.geometry.attributes.position.count; }
    // up to three lists of triangles in one buffer; switching between them costs nothing
    const pos = geo.attributes.position.array, L = [], tri = ni / 3, soft = !/dial|info|prnds|sync|screen|cluster|star|clim|decal|ui|logo|badge|mirror/i.test(g.m.name); let prev = idx, na = null;
    if (tri > SMALL && soft) { const nr = geo.attributes.normal; na = new Float32Array(nv * (g.pal ? 6 : 3)); const w = g.pal ? 6 : 3, C = geo.attributes.color; for (let i = 0; i < nv; i++) { na[i * w] = nr.getX(i); na[i * w + 1] = nr.getY(i); na[i * w + 2] = nr.getZ(i); if (g.pal) { na[i * w + 3] = C.getX(i); na[i * w + 4] = C.getY(i); na[i * w + 5] = C.getZ(i); } } }
    // paint mirrors straight lamps, and a turn of half a degree already bends one. Within arm's reach it keeps its real surface; further off it may turn by as much as nobody can see from there. Dull plastic can turn much further
    const gloss = g.raw || /paint/i.test(g.m.name) || (g.m.clearcoat || 0) >= .7; for (const k of g.lods) { const e = (gloss ? GLOSS : LODS)[k] * (g.cabin ? .7 : !gloss && tri > 40000 ? 2 : 1); let r = prev; if (na) { const w = e / (gloss ? TURN : [.4, .7, 1.4])[k], c = e / .08; r = MS.simplifyWithAttributes(prev, pos, 3, na, g.pal ? 6 : 3, g.pal ? [w, w, w, c, c, c] : [w, w, w], null, 0, e, k && !gloss ? ['ErrorAbsolute', 'Prune', 'Permissive'] : ['ErrorAbsolute', 'Prune'])[0]; if (!r.length) r = prev.slice(0, 3); } L.push(r); prev = r; }
    const all1 = new (nv > 65535 ? Uint32Array : Uint16Array)(L.reduce((a, l) => a + l.length, 0)), parts = []; let o = 0; for (const l of L) { all1.set(l, o); parts.push([o, l.length]); o += l.length; } geo.setIndex(new THREE.BufferAttribute(all1, 1)); geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, g.m); mesh.name = 'xr_' + g.set + '_' + (g.m.name || 'paint'); mesh.userData = { xr: true, car: true, cabin: g.cabin, set: g.set, lods: g.lods, parts, full: tri, own: g.own.name }; mesh.layers.mask = g.layers; mesh.renderOrder = g.order; mesh.visible = false;
    if (g.raw) { first.parent.add(mesh); mesh.position.copy(first.position); mesh.quaternion.copy(first.quaternion); mesh.scale.copy(first.scale); } else g.own.add(mesh); mesh.matrixAutoUpdate = false; mesh.updateMatrix(); return mesh; }
  // rims and tyres shrink about their own hubs to the published tyre size
  function wheelFit(v) { if (S.wheel === 1) return; const hx = v.x > 0 ? S.body.hubs[0] : S.body.hubs[1]; v.x = hx + (v.x - hx) * S.wheel; v.y = S.hubY + (v.y - S.hubY) * S.wheel; }

  /* ================= in and out ================= */
  let on = false, level = -1, inside = -1, open = null; const keep = { s: new THREE.Vector3(), y: 0 };
  function apply() { if (on) return; on = true; keep.s.copy(root.scale); keep.y = root.position.y; root.scale.set(...S.scale); root.position.y = S.drop; for (const [o] of src) o.layers.mask = 0; level = -1; lod(1, 2, false); }
  function release() { if (!on) return; on = false; for (const [o, k] of src) o.layers.mask = k; for (const m of made) m.visible = false; root.scale.copy(keep.s); root.position.y = keep.y; root.updateMatrixWorld(true); }
  // what sits behind tinted glass and is smaller than a fingertip from across the room: dials, letters, stitching. Skipped from a distance unless the dash is lit
  const TINY = /dial|info|prnds|sync|star|clim|cluster|decal|tell|needle|stitch|halo|_lens|sill|webbing|grille|perf|floormat|mat_blue/;
  // ext: 0 to 2, near to far. cabin: 0 every knob, 1 or 2 the still version, 3 none. moving: a door, lid or mirror is off its rest
  let dark = false; function lod(ext, cabin, moving, quiet = false) { if (ext === level && cabin === inside && moving === open && quiet === dark) return; level = ext; inside = cabin; open = moving; dark = quiet; const e = moving ? 'open' : 'shut', c = cabin === 0 ? 'near' : cabin < 3 ? 'far' : ''; for (const m of made) { const u = m.userData; m.visible = u.set === e || u.set === c || u.set === 'bay'; if (m.visible && quiet && cabin >= 2 && u.cabin && TINY.test(m.name)) m.visible = false; if (!m.visible) continue; const want = u.cabin ? cabin : ext; let i = 0; while (i < u.lods.length - 1 && u.lods[i] < want) i++; const p = u.parts[i]; m.geometry.setDrawRange(p[0], p[1]); } }
  function dispose() { release(); for (const m of made) { m.removeFromParent(); m.geometry.dispose(); } made.length = 0; }
  const sum = (set, i) => Math.round(made.reduce((a, m) => a + (m.userData.set === set ? m.userData.parts[Math.min(i, m.userData.parts.length - 1)][1] / 3 : 0), 0)), cnt = set => made.filter(m => m.userData.set === set).length;
  return { id, root, body, spec: S, made, src, apply, release, lod, dispose, get level() { return level; }, get cabin() { return inside; }, get open() { return open; }, stats: () => ({ full: Math.round(tri0), shut: [0, 1, 2].map(i => sum('shut', i)), open: [0, 1].map(i => sum('open', i)), near: [0, 1].map(i => sum('near', i)), far: [0, 1].map(i => sum('far', i)), bay: [0, 1, 2].map(i => sum('bay', i)), draws: ['shut', 'open', 'near', 'far', 'bay'].map(cnt), from: src.length }) };
}
