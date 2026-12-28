// Lining a car of known size up with a real one. Pure arithmetic, no graphics, so it runs in a plain test (scripts/xr/test_solver.mjs).
//
// What is measured: sight lines. Aiming a controller at a wheel hub says which way the hub is, not how far, so one aim is never treated as a position. A point becomes known
// when it has been aimed at from two places far enough apart, or when the headset's own depth sensing adds a distance. Every aim then pulls on one rigid pose:
// position and three rotations. The car's size is fixed. If the marks do not fit the car, the error is reported; the car is never stretched.
//
// Frames: x forward, y up, z toward the passenger side, metres, origin on the ground in the middle of the car. A pose is {R: 9 numbers by row, t: 3}.
export const D2R = Math.PI / 180;
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k], len = a => Math.hypot(a[0], a[1], a[2]), unit = a => mul(a, 1 / (len(a) || 1)), cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const rot = (R, v) => [R[0] * v[0] + R[1] * v[1] + R[2] * v[2], R[3] * v[0] + R[4] * v[1] + R[5] * v[2], R[6] * v[0] + R[7] * v[1] + R[8] * v[2]], mm = (A, B) => { const C = new Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) C[i * 3 + j] = A[i * 3] * B[j] + A[i * 3 + 1] * B[3 + j] + A[i * 3 + 2] * B[6 + j]; return C; }, tr = R => [R[0], R[3], R[6], R[1], R[4], R[7], R[2], R[5], R[8]];
export const apply = (P, v) => add(rot(P.R, v), P.t);
export const exp = w => { const a = len(w); if (a < 1e-12) return [1, 0, 0, 0, 1, 0, 0, 0, 1]; const [x, y, z] = mul(w, 1 / a), c = Math.cos(a), s = Math.sin(a), k = 1 - c; return [c + x * x * k, x * y * k - z * s, x * z * k + y * s, y * x * k + z * s, c + y * y * k, y * z * k - x * s, z * x * k - y * s, z * y * k + x * s, c + z * z * k]; };
export const yawPose = (yaw, t) => ({ R: [Math.cos(yaw), 0, Math.sin(yaw), 0, 1, 0, -Math.sin(yaw), 0, Math.cos(yaw)], t: [...t] });
// yaw, pitch (nose up) and roll (passenger side down), degrees, for reading out
export const angles = R => { const f = [R[0], R[3], R[6]], s = [R[2], R[5], R[8]]; return { yaw: Math.atan2(-f[2], f[0]) / D2R, pitch: Math.asin(Math.max(-1, Math.min(1, f[1]))) / D2R, roll: -Math.asin(Math.max(-1, Math.min(1, s[1]))) / D2R }; };

function solve(A, b) { const n = b.length, M = A.map((r, i) => [...r, b[i]]); for (let i = 0; i < n; i++) { let p = i; for (let k = i + 1; k < n; k++) if (Math.abs(M[k][i]) > Math.abs(M[p][i])) p = k; if (Math.abs(M[p][i]) < 1e-14) return null; [M[i], M[p]] = [M[p], M[i]]; for (let k = 0; k < n; k++) if (k !== i) { const f = M[k][i] / M[i][i]; if (f) for (let j = i; j <= n; j++) M[k][j] -= f * M[i][j]; } } return M.map((r, i) => r[n] / r[i]); }
export function invert(A) { const n = A.length, I = []; for (let i = 0; i < n; i++) { const e = new Array(n).fill(0); e[i] = 1; const c = solve(A, e); if (!c) return null; I.push(c); } return A.map((_, i) => I.map(c => c[i])); }

