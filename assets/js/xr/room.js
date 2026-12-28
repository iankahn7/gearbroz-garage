// The showroom as a place you can stand in. It is the garage's own room, with the two missing walls, a polished concrete floor that needs no mirror pass, and no post-processing.
import * as THREE from 'three';

const VS = `varying vec3 vW; varying vec2 vF; varying float vZ; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vF = w.xz; vec4 v = viewMatrix * w; vZ = -v.z; gl_Position = projectionMatrix * v; }`;
// The floor mirrors what is actually in the room, worked out per pixel from where those things are: the light frame overhead, the light slots along the walls, and a soft
// block of each car's own colour. Blur grows with distance the way it does on sealed concrete.
const FS = `varying vec3 vW; varying vec2 vF; varying float vZ; uniform sampler2D uMap; uniform float uK; uniform vec4 uA[2]; uniform vec4 uB[2]; uniform vec3 uFog;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
float slab(float x, float a, float b, float s){ return smoothstep(a - s, a + s, x) * (1. - smoothstep(b - s, b + s, x)); }
void main(){ vec3 E = normalize(cameraPosition - vW); float big = n(vF * .55) * .6 + n(vF * 1.9) * .4, fine = n(vF * 34.); float gloss = mix(.35, 1., smoothstep(.25, .75, big)); vec2 tl = abs(fract(vF / 4.) - .5); float joint = 1. - smoothstep(.0012, .0030, min(.5 - tl.x, .5 - tl.y));
  vec3 base = texture2D(uMap, vF * .25).rgb; base = mix(vec3(.0125, .0135, .0155), vec3(.026, .028, .032), big * .7 + fine * .3) + base * .55; base *= 1. - joint * .72;
  // light from the frame falls off toward the walls
  float pool = exp(-dot(vF * vec2(.105, .15), vF * vec2(.105, .15))); vec3 col = base * (.30 + 1.9 * pool) * uK;
  float wob = (n(vF * 7.) - .5) * .010 + (fine - .5) * .006; vec3 N = normalize(vec3(wob, 1., (n(vF * 7. + 9.) - .5) * .010)); vec3 R = reflect(-E, N); float F = .035 + .80 * pow(1. - max(dot(E, N), 0.), 5.); F *= gloss * (1. - joint);
  float t = (5.4 - vW.y) / max(R.y, .02); vec2 q = vW.xz + R.xz * t; float s = .10 + .045 * t; float up = smoothstep(.02, .10, R.y);
  float fr = max(slab(abs(q.y), 3.68, 3.82, s) * slab(q.x, -6., 6., s), slab(abs(q.x), 5.93, 6.07, s) * slab(q.y, -3.75, 3.75, s)) * .16 / (.10 + s); float zb = q.y - clamp(floor(q.y / 1.25 + .5), -2., 2.) * 1.25; fr += .62 * exp(-zb * zb / (s * s)) * .09 / (.05 + s) * slab(q.x, -5.4, 5.4, s);
  vec3 sky = vec3(1., .985, .96) * fr * 2.3 * up;
  // the slots at the foot of the walls draw long lines across the polish
  float tb = (-17.95 - vW.z) / min(R.z, -1e-3), yb = vW.y + R.y * tb, ta = (-19.95 - vW.x) / min(R.x, -1e-3), ya = vW.y + R.y * ta; float sl = .03 + .010 * min(tb, 60.), sr = .03 + .010 * min(ta, 60.);
  if (R.z < 0.) sky += vec3(1., .98, .95) * exp(-pow((yb - .12) / sl, 2.)) * .055 / sl; if (R.x < 0.) sky += vec3(1., .98, .95) * exp(-pow((ya - .12) / sr, 2.)) * .055 / sr;
  float blk = 0.; vec3 tint = vec3(0.);
  for (int i = 0; i < 2; i++) { if (uB[i].w < .5) continue; vec3 o = vW - vec3(uA[i].x, 0., uA[i].y), inv = 1. / (R + vec3(1e-5)); float cov = 0.; vec3 e = vec3(uA[i].z, .47, uA[i].w); vec3 a = (vec3(-e.x, .16, -e.z) - o) * inv, b = (vec3(e.x, .80, e.z) - o) * inv, mn = min(a, b), mx = max(a, b); float n0 = max(max(mn.x, mn.y), mn.z), f0 = min(min(mx.x, mx.y), mx.z); float d0 = max(n0, 0.), so = .10 + .22 * min(d0, 4.); cov = smoothstep(-so, so, f0 - d0) * exp(-d0 * .42);
    a = (vec3(-e.x * .52, .78, -e.z * .72) - o) * inv; b = (vec3(e.x * .22, 1.30, e.z * .72) - o) * inv; mn = min(a, b); mx = max(a, b); n0 = max(max(mn.x, mn.y), mn.z); f0 = min(min(mx.x, mx.y), mx.z); d0 = max(n0, 0.); so = .12 + .24 * min(d0, 4.); float c2 = smoothstep(-so, so, f0 - d0) * exp(-d0 * .35); tint = mix(tint, uB[i].rgb, cov); tint = mix(tint, vec3(.006), c2 * (1. - cov)); blk = max(blk, max(cov, c2)); }
  col += F * uK * mix(sky, tint, blk); float fog = smoothstep(14., 46., vZ); gl_FragColor = vec4(mix(col, uFog, fog), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function createRoom(X) {
  const G = X.G, sc = X.scene, S = G.scene, add = [], hid = [], U = { uMap: { value: G.floorOver.material.map }, uK: { value: 1 }, uA: { value: [new THREE.Vector4(), new THREE.Vector4()] }, uB: { value: [new THREE.Vector4(.012, .075, .42, 1), new THREE.Vector4(.36, .37, .39, 1)] }, uFog: { value: new THREE.Color(0x040507) } }; void sc;
  const hide = o => { if (o && o.visible) { hid.push(o); o.visible = false; } }, put = o => { S.add(o); add.push(o); o.userData.xr = true; return o; };
  let wall = null; G.xr.room().traverse(o => { if (!wall && o.isMesh && o.material?.map && o.geometry.parameters?.width === 64) wall = o.material; });
  hide(G.refl); hide(G.floorOver);
  const floor = put(new THREE.Mesh(new THREE.PlaneGeometry(40.2, 36.2).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: U }))); floor.position.set(0, 0, 0); floor.renderOrder = -2;
  if (wall) { const a = put(new THREE.Mesh(new THREE.PlaneGeometry(40, 10), wall)), b = put(new THREE.Mesh(new THREE.PlaneGeometry(36, 10), wall)); a.rotation.y = Math.PI; a.position.set(0, 5, 18); b.rotation.y = -Math.PI / 2; b.position.set(20, 5, 0);
    const led = k => new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .98, .95).multiplyScalar(k) }), lo = led(1.4), hi = led(.9); for (const [y, m] of [[.12, lo], [5.1, hi]]) { const p = put(new THREE.Mesh(new THREE.PlaneGeometry(40, .05), m)), q = put(new THREE.Mesh(new THREE.PlaneGeometry(36, .05), m)); p.rotation.y = Math.PI; p.position.set(0, y, 17.98); q.rotation.y = -Math.PI / 2; q.position.set(19.98, y, 0); }
    // a wide roller door on the entrance wall, so the room reads as a garage from inside
    const c = document.createElement('canvas'); c.width = 64; c.height = 512; const g = c.getContext('2d'); for (let i = 0; i < 16; i++) { const y = i * 32, gr = g.createLinearGradient(0, y, 0, y + 32); gr.addColorStop(0, '#2b2f36'); gr.addColorStop(.5, '#171a1f'); gr.addColorStop(.94, '#0c0e11'); gr.addColorStop(1, '#030405'); g.fillStyle = gr; g.fillRect(0, y, 64, 32); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const d = put(new THREE.Mesh(new THREE.PlaneGeometry(9, 4.2), new THREE.MeshStandardMaterial({ map: t, roughness: .55, metalness: .5, envMapIntensity: .25 }))); d.rotation.y = -Math.PI / 2; d.position.set(19.96, 2.1, 0);
    const rim = hi.clone(); for (const [w, h, y, z] of [[9.2, .035, 4.24, 0], [.035, 4.24, 2.12, 4.6], [.035, 4.24, 2.12, -4.6]]) { const p = put(new THREE.Mesh(new THREE.PlaneGeometry(w, h), rim)); p.rotation.y = -Math.PI / 2; p.position.set(19.95, y, z); } }
  const env = S.environmentIntensity;
  return { floor, U, cars(list) { list.forEach((c, i) => { U.uA.value[i].set(c.x, c.z, c.hl, c.hw); U.uB.value[i].w = c.on ? 1 : 0; }); }, tick() { U.uK.value = S.environmentIntensity / env; }, dispose() { for (const o of add) { o.removeFromParent(); o.geometry.dispose(); if (o.material !== wall) o.material.dispose(); } for (const o of hid) o.visible = true; } };
}
