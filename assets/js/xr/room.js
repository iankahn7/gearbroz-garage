// The showroom as a place you can stand in. The garage's own room, with the two missing walls, its light worked out once while the cars load and then
// only looked up: direct light from the ceiling frame and the wall slots, one bounce off every surface, and the darkening where surfaces meet.
// The whole shell is one draw, every lamp is one draw, and nothing in here needs a mirror pass or post-processing.
import * as THREE from 'three';

const HX = 20, HZ = 18, TOP = 6, LY = 5.4;   // half length, half depth, ceiling, light frame
const pause = () => new Promise(r => setTimeout(r, 0));

/* ================= shaders ================= */
const SHELL_V = `attribute vec3 aL; attribute vec3 aC; attribute vec2 aS; varying vec3 vL; varying vec2 vU; varying float vY; varying float vS; varying vec3 vC; varying float vZ;
void main(){ vL = aL; vC = aC; vU = uv; vY = position.y; vS = aS.x; vec4 v = viewMatrix * vec4(position, 1.); vZ = -v.z; gl_Position = projectionMatrix * v; }`;
// a light slot is part of the wall it sits in: its brightness is averaged over the pixel, so a line thinner than a pixel dims instead of breaking up
const SHELL_F = `varying vec3 vL; varying vec2 vU; varying float vY; varying float vS; varying vec3 vC; varying float vZ; uniform sampler2D uMap; uniform float uK; uniform vec3 uFog;
float slot(float y, float h){ float w = max(fwidth(vY), 1e-4), a = clamp((vY - y + h) / w + .5, 0., 1.), b = clamp((vY - y - h) / w + .5, 0., 1.); return (a - b) * 1.; }
void main(){ vec3 t = texture2D(uMap, vU).rgb; vec3 c = vC * mix(vec3(1.), t * 105., step(.5, vS)) * vL * uK;
  if (vS > 1.5) c += vec3(1., .98, .95) * uK * (1.5 * slot(.12, .025) + 1.0 * slot(5.1, .025));
  float fog = smoothstep(22., 60., vZ); gl_FragColor = vec4(mix(c, uFog, fog), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;
const VS = `varying vec3 vW; varying float vZ; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vec4 v = viewMatrix * w; vZ = -v.z; gl_Position = projectionMatrix * v; }`;
// Sealed concrete. It mirrors what is actually in the room, worked out from where those things are: the light frame, the wall slots, and a soft block of each car's
// own colour. Blur grows with distance. The grain comes from one small tiling picture with smaller copies, so it is steady at a distance and cheap up close.
const FS = `varying vec3 vW; varying float vZ; uniform sampler2D uN; uniform sampler2D uE; uniform sampler2D uSh; uniform vec4 uShR; uniform float uK; uniform float uHi; uniform vec4 uA[2]; uniform vec4 uB[2]; uniform vec3 uFog; uniform vec3 uBase;
float slab(float x, float a, float b, float s){ return smoothstep(a - s, a + s, x) * (1. - smoothstep(b - s, b + s, x)); }
void main(){ vec2 F2 = vW.xz; vec3 E = normalize(cameraPosition - vW); vec4 g = texture2D(uN, F2 * .25); float big = texture2D(uN, F2 * .071 + .37).r * .65 + g.r * .35; float gloss = mix(.42, 1., smoothstep(.30, .70, big));
  vec2 q0 = F2 / 4., tl = .5 - abs(fract(q0) - .5), fw = max(fwidth(q0), vec2(1e-5)); vec2 jw = vec2(.0010) / max(vec2(.0010), fw); vec2 jl = (1. - smoothstep(vec2(.0), max(vec2(.0020), fw * 1.5), tl)) * jw; float joint = max(jl.x, jl.y);
  vec3 lit = texture2D(uE, F2 / vec2(${(HX * 2).toFixed(1)}, ${(HZ * 2).toFixed(1)}) + .5).rgb * 4.; vec3 base = uBase * (.62 + .50 * big + .26 * g.g) * (1. - joint * .75);
  vec2 su = F2 * uShR.xy + uShR.zw; float sh = texture2D(uSh, su).a * step(0., su.x) * step(su.x, 1.) * step(0., su.y) * step(su.y, 1.); sh = min(1., sh * 1.25);
  float wide = 0.; for (int i = 0; i < 2; i++) { vec2 d = max(abs(F2 - uA[i].xy) - uA[i].zw * vec2(.86, .72), 0.); wide += uB[i].w * exp(-dot(d, d) * 3.2); } wide = min(wide, 1.);
  vec3 col = base * lit * uK * (1. - .62 * wide) * (1. - .93 * sh);
  if (uHi > .0) { vec3 N = normalize(vec3((g.b - .5) * .020, 1., (g.a - .5) * .020)); vec3 R = reflect(-E, N); float F = .035 + .80 * pow(1. - max(dot(E, N), 0.), 5.); F *= gloss * (1. - joint) * (1. - .75 * sh);
  float t = (${LY} - vW.y) / max(R.y, .02); vec2 q = vW.xz + R.xz * t; float s = .09 + .040 * t; float up = smoothstep(.02, .10, R.y);
  float fr = max(slab(abs(q.y), 3.68, 3.82, s) * slab(q.x, -6., 6., s), slab(abs(q.x), 5.93, 6.07, s) * slab(q.y, -3.75, 3.75, s)) * .16 / (.10 + s); float zb = q.y - clamp(floor(q.y / 1.25 + .5), -2., 2.) * 1.25; fr += .62 * exp(-zb * zb / (s * s)) * .09 / (.05 + s) * slab(q.x, -5.4, 5.4, s);
  vec3 sky = vec3(1., .985, .96) * (fr * 3.4 + .030) * up + .018;
  float tb = (sign(R.z) * 17.95 - vW.z) / (abs(R.z) < 1e-3 ? 1e-3 : R.z), yb = vW.y + R.y * tb, ta = (sign(R.x) * 19.95 - vW.x) / (abs(R.x) < 1e-3 ? 1e-3 : R.x), ya = vW.y + R.y * ta; float sl = .03 + .010 * min(tb, 60.), sr = .03 + .010 * min(ta, 60.);
  sky += vec3(1., .98, .95) * (tb < ta ? exp(-pow((yb - .12) / sl, 2.)) * .055 / sl : exp(-pow((ya - .12) / sr, 2.)) * .055 / sr);
  float blk = 0.; vec3 tint = vec3(0.);
  for (int i = 0; i < 2; i++) { if (uB[i].w < .5) continue; vec3 o = vW - vec3(uA[i].x, 0., uA[i].y), inv = 1. / (R + vec3(1e-5)); float cov = 0.; vec3 e = vec3(uA[i].z, .47, uA[i].w); vec3 a = (vec3(-e.x, .16, -e.z) - o) * inv, b = (vec3(e.x, .80, e.z) - o) * inv, mn = min(a, b), mx = max(a, b); float n0 = max(max(mn.x, mn.y), mn.z), f0 = min(min(mx.x, mx.y), mx.z); float d0 = max(n0, 0.), so = .10 + .22 * min(d0, 4.); cov = smoothstep(-so, so, f0 - d0) * exp(-d0 * .42);
    a = (vec3(-e.x * .52, .78, -e.z * .72) - o) * inv; b = (vec3(e.x * .22, 1.30, e.z * .72) - o) * inv; mn = min(a, b); mx = max(a, b); n0 = max(max(mn.x, mn.y), mn.z); f0 = min(min(mx.x, mx.y), mx.z); d0 = max(n0, 0.); so = .12 + .24 * min(d0, 4.); float c2 = smoothstep(-so, so, f0 - d0) * exp(-d0 * .35); tint = mix(tint, uB[i].rgb, cov); tint = mix(tint, vec3(.006), c2 * (1. - cov)); blk = max(blk, max(cov, c2)); }
  col += F * uK * mix(sky, tint, blk) * uHi; }
  float fog = smoothstep(22., 60., vZ); gl_FragColor = vec4(mix(col, uFog, fog), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/* ================= the light, worked out once ================= */
// Every lamp as a handful of points. p, direction it mostly faces, strength. The frame shines down and spills a little on the ceiling it hangs from
function lamps() { const L = [], line = (a, b, n, d, k) => { for (let i = 0; i < n; i++) { const t = (i + .5) / n; L.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, d[0], d[1], d[2], k / n]); } };
  for (const z of [-3.75, 3.75]) { line([-6, LY, z], [6, LY, z], 8, [0, -1, 0], 12 * .14 * 2.4); line([-6, LY, z], [6, LY, z], 8, [0, 1, 0], 12 * .14 * .7); }
  for (const x of [-6, 6]) line([x, LY, -3.75], [x, LY, 3.75], 5, [0, -1, 0], 7.5 * .14 * 2.4); for (let i = -2; i <= 2; i++) line([-5.4, LY, i * 1.25], [5.4, LY, i * 1.25], 7, [0, -1, 0], 10.8 * .07 * 1.6);
  for (const [y, k] of [[.12, 1.5], [5.1, 1.0]]) { for (const s of [-1, 1]) { line([-HX, y, s * HZ], [HX, y, s * HZ], 14, [0, 0, -s], HX * 2 * .05 * k * 2.2); line([s * HX, y, -HZ], [s * HX, y, HZ], 12, [-s, 0, 0], HZ * 2 * .05 * k * 2.2); } } return L; }
