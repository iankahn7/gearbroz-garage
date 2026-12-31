// The quality manager against made-up headsets (no graphics involved):  node scripts/xr/test_quality.mjs
import { readFileSync } from 'fs';
const src = readFileSync(new URL('../../assets/js/xr/quality.js', import.meta.url), 'utf8'), Q = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));
let ok = 0, n = 0; const ck = (t, v, x = '') => { n++; if (v) ok++; console.log(v ? 'PASS' : 'FAIL', t, x); };
const P = { ...Q.PROFILES.q3s_vr }, V = 1000 / 72; let seed = 3; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
// work a frame costs at each step, against what this headset can do; a late frame waits for the next screen refresh
const COST = [1, .98, .96, .92, .915, .89, .85, .74, .64, .55, .50, .42];
function drive(gov, secs, power, cpu = 3) { const L = []; let t = 0; while (t < secs * 1000) { const c = COST[gov.step] / power(t / 1000) * (1 + (rnd() - .5) * .05), ms = V * Math.max(1, Math.ceil(c)); gov.tick(ms, cpu); t += ms; L.push([t / 1000, gov.step, ms > V * 1.4]); } return L; }
const late = (L, a, b) => { const q = L.filter(l => l[0] >= a && l[0] < b); return q.filter(l => l[2]).length / q.length; }, changes = L => L.filter((l, i) => i && l[1] !== L[i - 1][1]).length;
{ const g = Q.createGovernor(P, {}), L = drive(g, 120, () => 1.3); ck('a headset with room to spare is left alone', g.step === 0 && changes(L) === 0); }
{ const g = Q.createGovernor(P, {}), L = drive(g, 60, () => .8); ck('too slow: smooth again within twelve seconds', late(L, 12, 40) < .02, 'step ' + g.step + ', late ' + (late(L, 12, 40) * 100).toFixed(1) + ' %'); ck('  and nothing that hurts the nearest car was touched', !g.q.hero); }
{ const g = Q.createGovernor(P, {}), L = drive(g, 1200, t => t < 420 ? 1.2 : .82); ck('heats up after seven minutes of twenty: settles, does not swing', changes(L.filter(l => l[0] > 460)) <= 12, changes(L.filter(l => l[0] > 460)) + ' changes in 12 minutes'); ck('  late frames over the last ten minutes', late(L, 600, 1200) < .02, (late(L, 600, 1200) * 100).toFixed(2) + ' %'); }
{ const g = Q.createGovernor(P, {}), L = drive(g, 600, t => t < 60 ? .8 : 1.4); ck('climbs back once it can', g.step <= 1, 'step ' + g.step); }
{ const g = Q.createGovernor(P, {}); drive(g, 40, () => .9, 12.5); ck('waiting on the processor: resolution is not thrown away', g.scale === 1, 'step ' + g.step); }
{ const g = Q.createGovernor(P, {}, { preset: 'performance' }); drive(g, 300, () => 2); ck('Performance never climbs past its own ceiling', g.step === Q.STEPS.findIndex(s => s.id === 'fov')); g.preset = 'balanced'; drive(g, 60, () => 2); ck('switching preset takes hold', g.step === 1); }
{ let asked = 0; const g = Q.createGovernor(P, { supportedFrameRates: new Float32Array([72, 80, 90, 120]), updateTargetFrameRate: r => { asked = r; return Promise.resolve(); } }); ck('asks for 72 Hz', asked === 72 && Math.round(g.target) === 72); g.preset = 'ultra'; ck('Ultra asks for 90 Hz', asked === 90 && Math.round(g.target) === 90); }
{ const g = Q.createGovernor(P, { supportedFrameRates: undefined }); ck('a browser without refresh rate control is fine', g.rates.length === 0 && Math.round(g.target) === 72); }
{ const g = Q.createGovernor(P, {}); g.held = true; drive(g, 20, () => .5); ck('held still during a benchmark', g.step === 0); }
console.log(ok + '/' + n); process.exit(ok === n ? 0 : 1);
