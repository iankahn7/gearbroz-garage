// Winter exhaust: water, not smoke. A litre of burnt petrol makes about a litre of water. It leaves the pipe as clear steam and only turns white where it has mixed
// with enough cold air to be over-saturated, then dries out again as it mixes further. That is worked out here for every puff from the outside temperature,
// the humidity, the temperature of the gas and how far it has thinned out, so weather and engine warmth change the plume by themselves.
//
// Puffs move on the processor (they need the wind, the throttle and the shape of the car) in fixed arrays that are never grown. Drawing is on the graphics card: soft
// round volumes with their own piece of 3D noise, at half size, only where the plume is, faded against the depth of the scene and laid over the picture once.
import * as THREE from 'three';
import { Pass, FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { CARS } from '/assets/js/ignition/cars.js';

const clamp = (v, a, b) => v < a ? a : v > b ? b : v, sm = (v, a, b) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const AIR = 84000;   // Albuquerque, about 1,600 m up: air pressure in pascals
export const sat = T => T >= 0 ? 610.94 * Math.exp(17.625 * T / (T + 243.04)) / AIR : 611.21 * Math.exp(22.587 * T / (T + 273.86)) / AIR;   // most water the air can hold, as a share of it
// how much of the mix is droplets: f is how much of the puff is still exhaust. Returns a share by volume
export function droplets(f, Tg, xg, Ta, xa) { const T = Ta + f * (Tg - Ta), x = xa + f * (xg - xa), over = x - sat(T); if (over <= 0) return 0; return over * (1 - .32 * clamp(over / Math.max(x, 1e-6), 0, 1)); }   // forming droplets gives off heat, which keeps some of it clear
// a number for the page: how thick the plume is a hand's width behind the pipe, 0 to 1
export function outlook(Tg, Ta, rh) { let m = 0, far = 0; const xa = rh * sat(Ta), xg = Math.min(.125, sat(Math.max(Tg, Ta + 4)) * 1.1); for (let f = .95; f > .01; f *= .9) { const d = droplets(f, Tg, xg, Ta, xa) / f; if (d > m) m = d; if (d > .012) far = 1 - f; } return { thick: clamp(m / .075, 0, 1), far }; }

const VS = `precision highp float; attribute vec4 aP; attribute vec4 aD; uniform vec3 uR, uU; uniform float uFlip; varying vec2 vUv; varying vec3 vW; varying vec4 vD; varying float vR; varying float vZ;
void main(){ vUv = position.xy; vD = aD; vR = aP.w; vec3 c = aP.xyz; vec3 w = c + (uR * position.x + uU * position.y) * aP.w; if (uFlip > .5) w.y = -w.y; vW = w; vec4 v = viewMatrix * vec4(w, 1.); vZ = -v.z; gl_Position = projectionMatrix * v; }`;
const FS = `precision highp float; precision highp sampler3D; varying vec2 vUv; varying vec3 vW; varying vec4 vD; varying float vR; varying float vZ;
uniform sampler3D uN; uniform sampler2D uDepth; uniform vec2 uRes; uniform float uNear, uFar, uFlip, uTime, uFine; uniform vec3 uR, uU, uV, uAmb, uSky; uniform vec4 uL[4]; uniform vec4 uC[4];
float lin(float d){ float z = d * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
void main(){ float q = dot(vUv, vUv); if (q > 1.) discard; float th = sqrt(1. - q);
  vec2 suv = gl_FragCoord.xy / uRes; float sz = lin(texture2D(uDepth, suv).x);
  if (uFlip > .5) { // seen in the polished floor: only where the floor is what the camera sees
    vec3 fw = cameraPosition + normalize(vW - cameraPosition) * (sz / max(1e-4, dot(normalize(vW - cameraPosition), -uV))); if (abs(fw.y) > .02) discard; }
  float gap = sz - vZ, soft = uFlip > .5 ? 1. : smoothstep(-vR * .10, vR * .75 + .02, gap); if (soft <= 0.) discard;
  // its own piece of noise, fixed to the puff and slowly churning, never a turning picture
  vec3 o = (uR * vUv.x + uU * vUv.y) * vR - uV * (-th * vR * .45); float fq = .62 / (.10 + vR * .75); vec3 s = vec3(vD.y * 7.13, vD.y * 3.71 + vD.z * .035, vD.y * 11.9 - vD.z * .05);
  float n = texture(uN, o * fq + s).r; float fine = texture(uN, o * fq * 2.7 + s * 1.7 + vec3(0., -vD.z * .09, 0.)).g; n = mix(n, fine, .30);
  // young vapour is close and round; as it ages it is pulled into threads and holes open in it
  float old = smoothstep(.15, 2.6, vD.z), body = smoothstep(.30 + .10 * old, 1.06, th * .66 + (n - .5) * (1.0 + 1.5 * old) + .22); body *= smoothstep(0., .55, th);
  float a = 1. - exp(-vD.x * body * 2.4); a *= soft * smoothstep(.06, .55, vZ); if (a < .0015) discard;
  // light: the ceiling strips from above, a little more through the thin edges, shade inside the thick parts
  float shade = 1.; if (uFine > .5) { float n2 = texture(uN, (o + vec3(.0, vR * .30, .0)) * fq + s).r; shade = clamp(1. + (n - n2) * 2.3, .45, 1.7); }
  float lit = .5 + .5 * (vUv.y * uU.y * .8 + th * uV.y * .6); vec3 col = uAmb * (.34 + .78 * lit * lit) * shade + uSky * (1. - body) * .55;
  for (int i = 0; i < 4; i++) { if (uC[i].a <= 0.) continue; vec3 d = uL[i].xyz - vW; if (uFlip > .5) d = vec3(d.x, uL[i].y + vW.y, d.z); float r2 = dot(d, d); col += uC[i].rgb * uC[i].a * exp(-sqrt(r2) * .55) / (.10 + r2) * (.4 + .6 * shade); }
  gl_FragColor = vec4(col * a, a); }`;
const MIX = `varying vec2 vUv; uniform sampler2D tDiffuse, tV, uDepth; uniform vec2 uLow; uniform float uNear, uFar;
float lin(float d){ float z = d * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
void main(){ vec4 base = texture2D(tDiffuse, vUv); vec2 p = vUv * uLow - .5, b = floor(p), f = p - b; float z0 = lin(texture2D(uDepth, vUv).x), ws = 0.; vec4 s = vec4(0.);
  for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) { vec2 o = vec2(float(i), float(j)), u = (b + o + .5) / uLow; float w = (i == 0 ? 1. - f.x : f.x) * (j == 0 ? 1. - f.y : f.y); float z = lin(texture2D(uDepth, u).x); w = (w + .002) / (.01 + abs(z - z0) / max(z0, .2)); s += texture2D(tV, u) * w; ws += w; }
  s /= ws; gl_FragColor = vec4(base.rgb * (1. - s.a) + s.rgb, base.a); }`;

function noise3(N = 48) { // two layers of smooth tiling noise, made once
  const d = new Uint8Array(N * N * N * 2); let seed = 91; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, fade = t => t * t * t * (t * (6 * t - 15) + 10), lat = p => { const a = new Float32Array(p * p * p); for (let i = 0; i < a.length; i++) a[i] = rnd(); return a; };
  const oct = [[4, .5, 0], [8, .3, 0], [16, .2, 0], [6, .4, 1], [12, .36, 1], [24, .24, 1]].map(([p, w, c]) => { const L = lat(p), X = []; for (let i = 0; i < N; i++) { const u = i / N * p, k = Math.floor(u); X.push([k % p, (k + 1) % p, fade(u - k)]); } return { p, w, c, L, X }; });
  for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let a = 0, b = 0; for (const { p, w, c, L, X } of oct) { const [x0, x1, fx] = X[x], [y0, y1, fy] = X[y], [z0, z1, fz] = X[z], g = (i, j, k) => L[i + p * (j + p * k)], l = (a, b, t) => a + (b - a) * t, v = l(l(l(g(x0, y0, z0), g(x1, y0, z0), fx), l(g(x0, y1, z0), g(x1, y1, z0), fx), fy), l(l(g(x0, y0, z1), g(x1, y0, z1), fx), l(g(x0, y1, z1), g(x1, y1, z1), fx), fy), fz); if (c) b += v * w; else a += v * w; } const i = 2 * (x + N * (y + N * z)), s = v => clamp((v - .5) * 1.75 + .5, 0, 1) * 255; d[i] = s(a); d[i + 1] = s(b); }
  const t = new THREE.Data3DTexture(d, N, N, N); t.format = THREE.RGFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t; }