const LAMPS = lamps();
function direct(x, y, z, nx, ny, nz) { let e = 0; for (const l of LAMPS) { const dx = l[0] - x, dy = l[1] - y, dz = l[2] - z, d2 = dx * dx + dy * dy + dz * dz + .06, d = Math.sqrt(d2), c = (dx * nx + dy * ny + dz * nz) / d, o = -(dx * l[3] + dy * l[4] + dz * l[5]) / d; if (c > 0 && o > 0) e += l[6] * c * o / d2; } return e; }
// one bounce: the room's six sides in tiles two metres across, each passing on what it received
let PATCH = null; function patches() { if (PATCH) return PATCH; const P = [], add = (x, y, z, nx, ny, nz, a, r) => P.push([x, y, z, nx, ny, nz, a * r * direct(x, y, z, nx, ny, nz) / Math.PI]); for (let i = 0; i < 16; i++) for (let j = 0; j < 14; j++) { const x = (i + .5) / 16 * 40 - 20, z = (j + .5) / 14 * 36 - 18, a = 2.5 * 36 / 14; add(x, 0, z, 0, 1, 0, a, .34); add(x, TOP, z, 0, -1, 0, a, .22); } for (let i = 0; i < 16; i++) for (let j = 0; j < 3; j++) { const u = (i + .5) / 16, y = j * 2 + 1; for (const s of [-1, 1]) { add(u * 40 - 20, y, s * HZ, 0, 0, -s, 5, .3); add(s * HX, y, u * 36 - 18, -s, 0, 0, 4.5, .3); } } return PATCH = P; }
function gather(x, y, z, nx, ny, nz) { let e = 0; for (const p of patches()) { const dx = p[0] - x, dy = p[1] - y, dz = p[2] - z, d2 = dx * dx + dy * dy + dz * dz + 1.2, d = Math.sqrt(d2), c = (dx * nx + dy * ny + dz * nz) / d, o = -(dx * p[3] + dy * p[4] + dz * p[5]) / d; if (c > 0 && o > 0) e += p[6] * c * o / d2; } return e; }
const corner = d => .58 + .42 * (1 - Math.exp(-Math.max(0, d) / .55)), GAIN = 6.4;
const light = (x, y, z, nx, ny, nz, out) => { const a = direct(x, y, z, nx, ny, nz) * GAIN, b = (gather(x, y, z, nx, ny, nz) + .010) * GAIN; let k = 1; if (!ny || Math.abs(ny) < .5) k = corner(y) * corner(TOP - y); if (Math.abs(nx) < .5) k *= corner(HX - Math.abs(x)); if (Math.abs(nz) < .5) k *= corner(HZ - Math.abs(z)); out[0] = (a + b * .97) * k; out[1] = (a * .985 + b * .985) * k; out[2] = (a * .955 + b * 1.02) * k; return out; };

