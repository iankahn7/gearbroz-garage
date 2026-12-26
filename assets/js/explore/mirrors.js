// Real reflections for a seated driver: the garage is drawn once from each mirror, facing back, and the glass looks it up along
// the true reflected ray. Tilting a mirror or moving your head changes what it shows without another drawing.
import * as THREE from 'three';
export class Mirrors {
  constructor(G) { this.G = G; this.list = []; this.on = false; this.t = 0; this.i = 0; }
  add(meshes, node, at, { size = 384, fov = 100, tint = .82, yaw = 0 } = {}) {
    const cam = new THREE.PerspectiveCamera(fov, 1.6, .05, 40); cam.layers.enable(0); cam.layers.enable(1);
    const rt = new THREE.WebGLRenderTarget(size, Math.round(size / 1.6), { type: THREE.HalfFloatType, samples: 0, generateMipmaps: false }), mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { map: { value: rt.texture }, vp: { value: new THREE.Matrix4() }, k: { value: tint }, day: { value: 1 } },
      vertexShader: 'varying vec3 p,n;void main(){vec4 w=modelMatrix*vec4(position,1.);p=w.xyz;n=mat3(modelMatrix)*normal;gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader: 'varying vec3 p,n;uniform sampler2D map;uniform mat4 vp;uniform float k,day;void main(){vec3 v=normalize(p-cameraPosition),N=normalize(n);if(dot(N,v)>0.)N=-N;vec3 r=reflect(v,N);vec4 c=vp*vec4(r,0.);vec2 u=c.xy/max(c.w,1e-3)*.5+.5;vec3 q=c.w>0.?texture2D(map,clamp(u,.004,.996)).rgb:vec3(.004);float e=c.w>0.?1.:0.;gl_FragColor=vec4(q*k*day*vec3(.95,.985,1.)+vec3(.0015),1.);}' });
    const m = { meshes, node, at: at.clone(), cam, rt, mat, yaw, keep: meshes.map(o => o.material), fresh: false }; this.list.push(m); return m; }
  set(on) { if (on === this.on) return; this.on = on; for (const m of this.list) m.meshes.forEach((o, i) => { o.material = on ? m.mat : m.keep[i]; }); if (on) { for (const m of this.list) m.fresh = false; } }
  draw(m) { const R = this.G.renderer, S = this.G.scene, t = R.getRenderTarget(), hid = [], refl = this.G.refl, rv = refl?.visible; m.node.updateWorldMatrix(true, false); m.cam.position.copy(m.at).applyMatrix4(m.node.matrixWorld); m.cam.up.set(0, 1, 0); m.cam.lookAt(m.cam.position.x - 1, m.cam.position.y - .04, m.cam.position.z + m.yaw); m.cam.updateMatrixWorld(); if (refl) refl.visible = false; for (const q of this.list) for (const o of q.meshes) { hid.push([o, o.visible]); o.visible = false; }
    R.setRenderTarget(m.rt); R.clear(); R.render(S, m.cam); R.setRenderTarget(t); for (const [o, v] of hid) o.visible = v; if (refl) refl.visible = rv; m.mat.uniforms.vp.value.multiplyMatrices(m.cam.projectionMatrix, new THREE.Matrix4().extractRotation(m.cam.matrixWorldInverse)); m.fresh = true; }
  // one mirror at a time, only while seated, and only when something behind may have changed
  step(now, dirty) { if (!this.on || !this.list.length) return; if (dirty) for (const m of this.list) m.fresh = false; if (now - this.t < 90) return; const m = this.list.find(q => !q.fresh); if (!m) return; this.t = now; this.draw(m); }
  dispose() { this.set(false); for (const m of this.list) { m.rt.dispose(); m.mat.dispose(); } this.list = []; }
}
