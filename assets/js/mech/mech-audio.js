// TransformationAudioManager: original procedural sound design (Web Audio, no samples).
export class MechAudio {
  constructor() {
    const AC = window.AudioContext || window.webkitAudioContext; this.ok = !!AC; if (!this.ok) return;
    this.ctx = new AC(); const c = this.ctx;
    this.master = c.createGain(); this.comp = c.createDynamicsCompressor(); this.comp.threshold.value = -14; this.comp.ratio.value = 4;
    this.master.connect(this.comp); this.comp.connect(c.destination);
    this.verb = c.createConvolver(); this.verb.buffer = this.impulse(2.2, 2.6); this.wet = c.createGain(); this.wet.gain.value = .22; this.verb.connect(this.wet); this.wet.connect(this.master);
    let vol = .8, muted = false; try { vol = +(localStorage.getItem('gb_mech_vol') ?? .8); muted = localStorage.getItem('gb_mech_mute') === '1'; } catch (e) {}
    this.vol = vol; this.muted = muted; this.apply();
    this.noiseBuf = this.noise(2);
  }
  apply() { if (!this.ok) return; this.master.gain.setTargetAtTime(this.muted ? 0 : this.vol, this.ctx.currentTime, .02);
    try { localStorage.setItem('gb_mech_vol', this.vol); localStorage.setItem('gb_mech_mute', this.muted ? '1' : '0'); } catch (e) {} }
  setVolume(v) { this.vol = v; this.apply(); } setMuted(m) { this.muted = m; this.apply(); }
  resume() { if (this.ok && this.ctx.state !== 'running') return this.ctx.resume(); }
  now(d = 0) { return this.ctx.currentTime + d; }
  noise(sec) { const b = this.ctx.createBuffer(1, this.ctx.sampleRate * sec, this.ctx.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; return b; }
  impulse(sec, decay) { const r = this.ctx.sampleRate, b = this.ctx.createBuffer(2, r * sec, r); for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, decay); } return b; }
  out(node, wet = .5) { const dry = this.ctx.createGain(); dry.gain.value = 1; node.connect(dry); dry.connect(this.master); if (wet) { const w = this.ctx.createGain(); w.gain.value = wet; node.connect(w); w.connect(this.verb); } }
  env(g, t, a, peak, d, end = .0001) { g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + a); g.gain.exponentialRampToValueAtTime(end, t + a + d); }
  src(t, dur) { const s = this.ctx.createBufferSource(); s.buffer = this.noiseBuf; s.loop = true; s.start(t); s.stop(t + dur + .05); return s; }

  // V8 rev: firing-pulse modulated saw stack through drive and a low-pass
  engine(delay = 0, dur = 1.4, { low = 38, high = 120, gain = .5 } = {}) { if (!this.ok) return; const c = this.ctx, t = this.now(delay);
    const g = c.createGain(), lp = c.createBiquadFilter(), sh = c.createWaveShaper(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(500, t); lp.frequency.linearRampToValueAtTime(1800, t + dur * .45); lp.frequency.linearRampToValueAtTime(700, t + dur);
    const curve = new Float32Array(1024); for (let i = 0; i < 1024; i++) { const x = i / 512 - 1; curve[i] = Math.tanh(x * 3); } sh.curve = curve;
    const am = c.createGain(); am.gain.value = .5; const lfo = c.createOscillator(); lfo.type = 'square'; const lfoG = c.createGain(); lfoG.gain.value = .5; lfo.connect(lfoG); lfoG.connect(am.gain);
    for (const [mult, type, v] of [[1, 'sawtooth', .6], [.5, 'square', .4], [2, 'sawtooth', .2]]) { const o = c.createOscillator(), og = c.createGain(); o.type = type; og.gain.value = v;
      o.frequency.setValueAtTime(low * mult, t); o.frequency.exponentialRampToValueAtTime(high * mult, t + dur * .4); o.frequency.exponentialRampToValueAtTime(low * 1.2 * mult, t + dur);
      o.connect(og); og.connect(am); o.start(t); o.stop(t + dur + .1); }
    lfo.frequency.setValueAtTime(low * 4, t); lfo.frequency.exponentialRampToValueAtTime(high * 4, t + dur * .4); lfo.frequency.exponentialRampToValueAtTime(low * 4.8, t + dur); lfo.start(t); lfo.stop(t + dur + .1);
    am.connect(sh); sh.connect(lp); lp.connect(g); this.env(g, t, .08, gain, dur); this.out(g, .25);
  }
  // servo whine
  servo(delay = 0, dur = .5, f = 420, gain = .08) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), o = c.createOscillator(), g = c.createGain(), bp = c.createBiquadFilter();
    o.type = 'sawtooth'; o.frequency.setValueAtTime(f * .7, t); o.frequency.exponentialRampToValueAtTime(f * 1.4, t + dur * .7); o.frequency.exponentialRampToValueAtTime(f, t + dur);
    bp.type = 'bandpass'; bp.frequency.value = f * 2; bp.Q.value = 3; o.connect(bp); bp.connect(g); this.env(g, t, .04, gain, dur); o.start(t); o.stop(t + dur + .1); this.out(g, .2); }
  // hydraulic push: swept band of noise plus a low hiss
  hydraulic(delay = 0, dur = .7, gain = .22) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), s = this.src(t, dur), bp = c.createBiquadFilter(), g = c.createGain();
    bp.type = 'bandpass'; bp.Q.value = 1.4; bp.frequency.setValueAtTime(300, t); bp.frequency.exponentialRampToValueAtTime(2400, t + dur * .8);
    s.connect(bp); bp.connect(g); this.env(g, t, .05, gain, dur); this.out(g, .3); }
  // metallic clank: resonant noise burst with a thump
  clank(delay = 0, gain = .35, pitch = 1) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), s = this.src(t, .5);
    for (const [f, q, v] of [[620, 18, 1], [1450, 25, .6], [2900, 30, .35], [4100, 40, .2]]) { const bp = c.createBiquadFilter(), g = c.createGain(); bp.type = 'bandpass'; bp.frequency.value = f * pitch; bp.Q.value = q; s.connect(bp); bp.connect(g); this.env(g, t, .002, gain * v, .32); this.out(g, .35); }
    const o = c.createOscillator(), og = c.createGain(); o.frequency.setValueAtTime(140 * pitch, t); o.frequency.exponentialRampToValueAtTime(55, t + .15); o.connect(og); this.env(og, t, .003, gain * .9, .18); o.start(t); o.stop(t + .3); this.out(og, .1); }
  // ratchet lock: quick train of clicks ending in a heavy clamp
  lock(delay = 0, gain = .25) { if (!this.ok) return; for (let i = 0; i < 6; i++) this.clank(delay + i * .028, gain * .35, 2.2 + i * .05); this.clank(delay + .2, gain, .9); }
  // charge-up for the core and eyes
  charge(delay = 0, dur = 1.2, gain = .12) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), o = c.createOscillator(), o2 = c.createOscillator(), g = c.createGain();
    o.type = 'sine'; o2.type = 'triangle'; o.frequency.setValueAtTime(90, t); o.frequency.exponentialRampToValueAtTime(1400, t + dur); o2.frequency.setValueAtTime(181, t); o2.frequency.exponentialRampToValueAtTime(2803, t + dur);
    o.connect(g); o2.connect(g); this.env(g, t, dur * .8, gain, .25); o.start(t); o2.start(t); o.stop(t + dur + .3); o2.stop(t + dur + .3); this.out(g, .4); }
  // cinematic impact: sub drop, body, debris noise
  impact(delay = 0, gain = .9) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), o = c.createOscillator(), g = c.createGain();
    o.type = 'sine'; o.frequency.setValueAtTime(95, t); o.frequency.exponentialRampToValueAtTime(28, t + 1.1); o.connect(g); this.env(g, t, .005, gain, 1.3); o.start(t); o.stop(t + 1.4); this.out(g, .5);
    const s = this.src(t, 1), lp = c.createBiquadFilter(), ng = c.createGain(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(2500, t); lp.frequency.exponentialRampToValueAtTime(200, t + .8); s.connect(lp); lp.connect(ng); this.env(ng, t, .004, gain * .6, .9); this.out(ng, .6);
    this.clank(delay, gain * .5, .6); }
  step(delay = 0, gain = .5) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), o = c.createOscillator(), g = c.createGain(); o.frequency.setValueAtTime(70, t); o.frequency.exponentialRampToValueAtTime(35, t + .3); o.connect(g); this.env(g, t, .004, gain, .4); o.start(t); o.stop(t + .5); this.out(g, .4); this.clank(delay, gain * .3, .7); }
  vent(delay = 0, dur = .9, gain = .1) { if (!this.ok) return; const c = this.ctx, t = this.now(delay), s = this.src(t, dur), hp = c.createBiquadFilter(), g = c.createGain(); hp.type = 'highpass'; hp.frequency.value = 2500; s.connect(hp); hp.connect(g); this.env(g, t, .02, gain, dur); this.out(g, .2); }
  ui() { this.servo(0, .18, 900, .05); this.clank(.05, .12, 2.5); }
}