let BAKED = null;   // kept for the next visit in the same tab
export async function bakeRoom() { if (BAKED) return BAKED; const pos = [], uv = [], col = [], lit = [], sty = [], idx = [], c = [0, 0, 0]; let n = 0, t0 = performance.now();
  const breathe = async () => { if (performance.now() - t0 > 7) { await pause(); t0 = performance.now(); } };
  // a flat sheet cut along the given lines. style 0 plain, 1 concrete picture, 2 concrete wall with light slots
  async function sheet(o, U, V, us, vs, N, albedo, style, tex) { const b = n; for (const v of vs) { for (const u of us) { const x = o[0] + U[0] * u + V[0] * v, y = o[1] + U[1] * u + V[1] * v, z = o[2] + U[2] * u + V[2] * v; light(x + N[0] * .01, y + N[1] * .01, z + N[2] * .01, ...N, c); pos.push(x, y, z); uv.push(u * tex[0], v * tex[1]); col.push(...albedo); lit.push(c[0], c[1], c[2]); sty.push(style, 0); n++; } await breathe(); }
    const w = us.length; for (let j = 0; j < vs.length - 1; j++) for (let i = 0; i < w - 1; i++) { const a = b + j * w + i; idx.push(a, a + 1, a + w + 1, a, a + w + 1, a + w); } }
  const steps = (a, b, k) => Array.from({ length: k + 1 }, (_, i) => a + (b - a) * i / k), wallY = [0, .04, .09, .15, .22, .32, .5, .8, 1.3, 2, 2.8, 3.6, 4.3, 4.75, 4.95, 5.05, 5.15, 5.3, 5.6, 6], W = [.150, .155, .168];
  await sheet([-HX, 0, -HZ], [1, 0, 0], [0, 1, 0], steps(0, 40, 40), wallY, [0, 0, 1], W, 2, [6 / 64, .2]); await sheet([HX, 0, HZ], [-1, 0, 0], [0, 1, 0], steps(0, 40, 40), wallY, [0, 0, -1], W, 2, [6 / 64, .2]);
  await sheet([-HX, 0, HZ], [0, 0, -1], [0, 1, 0], steps(0, 36, 36), wallY, [1, 0, 0], W, 2, [6 / 64, .2]); await sheet([HX, 0, -HZ], [0, 0, 1], [0, 1, 0], steps(0, 36, 36), wallY, [-1, 0, 0], W, 2, [6 / 64, .2]);
  await sheet([-HX, TOP, -HZ], [1, 0, 0], [0, 0, 1], steps(0, 40, 40), steps(0, 36, 36), [0, -1, 0], [.085, .088, .096], 1, [1 / 8, 1 / 8]);
  async function box(cx, cy, cz, w, h, d, albedo, style = 0, k = 1, skip = '') { const x = w / 2, y = h / 2, z = d / 2, s = (a, q) => steps(0, a, q); const F = [['f', [cx - x, cy - y, cz + z], [1, 0, 0], [0, 1, 0], w, h, [0, 0, 1]], ['b', [cx + x, cy - y, cz - z], [-1, 0, 0], [0, 1, 0], w, h, [0, 0, -1]], ['r', [cx + x, cy - y, cz + z], [0, 0, -1], [0, 1, 0], d, h, [1, 0, 0]], ['l', [cx - x, cy - y, cz - z], [0, 0, 1], [0, 1, 0], d, h, [-1, 0, 0]], ['t', [cx - x, cy + y, cz + z], [1, 0, 0], [0, 0, -1], w, d, [0, 1, 0]], ['u', [cx - x, cy - y, cz - z], [1, 0, 0], [0, 0, 1], w, d, [0, -1, 0]]]; for (const [q, o, U, V, a, b, N] of F) if (!skip.includes(q)) await sheet(o, U, V, s(a, Math.max(1, Math.min(k, Math.ceil(a)))), s(b, Math.max(1, Math.min(k, Math.ceil(b)))), N, albedo, style, [.12, .2]); }
  for (const [x, z] of [[-12, -14], [12, -14], [-16, 10]]) await box(x, 3, z, .8, 6, .8, W, 1, 6, 'tu');
  // what the light frame hangs in: extruded rails above each lamp, and the rods that carry them
  const rail = [.030, .031, .034]; for (const z of [-3.75, 3.75]) await box(0, 5.455, z, 12.2, .06, .20, rail, 0, 6); for (const x of [-6, 6]) await box(x, 5.455, 0, .20, .06, 7.7, rail, 0, 4); for (let i = -2; i <= 2; i++) await box(0, 5.495, i * 1.25, 11.8, .05, .11, rail, 0, 6); for (const x of [-6, -2, 2, 6]) for (const z of [-3.75, 3.75]) await box(x, 5.74, z, .022, .52, .022, rail, 0, 1, 'tu');
  // steel beams across the ceiling, and the frame of the roller door on the entrance wall
  for (const z of [-13.5, -9, 9, 13.5]) await box(0, 5.86, z, 40, .28, .22, [.046, .048, .054], 0, 20, 't'); for (const z of [-4.72, 4.72]) await box(19.92, 2.14, z, .16, 4.28, .16, [.05, .052, .057], 0, 4); await box(19.92, 4.36, 0, .16, .16, 9.6, [.05, .052, .057], 0, 8);
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('aC', new THREE.Float32BufferAttribute(col, 3)); geo.setAttribute('aL', new THREE.Float32BufferAttribute(lit, 3)); geo.setAttribute('aS', new THREE.Float32BufferAttribute(sty, 2)); geo.setIndex(idx);
  // the floor's light, a value every 60 cm, smooth in between
  const FW = 64, FH = 58, E = new Uint8Array(FW * FH * 4); for (let j = 0; j < FH; j++) { for (let i = 0; i < FW; i++) { light((i + .5) / FW * 40 - 20, 0, (j + .5) / FH * 36 - 18, 0, 1, 0, c); const o = (j * FW + i) * 4; for (let k = 0; k < 3; k++) E[o + k] = Math.min(255, c[k] / 4 * 255); E[o + 3] = 255; } await breathe(); }
  return BAKED = { geo, E, FW, FH }; }

