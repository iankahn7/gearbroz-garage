// MechEffectsManager: pooled sparks and dust, camera shake, garage light dimming, panel-gap glow.
import * as THREE from 'three';

export function softDot(inner = '#ffffff', outer = 'rgba(255,255,255,0)') {
  const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, inner); g.addColorStop(.35, inner); g.addColorStop(1, outer); x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export class Pool { // fixed-size particle pool drawn as one Points object
  constructor(parent, n, mat) {
    this.n = n; this.pos = new Float32Array(n * 3); this.vel = new Float32Array(n * 3); this.life = new Float32Array(n); this.max = new Float32Array(n); this.size = new Float32Array(n); this.alpha = new Float32Array(n);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); g.setAttribute('size', new THREE.BufferAttribute(this.size, 1)); g.setAttribute('alpha', new THREE.BufferAttribute(this.alpha, 1));
    this.points = new THREE.Points(g, mat); this.points.frustumCulled = false; parent.add(this.points); this.i = 0;
  }
  spawn(p, v, life, size) { const i = this.i = (this.i + 1) % this.n; this.pos.set(p, i * 3); this.vel.set(v, i * 3); this.life[i] = life; this.max[i] = life; this.size[i] = size; }
  step(dt, gravity, drag, grow) {
    for (let i = 0; i < this.n; i++) { if (this.life[i] <= 0) { this.alpha[i] = 0; continue; }
      this.life[i] -= dt; const k = i * 3; this.vel[k + 1] -= gravity * dt; const d = Math.exp(-drag * dt); this.vel[k] *= d; this.vel[k + 1] *= d; this.vel[k + 2] *= d;
      this.pos[k] += this.vel[k] * dt; this.pos[k + 1] += this.vel[k + 1] * dt; this.pos[k + 2] += this.vel[k + 2] * dt;
      if (this.pos[k + 1] < .01) { this.pos[k + 1] = .01; this.vel[k + 1] *= -.3; }
      this.size[i] += grow * dt; this.alpha[i] = Math.max(0, this.life[i] / this.max[i]); }
    const a = this.points.geometry.attributes; a.position.needsUpdate = a.size.needsUpdate = a.alpha.needsUpdate = true;
  }
}
export const pointMat = (tex, color, additive) => new THREE.ShaderMaterial({
  uniforms: { map: { value: tex }, color: { value: new THREE.Color(color) }, scale: { value: 600 } },
  vertexShader: 'attribute float size; attribute float alpha; varying float vA; uniform float scale; void main(){ vA = alpha; vec4 mv = modelViewMatrix * vec4(position,1.); gl_PointSize = size * scale / -mv.z; gl_Position = projectionMatrix * mv; }',
  fragmentShader: 'uniform sampler2D map; uniform vec3 color; varying float vA; void main(){ vec4 t = texture2D(map, gl_PointCoord); gl_FragColor = vec4(color * t.rgb, t.a * vA); if (gl_FragColor.a < .01) discard; }',
  transparent: true, depthWrite: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending
});

export class MechFX {
  constructor(G) {
    this.G = G; this.group = new THREE.Group(); this.group.name = 'mech-fx'; G.scene.add(this.group);
    this.sparks = new Pool(this.group, 420, pointMat(softDot('#ffffff'), new THREE.Color(3, 2.1, 1.1), true));
    this.dust = new Pool(this.group, 160, pointMat(softDot('rgba(140,140,150,.55)', 'rgba(140,140,150,0)'), 0x9aa0aa, false));
    this.shakeAmp = 0; this.shakeT = 0;
    this.leak = [new THREE.PointLight(0x5fb0ff, 0, 5, 2), new THREE.PointLight(0x5fb0ff, 0, 5, 2)]; this.leak.forEach(l => this.group.add(l));
    this.leds = []; G.scene.traverse(o => { if (o.isMesh && o.material?.isMeshBasicMaterial && !o.material.map && o.material.color.r > .8) this.leds.push({ m: o.material, c: o.material.color.clone() }); });
    this.baseExposure = G.renderer.toneMappingExposure; this.baseBloom = G.bloom ? G.bloom.strength : 0; this.baseThreshold = G.bloom ? G.bloom.threshold : 1;
  }
  burst(p, n = 26, speed = 3.2) { for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, u = Math.random() * .9 + .1;
    this.sparks.spawn([p.x, p.y, p.z], [Math.cos(a) * speed * u, Math.random() * speed * .9 + .4, Math.sin(a) * speed * u], .35 + Math.random() * .45, .025 + Math.random() * .03); } }
  dustRing(p, n = 60, r = 1.6) { for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + Math.random() * .2, s = r * (.6 + Math.random() * .7);
    this.dust.spawn([p.x + Math.cos(a) * .3, .05 + Math.random() * .1, p.z + Math.sin(a) * .3], [Math.cos(a) * s, .25 + Math.random() * .35, Math.sin(a) * s], 1.4 + Math.random() * .9, .35 + Math.random() * .35); } }
  shake(a) { this.shakeAmp = Math.max(this.shakeAmp, a); }
  // light level: 1 = normal garage, 0 = full transformation mood
  mood(k) { const G = this.G; G.renderer.toneMappingExposure = this.baseExposure * (.62 + .38 * k);
    for (const l of this.leds) l.m.color.copy(l.c).multiplyScalar(.28 + .72 * k);
    // panels at mech angles catch the studio's hottest highlights; only true emitters should bloom
    if (G.bloom) { G.bloom.strength = this.baseBloom + (1 - k) * .25; G.bloom.threshold = k >= 1 ? this.baseThreshold : this.baseThreshold + 2.2; } }
  gapGlow(v, a, b) { this.leak[0].intensity = v * 6; this.leak[1].intensity = v * 6; if (a) this.leak[0].position.copy(a); if (b) this.leak[1].position.copy(b); }
  step(dt) { this.sparks.step(dt, 9.8, 1.2, 0); this.dust.step(dt, -.05, 1.6, .55); this.shakeAmp *= Math.exp(-dt * 6); this.shakeT += dt; }
  applyShake(camera) { if (this.shakeAmp < 1e-4) return; const t = this.shakeT * 40, a = this.shakeAmp;
    camera.position.x += (Math.sin(t * 1.3) + Math.sin(t * 2.7) * .5) * a * .04; camera.position.y += (Math.sin(t * 1.7 + 1) + Math.sin(t * 3.1) * .5) * a * .05; camera.position.z += Math.sin(t * 2.1 + 2) * a * .03; }
}
