// VehicleRig: splits a loaded garage car into articulated body parts at runtime.
// The original car meshes are never moved or edited; parts are separate meshes that share the car's materials,
// so paint changes carry over and returning to the car is exact.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();

const GHOST = new THREE.MeshBasicMaterial({ visible: false });

export class VehicleRig {
  // car: the garage car group. classify(info) -> part id or null (null = stays hidden with the car)
  constructor(car, classify, planes = []) {
    this.car = car; this.parts = new Map(); this.group = new THREE.Group(); this.group.name = 'vehicle-rig';
    car.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(car.matrixWorld).invert();
    const buckets = new Map(); // partId -> Map(material -> [geometry])
    car.traverse(o => {
      if (!o.isMesh || !o.visible || o.userData.cabin || !o.geometry?.attributes?.position) return;
      const mat = o.userData.cabinPlaceholder ? GHOST : o.material; // the detailed cabin rides along instead of its placeholder
      const m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld);
      const g = toFloat(o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone());
      g.applyMatrix4(m);
      if (planes.length) clipAll(g, planes);
      const pos = g.attributes.position, n = pos.count / 3;
      const byPart = new Map();
      for (let t = 0; t < n; t++) {
        _a.fromBufferAttribute(pos, t * 3); _b.fromBufferAttribute(pos, t * 3 + 1); _c.fromBufferAttribute(pos, t * 3 + 2);
        const c = _a.clone().add(_b).add(_c).multiplyScalar(1 / 3);
        const id = classify({ c, mesh: o.name, mat: o.material.name || '' });
        if (!id) continue;
        if (!byPart.has(id)) byPart.set(id, []); byPart.get(id).push(t);
      }
      for (const [id, tris] of byPart) {
        const sub = pick(g, tris);
        if (!buckets.has(id)) buckets.set(id, new Map());
        const bm = buckets.get(id); if (!bm.has(mat)) bm.set(mat, []); bm.get(mat).push(sub);
      }
      g.dispose();
    });
    for (const [id, bm] of buckets) {
      const part = new THREE.Group(); part.name = id; const box = new THREE.Box3();
      const meshes = [];
      for (const [mat, geos] of bm) {
        const geo = geos.length > 1 ? mergeGeometries(geos.map(normalizeAttrs), false) : geos[0];
        if (!geo) continue; geo.computeBoundingBox(); box.union(geo.boundingBox);
        const mesh = new THREE.Mesh(geo, mat); mesh.userData.car = true; mesh.castShadow = false; meshes.push(mesh);
      }
      const pivot = box.getCenter(new THREE.Vector3());
      for (const mesh of meshes) { mesh.geometry.translate(-pivot.x, -pivot.y, -pivot.z); mesh.geometry.computeBoundingSphere(); part.add(mesh); }
      part.position.copy(pivot); part.userData.rest = { position: pivot.clone(), quaternion: new THREE.Quaternion(), size: box.getSize(new THREE.Vector3()) };
      this.parts.set(id, part); this.group.add(part);
    }
    this.group.visible = false; car.add(this.group);
  }
  part(id) { return this.parts.get(id); }
  setActive(on) { // swap between the untouched car and its separable parts
    this.group.visible = on;
    const cabin = this.car.userData.cabin, host = this.parts.get('cockpit');
    if (cabin && host) { (on ? host : this.car).add(cabin); if (on) cabin.position.copy(host.userData.rest.position).negate(); else cabin.position.set(0, 0, 0); }
    for (const o of this.car.children) if (o !== this.group && !o.isLight) o.visible = !on;
  }
  dispose() { this.group.traverse(o => { if (o.isMesh) o.geometry.dispose(); }); this.group.removeFromParent(); }
}

// Slice triangles exactly along axis planes so parts separate along clean, straight seams.
function clipAll(g, planes) {
  const names = Object.keys(g.attributes), attrs = names.map(n => g.attributes[n]);
  const sizes = attrs.map(a => a.itemSize), stride = sizes.reduce((a, b) => a + b, 0), off = []; let o = 0; for (const s of sizes) { off.push(o); o += s; }
  // pack vertices into one flat array per triangle
  let tris = [];
  const n = g.attributes.position.count;
  for (let t = 0; t < n; t += 3) { const tri = []; for (let v = 0; v < 3; v++) { const vert = new Float32Array(stride); attrs.forEach((a, i) => { for (let k = 0; k < sizes[i]; k++) vert[off[i] + k] = a.array[(t + v) * sizes[i] + k]; }); tri.push(vert); } tris.push(tri); }
  const P = off[names.indexOf('position')];
  for (const pl of planes) {
    const ax = P + 'xyz'.indexOf(pl.axis), v0 = pl.v, next = [];
    for (const tri of tris) {
      const d = tri.map(v => v[ax] - v0);
      if ((d[0] >= 0 && d[1] >= 0 && d[2] >= 0) || (d[0] <= 0 && d[1] <= 0 && d[2] <= 0)) { next.push(tri); continue; }
      for (const sgn of [1, -1]) { // Sutherland-Hodgman against each side
        const poly = [];
        for (let i = 0; i < 3; i++) { const a = tri[i], b = tri[(i + 1) % 3], da = d[i] * sgn, db = d[(i + 1) % 3] * sgn;
          if (da >= 0) poly.push(a);
          if ((da >= 0) !== (db >= 0)) { const t = da / (da - db), m = new Float32Array(stride); for (let k = 0; k < stride; k++) m[k] = a[k] + (b[k] - a[k]) * t; poly.push(m); } }
        for (let i = 1; i + 1 < poly.length; i++) next.push([poly[0], poly[i], poly[i + 1]]);
      }
    }
    tris = next;
  }
  attrs.forEach((a, i) => { const arr = new Float32Array(tris.length * 3 * sizes[i]); let k = 0;
    for (const tri of tris) for (const v of tri) for (let c = 0; c < sizes[i]; c++) arr[k++] = v[off[i] + c];
    g.setAttribute(names[i], new THREE.BufferAttribute(arr, sizes[i])); });
}
// meshopt-compressed models store positions as normalized integers; transforming those in place clamps them
function toFloat(g) {
  for (const [name, attr] of Object.entries(g.attributes)) {
    if (attr.array instanceof Float32Array && !attr.isInterleavedBufferAttribute) continue;
    const n = attr.count, s = attr.itemSize, out = new Float32Array(n * s);
    for (let i = 0; i < n; i++) for (let k = 0; k < s; k++) out[i * s + k] = attr.getComponent ? attr.getComponent(i, k) : [attr.getX, attr.getY, attr.getZ, attr.getW][k].call(attr, i);
    g.setAttribute(name, new THREE.BufferAttribute(out, s));
  }
  return g;
}
function pick(g, tris) {
  const out = new THREE.BufferGeometry();
  for (const [name, attr] of Object.entries(g.attributes)) {
    const s = attr.itemSize, src = attr.array, dst = new src.constructor(tris.length * 3 * s);
    let k = 0; for (const t of tris) for (let v = 0; v < 3; v++) { const base = (t * 3 + v) * s; for (let i = 0; i < s; i++) dst[k++] = src[base + i]; }
    out.setAttribute(name, new THREE.BufferAttribute(dst, s, attr.normalized));
  }
  return out;
}
// merged geometries must share attribute sets; keep the common ones
function normalizeAttrs(g) { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
  if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
  if (!g.attributes.normal) g.computeVertexNormals(); return g; }