// the concrete's grain: broad stains, fine specks and a gentle waviness, tiling every four metres
let GRAIN = null; function grain() { if (GRAIN) return GRAIN; const N = 512, d = new Uint8Array(N * N * 4), tile = (cells, seed) => { let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, a = Float32Array.from({ length: cells * cells }, r); return (x, y) => { x *= cells / N; y *= cells / N; const i = x | 0, j = y | 0; let f = x - i, h = y - j; f = f * f * (3 - 2 * f); h = h * h * (3 - 2 * h); const A = (p, q) => a[(p % cells) + (q % cells) * cells]; return (A(i, j) * (1 - f) + A(i + 1, j) * f) * (1 - h) + (A(i, j + 1) * (1 - f) + A(i + 1, j + 1) * f) * h; }; };
  const a = tile(4, 7), b = tile(11, 19), c = tile(37, 31), f = tile(170, 43), g = tile(256, 5), u = tile(28, 61), v = tile(28, 83); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const o = (y * N + x) * 4; d[o] = 255 * (a(x, y) * .5 + b(x, y) * .32 + c(x, y) * .18); d[o + 1] = 255 * (f(x, y) * .55 + g(x, y) * .45); d[o + 2] = 255 * (u(x, y) * .75 + f(x, y) * .25); d[o + 3] = 255 * (v(x, y) * .75 + g(x, y) * .25); }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return GRAIN = t; }

