// Everything the visit can need is prepared while the welcome panel is up: shaders built, shapes and pictures sent to the graphics memory. A headset shows any of that as a
// frozen frame if it happens later, the first time a hood opens or somebody sits down.
import * as THREE from 'three';
export async function warmUp(X, meshes, { step = () => {}, gone = () => false, max = 25000 } = {}) {
  const R = X.G.renderer, S = X.scene, t0 = performance.now(), list = [...new Set(meshes)].filter(o => o?.geometry && o.material), tex = new Set(), rest = () => new Promise(r => setTimeout(r, 0));
  // shaders first, for the headset's own picture: colours are finished differently there, so the page's versions do not count. The browser builds them in the background where it can
  const eye = X.eye, bag = { traverse(f) { for (const o of list) f(o); }, traverseVisible() {} }; let ready = null; const was = R.getRenderTarget();
  try { if (eye) R.setRenderTarget(eye); ready = R.compileAsync(bag, X.cam, S); } catch (e) { X.note?.('warm', e); } finally { R.setRenderTarget(was); }
  for (const o of list) for (const m of [].concat(o.material)) { for (const k in m) if (m[k]?.isTexture && m[k].image) tex.add(m[k]); for (const u of Object.values(m.uniforms || {})) if (u?.value?.isTexture && u.value.image && !u.value.isRenderTargetTexture) tex.add(u.value); }
  // then the data, a few pieces per frame, drawn once into a picture nobody sees
  const rt = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false }), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 2), mat = new THREE.MeshBasicMaterial(), geos = [...new Set(list.map(o => o.geometry))], pics = [...tex]; sc.matrixWorldAutoUpdate = false; let done = 0; const total = geos.length + pics.length;
  const draw = () => { const a = R.getRenderTarget(), x = R.xr.enabled; R.xr.enabled = false; R.setRenderTarget(rt); try { R.render(sc, cam); } finally { R.setRenderTarget(a); R.xr.enabled = x; } };
  while (geos.length && !gone()) { const t = performance.now(); sc.clear(); let n = 0; while (geos.length && n < 10) { const g = geos.shift(), m = new THREE.Mesh(g, mat), dr = g.drawRange, k = [dr.start, dr.count]; m.frustumCulled = false; m.matrixAutoUpdate = false; m.userData.k = k; g.setDrawRange(0, 3); sc.add(m); n++; done++; } try { draw(); } finally { for (const m of sc.children) m.geometry.setDrawRange(...m.userData.k); } step(done / total * .7); if (performance.now() - t > 4) await rest(); }
  while (pics.length && !gone()) { try { R.initTexture(pics.shift()); } catch (e) {} done++; step(done / total * .7); await rest(); }
  sc.clear(); rt.dispose(); mat.dispose(); let ok = false; if (ready) { ready.then(() => { ok = true; }).catch(e => { ok = null; X.note?.('warm', e); }); while (ok === false && !gone() && performance.now() - t0 < max) { step(.7 + .3 * Math.min(1, (performance.now() - t0) / 8000)); await new Promise(r => setTimeout(r, 60)); } }
  return { ms: Math.round(performance.now() - t0), shapes: list.length, pictures: tex.size, shaders: ok === true }; }
