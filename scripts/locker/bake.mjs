// Hangs the jeans from their clips and lets them settle, then saves where every point came to rest.   node scripts/locker/bake.mjs
import { writeFileSync, mkdirSync } from 'node:fs';
import { GRID, createPattern, buildCloth, firstShape } from '../../assets/js/locker/jeans.js';
import { createCloth } from '../../assets/js/locker/cloth.js';
const dir = new URL('../../assets/locker/ace-jeans/', import.meta.url); mkdirSync(dir, { recursive: true });
for (const [k, q] of Object.entries(GRID)) { const P = createPattern(q), C = buildCloth(P), S = createCloth(C, firstShape(P), { substeps: k === 'hi' ? 10 : 8, memory: false }); const t = performance.now(); let n = 0;
  // a small sway while it drops, so the folds are not a mirror image of each other
  for (; n < 1500; n++) { const e = Math.max(0, 1 - n / 260); S.hanger.yaw = .5 * e * Math.sin(n * .045); S.hanger.x = .02 * e * Math.sin(n * .08); S.tick(); if (n > 300 && S.asleep) break; }
  const out = new Int16Array(P.N * 3); let lo = 9, wide = 0; for (let i = 0; i < out.length; i++) out[i] = Math.round(S.x[i] * 20000); for (let i = 0; i < P.N; i++) { lo = Math.min(lo, S.x[i * 3 + 1]); wide = Math.max(wide, Math.abs(S.x[i * 3])); }
  writeFileSync(new URL(`rest-${k}.bin`, dir), Buffer.from(out.buffer)); console.log(k, P.N, 'points', C.st.length + C.sh.length + C.be.length, 'links', n, 'steps', S.asleep ? 'settled' : 'still moving ' + S.fastest.toFixed(4), 'ms/step', ((performance.now() - t) / n).toFixed(2), 'hem at', lo.toFixed(3), 'half width', wide.toFixed(3), out.byteLength, 'bytes'); }