/* ================= one point from several sight lines ================= */
// returns {p, spread: widest angle between two lines in degrees, miss: how far the lines pass from p, sd: likely error}
export function triangulate(rays) { if (rays.length < 2) return null; const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0]; for (const r of rays) { const d = unit(r.d), w = 1 / Math.max(.3, r.range || 2) ** 2; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { const m = ((i === j ? 1 : 0) - d[i] * d[j]) * w; A[i][j] += m; b[i] += m * r.o[j]; } } const p = solve(A, b); if (!p) return null; let spread = 0; for (let i = 0; i < rays.length; i++) for (let j = i + 1; j < rays.length; j++) { const u = unit(sub(p, rays[i].o)), v = unit(sub(p, rays[j].o)); spread = Math.max(spread, Math.acos(Math.max(-1, Math.min(1, dot(u, v)))) / D2R); }
  let miss = 0, front = true, far = 0; for (const r of rays) { const u = sub(p, r.o), d = unit(r.d), k = dot(u, d); if (k < .1) front = false; far = Math.max(far, k); miss = Math.max(miss, len(sub(u, mul(d, k)))); } if (!front) return null; return { p, spread, miss, sd: far * .006 / Math.max(.02, Math.sin(spread * D2R)) }; }
export const WIDE = 12;   // degrees two sight lines must differ by before they count as two views

/* ================= first guess ================= */
// 2 or more known points: best turn about the vertical and best shift, no stretching (a flat version of Kabsch's method)
export function fitFlat(pairs) { const n = pairs.length; if (n < 2) return null; let W = 0; const a = [0, 0, 0], b = [0, 0, 0]; for (const { m, p, w = 1 } of pairs) { W += w; for (let i = 0; i < 3; i++) { a[i] += m[i] * w; b[i] += p[i] * w; } } for (let i = 0; i < 3; i++) { a[i] /= W; b[i] /= W; } let c = 0, s = 0; for (const { m, p, w = 1 } of pairs) { const x = m[0] - a[0], z = m[2] - a[2], X = p[0] - b[0], Z = p[2] - b[2]; c += w * (x * X + z * Z); s += w * (z * X - x * Z); } const yaw = Math.atan2(s, c), P = yawPose(yaw, [0, 0, 0]); P.t = sub(b, rot(P.R, a)); return P; }
// how big the marks think the car is, next to how big it really is. Only ever reported
export function sizeCheck(pairs) { if (pairs.length < 3) return null; let a = 0, b = 0; for (let i = 0; i < pairs.length; i++) for (let j = i + 1; j < pairs.length; j++) { a += len(sub(pairs[i].p, pairs[j].p)); b += len(sub(pairs[i].m, pairs[j].m)); } return a / b; }

/* ================= the fit =================
   marks: { id: { m: [x,y,z], s: [sx,sy,sz] } }   where each landmark is on the car, and how sure we are of that, in metres
   sights: [{ id, o, d, range?, rs? }]            one per aim: from where, which way, and a depth reading with its error where there is one
   ground: [{ m: [x,0,z], y, s }]                 the floor under the tyres
   prior: { P, st, sr }                           an earlier pose to stay near, used by the engine bay refinement */
export const AIM = .0065, HAND = .004;   // radians and metres: a steady hand on a controller ray

