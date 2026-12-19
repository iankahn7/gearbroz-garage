// Procedural mechanical geometry: bevelled plates, machined drums, I-beams, pistons, fasteners.
// Every piece is merged per material per bone, so a full mech stays at a few dozen draw calls.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// Chamfered rectangle extruded along Z, centered. w (x) by h (y) by d (z).
export function plate(w, h, d, { cut = Math.min(w, h) * .18, bevel = Math.min(.012, d * .25) } = {}) {
  const x = w / 2, y = h / 2, c = Math.min(cut, x * .9, y * .9), s = new THREE.Shape();
  s.moveTo(-x + c, -y); s.lineTo(x - c, -y); s.lineTo(x, -y + c); s.lineTo(x, y - c); s.lineTo(x - c, y); s.lineTo(-x + c, y); s.lineTo(-x, y - c); s.lineTo(-x, -y + c); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(.001, d - bevel * 2), bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1, curveSegments: 1 });
  g.translate(0, 0, -(d - bevel * 2) / 2); return g;
}
// Arbitrary 2D outline (x,y pairs) extruded along Z, centered.
export function profile(pts, d, bevel = .01) {
  const s = new THREE.Shape(); s.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) s.lineTo(pts[i][0], pts[i][1]); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(.001, d - bevel * 2), bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 1, curveSegments: 4 });
  g.translate(0, 0, -(d - bevel * 2) / 2); return g;
}
// Machined joint drum along Y: flanged ends, recessed waist, axle cap.
export function drum(r, len, seg = 28) {
  const h = len / 2, p = [
    [0, -h], [r * .55, -h], [r * .62, -h + .006], [r, -h + .012], [r, -h + len * .22], [r * .9, -h + len * .26], [r * .9, h - len * .26], [r, h - len * .22], [r, h - .012], [r * .62, h - .006], [r * .55, h], [0, h]
  ].map(([a, b]) => new THREE.Vector2(a, b));
  return new THREE.LatheGeometry(p, seg);
}
export function ring(r, t, h, seg = 32) { // collar ring along Y
  const p = [[r - t, -h / 2], [r, -h / 2 + .004], [r, h / 2 - .004], [r - t, h / 2]].map(([a, b]) => new THREE.Vector2(a, b));
  return new THREE.LatheGeometry(p, seg);
}
export function nozzle(r, len, seg = 20) { // exhaust-style vent along Y
  const p = [[r * .7, 0], [r, .01], [r * 1.05, len * .2], [r * .95, len * .25], [r * .95, len], [r * .78, len], [r * .72, len * .3]].map(([a, b]) => new THREE.Vector2(a, b));
  return new THREE.LatheGeometry(p, seg);
}
// I-beam along Y, centered. w = flange width (x), dz = depth (z).
export function ibeam(len, w, dz, t = .022) {
  const x = w / 2, z = dz / 2, s = new THREE.Shape();
  s.moveTo(-x, -z); s.lineTo(x, -z); s.lineTo(x, -z + t); s.lineTo(t / 2, -z + t); s.lineTo(t / 2, z - t); s.lineTo(x, z - t); s.lineTo(x, z); s.lineTo(-x, z); s.lineTo(-x, z - t); s.lineTo(-t / 2, z - t); s.lineTo(-t / 2, -z + t); s.lineTo(-x, -z + t); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: len, bevelEnabled: false }); g.rotateX(Math.PI / 2); g.translate(0, len / 2, 0); return g;
}
export function rod(r, len, seg = 14) { return new THREE.CylinderGeometry(r, r, len, seg, 1); }
export function bolt(r = .014) { return new THREE.CylinderGeometry(r, r, r * .9, 6, 1); }

// Collects transformed pieces per material key, then merges.
export class Kit {
  constructor() { this.parts = new Map(); }
  add(key, geo, { p = [0, 0, 0], r = [0, 0, 0], s = null } = {}) {
    const m = new THREE.Matrix4().compose(new THREE.Vector3(...p), new THREE.Quaternion().setFromEuler(new THREE.Euler(...r)), new THREE.Vector3(...(s || [1, 1, 1])));
    const g = geo.index ? geo.toNonIndexed() : geo; g.applyMatrix4(m);
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
    if (!this.parts.has(key)) this.parts.set(key, []); this.parts.get(key).push(g); return this;
  }
  bolts(key, pts, r = .014, axis = 'x') { const rot = axis === 'x' ? [0, 0, Math.PI / 2] : axis === 'z' ? [Math.PI / 2, 0, 0] : [0, 0, 0]; for (const p of pts) this.add(key, bolt(r), { p, r: rot }); return this; }
  build(materials, parent) {
    for (const [key, geos] of this.parts) { const g = mergeGeometries(geos, false); g.computeBoundingSphere();
      const mesh = new THREE.Mesh(g, materials[key]); mesh.userData.car = true; mesh.userData.mech = key; parent.add(mesh); }
    this.parts.clear(); return parent;
  }
}

// Hydraulic piston between two points on two different bones; barrel rides on A, rod on B.
const _p = new THREE.Vector3(), _q = new THREE.Vector3(), _d = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0), _qq = new THREE.Quaternion();
export class Piston {
  constructor(parent, A, a, B, b, { r = .045, barrel = .45, mats }) {
    this.A = A; this.B = B; this.a = new THREE.Vector3(...a); this.b = new THREE.Vector3(...b); this.parent = parent;
    const kb = new Kit(); kb.add('gun', rod(r, barrel), { p: [0, barrel / 2, 0] }).add('chrome', ring(r * 1.25, r * .4, .03), { p: [0, barrel - .015, 0] }).add('chrome', ring(r * 1.25, r * .4, .03), { p: [0, .02, 0] });
    this.barrel = kb.build(mats, new THREE.Group());
    const kr = new Kit(); kr.add('chrome', rod(r * .52, barrel * 1.05), { p: [0, barrel * .525, 0] }).add('gun', drum(r * .9, r * 1.4, 14), { r: [0, 0, Math.PI / 2] });
    this.rod = kr.build(mats, new THREE.Group());
    parent.add(this.barrel, this.rod);
  }
  update() {
    this.parent.updateWorldMatrix(true, false);
    const inv = _qq.copy(this.parent.getWorldQuaternion(new THREE.Quaternion())).invert();
    _p.copy(this.a); this.A.localToWorld(_p); this.parent.worldToLocal(_p);
    _q.copy(this.b); this.B.localToWorld(_q); this.parent.worldToLocal(_q);
    _d.subVectors(_q, _p); const len = _d.length(); if (len < 1e-5) return; _d.divideScalar(len);
    this.barrel.position.copy(_p); this.barrel.quaternion.setFromUnitVectors(_up, _d);
    this.rod.position.copy(_q); this.rod.quaternion.setFromUnitVectors(_up, _d.negate());
  }
}
