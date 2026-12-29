// The Ace Jeans as a sewing pattern: how wide every panel is at every height, and how the panels join. No 3D library in here, so the same file runs in the
// page, in the bake script and in the tests. Lengths are meters on the flat cloth. The wearer's left is +x, the front is +z, s runs down from the waist edge.
// Sources and estimates for every number: scripts/locker/REFERENCE.md
const lerp = (a, b, k) => a + (b - a) * k;
export const FIT = {
  waist: .851,          // listing, Medium: 33 to 34 in. 33.5 in used
  inseam: .762,         // listing, Medium: 30 in
  hem: .757,            // all the way round one cuff (29.8 in). Read off the flat photos. The listing says 26 in and not how it was measured
  rise: { cf: .280, side: .300, cb: .330 }, band: .040, hemFold: .028,
  // half panels: center line to side seam, at the waist, the crotch line and the hem. inner: from the center line to the inseam
  front: [.2055, .250, .285], back: [.2200, .275, .300], innerFront: [.055, .080], innerBack: [.085, .092]
};
export const GRID = { hi: { M: 20, K: 6, B: 9, L: 25 }, lo: { M: 14, K: 4, B: 7, L: 18 } };

// Columns of one side: 0 center front, M/2 side seam, M center back, then K steps through the inner leg back to 0. The right side mirrors the left.
export function createPattern(q = GRID.hi, F = FIT) {
  const { M, K, B, L } = q, R = B + L, H = M / 2, W = M + K, body = B * 2 * M, ids = [];
  const wrap = c => ((c % W) + W) % W;
  // one particle id for (side 0 left / 1 right, row, column). The waist to crotch part is one closed ring, both legs share the crotch seam
  function id(side, r, c) {
    if (r < B) { if (c < 0 || c > M) throw new Error('no column ' + c); return r * 2 * M + (side ? (2 * M - c) % (2 * M) : c); }
    c = wrap(c); if (r === B) return c <= M ? body + (side ? (2 * M - c) % (2 * M) : c) : body + 2 * M + (c - M - 1);
    return body + 2 * M + K - 1 + side * L * W + (r - B - 1) * W + c;
  }
  const N = body + 2 * M + K - 1 + 2 * L * W;
  const rise = c => { c = Math.abs(c); if (c > M) c = M; return c <= H ? lerp(F.rise.cf, F.rise.side, c / H) : lerp(F.rise.side, F.rise.cb, (c - H) / H); };
  const sAt = (r, c) => { const cc = c > M ? lerp(M, 0, (c - M) / K) : Math.max(0, c); return r <= B ? rise(cc) * r / B : rise(cc) + (r - B) / L * F.inseam; };
  const rowAt = (s, c) => { const q = rise(c); return s <= q ? s / q * B : B + (s - q) / F.inseam * L; };
  // width of one half panel at a row, and of its inner leg part
  const wide = (P, r) => r <= B ? lerp(P[0], P[1], Math.sin(Math.min(1, r / B) * Math.PI / 2) * .75 + .25 * r / B) : lerp(P[1], P[2], (r - B) / L);
  const inner = (P, r) => lerp(P[0], P[1], Math.max(0, r - B) / L);
  const GRAIN = .54; // the straight grain runs down the middle of each leg panel, so side seams cut across the weave like they do on the real pair
  // flat x on the front (face 0) or back (face 1) panel. c for the front may run below 0 into the inner leg, for the back above M
  function flatX(face, r, c) { if (!face) { const w = wide(F.front, r), g = w * GRAIN; return c >= 0 ? c / H * w - g : c / (K / 2) * inner(F.innerFront, r) - g; }
    const w = wide(F.back, r), g = w * GRAIN; return c <= M ? (M - c) / H * w - g : -(c - M) / (K / 2) * inner(F.innerBack, r) - g; }
  // feature placement: x meters out from the center line, s meters down from the waist edge
  function locate(face, x, s) { let r = rowAt(s, face ? M : 0), c = 0; for (let i = 0; i < 4; i++) { const w = wide(face ? F.back : F.front, r); c = face ? M - x / w * H : x / w * H; r = rowAt(s, c); } return { c, r }; }
  return { M, K, B, L, R, H, W, N, F, id, sAt, rowAt, rise, flatX, locate, wide, inner };
}