export function fit({ marks, sights, ground = [], prior = null, start = null, robust = 2.4, rounds = 24 }) {
  const by = {}; for (const s of sights) (by[s.id] ??= []).push(s); let P = start;
  if (!P) { const known = []; for (const id in by) { const T = triangulate(by[id]); if (T && T.spread > 5) known.push({ m: marks[id].m, p: T.p, w: 1 / (T.sd * T.sd + .0004) }); } P = fitFlat(known); if (!P) P = search(); if (!P) return null; }
  // too few crossings for a direct answer: walk every direction and distance along the first lines and keep the best
  function search() { const ids = Object.keys(by); if (ids.length < 2) return null; let best = null, bc = 1e9; const r = by[ids[0]][0], d = unit(r.d); for (let k = 1.2; k < 9; k += .35) { const p = add(r.o, mul(d, k)); for (let y = 0; y < 24; y++) { const Q = yawPose(y / 24 * 2 * Math.PI, [0, 0, 0]); Q.t = sub(p, rot(Q.R, marks[ids[0]].m)); Q.t[1] = ground[0]?.y ?? Q.t[1]; let c = 0; for (const s of sights) { const u = sub(apply(Q, marks[s.id].m), s.o), e = unit(s.d), h = dot(u, e); c += h < .2 ? 4 : Math.min(4, len(sub(u, mul(e, h))) ** 2); } if (c < bc) { bc = c; best = Q; } } } return best; }
  let last = 1e18, H = null, info = null, lambda = 1e-4;
  const build = P1 => { const A = Array.from({ length: 6 }, () => new Array(6).fill(0)), g = new Array(6).fill(0); let cost = 0, chi = 0, n = 0; const put = (J, r, w) => { for (let i = 0; i < 6; i++) { g[i] += J[i] * r * w; for (let j = 0; j < 6; j++) A[i][j] += J[i] * J[j] * w; } };
    // moving the pose by a small turn w and shift v moves a car point q by w × (q - t) + v
    const Jrow = (e, a) => { const c = cross(a, e); return [c[0], c[1], c[2], e[0], e[1], e[2]]; };
    for (const s of sights) { const K = marks[s.id], a = rot(P1.R, K.m), u = sub(add(a, P1.t), s.o), d = unit(s.d), k = dot(u, d), e1 = unit(Math.abs(d[1]) < .9 ? cross(d, [0, 1, 0]) : cross(d, [1, 0, 0])), e2 = cross(d, e1), sm = Math.max(.3, Math.abs(k)) * AIM; const V = e => { const q = rot(tr(P1.R), e); return (q[0] * K.s[0]) ** 2 + (q[1] * K.s[1]) ** 2 + (q[2] * K.s[2]) ** 2; };
      const qa = rot(tr(P1.R), e1), qb = rot(tr(P1.R), e2), c11 = V(e1) + sm * sm + HAND * HAND, c22 = V(e2) + sm * sm + HAND * HAND, c12 = qa[0] * qb[0] * K.s[0] ** 2 + qa[1] * qb[1] * K.s[1] ** 2 + qa[2] * qb[2] * K.s[2] ** 2, l11 = Math.sqrt(c11), l21 = c12 / l11, l22 = Math.sqrt(Math.max(1e-12, c22 - l21 * l21)), r1 = dot(u, e1), r2 = dot(u, e2), y1 = r1 / l11, y2 = (r2 - l21 * y1) / l22, z = Math.hypot(y1, y2), w = z > robust ? robust / z : 1, share = 1 / by[s.id].length ** .35;
      const j1 = Jrow(e1, a), j2 = Jrow(e2, a), J1 = j1.map(v => v / l11), J2 = j2.map((v, i) => (v - l21 * J1[i]) / l22); put(J1, y1, w * share); put(J2, y2, w * share); cost += (z > robust ? robust * (2 * z - robust) : z * z) * share; chi += Math.min(z, 4) ** 2; n += 2;
      if (s.range) { const sr = Math.hypot(s.rs || .05, Math.sqrt(V(d))), r = (k - s.range) / sr, wr = Math.abs(r) > robust ? robust / Math.abs(r) : 1; put(Jrow(d, a).map(v => v / sr), r, wr * share); cost += (Math.abs(r) > robust ? robust * (2 * Math.abs(r) - robust) : r * r) * share; } }
    for (const q of ground) { const a = rot(P1.R, q.m), r = (a[1] + P1.t[1] - q.y) / q.s; put(Jrow([0, 1, 0], a).map(v => v / q.s), r, 1); cost += r * r; }
    if (prior) { const D = mm(P1.R, tr(prior.P.R)), w = [(D[7] - D[5]) / 2, (D[2] - D[6]) / 2, (D[3] - D[1]) / 2], v = sub(P1.t, prior.P.t); for (let i = 0; i < 3; i++) { const e = [0, 0, 0, 0, 0, 0]; e[i] = 1 / prior.sr; put(e, w[i] / prior.sr, 1); cost += (w[i] / prior.sr) ** 2; const f = [0, 0, 0, 0, 0, 0]; f[3 + i] = 1 / prior.st; put(f, v[i] / prior.st, 1); cost += (v[i] / prior.st) ** 2; } }
    return { A, g, cost, chi, n }; };
  let B = build(P); for (let it = 0; it < rounds; it++) { const A = B.A.map((r, i) => r.map((v, j) => i === j ? v * (1 + lambda) + 1e-9 : v)), dx = solve(A, B.g.map(v => -v)); if (!dx) break; const w = dx.slice(0, 3), k = Math.min(1, .5 / (len(w) || 1e-9)), Q = { R: mm(exp(mul(w, k)), P.R), t: add(P.t, mul(dx.slice(3), k)) }, C = build(Q); if (C.cost <= B.cost + 1e-12) { const done = B.cost - C.cost < 1e-9; P = Q; B = C; lambda = Math.max(1e-7, lambda * .3); if (done) break; } else { lambda *= 8; if (lambda > 1e6) break; } } last = B.cost; void last; H = B.A; info = B;
  // tidy the rotation so tiny rounding never adds up to a stretch
  { const x = unit([P.R[0], P.R[3], P.R[6]]), y0 = [P.R[1], P.R[4], P.R[7]], y = unit(sub(y0, mul(x, dot(x, y0)))), z = cross(x, y); P = { R: [x[0], y[0], z[0], x[1], y[1], z[1], x[2], y[2], z[2]], t: P.t }; }
  const cov = invert(H.map((r, i) => r.map((v, j) => i === j ? v + 1e-9 : v))), extra = Math.max(1, info.n > 6 ? info.chi / (info.n - 6) : 1); const each = {}; let sum = 0, cnt = 0; for (const id in by) { let e = 0; for (const s of by[id]) e += miss(P, marks[id].m, s) ** 2; each[id] = Math.sqrt(e / by[id].length); sum += e; cnt += by[id].length; }
  // likely error of any point on the car, one standard deviation, metres
  const at = m => { if (!cov) return Infinity; const a = rot(P.R, m); let v = 0; for (const e of [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) { const c = cross(a, e), J = [c[0], c[1], c[2], ...e]; for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) v += J[i] * cov[i][j] * J[j]; } return Math.sqrt(Math.max(0, v) * extra); };
  const seen = Object.keys(by).map(id => { const T = triangulate(by[id]); return { id, n: by[id].length, spread: T?.spread || 0, ranged: by[id].some(s => s.range) }; }), solid = seen.filter(q => q.spread >= WIDE || q.ranged), pairs = seen.filter(q => q.spread >= 5).map(q => ({ m: marks[q.id].m, p: triangulate(by[q.id]).p }));
  return { P, rms: Math.sqrt(sum / Math.max(1, cnt)), each, at, seen, solid: solid.length, size: sizeCheck(pairs), cov, chi: extra, angles: angles(P.R) };
}
// how far a sight line passes from where the fitted car puts that landmark, metres
export function miss(P, m, s) { const u = sub(apply(P, m), s.o), d = unit(s.d), k = dot(u, d); return k < 0 ? len(u) : len(sub(u, mul(d, k))); }

