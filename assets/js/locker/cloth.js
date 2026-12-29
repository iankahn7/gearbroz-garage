// Heavy cloth: position based dynamics with compliance (XPBD) in small steps. Everything is in meters, kilograms and seconds, in a frame that stands still while
// the hanger moves, so a turn of the hanger reaches the cloth only through the clips. No 3D library in here.
const G = 9.81;
export const DENIM = {
  weight: .50,                          // kg per square meter, about 14.5 oz
  stretch: [4e-5, 2e-5, 1e-5],          // compliance for plain cloth, doubled cloth, waistband
  shear: [9e-4, 9e-4, 1e-4, 1.2e-2],  // the last one is the pressed crease
  bend: [.20, .07, .004, 4],              // the smaller, the stiffer
  air: .95, inner: .10, creep: .022, creepAt: .11, friction: .35, top: 5.0
};
export function createCloth(C, start, { substeps = 10, mat = DENIM, memory = true } = {}) {
  const N = C.N, x = new Float32Array(start), px = new Float32Array(N * 3), v = new Float32Array(N * 3), w = new Float32Array(N), pinned = new Uint8Array(N);
  for (let i = 0; i < N; i++) w[i] = 1 / Math.max(1e-4, C.area[i] * mat.weight); for (const c of C.clip) { pinned[c.i] = 1; w[c.i] = 0; }
  const all = [...C.st.map(e => [...e, mat.stretch[e[3]]]), ...C.sh.map(e => [...e, mat.shear[e[3]]])], E = all.length, ea = new Uint16Array(E), eb = new Uint16Array(E), el = new Float32Array(E), ec = new Float32Array(E), nst = C.st.length;
  all.forEach((e, i) => { ea[i] = e[0]; eb[i] = e[1]; el[i] = e[2]; ec[i] = e[4]; });
  const Q = C.be.length, ba = new Uint16Array(Q), bb = new Uint16Array(Q), bc = new Uint16Array(Q), bk = new Float32Array(Q); C.be.forEach((e, i) => { ba[i] = e[0]; bb[i] = e[1]; bc[i] = e[2]; bk[i] = mat.bend[e[3]]; });

  /* how far each point can ever be from each clip, along the cloth: keeps heavy denim from stretching like rubber */
  const adj = Array.from({ length: N }, () => []); for (let i = 0; i < E; i++) { adj[ea[i]].push([eb[i], el[i]]); adj[eb[i]].push([ea[i], el[i]]); }
  function reach(from) { const d = new Float32Array(N).fill(1e9), open = from.slice(); for (const i of from) d[i] = 0; const inq = new Uint8Array(N); let h = 0; while (h < open.length) { const i = open[h++]; inq[i] = 0; for (const [j, l] of adj[i]) if (d[i] + l < d[j] - 1e-6) { d[j] = d[i] + l; if (!inq[j]) { inq[j] = 1; open.push(j); } } } return d; }
  const teth = [0, 1].flatMap(s => { const p = C.clip.filter(c => c.s === s).sort((a, b) => a.y - b.y), f = p.find(c => c.z > 0).i, b = p.find(c => c.z < 0).i; return [{ a: f, d: reach([f]) }, { a: b, d: reach([b]) }]; });

  /* neighbors that may touch freely */
  const near = new Uint8Array(Math.ceil(N * N / 8)), mark = (a, b) => { const k = a * N + b; near[k >> 3] |= 1 << (k & 7); }, isNear = (a, b) => { const k = a * N + b; return near[k >> 3] >> (k & 7) & 1; };
  for (let i = 0; i < N; i++) { mark(i, i); for (const [j] of adj[i]) { mark(i, j); mark(j, i); for (const [k] of adj[j]) { mark(i, k); mark(k, i); } } }

  /* pairs that could touch during this frame, found with a grid */
  const HS = 4096, head = new Int32Array(HS), next = new Int32Array(N), cell = .05, MAXP = N * 24, pa = new Uint16Array(MAXP), pb = new Uint16Array(MAXP), hash = (a, b, c) => ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & (HS - 1); let pn = 0;
  function pairs() { head.fill(-1); pn = 0; for (let i = 0; i < N; i++) { const h = hash(Math.floor(x[i * 3] / cell), Math.floor(x[i * 3 + 1] / cell), Math.floor(x[i * 3 + 2] / cell)); next[i] = head[h]; head[h] = i; }
    for (let i = 0; i < N; i++) { const X = x[i * 3], Y = x[i * 3 + 1], Z = x[i * 3 + 2], a = Math.floor(X / cell), b = Math.floor(Y / cell), c = Math.floor(Z / cell);
      for (let p = -1; p < 2; p++) for (let q = -1; q < 2; q++) for (let r = -1; r < 2; r++) for (let j = head[hash(a + p, b + q, c + r)]; j >= 0; j = next[j]) { if (j <= i || isNear(i, j)) continue; const dx = x[j * 3] - X, dy = x[j * 3 + 1] - Y, dz = x[j * 3 + 2] - Z, m = C.rad[i] + C.rad[j] + .018; if (dx * dx + dy * dy + dz * dz < m * m && pn < MAXP) { pa[pn] = i; pb[pn++] = j; } } } }

  /* the hanger: clips go where it goes */
  const hanger = { x: 0, y: 0, z: 0, yaw: 0, tilt: 0 }, was = { ...hanger };
  function clips(k) { const l = (a, b) => a + (b - a) * k, yaw = l(was.yaw, hanger.yaw), c = Math.cos(yaw), s = Math.sin(yaw), X = l(was.x, hanger.x), Y = l(was.y, hanger.y), Z = l(was.z, hanger.z), t = l(was.tilt, hanger.tilt);
    for (const p of C.clip) { const i = p.i * 3, py = p.y + p.x * t; x[i] = X + p.x * c + p.z * s; x[i + 1] = Y + py; x[i + 2] = Z - p.x * s + p.z * c; } }

  /* a hand on the cloth */
  let grab = null; const speed = 2.6, tgt = [0, 0, 0];
  function hold(i, point, r = .055) { const d = new Map([[i, 0]]), o = [i]; for (let h = 0; h < o.length; h++) for (const [j, l] of adj[o[h]]) { const q = d.get(o[h]) + l; if (q < r && (d.get(j) ?? 1e9) > q) { d.set(j, q); o.push(j); } }
    grab = { list: [...d].filter(([j]) => !pinned[j]).map(([j, q]) => ({ j, k: Math.pow(1 - q / r, 1.5) + .05, o: [x[j * 3] - point[0], x[j * 3 + 1] - point[1], x[j * 3 + 2] - point[2]] })), at: [...point], to: [...point], from: i }; quiet = 0; asleep = false; return grab; }
  function drag(p) { if (!grab) return; let q = [...p]; // no further than the cloth can reach from the clips
    for (const t of teth) { const a = t.a * 3, m = t.d[grab.from] * .985, dx = q[0] - x[a], dy = q[1] - x[a + 1], dz = q[2] - x[a + 2], d = Math.hypot(dx, dy, dz); if (d > m) { const k = m / d; q = [x[a] + dx * k, x[a + 1] + dy * k, x[a + 2] + dz * k]; } } grab.to = q; asleep = false; quiet = 0; }
  function letGo() { if (!grab) return; for (const g of grab.list) { const i = g.j * 3, s = Math.hypot(v[i], v[i + 1], v[i + 2]); if (s > 1.6) { const k = 1.6 / s; v[i] *= k; v[i + 1] *= k; v[i + 2] *= k; } } grab = null; quiet = 0; idle = 0; asleep = false; }

  const boxes = []; // solid things: { c:[x,y,z], h:[x,y,z] } in the same frame
  let quiet = 0, asleep = false, fastest = 0, energy = 0, acc = 0, idle = 0;
  function sub(h, k) {
    const air = Math.exp(-(mat.air + Math.max(0, idle - 2.2) * 1.6) * h), hh = h * h, cap = mat.top;
    for (let i = 0, n = N * 3; i < n; i += 3) { px[i] = x[i]; px[i + 1] = x[i + 1]; px[i + 2] = x[i + 2]; if (!w[i / 3]) continue; v[i] *= air; v[i + 1] = (v[i + 1] - G * h) * air; v[i + 2] *= air; x[i] += v[i] * h; x[i + 1] += v[i + 1] * h; x[i + 2] += v[i + 2] * h; }
    if (memory && idle > .9) { const c = Math.cos(hanger.yaw), q = Math.sin(hanger.yaw), m = Math.min(1, idle - .9) * h * h; for (let i = 0, n = N * 3; i < n; i += 3) { if (!w[i / 3]) continue; let a = hanger.x + start[i] * c + start[i + 2] * q - x[i], b = hanger.y + start[i + 1] - x[i + 1], d = hanger.z - start[i] * q + start[i + 2] * c - x[i + 2]; const l = Math.sqrt(a * a + b * b + d * d), f = l > 1e-5 ? Math.min(9 * l, .9) / l * m : 0; x[i] += a * f; x[i + 1] += b * f; x[i + 2] += d * f; } }   // old creases: left alone for a second, the folds are drawn back, with at most a tenth of gravity, to the way they always hang
    clips(k);
    if (grab) { let dx = grab.to[0] - grab.at[0], dy = grab.to[1] - grab.at[1], dz = grab.to[2] - grab.at[2]; const d = Math.hypot(dx, dy, dz), m = speed * h, q = Math.min(.16, d > 1e-9 ? m / d : 1); grab.at[0] += dx * q; grab.at[1] += dy * q; grab.at[2] += dz * q; }
    for (let n = 0; n < E; n++) { const e = n, a = ea[e], b = eb[e], wa = w[a], wb = w[b], ws = wa + wb; if (!ws) continue; const i = a * 3, j = b * 3, dx = x[j] - x[i], dy = x[j + 1] - x[i + 1], dz = x[j + 2] - x[i + 2], d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-9, s = (d - el[e]) / (ws + ec[e] / hh) / d; x[i] += dx * s * wa; x[i + 1] += dy * s * wa; x[i + 2] += dz * s * wa; x[j] -= dx * s * wb; x[j + 1] -= dy * s * wb; x[j + 2] -= dz * s * wb; }
    for (let n = 0; n < Q; n++) { const a = ba[n], b = bb[n], c = bc[n], i = a * 3, j = b * 3, l = c * 3, wa = w[a], wb = w[b], wc = w[c], ws = .25 * wa + wb + .25 * wc; if (!ws) continue; const s = 1 / (ws + bk[n] / hh), ex = ((x[i] + x[l]) * .5 - x[j]) * s, ey = ((x[i + 1] + x[l + 1]) * .5 - x[j + 1]) * s, ez = ((x[i + 2] + x[l + 2]) * .5 - x[j + 2]) * s; x[j] += ex * wb; x[j + 1] += ey * wb; x[j + 2] += ez * wb; const p = .5 * wa, q = .5 * wc; x[i] -= ex * p; x[i + 1] -= ey * p; x[i + 2] -= ez * p; x[l] -= ex * q; x[l + 1] -= ey * q; x[l + 2] -= ez * q; }
    if (grab) for (const g of grab.list) { const i = g.j * 3, s = 1 / (1 + 1 / (900 * g.k * w[g.j] * hh)); for (let q = 0; q < 3; q++) x[i + q] += (grab.at[q] + g.o[q] - x[i + q]) * s; }
    for (const t of teth) { const a = t.a * 3, X = x[a], Y = x[a + 1], Z = x[a + 2], D = t.d; for (let i = 0; i < N; i++) { if (!w[i]) continue; const j = i * 3, m = D[i] * 1.004 + .001, dx = x[j] - X, dy = x[j + 1] - Y, dz = x[j + 2] - Z, q = dx * dx + dy * dy + dz * dz; if (q > m * m) { const s = m / Math.sqrt(q); x[j] = X + dx * s; x[j + 1] = Y + dy * s; x[j + 2] = Z + dz * s; } } }
    // cloth against cloth: the legs, front against back, and folds against folds
    const fr = mat.friction; for (let n = 0; n < pn; n++) { const a = pa[n], b = pb[n], i = a * 3, j = b * 3, m = C.rad[a] + C.rad[b], dx = x[j] - x[i], dy = x[j + 1] - x[i + 1], dz = x[j + 2] - x[i + 2], q = dx * dx + dy * dy + dz * dz; if (q >= m * m || q < 1e-12) continue; const wa = w[a], wb = w[b], ws = wa + wb; if (!ws) continue; const d = Math.sqrt(q), s = Math.min(.5, .35 * (m - d) / d) / ws, nx = dx / d, ny = dy / d, nz = dz / d;
      let tx = (x[j] - px[j]) - (x[i] - px[i]), ty = (x[j + 1] - px[j + 1]) - (x[i + 1] - px[i + 1]), tz = (x[j + 2] - px[j + 2]) - (x[i + 2] - px[i + 2]); const tn = tx * nx + ty * ny + tz * nz, f = fr / ws; tx = (tx - nx * tn) * f; ty = (ty - ny * tn) * f; tz = (tz - nz * tn) * f;
      x[i] += (tx - dx * s) * wa; x[i + 1] += (ty - dy * s) * wa; x[i + 2] += (tz - dz * s) * wa; x[j] -= (tx - dx * s) * wb; x[j + 1] -= (ty - dy * s) * wb; x[j + 2] -= (tz - dz * s) * wb; }
    for (const B of boxes) for (let i = 0; i < N; i++) { if (!w[i]) continue; const j = i * 3, r = .012, dx = x[j] - B.c[0], dy = x[j + 1] - B.c[1], dz = x[j + 2] - B.c[2], ax = B.h[0] + r - Math.abs(dx), ay = B.h[1] + r - Math.abs(dy), az = B.h[2] + r - Math.abs(dz); if (ax <= 0 || ay <= 0 || az <= 0) continue; if (ay <= ax && ay <= az) x[j + 1] += dy < 0 ? -ay : ay; else if (ax <= az) x[j] += dx < 0 ? -ax : ax; else x[j + 2] += dz < 0 ? -az : az; }
    const ih = 1 / h; fastest = 0; energy = 0; const at = mat.creepAt; for (let i = 0; i < N; i++) { const j = i * 3; let a = (x[j] - px[j]) * ih, b = (x[j + 1] - px[j + 1]) * ih, c = (x[j + 2] - px[j + 2]) * ih, s = Math.sqrt(a * a + b * b + c * c); if (w[i]) { if (s > cap) { const q = cap / s; a *= q; b *= q; c *= q; s = cap; } if (s < at) { const q = 1 - mat.creep * (1 - s / at); a *= q; b *= q; c *= q; } if (s > fastest) fastest = s; energy += s * s; } v[j] = a; v[j + 1] = b; v[j + 2] = c; }
    // the weave rubs against itself: neighbors lose their differences, the swing of a whole leg stays
    const kk = mat.inner; for (let e = 0; e < nst; e++) { const a = ea[e], b = eb[e], wa = w[a], wb = w[b], ws = wa + wb; if (!ws) continue; const i = a * 3, j = b * 3, s = kk / ws, p = (v[j] - v[i]) * s, q = (v[j + 1] - v[i + 1]) * s, r = (v[j + 2] - v[i + 2]) * s; v[i] += p * wa; v[i + 1] += q * wa; v[i + 2] += r * wa; v[j] -= p * wb; v[j + 1] -= q * wb; v[j + 2] -= r * wb; }
  }
  const STEP = 1 / 60;
  function tick() { const moved = Math.abs(hanger.x - was.x) + Math.abs(hanger.y - was.y) + Math.abs(hanger.z - was.z) + Math.abs(hanger.yaw - was.yaw) + Math.abs(hanger.tilt - was.tilt) > 1e-5; if (moved || grab) { asleep = false; quiet = 0; idle = 0; } if (asleep) return false; idle += STEP;   // left alone, real denim rubs itself still: the longer nothing touches it, the more it holds
    pairs(); for (let i = 1; i <= api.substeps; i++) sub(STEP / api.substeps, i / api.substeps); Object.assign(was, hanger); const lax = 1 + Math.max(0, idle - 2) ** 2; if (energy < N * 3.6e-5 * lax && fastest < .08 * lax || idle > 9) { if (++quiet > 24) { asleep = true; v.fill(0); } } else quiet = 0;
    if (!Number.isFinite(x[0] + x[(N - 1) * 3 + 1] + fastest)) reset(); return true; }
  // fixed steps whatever the screen does. At most three to catch up, the rest of a long pause is dropped
  function advance(dt, each) { acc = Math.min(acc + dt, STEP * 3.5); let n = 0; while (acc >= STEP) { acc -= STEP; each?.(STEP); if (tick()) n++; } return n; }
  function reset() { const h = { ...hanger }, o = { x: 0, y: 0, z: 0, yaw: 0, tilt: 0 }; x.set(start); Object.assign(hanger, o); place(h); grab = null; quiet = 0; asleep = false; acc = 0; clips(1); }   // back to the settled shape, wherever the hanger is
  function place(h) { const dx = h.x - hanger.x, dy = h.y - hanger.y, dz = h.z - hanger.z, a = h.yaw - hanger.yaw, c = Math.cos(a), s = Math.sin(a), X = hanger.x, Z = hanger.z; for (let i = 0; i < N * 3; i += 3) { const p = x[i] - X, q = x[i + 2] - Z; x[i] = X + p * c + q * s + dx; x[i + 1] += dy; x[i + 2] = Z - p * s + q * c + dz; } Object.assign(hanger, h); Object.assign(was, hanger); v.fill(0); }   // moves everything at once, with no force
  const api = { N, x, v, w, hanger, boxes, substeps, STEP, tick, advance, reset, place, hold, drag, letGo, adj, reach, edges: { a: ea, b: eb, l: el, n: nst }, wake() { asleep = false; quiet = 0; }, get grab() { return grab; }, get asleep() { return asleep; }, get fastest() { return fastest; }, get touching() { return pn; }, set quality(n) { api.substeps = n; } };
  return api;
}
