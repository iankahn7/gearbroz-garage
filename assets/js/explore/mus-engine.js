// A simulated V8 for Ian's Mustang, built from firing pulses in the browser. It is not a recording of his car, and the page says so.
// To use his own ROUSH recording later: put a clean idle loop at RECORDING below and the same filters and speed control apply to it.
const RECORDING = null;   // e.g. '/assets/audio/ian-roush-idle.mp3'
const BASE = 700;         // engine speed the loop is made at
export function createEngine(sounds) {
  let ctx = null, src = null, src2 = null, lp, hs, gain, fanG, fanF, fanS, want = false, own = null;
  function init() { ctx = sounds.context?.(); if (!ctx) return false; if (gain) return true;
    lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900; lp.Q.value = .4; hs = ctx.createBiquadFilter(); hs.type = 'highpass'; hs.frequency.value = 34; gain = ctx.createGain(); gain.gain.value = 0; lp.connect(hs).connect(gain).connect(sounds.out());
    fanG = ctx.createGain(); fanG.gain.value = 0; fanF = ctx.createBiquadFilter(); fanF.type = 'bandpass'; fanF.frequency.value = 520; fanF.Q.value = .5; fanF.connect(fanG).connect(sounds.out()); return true; }
  // one full engine cycle is two turns: eight uneven bank pulses, which is where the cross-plane burble comes from
  function loop() { if (own) return own; const sr = ctx.sampleRate, cyc = 120 / BASE, N = 12, len = Math.round(sr * cyc * N), b = ctx.createBuffer(2, len, sr), bankL = [0, 270, 450, 540], bankR = [90, 180, 360, 630]; let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); for (let n = 0; n < N; n++) for (const [bank, near] of [[bankL, ch === 0 ? 1 : .55], [bankR, ch === 1 ? 1 : .55]]) for (const a of bank) { const t0 = (n + a / 720) * cyc + (rnd() - .5) * .0012, amp = near * (.80 + rnd() * .4), s0 = Math.round(t0 * sr), L = Math.round(sr * .085); const f1 = 62 + rnd() * 5, f2 = 118 + rnd() * 9, f3 = 236 + rnd() * 26; let lpn = 0; for (let i = 0; i < L; i++) { const t = i / sr, at = Math.min(1, t / .0016); lpn += (rnd() * 2 - 1 - lpn) * .22; d[(s0 + i + len) % len] += amp * at * (Math.sin(6.283 * f1 * t) * Math.exp(-t * 26) * .62 + Math.sin(6.283 * f2 * t + .6) * Math.exp(-t * 38) * .46 + Math.sin(6.283 * f3 * t) * Math.exp(-t * 60) * .20 + lpn * Math.exp(-t * 85) * .55); } }
      let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); for (let i = 0; i < len; i++) d[i] = Math.tanh(d[i] / m * 1.6) * .8; } return own = b; }
  if (RECORDING) fetch(RECORDING).then(r => r.arrayBuffer()).then(a => { const wait = setInterval(() => { if (!ctx) return; clearInterval(wait); ctx.decodeAudioData(a, b => { own = b; }); }, 400); }).catch(() => {});
  const kill = () => { if (src) { try { src.stop(); } catch (e) {} src.disconnect(); src = null; } };
  return {
    simulated: !RECORDING,
    crank() { sounds.play('crank'); },
    start(ok) { want = true; if (!ok || !init() || src) return; src = ctx.createBufferSource(); src.buffer = loop(); src.loop = true; src.connect(lp); src.start(); },
    stop(now) { want = false; if (!gain) return; const t = ctx.currentTime; gain.gain.cancelScheduledValues(t); gain.gain.setTargetAtTime(0, t, now ? .02 : .16); if (now) { fanG.gain.setTargetAtTime(0, t, .05); if (fanS) { fanS.stop(t + .3); fanS = null; } } const s = src; src = null; if (s) { try { s.stop(t + (now ? .12 : .9)); } catch (e) {} } },
    // inside, the cabin muffles the exhaust; an open window or door lets it back in
    update(rpm, e) { if (!gain) { if (e.fan && e.on) init(); if (!gain) return; } if (ctx.state !== 'running') return; const t = ctx.currentTime, k = .09; if (src) { src.playbackRate.setTargetAtTime(Math.max(.4, rpm / BASE), t, .03); const lvl = e.inside ? .30 + .34 * e.open : 1.05 / (1 + Math.max(0, e.dist - 2.5) * .16); gain.gain.setTargetAtTime(want && e.on ? lvl * (.62 + Math.min(.6, rpm / 5200)) : 0, t, k); lp.frequency.setTargetAtTime(e.inside ? 210 + 1500 * e.open * e.open + 400 * e.open : 2600, t, k); }
      if (e.fan > 0 && e.on && !fanS) { fanS = ctx.createBufferSource(); fanS.buffer = sounds.noise(); fanS.loop = true; fanS.connect(fanF); fanS.start(); } if (fanS) { fanG.gain.setTargetAtTime(e.on ? e.fan * e.fan * .10 : 0, t, .2); fanF.frequency.setTargetAtTime(360 + e.fan * 620, t, .2); } },
    get running() { return !!src; }, dispose() { kill(); if (fanS) { try { fanS.stop(); } catch (e) {} } },
  };
}
