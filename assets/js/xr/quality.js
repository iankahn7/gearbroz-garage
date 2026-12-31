// Which headset is this, how hard may it be pushed, and what to give up first when a frame runs late.
// Desktop and phone profiles are the garage's own (garage.html and its adaptive tiers); they are listed here so every device's settings can be read in one place.
export const PROFILES = {
  desktop: { name: 'Desktop', by: 'garage.html', note: 'Full resolution, ambient occlusion, bloom, mirrored floor. Steps down by itself when frames run long.' },
  mobile: { name: 'Phone', by: 'garage.html', note: 'Lower pixel ratio, half-size floor mirror, no ambient occlusion.' },
  q3s_vr: { name: 'Quest 3S, VR', fps: 72, scale: 1, foveation: .45, near: .04, far: 60, lodNear: 2.4, lodFar: 5.2, puffs: 90, coat: false, floor: 1, hands: true, probe: 256 },
  q3s_mr: { name: 'Quest 3S, mixed reality', fps: 72, scale: 1, foveation: .35, near: .04, far: 30, lodNear: 2.0, lodFar: 4.0, puffs: 40, coat: false, floor: 0, hands: false },
  high_vr: { name: 'Faster headset, VR', fps: 90, scale: 1.15, foveation: .2, near: .04, far: 60, lodNear: 4.5, lodFar: 9, puffs: 200, coat: true, floor: 1, hands: true, probe: 512 },
  high_mr: { name: 'Faster headset, mixed reality', fps: 90, scale: 1.1, foveation: .15, near: .04, far: 30, lodNear: 4, lodFar: 8, puffs: 90, coat: true, floor: 0, hands: false },
};
export const standalone = (ua = navigator.userAgent) => /OculusBrowser|Quest|Android.*(XR|VR)|Pico/i.test(ua);
export const headset = (ua = navigator.userAgent) => /Quest 3S/i.test(ua) ? 'Quest 3S' : /Quest 3\b/i.test(ua) ? 'Quest 3' : /Quest 2/i.test(ua) ? 'Quest 2' : /Quest Pro/i.test(ua) ? 'Quest Pro' : /OculusBrowser|Quest/i.test(ua) ? 'Quest' : 'WebXR headset';

/* ================= what is given up, in order =================
   Each step keeps everything the ones above it gave up. The things nobody misses go first, the car in front of you goes last. */
export const STEPS = [
  { id: 'full', say: 'everything on' },
  { id: 'fx', say: 'paint flake and half the exhaust off', fx: 0 },
  { id: 'far', say: 'distant detail comes in later', far: 1 },
  { id: 'floor', say: 'floor reflections off', floor: 0 },
  { id: 'shadow', say: 'shadows redrawn less often', shadow: 0 },
  { id: 'bg', say: 'the car further away is simpler', bg: 1 },
  { id: 'fov', say: 'edges of the view softer', fov: 1 },
  { id: 'r90', say: 'resolution 90 %', scale: .90 }, { id: 'r80', say: 'resolution 80 %', scale: .80 }, { id: 'r70', say: 'resolution 70 %', scale: .70 },
  { id: 'hero', say: 'the nearest car is simpler', hero: 1 }, { id: 'r60', say: 'resolution 60 %', scale: .60 } ];
const at = id => STEPS.findIndex(s => s.id === id), sum = n => STEPS.slice(0, n + 1).reduce((a, s) => Object.assign(a, s), { fx: 1, far: 0, floor: 1, shadow: 1, bg: 0, fov: 0, scale: 1, hero: 0 });
/* start: where a session begins. floor: the best it may climb to. Every preset may still step down, because a dropped frame in a headset is worse than any of this */
export const PRESETS = {
  auto: { name: 'Automatic', start: 0, floor: 0 }, performance: { name: 'Performance', start: at('r90'), floor: at('fov') }, balanced: { name: 'Balanced', start: at('fx'), floor: at('fx') }, ultra: { name: 'Ultra', start: 0, floor: 0, fps: 90, scale: 1.2, fovea: .5 } };