export function createVapor(G, { light = false } = {}) {
  const MAX = light ? 300 : 760, F = () => new Float32Array(MAX), px = F(), py = F(), pz = F(), vx = F(), vy = F(), vz = F(), rad = F(), r0 = F(), age = F(), mass = F(), sd = F(), Tg = F(), xg = F(), tau = F(), dens = F(), live = new Uint8Array(MAX), free = [], order = [], depth = F(); for (let i = MAX - 1; i >= 0; i--) free.push(i);
  const W = { T: -9.4, rh: .55, wind: [-.18, 0, .32], gust: 0 }, emit = {}; let t = 0, seed = 1234567, count = 0; const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647, bell = () => rnd() + rnd() - 1;
  for (const id in CARS) emit[id] = { id, on: false, owed: CARS[id].tips.map(() => rnd()), breath: 0, vary: CARS[id].tips.map(() => .85 + rnd() * .3), off: [0, 0, 0] };

  /* ================= what a puff does ================= */
  function put(id, n, E) { if (!free.length) return; const C = CARS[id], tip = C.tips[n], e = emit[id], i = free.pop(); live[i] = 1; order.push(i); count++; const share = E.flow / 1000 / C.tips.length * e.vary[n] * (1 + .25 * bell()), rho = AIR / (287 * (E.gas + 273)), pipe = tip.r * .80, u = share / rho / (Math.PI * pipe * pipe), a = rnd() * 6.283, q = Math.sqrt(rnd()) * pipe * .6;
    px[i] = tip.p[0] + e.off[0] - rnd() * .02; py[i] = tip.p[1] + e.off[1] + Math.sin(a) * q; pz[i] = tip.p[2] + e.off[2] + Math.cos(a) * q; vx[i] = -(u * (.55 + .8 * rnd()) + .10); vy[i] = bell() * .05 * (1 + u * .25); vz[i] = bell() * .06 * (1 + u * .25); rad[i] = pipe * (.85 + .25 * rnd()); r0[i] = rad[i] * (.70 + .30 * rnd()); age[i] = 0; sd[i] = rnd() * 9; Tg[i] = E.gas; e.breath += (rnd() - .5) * .5; e.breath *= .93; dens[i] = clamp(.45 + 1.1 * rnd() * rnd() * 2 + e.breath, .2, 2.4);
    // a cold pipe wrings most of the water out before it gets to the end. That is what drips from the tips
    xg[i] = Math.min(.125, sat(Math.max(E.gas, W.T + 4)) * 1.1); mass[i] = share / rate(E); tau[i] = 0; }
  const rate = E => clamp((light ? 7 : 11) + E.flow * (light ? .16 : .26), 6, light ? 20 : 40);
  const drop = k => { const i = order[k]; live[i] = 0; free.push(i); order[k] = order[order.length - 1]; order.pop(); count--; };
  // smooth swirls that neither gather nor thin the vapour: a sum of divergence-free waves drifting through each other
  const C1 = [[1.9, .085, .23], [4.3, .070, .41], [9.7, .045, .83]];
  function step(dt, engines) { if (dt <= 0) return; dt = Math.min(dt, .05); t += dt; const g = .75 + .35 * Math.sin(t * .37) + .25 * Math.sin(t * .91 + 1.3), wx = W.wind[0] * g, wz = W.wind[2] * g, xa = W.rh * sat(W.T), Ka = W.T + 273;
    for (const E of engines) { const e = emit[E.id]; if (!e.on || !(E.flow > .15)) continue; const n = CARS[E.id].tips.length, R = rate(E); for (let k = 0; k < n; k++) { e.owed[k] += R * dt * (.75 + .5 * rnd()); while (e.owed[k] >= 1) { e.owed[k]--; put(E.id, k, E); } } }
    for (let k = order.length - 1; k >= 0; k--) { const i = order[k]; age[i] += dt; const x = px[i], y = py[i], z = pz[i], r = rad[i]; let ux = 0, uy = 0, uz = 0; for (const [q, a, w] of C1) { const T = t * w * 2.2, s = sm(r * q, .02, .5); ux += a * s * (Math.sin(q * z + T) + Math.cos(q * y - T * .7)); uy += a * s * (Math.sin(q * x - T * .9) + Math.cos(q * z + T * .6)); uz += a * s * (Math.sin(q * y + T * 1.1) + Math.cos(q * x + T * .8)); }
      const near = sm(y, .02, .5), dx = vx[i] - wx * near, dy = vy[i], dz = vz[i] - wz * near, sp = Math.sqrt(dx * dx + dy * dy + dz * dz), f = 1 / (1 + Math.pow(r / r0[i], 2.25) - 1 + 1e-6), hot = f * (Tg[i] - W.T);
      // drags the still air along and slows down with it; warm air climbs
      const kd = Math.min(9, .42 * sp / r + .35); vx[i] -= dx * kd * dt; vy[i] -= dy * kd * dt; vz[i] -= dz * kd * dt; vy[i] += 9.81 * hot / Ka * .55 * dt; rad[i] = r + (.105 * sp + .040 + .030 * Math.sqrt(Math.max(0, hot) / 30)) * dt;
      const m = sm(age[i], .08, .7); let nx = x + (vx[i] + ux * m) * dt, ny = y + (vy[i] + uy * m) * dt, nz = z + (vz[i] + uz * m) * dt; const lo = rad[i] * .55; if (ny < lo) { ny += (lo - ny) * Math.min(1, dt * 6); if (vy[i] < 0) vy[i] *= 1 - Math.min(1, dt * 8); }
      // it goes round the car, never through it
      for (const id in emit) { const e = emit[id]; if (!e.solid) continue; const rr = rad[i] * .55, ax = nx - e.off[0], az = nz - e.off[2], back = CARS[id].rear - rr * .55, fr = 2.35 + rr, side = .93 + rr, top = (ax < -1.55 ? .98 : 1.30) + rr * .6; if (age[i] > .22 && ax > back && ax < fr && Math.abs(az) < side && ny < top) { const a = ax - back, b = side - Math.abs(az), c = top - ny, m2 = Math.min(a, b, c), pu = Math.min(1, dt * 7); if (m2 === a) { nx -= a * pu; if (vx[i] > 0) vx[i] *= .8; } else if (m2 === b) nz += Math.sign(az || 1) * b * pu; else ny += c * pu; } }
      px[i] = nx; py[i] = ny; pz[i] = nz;
      // grams of droplets in this puff, spread over its face: that is what the eye sees
      const d = droplets(f, Tg[i], xg[i], W.T, xa), water = mass[i] * d / f * .622, want = 118 * water * dens[i] * 1.5 / (Math.PI * rad[i] * rad[i]); tau[i] += (want - tau[i]) * Math.min(1, dt * 34); if ((age[i] > .5 && tau[i] < .0025) || age[i] > 14) drop(k); } }
  const clear = () => { while (order.length) drop(order.length - 1); };

  /* ================= how it is drawn ================= */
  const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); geo.setIndex([0, 1, 2, 0, 2, 3]); const aP = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4), aD = new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); aP.setUsage(THREE.DynamicDrawUsage); aD.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('aP', aP); geo.setAttribute('aD', aD); geo.instanceCount = 0;
  const U = { uN: { value: null }, uDepth: { value: null }, uRes: { value: new THREE.Vector2() }, uNear: { value: .1 }, uFar: { value: 100 }, uFlip: { value: 0 }, uTime: { value: 0 }, uFine: { value: light ? 0 : 1 }, uR: { value: new THREE.Vector3() }, uU: { value: new THREE.Vector3() }, uV: { value: new THREE.Vector3() }, uAmb: { value: new THREE.Vector3(.44, .47, .52) }, uSky: { value: new THREE.Vector3(.16, .18, .21) }, uL: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) }, uC: { value: [0, 1, 2, 3].map(() => new THREE.Vector4()) } };
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: U, transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }), mesh = new THREE.Mesh(geo, mat), scene = new THREE.Scene(); mesh.frustumCulled = false; scene.add(mesh);
  const low = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false }), mix = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, tV: { value: low.texture }, uDepth: { value: null }, uLow: { value: new THREE.Vector2() }, uNear: U.uNear, uFar: U.uFar }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: MIX, depthTest: false, depthWrite: false }), quad = new FullScreenQuad(mix);
  const pr = new THREE.Vector3(), clr = new THREE.Color(); let floor = !light, withDepth = false;
  // without the ambient-shading pass (phones, slower machines) the picture keeps its own depth, switched on the first time an engine starts
  function keepDepth() { if (withDepth) return; withDepth = true; for (const r of [G.composer.renderTarget1, G.composer.renderTarget2]) { r.depthTexture = new THREE.DepthTexture(r.width, r.height); r.depthTexture.type = THREE.UnsignedIntType; r.dispose(); } }
  class VaporPass extends Pass { constructor() { super(); this.needsSwap = true; this.enabled = false; }
    render(R, write, read) { const cam = G.camera, ao = G.quality.gtao, dt = ao.enabled ? ao.depthTexture : read.depthTexture; mix.uniforms.tDiffuse.value = read.texture; const w = Math.max(2, Math.round(read.width * (light ? .4 : .5))), h = Math.max(2, Math.round(read.height * (light ? .4 : .5))); if (low.width !== w || low.height !== h) low.setSize(w, h); 
      U.uDepth.value = mix.uniforms.uDepth.value = dt || null; U.uRes.value.set(w, h); mix.uniforms.uLow.value.set(w, h); U.uNear.value = cam.near; U.uFar.value = cam.far; U.uTime.value = t; const e = cam.matrixWorld.elements; U.uR.value.set(e[0], e[1], e[2]); U.uU.value.set(e[4], e[5], e[6]); U.uV.value.set(e[8], e[9], e[10]);
      const cx = e[12], cy = e[13], cz = e[14], v = U.uV.value; for (const i of order) depth[i] = (px[i] - cx) * v.x + (py[i] - cy) * v.y + (pz[i] - cz) * v.z; order.sort((a, b) => depth[a] - depth[b]); const P = aP.array, D = aD.array; let n = 0; for (const i of order) { if (tau[i] < .0012 || depth[i] > rad[i]) continue; const k = n * 4, r = rad[i] * 1.45; P[k] = px[i]; P[k + 1] = py[i]; P[k + 2] = pz[i]; P[k + 3] = r; D[k] = Math.min(1.6, tau[i] * 1.25 * sm(age[i], -.02, .04)); D[k + 1] = sd[i]; D[k + 2] = age[i]; D[k + 3] = 0; n++; } aP.clearUpdateRanges(); aD.clearUpdateRanges(); aP.addUpdateRange(0, n * 4); aD.addUpdateRange(0, n * 4); aP.needsUpdate = aD.needsUpdate = true; geo.instanceCount = n;
      const auto = R.autoClear; R.getClearColor(clr); const ca = R.getClearAlpha(); R.autoClear = false; R.setRenderTarget(low); R.setClearColor(0, 0); R.clear(true, false, false); if (dt && n) { if (floor && cy < 3.2) { U.uFlip.value = 1; const a = U.uAmb.value, s = U.uSky.value; a.multiplyScalar(.16); s.multiplyScalar(.16); for (const c of U.uC.value) c.w *= .16; R.render(scene, cam); a.multiplyScalar(6.25); s.multiplyScalar(6.25); for (const c of U.uC.value) c.w *= 6.25; mat.uniformsNeedUpdate = true; } U.uFlip.value = 0; mat.uniformsNeedUpdate = true; R.render(scene, cam); } R.setClearColor(clr, ca); R.autoClear = auto; R.setRenderTarget(this.renderToScreen ? null : write); quad.render(R); } }
  const pass = new VaporPass(); let made = false;
  // both programs are built for the kind of target they will draw to, in the background, so the first puff does not stop the picture
  function warm() { const R = G.renderer, rt = R.getRenderTarget(), q = new THREE.Scene(); low.setSize(8, 8); q.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mix)); try { R.setRenderTarget(low); const a = R.compileAsync?.(scene, G.camera), b = R.compileAsync?.(q, G.camera); R.initTexture(U.uN.value); a?.catch?.(() => {}); b?.catch?.(() => {}); } catch (e) {} R.setRenderTarget(rt); }
  return { W, emit, pass, step, clear, puffs: { order, px, py, pz, rad, tau, age, sd }, get count() { return count; }, get max() { return MAX; }, U, drops: droplets, set floor(v) { floor = v && !light; },
    // the noise is made and the shader compiled before the first start, not during it
    prepare() { if (made) return; made = true; U.uN.value = noise3(light ? 32 : 48); G.composer.insertPass(pass, 2); warm(); if (!G.quality.gtao.enabled) keepDepth(); }, get ready() { return made; }, keepDepth,
    // lamps: up to four, [x, y, z, strength], red
    lamps(list) { for (let i = 0; i < 4; i++) { const l = list[i]; if (l) { U.uL.value[i].set(l[0], l[1], l[2], 0); U.uC.value[i].set(1, .045, .030, l[3]); } else U.uC.value[i].w = 0; } }, light(k) { U.uAmb.value.set(.44, .47, .52).multiplyScalar(k); U.uSky.value.set(.16, .18, .21).multiplyScalar(k); },
    dispose() { geo.dispose(); mat.dispose(); mix.dispose(); quad.dispose(); low.dispose(); U.uN.value?.dispose(); } };
}