// Everything the solver needs: rest lengths taken from the flat pattern, stiffer cloth where it is doubled, and the two clip patches.
export function buildCloth(P) {
  const { M, K, B, R, H, W, N, F, id } = P, st = [], sh = [], be = [], area = new Float32Array(N), kind = new Uint8Array(N), rad = new Float32Array(N), step = F.hem / W;
  const face = (c0, c1) => (c0 + c1) / 2 < H || (c0 + c1) / 2 > M + K / 2 ? 0 : 1, col = (f, c) => !f && c > H ? c - W : c;
  const dist = (r0, c0, r1, c1) => { const f = face(c0, c1); return Math.hypot(P.flatX(f, r0, col(f, c0)) - P.flatX(f, r1, col(f, c1)), P.sAt(r0, c0 >= W ? 0 : c0) - P.sAt(r1, c1 >= W ? 0 : c1)); };
  const seen = new Set(), put = (L, a, b, len, k) => { const q = a < b ? a * N + b : b * N + a; if (a === b || seen.has(q)) return; seen.add(q); L.push([a, b, len, k]); };
  const seam = c => c % W === 0 || c === H || c === M || c === M + K / 2, hemRow = R - Math.max(1, Math.round(F.hemFold / F.inseam * P.L)), bandRow = Math.max(1, Math.round(F.band / F.rise.side * B));
  for (const s of [0, 1]) for (let r = 0; r <= R; r++) { const last = r < B ? M : W;
    for (let c = 0; c < last; c++) { const a = id(s, r, c), b = id(s, r, c + 1), h = dist(r, c, r, c + 1); put(st, a, b, h, r <= bandRow ? 2 : r >= hemRow ? 1 : 0);
      if (r < R) { const a2 = id(s, r + 1, c), b2 = id(s, r + 1, c + 1), v = dist(r, c, r + 1, c); put(st, a, a2, v, seam(c) ? 1 : 0); put(sh, a, b2, dist(r, c, r + 1, c + 1), r < bandRow ? 2 : 0); put(sh, b, a2, dist(r, c + 1, r + 1, c), r < bandRow ? 2 : 0);
        if (c === last - 1 && r < B) put(st, b, b2, dist(r, c + 1, r + 1, c + 1), 1); const A = h * v / 4 * (r < bandRow ? 2.6 : r >= hemRow ? 2.4 : 1); for (const p of [a, b, a2, b2]) area[p] += A; } } }
  // rear pockets are a second layer of cloth
  for (const s of [0, 1]) for (let r = 0; r <= R; r++) for (let c = H; c <= M; c++) { const y = P.sAt(r, c); if (y > .10 && y < .32) area[id(s, r, c)] *= 1.6; }
  // bending: three neighbors in a line want to stay straight. Doubled cloth resists far more
  const bend = (a, b, c, k) => { if (a !== b && b !== c && a !== c) be.push([a, b, c, k]); };
  for (const s of [0, 1]) for (let r = 0; r <= R; r++) { for (let c = 0; c <= (r < B ? M : W - 1); c++) { if (s && r <= B && (c === 0 || c === M || c > M)) continue;
      const bk = r <= bandRow ? 2 : r >= hemRow ? 1 : 0, at = d => { let q = c + d; if (r < B || (r === B && c <= M)) { if (q < 0) return id(1 - s, r, -q); if (q > M) return id(1 - s, r, 2 * M - q); } return id(s, r, q); }; bend(at(-1), id(s, r, c), at(1), (Math.abs(c - H) <= 1 && r <= bandRow + 1) || (r > bandRow && (c === H || c === M + K / 2)) ? 3 : bk);
      if (r > 0 && r < R && !(r === B && c > M)) { const up = id(s, r - 1, c > M && r - 1 < B ? 0 : c); if (!(c > M && r - 1 < B)) bend(up, id(s, r, c), id(s, r + 1, c), r <= bandRow ? 2 : seam(c) ? 1 : r >= hemRow ? 1 : 0); } } }
  // washed and folded flat many times, the legs keep a crease down the side seam and the inseam. It is what makes them hang wide instead of round
  for (const s of [0, 1]) for (let r = bandRow + 1; r <= R; r++) for (const [c, n] of [[H, 1], [M + K / 2, 1], [H, 2], [M + K / 2, 2]]) { if (c > M && r < B + 1 + P.L * .28) continue; const a = id(s, r, c - n), b = id(s, r, c + n); put(sh, a, b, (dist(r, c - n, r, c) + dist(r, c, r, c + n)) * (n > 1 ? .52 : .60), 3); }
  for (const s of [0, 1]) for (let r = 0; r <= R; r++) for (let c = 0; c <= (r < B ? M : W - 1); c++) { const i = id(s, r, c); kind[i] = r <= bandRow ? 2 : r >= hemRow ? 1 : 0; rad[i] = r <= bandRow ? .004 : r === bandRow + 1 ? .009 : Math.min(.0145, step * .42 + .001); }
  // the clips bite the waistband, front and back together. Nothing else is held
  const clip = [], cx = .148; for (const s of [0, 1]) for (const f of [0, 1]) for (let r = 0; r <= bandRow; r++) for (let c = f ? H : 0; c <= (f ? M : H); c++) { const x = f ? (M - c) / H * P.wide(F.back, 0) : c / H * P.wide(F.front, 0); if (Math.abs(x - cx) < F.waist / (2 * M) * .75) clip.push({ i: id(s, r, c), x: (s ? -1 : 1) * x, y: -P.sAt(r, c) + (f ? .006 : 0), z: f ? -.0035 : .0035, s }); }
  return { N, st, sh, be, area, kind, rad, clip, cx, bandRow, hemRow };
}

// A first guess to drape from: two flattened tubes. Only the bake uses it, the page starts from the settled result.
export function firstShape(P) {
  const { M, K, B, R, H, W, N, F, id } = P, x = new Float32Array(N * 3), set = (i, a, b, c) => { x[i * 3] = a; x[i * 3 + 1] = b; x[i * 3 + 2] = c; };
  for (const s of [0, 1]) { const g = s ? -1 : 1; for (let r = 0; r <= R; r++) for (let c = 0; c <= (r < B ? M : W - 1); c++) { const y = -P.sAt(r, c), t = Math.max(0, r - B) / P.L, k = Math.min(1, r / B);
        let X, Z; const fx = P.wide(F.front, r); if (c <= M) { const a = c <= H ? c / H : (M - c) / H; X = a * fx; Z = (c <= H ? 1 : -1) * (.004 + .035 * k) * Math.sqrt(Math.max(0, 1 - a * a) + .02) * (1 + .3 * t); if (c === H) Z = 0; } else { const a = (c - M) / K; X = -.055 * t * Math.sin(a * Math.PI); Z = lerp(-1, 1, a) * (.004 + .035 * k); }
        const lean = .012 + t * .075; set(id(s, r, c), g * (X + (r > B ? lean * Math.min(1, t * 6) : 0)), y, Z); } }
  return x;
}
