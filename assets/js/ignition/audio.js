// The sound of both engines. Plays the library in /assets/audio/engines/<car>/ and never decides anything about the engine itself:
// it is told the state (sim.js) and where the listener stands.
//
// How it stays seamless: every loop holds a whole number of engine cycles and starts on the same crank angle. One control signal, the engine speed, drives the
// playback rate of all of them, so neighbouring speed bands turn together and can be blended without beating or cancelling.
//
// To put in a real recording: replace the file in the library folder, set "source":"recorded" for it in library.json, and keep "rpm", "at" and "len" true to the new
// file. The recipe is in /assets/audio/engines/README.md.
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, sm = (v, a, b) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, dB = v => Math.pow(10, v / 20);
const DELAY = 1105 / 48000;   // what an MP3 decoder adds in front if it does not take it off itself
const FIRST = ['button', 'electrics', 'starter_cold', 'start_cold', 'starter_warm', 'start_warm', 'idle_a', 'cold_a', 'stop', 'stop_mech', 'off_1000', 'on_1400', 'mech_800', 'mech_1600'];

export function createAudio({ base = '/assets/audio/engines/', light = false, context = null, limits = { mustang: 4500, brz: 7000 } } = {}) {
  let ctx = context, out = null, wake = false, muted = false, clock = null; const banks = {}, voices = {}, vol = { master: .7, exhaust: 1, mech: 1 }, gainOf = () => muted ? 0 : vol.master * vol.master * .68, now = () => clock ?? ctx.currentTime;
  const A = { vol, banks, voices, status: {}, get ctx() { return ctx; }, get running() { return !!ctx && ctx.state === 'running'; }, set clock(v) { clock = v; }, solo: null, natural: false };

  /* ---------------- files ---------------- */
  const Off = window.OfflineAudioContext || window.webkitOfflineAudioContext; let dec = null;
  const decode = a => new Promise((y, n) => { dec ??= new Off(1, 128, 48000); const p = dec.decodeAudioData(a, y, n); p?.then?.(y, n); });
  function bank(id) { return banks[id] ??= { id, buf: {}, meta: null, jobs: {}, open: fetch(`${base}${id}/library.json`).then(r => { if (!r.ok) throw new Error('library ' + r.status); return r.json(); }).then(j => { banks[id].meta = j; return j; }).catch(e => { delete banks[id]; throw e; }) }; }
  async function one(b, name) { const s = b.meta.sounds[name]; if (!s || b.buf[name]) return; return b.jobs[name] ??= (async () => { const r = await fetch(`${base}${b.id}/${s.file}`); if (!r.ok) throw new Error(name + ' ' + r.status); const x = await decode(await r.arrayBuffer()); x.skip = x.length / x.sampleRate * 48000 - s.n > 600 ? DELAY : 0; b.buf[name] = x; })().finally(() => { delete b.jobs[name]; }); }
  // the engine never turns faster than its standing limit here, so higher bands stay on the server. Phones take every other band
  function wanted(b, stage) { const top = stage === 3 ? 1e9 : limits[b.id], all = Object.entries(b.meta.sounds), by = {}; for (const [n, s] of all) if (s.len) (by[s.layer + s.state] ??= []).push([n, s.rpm]); const keep = new Set(all.filter(([, s]) => !s.len).map(([n]) => n)); for (const L of Object.values(by)) { L.sort((p, q) => p[1] - q[1]); let done = false; L.forEach(([n, r], i) => { if (done) return; if (r >= top) done = true; if (light && L.length > 3 && i % 2 && !done) return; keep.add(n); }); if (L.some(([n]) => /^(idle|cold)_/.test(n))) for (const [n] of L) if (!light || n.endsWith('_a')) keep.add(n); }
    return [...keep].filter(n => { const first = FIRST.includes(n) && keep.has(n), cab = n.startsWith('cabin'); return stage === 0 ? first : stage === 1 ? !first && !cab : stage === 2 ? cab : !cab; }); }
  const loads = {};
  A.load = (id, stage = 1) => loads[id + stage] ??= (async () => { const b = bank(id); await b.open; if (stage > 0) await A.load(id, 0); if (!A.status[id]) A.status[id] = 'loading'; const L = wanted(b, stage); let i = 0; await Promise.all([0, 1, 2, 3].map(async () => { while (i < L.length) await one(b, L[i++]); })); A.status[id] = stage ? 'full' : 'ready'; refill(id); return b; })().catch(e => { delete loads[id + stage]; A.status[id] = 'failed'; console.warn('[engine sound]', e); throw e; });
  A.ready = id => { const b = banks[id]; return !!b?.buf.start_cold && !!b.buf.idle_a && !!b.buf.start_warm && !!b.buf.cold_a; };
  A.unload = id => { if (voices[id]?.on) return; delete banks[id]; for (const k of [0, 1, 2, 3]) delete loads[id + k]; A.status[id] = undefined; };

  /* ---------------- the desk: buses, room, limiter ---------------- */
  // sound may only begin inside a click, a tap or a key press
  A.unlock = () => { try { if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }); if (ctx.state !== 'running' && ctx.resume) ctx.resume().catch?.(() => {}); build(); wake = true; } catch (e) { return false; } return true; };
  const G = (v, ...to) => { const g = ctx.createGain(); g.gain.value = v; for (const t of to) g.connect(t); return g; }, F = (type, f, q, g, to) => { const n = ctx.createBiquadFilter(); n.type = type; n.frequency.value = f; if (q != null) n.Q.value = q; if (g != null) n.gain.value = g; if (to) n.connect(to); return n; };
  function build() { if (out) return; const lim = ctx.createDynamicsCompressor(); lim.threshold.value = -9; lim.knee.value = 6; lim.ratio.value = 14; lim.attack.value = .002; lim.release.value = .16; const trim = G(.84, ctx.destination); lim.connect(trim); const hp = F('highpass', 24, .7, null, lim), master = G(gainOf(), hp), room = ctx.createConvolver(); room.normalize = false; room.buffer = garage(); const wet = G(1, master); room.connect(wet); out = { lim, trim, master, room, wet, ui: G(.75, master) }; }
  // the garage: concrete floor, hard walls, a dozen metres across. Early bounces, then a second of tail that loses its top end
  function garage() { const sr = ctx.sampleRate, n = Math.round(sr * 1.15), b = ctx.createBuffer(2, n, sr); let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 1073741823.5 - 1; for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let l1 = 0, l2 = 0, e = 0; for (let i = 0; i < n; i++) { const t = i / sr, k = .55 * Math.exp(-t * 3.2) + .06; l1 += (rnd() - l1) * k; l2 += (l1 - l2) * Math.min(1, k * 1.5); d[i] = t < .012 ? 0 : l2 * Math.exp(-t * 5.4) * (1 - Math.exp(-(t - .012) * 60)); e += d[i] * d[i]; } for (const [t, g] of c ? [[.0171, .55], [.0287, -.42], [.0412, .33], [.0633, .2]] : [[.0148, .5], [.0317, .44], [.0455, -.3], [.0702, .22]]) d[Math.round(t * sr)] += g * Math.sqrt(e) * .5; const s = 1 / Math.sqrt(e * 1.3); for (let i = 0; i < n; i++) d[i] *= s; } return b; }
  const set = (p, v, tau = .03) => { if (p.last !== undefined && Math.abs(v - p.last) <= Math.max(1e-5, Math.abs(p.last) * .008)) return; p.last = v; p.setTargetAtTime(v, now(), tau); };

  /* ---------------- one car ---------------- */
  function pan() { const p = ctx.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = 3.2; p.rolloffFactor = .8; p.maxDistance = 60; return p; }   // equal power, not HRTF: two outlets close together must never comb against each other
  const put = (p, x, y, z) => { if (p.positionX) { set(p.positionX, x, .02); set(p.positionY, y, .02); set(p.positionZ, z, .02); } else p.setPosition(x, y, z); };
  function voice(id) { if (voices[id]) return voices[id]; build(); const V = { id, loops: [], shots: new Set(), on: false, mix: 0, tail: 0 };
    V.car = G(1, out.master); V.exh = G(0, V.car); V.shape = F('lowshelf', 130, null, 0, null); V.lp = F('lowpass', 12000, .5); V.shape.connect(V.lp); const sp = ctx.createChannelSplitter(2); V.lp.connect(sp); V.pan = [pan(), pan()]; V.pan.forEach((p, i) => { sp.connect(p, i); p.connect(V.exh); }); V.exSend = G(.2, out.room); V.lp.connect(V.exSend);
    V.mpan = pan(); V.ipan = pan(); V.mech = F('lowpass', 2000, .5, null, V.mpan); V.mout = G(0, V.car); V.mpan.connect(V.mout); V.inlet = F('lowpass', 1500, .6, null, V.ipan); V.iout = G(0, V.car); V.ipan.connect(V.iout); V.mSend = G(.12, out.room); V.mech.connect(V.mSend);
    V.cabin = G(0, V.car); V.bus = { exhaust: V.shape, mech: V.mech, intake: V.inlet, cabin: V.cabin }; return voices[id] = V; }
  function shot(V, name, bus, db, { at = 0, fade = 0 } = {}) { const b = banks[V.id]?.buf[name]; if (!b) return null; const s = ctx.createBufferSource(), g = G(dB(db), bus), t = now() + at; s.buffer = b; s.connect(g); s.start(t, b.skip); const o = { s, g, name, end(tau = .05) { g.gain.setTargetAtTime(0, now(), tau); try { s.stop(now() + tau * 7); } catch (e) {} } }; V.shots.add(o); s.onended = () => { V.shots.delete(o); g.disconnect(); }; return o; }
  // all loops of one car, started together on the same crank angle
  function spin(V, E, fadeIn) { const b = banks[V.id]; if (!b) return; const t = now() + .02, set_ = []; if (!V.rpm) { V.rpm = ctx.createConstantSource(); V.rpm.offset.value = Math.max(60, E.rpm); V.rpm.start(); }
    for (const [name, m] of Object.entries(b.meta.sounds)) { const x = m.len && b.buf[name]; if (!x) continue; const s = ctx.createBufferSource(), k = G(1 / m.rpm), g = G(0, V.bus[m.layer]); s.buffer = x; s.loop = true; s.loopStart = m.at / 48000 + x.skip; s.loopEnd = (m.at + m.len) / 48000 + x.skip; s.playbackRate.value = 0; V.rpm.connect(k); k.connect(s.playbackRate); s.connect(g); s.start(t, s.loopStart); set_.push({ name, m, s, k, g, fam: m.state === 'idle' || m.state === 'cold' ? 'idle' : m.layer === 'exhaust' ? m.state : m.layer }); }
    const old = V.loops; V.loops = set_; V.fam = {}; for (const l of set_) (V.fam[l.fam] ??= []).push(l); for (const f of Object.values(V.fam)) f.sort((p, q) => p.m.rpm - q.m.rpm); V.names = set_.length; if (old.length) hush(V, old, .06); }
  function hush(V, L, tau) { for (const l of L) { l.g.gain.setTargetAtTime(0, now(), tau); try { l.s.stop(now() + tau * 8); } catch (e) {} l.s.onended = () => { l.g.disconnect(); try { V.rpm?.disconnect(l.k); } catch (e) {} l.k.disconnect(); }; } }
  function refill(id) { const V = voices[id]; if (V?.on && V.engine && V.loops.length) spin(V, V.engine); }
  const stopLoops = (V, tau) => { hush(V, V.loops, tau); V.loops = []; V.fam = {}; };

  A.press = id => { const b = banks[id]; if (!ctx || !out || !b) return; shot(voice(id), 'button', out.ui, 0); };
  A.event = (e, E) => { if (!ctx || !wake) return; const V = voice(E.id), b = banks[E.id]; V.engine = E; if (!b?.meta) return; const M = b.meta.sounds, L = lv(E.spec, E.kind === 'cold' ? E.spec.coldIdle : E.spec.idle, .2, E.kind === 'cold' ? 1 : 0);
    if (e === 'key') { V.on = true; V.mix = 0; if (V.loops.length) stopLoops(V, .04); shot(V, 'electrics', V.mech, -13); }
    if (e === 'crank') { V.on = true; V.mix = 0; if (V.loops.length) stopLoops(V, .04); V.start = shot(V, 'start_' + E.kind, V.shape, L - M['start_' + E.kind].db); V.starter = shot(V, 'starter_' + E.kind, V.mech, -5); }
    if (e === 'fire') spin(V, E);
    if (e === 'run' && !V.loops.length) spin(V, E);
    if (e === 'rundown') { stopLoops(V, .05); V.start?.end(.05); shot(V, 'stop', V.shape, lv(E.spec, E.spec.idle, .16, 0) - M.stop.db); shot(V, 'stop_mech', V.mech, -12); }
    if (e === 'stop' && (E.state === 'off' || !V.loops.length)) for (const o of V.shots) if (o.name !== 'button') o.end(.05);
    if (e === 'off') { V.on = false; V.tail = now(); } if (e === 'kill') { V.on = false; stopLoops(V, .035); for (const o of V.shots) if (o.name !== 'button') o.end(.035); } };

  // loudness in dB. Set by ear-loudness (the "db" of each file is its measured loudness), so no band jumps out
  function lv(K, rpm, load, cold) { return -21 + 13 * Math.pow(clamp((rpm - 600) / 6400, 0, 1.1), .55) - 4.5 * (1 - sm(load, 0, .35)) + 2.5 * sm(load, .3, .9) + 1.0 * cold; }
  const near = (L, r, f) => { if (!L?.length) return; let i = 0; while (i < L.length - 1 && L[i + 1].m.rpm < r) i++; const a = L[i], b = L[Math.min(i + 1, L.length - 1)], u = a === b ? 0 : clamp(Math.log(r / a.m.rpm) / Math.log(b.m.rpm / a.m.rpm), 0, 1); for (const l of L) l.w = 0; a.w = Math.pow(1 - u, .8); if (b !== a) b.w = Math.pow(u, .8); f(L); };
  A.update = (E, P, t) => { const V = voices[E.id]; if (!V || !ctx || !wake) return; const K = E.spec, r = E.rpm, dt = V.t === undefined ? .016 : clamp(t - V.t, 0, .1); V.t = t; V.engine = E; if (!V.on && !V.loops.length && !V.shots.size) return; if (V.rpm && r > 20) V.rpm.offset.setTargetAtTime(r, now(), .012);
    // hand over from the start-up recording to the running loops
    const target = E.state === 'run' ? 1 : E.state === 'flare' ? sm(E.since, 1.0, 2.0) : E.state === 'stopping' ? 1 : 0; V.mix += clamp(target - V.mix, -dt / .2, dt / .22); if (V.start) { set(V.start.g.gain, dB(lv(K, E.kind === 'cold' ? K.coldIdle : K.idle, .2, E.kind === 'cold' ? 1 : 0) - banks[E.id].meta.sounds['start_' + E.kind].db) * Math.cos(V.mix * Math.PI / 2), .02); if (V.mix >= 1) { V.start.end(.04); V.start = null; } }
    // on the limiter the throttle is still wide open, only the spark comes and goes
    V.lim = E.limiting ? 1 : Math.max(0, (V.lim || 0) - dt * 5); const run = Math.sin(V.mix * Math.PI / 2), load = Math.max(E.load, .85 * Math.min(1, V.lim * 1.6)), cutK = E.limiting ? .48 : 1, ic = K.coldIdle, coast = E.state === 'run' && load < .1 && r > K.idle * 1.25 ? 1 : 0; V.coast = (V.coast ?? 0) + (coast - (V.coast ?? 0)) * Math.min(1, dt * 9); const wI = (1 - sm(r, ic * .98, ic * 1.32)) * (1 - sm(E.plate, .015, .10)) * (1 - V.coast), wN = (1 - wI) * sm(load, .07, .42), wF = 1 - wI - wN, base = lv(K, r, load, E.coldness * (1 - sm(r, 1500, 3000))), g = (l, w, db) => set(l.g.gain, w > 1e-3 ? w * dB(db - l.m.db) * run : 0, .022), f = V.fam || {};
    // two different idles take turns, so nobody hears the same three seconds twice
    const sw = .5 + .5 * Math.sin(t * .57 + (K.cyl === 8 ? 0 : 2)); const I = f.idle || [], pick = s => I.filter(l => l.m.state === s), ia = pick('idle'), ic_ = pick('cold'), u = clamp(Math.log(Math.max(r, 300) / K.idle) / Math.log(ic / K.idle), 0, 1); for (const [L, w] of [[ia, Math.pow(1 - u, .8)], [ic_, Math.pow(u, .8)]]) L.forEach((l, i) => g(l, wI * w * (L.length > 1 ? Math.sqrt(i ? sw : 1 - sw) : 1), base));
    near(f.on, r, L => L.forEach(l => g(l, wN * l.w * cutK, base))); near(f.off, r, L => L.forEach(l => g(l, wF * l.w * (cutK < 1 ? .6 : 1), base)));
    const rr = Math.pow(clamp((r - 600) / 6400, 0, 1), .6); near(f.mech, r, L => L.forEach(l => g(l, l.w, -29 + 13 * rr + 3 * E.coldness * (1 - rr)))); near(f.intake, r, L => L.forEach(l => g(l, l.w * cutK, -39 + 9 * rr + 19 * sm(load, .05, .9)))); near(f.cabin, r, L => L.forEach(l => g(l, l.w * cutK, base + 1)));
    // where the listener stands: rear, front, over the open hood, in the seat
    const q = P.seat, open = P.open, front = P.front, hood = P.hood * (1 - q), solo = A.solo && A.solo !== E.id ? 0 : 1; set(V.car.gain, solo * (P.fade ?? 1), .06);
    set(V.exh.gain, vol.exhaust * dB(-7.5 * front) * (1 - q * (1 - (.10 + .34 * open))), .05); set(V.lp.frequency, Math.exp(Math.log(15000) * (1 - front) + Math.log(1500) * front) * (1 - q) + q * (320 + 3200 * open * open), .05); set(V.shape.gain, 3.5 * (1 - front) * (1 - q) * sm(5 - P.tip, 0, 3.5) - 2 * q, .06);
    const bay = Math.max(hood, 0); set(V.mout.gain, vol.mech * dB(-15 + 11 * front + 8 * bay * (.45 + .55 * front) - 12 * q + 6 * q * open) * 2.2, .05); set(V.mech.frequency, Math.exp(Math.log(1500) + (Math.log(15000) - Math.log(1500)) * clamp(.30 * front + .75 * bay, 0, 1)) * (1 - .7 * q), .05); set(V.iout.gain, vol.mech * dB(-10 + 8 * front + 6 * bay - 7 * q) * 2, .05); set(V.inlet.frequency, 900 + 1600 * front + 6500 * bay, .05);
    set(V.cabin.gain, vol.exhaust * q * .85, .08); set(V.exSend.gain, vol.exhaust * dB(-13 - 3 * front) * (1 - .85 * q), .06); set(V.mSend.gain, vol.mech * dB(-22 + 8 * bay) * (1 - q), .06);
    P.tips.forEach((p, i) => put(V.pan[i], ...p)); put(V.mpan, ...P.engine); put(V.ipan, ...P.airbox); };
  A.listen = (p, f, u) => { if (!ctx || !out) return; const l = ctx.listener; if (l.positionX) { const v = [p.x, p.y, p.z, f.x, f.y, f.z, u.x, u.y, u.z]; [l.positionX, l.positionY, l.positionZ, l.forwardX, l.forwardY, l.forwardZ, l.upX, l.upY, l.upZ].forEach((q, i) => set(q, v[i], .02)); } else { l.setPosition(p.x, p.y, p.z); l.setOrientation(f.x, f.y, f.z, u.x, u.y, u.z); } };
  A.volume = (k, v) => { vol[k] = clamp(v, 0, 1); if (out && k === 'master') set(out.master.gain, gainOf(), .04); }; Object.defineProperty(A, 'muted', { get: () => muted, set: v => { muted = v; if (out) set(out.master.gain, gainOf(), .04); } });
  // nothing plays from a tab nobody is looking at
  A.sleep = v => { if (!ctx || !wake) return; if (v) ctx.suspend?.().catch?.(() => {}); else ctx.resume?.().catch?.(() => {}); };
  A.level = () => { if (!out) return 0; out.an ??= (() => { const a = ctx.createAnalyser(); a.fftSize = 2048; out.trim.connect(a); return a; })(); const d = new Float32Array(2048); out.an.getFloatTimeDomainData(d); let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); return m; };
  A.dispose = () => { try { ctx?.close?.(); } catch (e) {} ctx = out = null; for (const k in voices) delete voices[k]; };
  return A;
}
