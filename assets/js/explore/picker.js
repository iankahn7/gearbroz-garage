// Depth-aware picking. The scene around the pointer is redrawn into a tiny buffer where every control writes its own number,
// so spokes, glass, closed lids and trim block a control exactly as they do on screen, and moving parts need no bookkeeping.
import * as THREE from 'three';

const VS = 'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', FS = 'uniform vec3 id;void main(){gl_FragColor=vec4(id,1.);}';
export class Picker {
  constructor(G) { this.G = G; this.scene = new THREE.Scene(); this.scene.matrixWorldAutoUpdate = false; this.cam = new THREE.PerspectiveCamera(); this.cam.matrixAutoUpdate = false; this.cam.matrixWorldAutoUpdate = false; this.items = []; this.byId = new Map(); this.mats = []; this.N = 33;
    this.rt = new THREE.WebGLRenderTarget(this.N, this.N, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); this.buf = new Uint8Array(this.N * this.N * 4); this.black = this.mat(0); }
  mat(n) { const m = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide, uniforms: { id: { value: new THREE.Vector3((n & 255) / 255, (n >> 8 & 255) / 255, 0) } }, toneMapped: false }); this.mats.push(m); return m; }
  // geometry that only hides what is behind it, sharing the live world matrix of its source
  occluder(src, when) { const m = new THREE.Mesh(src.geometry, this.black); m.matrixAutoUpdate = false; m.matrixWorld = src.matrixWorld; m.frustumCulled = true; this.scene.add(m); this.items.push({ m, src, when, occ: true }); return m; }
  // a pickable shape: either an existing mesh or a proxy geometry whose world matrix the caller keeps
  target(id, geometry, matrixWorld, when, src) { const n = this.byId.size + 1, prev = this.byId.get(id); const num = prev ? prev.n : n; if (!prev) { this.byId.set(id, { n: num, id }); this[num] = id; } const m = new THREE.Mesh(geometry, this.mat(num)); m.matrixAutoUpdate = false; m.matrixWorld = matrixWorld; this.scene.add(m); this.items.push({ m, src, when, id }); return m; }
  _render(x, y, w, h, W, H, cam, ctx, rt) {
    const R = this.G.renderer, c = this.cam; c.fov = cam.fov; c.aspect = cam.aspect; c.near = cam.near; c.far = 30; c.setViewOffset(W, H, x, y, w, h); c.updateProjectionMatrix(); c.matrixWorld.copy(cam.matrixWorld); c.matrixWorldInverse.copy(cam.matrixWorld).invert();
    for (const i of this.items) { let v = !i.when || i.when(ctx); if (v && i.src) for (let o = i.src; o && v; o = o.parent) if (!o.visible && !o.userData.pickAlways) v = false; i.m.visible = v; }
    const t0 = R.getRenderTarget(), ac = R.autoClear, cc = R.getClearColor(new THREE.Color()), ca = R.getClearAlpha(), sh = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; R.setRenderTarget(rt); R.setClearColor(0, 0); R.autoClear = true; R.clear(); R.render(this.scene, c); R.setRenderTarget(t0); R.setClearColor(cc, ca); R.autoClear = ac; R.shadowMap.autoUpdate = sh; }
  // nearest target to a point, within `radius` css pixels
  at(px, py, radius, ctx) { const N = this.N, s = Math.max(1, (radius * 2 + 1) / N), size = Math.max(3, Math.round(N * s)), h = size / 2; this._render(px - h, py - h, size, size, innerWidth, innerHeight, this.G.camera, ctx, this.rt); this.G.renderer.readRenderTargetPixels(this.rt, 0, 0, N, N, this.buf);
    let best = null, bd = 1e9; const c = (N - 1) / 2; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = (j * N + i) * 4, n = this.buf[k] + this.buf[k + 1] * 256; if (!n) continue; const d = Math.hypot(i - c, j - c) * size / N; if (d < bd && d <= radius + .7) { bd = d; best = this[n]; } } return best; }
  // how much of each target can be seen from a camera; used to choose close-up views and by the reach test
  census(cam, w, h, ctx) { const rt = new THREE.WebGLRenderTarget(w, h, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); const b = new Uint8Array(w * h * 4); this._render(0, 0, w, h, w, h, cam, ctx, rt); this.G.renderer.readRenderTargetPixels(rt, 0, 0, w, h, b); rt.dispose(); const o = {}; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const k = (j * w + i) * 4, n = b[k] + b[k + 1] * 256; if (!n) continue; const e = o[this[n]] ??= { px: 0, x: 0, y: 0, x0: w, x1: 0, y0: h, y1: 0 }; e.px++; e.x += i; e.y += h - 1 - j; e.x0 = Math.min(e.x0, i); e.x1 = Math.max(e.x1, i); e.y0 = Math.min(e.y0, h - 1 - j); e.y1 = Math.max(e.y1, h - 1 - j); } for (const e of Object.values(o)) { e.x /= e.px; e.y /= e.px; } return { hits: o, buf: b, idAt: (x, y) => { const k = ((h - 1 - y) * w + x) * 4; return this[b[k] + b[k + 1] * 256] || null; } }; }
  dispose() { this.rt.dispose(); for (const m of this.mats) m.dispose(); for (const i of this.items) if (i.own) i.m.geometry.dispose(); this.scene.clear(); this.items = []; this.byId.clear(); }
}