export function pick(kind, quality = 'auto') { const ar = kind === 'ar', key = (standalone() ? 'q3s' : 'high') + (ar ? '_mr' : '_vr'), Q = PRESETS[quality] || PRESETS.auto, P = { ...PROFILES[key], key }; if (Q.fps) P.fps = Q.fps; if (Q.scale) P.scale = Math.max(P.scale, Q.scale); if (Q.fovea) P.foveation *= Q.fovea; return P; }

// Watches real frame intervals, one second at a time. Late frames move it down a step (two if it is bad); a long clean spell moves it up one. If a climb turns out to be
// too much, it waits twice as long before trying again, so the picture settles instead of swinging.
export function createGovernor(P, session, { preset = 'auto', foveate = null } = {}) {
  const N = 72, iv = new Float32Array(N), sorted = new Float32Array(N); let Q = PRESETS[preset] ? preset : 'auto', i = 0, step = PRESETS[Q].start, good = 0, want = 1000 / P.fps, late = 0, frames = 0, patience = 30, climbed = -1e9, cpu = 0, held = false, now = 0; const log = [];
  const rates = session.supportedFrameRates ? [...session.supportedFrameRates].map(Math.round) : [];
  const rate = fps => { if (!rates.length || !session.updateTargetFrameRate) return; const r = rates.includes(fps) ? fps : rates.reduce((a, b) => Math.abs(b - fps) < Math.abs(a - fps) ? b : a); want = 1000 / r; session.updateTargetFrameRate(r).catch(() => {}); }; rate(P.fps);
  let q = sum(step); const go = n => { n = Math.max(PRESETS[Q].floor, Math.min(STEPS.length - 1, n)); if (n === step) return false; log.push([Math.round(now / 1000), STEPS[step].id, STEPS[n].id]); if (log.length > 60) log.shift(); step = n; q = sum(step); foveate?.(q.fov ? 1 : P.foveation); return true; };
  const G = { rates, log, get preset() { return Q; }, set preset(v) { if (!PRESETS[v]) return; Q = v; i = 0; good = 0; patience = 30; step = PRESETS[v].start; q = sum(step); foveate?.(q.fov ? 1 : P.foveation); rate(PRESETS[v].fps || P.fps); }, get step() { return step; }, get q() { return q; }, get scale() { return q.scale; }, get level() { return q.hero ? 2 : q.bg ? 1 : 0; }, get target() { return 1000 / want; }, get late() { return late; }, get frames() { return frames; }, get held() { return held; }, set held(v) { held = v; i = 0; good = 0; },
    reset() { i = 0; good = 0; }, typical() { sorted.set(iv); sorted.sort(); return sorted[N >> 1]; }, worst() { sorted.set(iv); sorted.sort(); return sorted[Math.floor(N * .97)]; },
    tick(ms, cpuMs = 0) { if (ms <= 0 || ms > 400) { i = 0; return false; } now += ms; iv[i++] = ms; cpu += (cpuMs - cpu) * .05; frames++; if (ms > want * 1.45) late++;
      if (now - climbed < 1200 && !held && i >= 16) { let b = 0; for (let k = i - 16; k < i; k++) if (iv[k] > want * 1.4) b++; if (b > 5) { i = 0; good = 0; climbed = -1e9; patience = Math.min(480, patience * 2); return go(step + 1); } }   // the first quarter second after a climb decides whether it stays
      if (i < N) return false; i = 0; if (held) return false; let slow = 0; for (let k = 0; k < N; k++) if (iv[k] > want * 1.4) slow++;
      if (slow > N * .08) { good = 0; if (now - climbed < 20000) patience = Math.min(480, patience * 2); climbed = -1e9; let n = step + (slow > N * .4 ? 2 : 1); while (cpu > want * .75 && n < STEPS.length - 1 && STEPS[n].scale) n++; return go(n); }   // waiting on the processor: fewer pixels would not help, so those steps are skipped
      if (slow <= 1) { if (++good >= patience && step > PRESETS[Q].floor) { good = 0; climbed = now; return go(step - 1); } } else good = Math.max(0, good - 2); return false; } };
  return G; }
// the browser may resize what each eye draws without rebuilding anything (WebXR viewport scaling)
export function applyScale(pose, s) { if (!pose) return false; let ok = false; for (const v of pose.views) if (v.requestViewportScale) { v.requestViewportScale(s); ok = true; } return ok; }
