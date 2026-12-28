// Which headset is this, how hard may it be pushed, and what to give up first when a frame runs late.
// Desktop and phone profiles are the garage's own (garage.html and its adaptive tiers); they are listed here so every device's settings can be read in one place.
export const PROFILES = {
  desktop: { name: 'Desktop', by: 'garage.html', note: 'Full resolution, ambient occlusion, bloom, mirrored floor. Steps down by itself when frames run long.' },
  mobile: { name: 'Phone', by: 'garage.html', note: 'Lower pixel ratio, half-size floor mirror, no ambient occlusion.' },
  q3s_vr: { name: 'Quest 3S, VR', fps: 72, scale: 1, foveation: .55, near: .04, far: 60, lodNear: 2.4, lodFar: 5.2, puffs: 90, coat: false, floor: 1, hands: true },
  q3s_mr: { name: 'Quest 3S, mixed reality', fps: 72, scale: 1, foveation: .35, near: .04, far: 30, lodNear: 2.0, lodFar: 4.0, puffs: 40, coat: false, floor: 0, hands: false },
  high_vr: { name: 'Faster headset, VR', fps: 90, scale: 1.15, foveation: .2, near: .04, far: 60, lodNear: 4.5, lodFar: 9, puffs: 200, coat: true, floor: 1, hands: true },
  high_mr: { name: 'Faster headset, mixed reality', fps: 90, scale: 1.1, foveation: .15, near: .04, far: 30, lodNear: 4, lodFar: 8, puffs: 90, coat: true, floor: 0, hands: false },
};
export const standalone = (ua = navigator.userAgent) => /OculusBrowser|Quest|Android.*(XR|VR)|Pico/i.test(ua);
export const headset = (ua = navigator.userAgent) => /Quest 3S/i.test(ua) ? 'Quest 3S' : /Quest 3\b/i.test(ua) ? 'Quest 3' : /Quest 2/i.test(ua) ? 'Quest 2' : /Quest Pro/i.test(ua) ? 'Quest Pro' : /OculusBrowser|Quest/i.test(ua) ? 'Quest' : 'WebXR headset';
export function pick(kind) { const ar = kind === 'ar'; return { ...PROFILES[(standalone() ? 'q3s' : 'high') + (ar ? '_mr' : '_vr')], key: (standalone() ? 'q3s' : 'high') + (ar ? '_mr' : '_vr') }; }

// Watches real frame intervals. Resolution goes first (down to 65 %), then detail, then the exhaust. It only climbs back after a long clean spell, so it cannot see-saw.
export function createGovernor(P, session) {
  const N = 72, iv = new Float32Array(N); let i = 0, full = false, scale = 1, level = 0, good = 0, want = 1000 / P.fps, tBad = 0, late = 0, frames = 0; const sorted = new Float32Array(N);
  const rates = session.supportedFrameRates ? [...session.supportedFrameRates] : [];
  if (rates.length && session.updateTargetFrameRate) { const r = rates.includes(P.fps) ? P.fps : rates.reduce((a, b) => Math.abs(b - P.fps) < Math.abs(a - P.fps) ? b : a); session.updateTargetFrameRate(r).then(() => { want = 1000 / r; }).catch(() => {}); want = 1000 / r; }
  return { rates, get scale() { return scale; }, get level() { return level; }, get target() { return 1000 / want; }, get late() { return late; }, get frames() { return frames; }, reset() { i = 0; full = false; good = 0; },
    typical() { sorted.set(iv); sorted.sort(); return sorted[N >> 1]; }, worst() { sorted.set(iv); sorted.sort(); return sorted[Math.floor(N * .97)]; },
    tick(ms) { if (ms <= 0 || ms > 400) return false; iv[i++] = ms; frames++; if (ms > want * 1.45) late++; if (i < N) return false; i = 0; full = true; let slow = 0; for (let k = 0; k < N; k++) if (iv[k] > want * 1.4) slow++;
      if (slow > N * .10) { good = 0; tBad++; if (scale > .66) scale = Math.max(.65, scale - (slow > N * .4 ? .15 : .08)); else if (level < 2) level++; return true; } if (slow <= 1) { if (++good > 12) { good = 0; if (level > 0) level--; else if (scale < 1) scale = Math.min(1, scale + .05); else return false; return true; } } else good = Math.max(0, good - 1); return false; } };
}
// the browser may resize what each eye draws without rebuilding anything (WebXR viewport scaling)
export function applyScale(pose, s) { if (!pose) return false; let ok = false; for (const v of pose.views) if (v.requestViewportScale) { v.requestViewportScale(s); ok = true; } return ok; }