/* ================= in words ================= */
// engine: a point near the engine, where being right matters most
export function grade(F, engine) { if (!F) return { ok: false, word: 'Not enough marks', sd: Infinity }; const sd = F.at(engine), off = F.size ? Math.abs(F.size - 1) : 0; if (F.solid < 3) return { ok: false, word: 'More views needed', sd, why: 'Aim at three or more marks, each from two places about two steps apart.' }; if (off > .045) return { ok: false, word: 'The marks don’t fit this car', sd, why: `They are ${Math.round(off * 100)}% ${F.size > 1 ? 'too far apart' : 'too close together'}. Check that the right car is picked and that each aim was on the right mark.` }; if (F.rms > .055 || sd > .045) return { ok: false, word: 'Not close enough yet', sd, why: 'Redo the marks with the largest error.' }; if (F.rms > .028 || sd > .022) return { ok: true, word: 'Fair', sd, why: 'Good enough to look around. Redo the worst mark to tighten it.' }; return { ok: true, word: 'Good', sd, why: '' }; }
// the second look: marks that took no part in the fit
export function check(P, marks, sights) { const by = {}; for (const s of sights) (by[s.id] ??= []).push(miss(P, marks[s.id].m, s)); const each = {}; let w = 0; for (const id in by) { each[id] = Math.max(...by[id]); w = Math.max(w, each[id] - 2 * Math.hypot(...marks[id].s) * .5); } const v = Object.values(each); return { each, worst: v.length ? Math.max(...v) : 0, mean: v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0, ok: v.length > 0 && w < .035 }; }