export async function createRoom(X) {
  const G = X.G, S = G.scene, add = [], hid = [], own = [], base = await bakeRoom(), cs = G.xr.contact, csMap = cs.children.find(o => o.isMesh && o.material.map)?.material.map, CW = 16, CH = 12;
  const lm = new THREE.DataTexture(base.E, base.FW, base.FH); lm.magFilter = lm.minFilter = THREE.LinearFilter; lm.needsUpdate = true; own.push(lm); const fogC = new THREE.Color(0x040507), uK = { value: 1 };
  const U = { uN: { value: grain() }, uE: { value: lm }, uSh: { value: csMap }, uShR: { value: new THREE.Vector4(1 / CW, 1 / CH, .5, .5) }, uK, uHi: { value: 1 }, uBase: { value: new THREE.Color(.052, .055, .061) }, uA: { value: [new THREE.Vector4(), new THREE.Vector4()] }, uB: { value: [new THREE.Vector4(.012, .085, .46, 1), new THREE.Vector4(.42, .43, .45, 1)] }, uFog: { value: fogC } };
  const hide = o => { if (o && o.visible) { hid.push(o); o.visible = false; } }, put = o => { S.add(o); add.push(o); o.userData.xr = true; o.matrixAutoUpdate = false; o.updateMatrix(); return o; };
  // everything plain in the page's room is replaced by the baked shell. The logo, the lettering and the glow behind them stay
  let wall = null; G.xr.room().traverse(o => { if (!o.isMesh || o === G.refl || o === G.floorOver) return; if (o.material?.map && o.material.isMeshStandardMaterial && !wall) wall = o.material.map; if (o.material?.isMeshStandardMaterial || (o.material?.isMeshBasicMaterial && !o.material.map)) hide(o); }); hide(G.refl); hide(G.floorOver); hide(cs.children.find(o => o.isMesh && o.material.map));
  const wm = wall.clone(); wm.repeat.set(1, 1); wm.needsUpdate = true; own.push(wm);
  const shell = put(new THREE.Mesh(base.geo, new THREE.ShaderMaterial({ vertexShader: SHELL_V, fragmentShader: SHELL_F, uniforms: { uMap: { value: wm }, uK, uFog: { value: fogC } } }))); shell.name = 'xr_shell'; shell.renderOrder = 3; shell.frustumCulled = false;   // drawn after the cars, so nothing hidden behind them is ever shaded
  const floor = put(new THREE.Mesh(new THREE.PlaneGeometry(HX * 2, HZ * 2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: U }))); floor.name = 'xr_floor'; floor.renderOrder = 4;
  // all lamps in one draw
  const bars = []; const bar = (x, y, z, w, h, d, k) => { const g = new THREE.BoxGeometry(w, h, d).translate(x, y, z), n = g.attributes.position.count; g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3).fill(k), 3)); bars.push(g); };
  for (const z of [-3.75, 3.75]) bar(0, LY, z, 12, .05, .14, 2.4); for (const x of [-6, 6]) bar(x, LY, 0, .14, .05, 7.5, 2.4); for (let i = -2; i <= 2; i++) bar(0, 5.45, i * 1.25, 10.8, .04, .07, 1.6); for (const [x, z] of [[-12, -14], [12, -14], [-16, 10]]) bar(x, 3, z + .401, .04, 5.2, .004, 1.1); bar(19.83, 4.27, 0, .02, .03, 9.2, .9);
  const lg = merge(bars), led = put(new THREE.Mesh(lg, new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(1, .98, .95) }))); led.name = 'xr_lamps'; led.renderOrder = 2; const led0 = led.material.color.clone();
  // a wide roller door on the entrance wall, so the room reads as a garage from inside
  const c = document.createElement('canvas'); c.width = 64; c.height = 512; { const g = c.getContext('2d'); for (let i = 0; i < 16; i++) { const y = i * 32, gr = g.createLinearGradient(0, y, 0, y + 32); gr.addColorStop(0, '#5a606a'); gr.addColorStop(.5, '#3a3f47'); gr.addColorStop(.94, '#1d2025'); gr.addColorStop(1, '#08090b'); g.fillStyle = gr; g.fillRect(0, y, 64, 32); } } const dt = new THREE.CanvasTexture(c); dt.colorSpace = THREE.SRGBColorSpace; dt.anisotropy = 4; own.push(dt); const door = put(new THREE.Mesh(new THREE.PlaneGeometry(9.3, 4.28).rotateY(-Math.PI / 2).translate(19.96, 2.14, 0), new THREE.MeshBasicMaterial({ map: dt }))); door.renderOrder = 2; const dk = new THREE.Color(.46, .47, .49);
  const env = S.environmentIntensity; let lastK = -1;
  return { floor, shell, led, U, uK, base: env, cars(list) { list.forEach((c, i) => { U.uA.value[i].set(c.x, c.z, c.hl, c.hw); U.uB.value[i].w = c.on ? 1 : 0; }); },
    detail(v) { U.uHi.value = v ? 1 : 0; },   // the floor's reflections are the first thing a slow headset can do without
    tick() { const k = S.environmentIntensity / this.base; if (k === lastK) return; lastK = k; uK.value = k; led.material.color.copy(led0).multiplyScalar(.2 + .8 * k); door.material.color.copy(dk).multiplyScalar(k); },
    dispose() { for (const o of add) { o.removeFromParent(); if (o.geometry !== base.geo) o.geometry.dispose(); o.material.dispose(); } base.geo.dispose(); GRAIN?.dispose(); for (const t of own) t.dispose(); for (const o of hid) o.visible = true; } };
}
function merge(list) { let nv = 0, ni = 0; for (const g of list) { nv += g.attributes.position.count; ni += g.index.count; } const P = new Float32Array(nv * 3), C = new Float32Array(nv * 3), I = new Uint16Array(ni); let v = 0, i = 0; for (const g of list) { P.set(g.attributes.position.array, v * 3); C.set(g.attributes.color.array, v * 3); for (const k of g.index.array) I[i++] = k + v; v += g.attributes.position.count; g.dispose(); } const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(P, 3)); o.setAttribute('color', new THREE.BufferAttribute(C, 3)); o.setIndex(new THREE.BufferAttribute(I, 1)); return o; }
