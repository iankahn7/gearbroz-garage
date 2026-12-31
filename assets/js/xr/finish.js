// How the cars catch the light inside a headset. The page's cars reflect a photo studio that is infinitely far away, which is fine on a screen. Standing next to a car
// it is not: a reflection has to slide over the bodywork as you walk, and it has to be of the room you are in. So the room is photographed once into a small
// reflection probe, and the shaders look that probe up from where each point of the car really is. Everything here is put back when the session ends.
import * as THREE from 'three';

const BOX = { min: [-20, 0, -18], max: [20, 5.45, 18], at: [0, 1.15, 0] };   // the top is the height of the lamps, so those line up exactly
const v3 = a => `vec3(${a.map(n => n.toFixed(3)).join(', ')})`;

/* ================= the probe ================= */
// lamps are photographed at their real strength (a screen would clip them), then blurred into the set of roughness steps the shaders read
export function createProbe(X, room, { size = 256, gain = 6.5, fill = 2.5 } = {}) { const R = X.G.renderer, S = X.G.scene, hid = [], keep = { env: S.environment, k: S.environmentIntensity, rot: S.environmentRotation.y, bg: S.background, tm: R.toneMapping, xr: R.xr.enabled, t: R.getRenderTarget(), auto: R.xr.enabled };
  const rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: false, minFilter: THREE.LinearFilter }), cam = new THREE.CubeCamera(.1, 80, rt), pm = new THREE.PMREMGenerator(R); let out = null; cam.position.set(...BOX.at);
  const show = new Set([room.shell, room.led, room.floor]), led = room.led.material.color.clone(), base = room.uK.value;
  for (const o of S.children) if (o.visible && !show.has(o) && o !== X.G.xr.room() && !o.isLight) { hid.push(o); o.visible = false; }
  try { R.xr.enabled = false; R.toneMapping = THREE.NoToneMapping; S.background = new THREE.Color(0); room.led.material.color.multiplyScalar(gain); room.uK.value = base * fill; room.U.uFog.value.setScalar(0); cam.updateMatrixWorld(); cam.update(R, S); out = pm.fromCubemap(rt.texture); }
  finally { for (const o of hid) o.visible = true; room.led.material.color.copy(led); room.uK.value = base; room.U.uFog.value.setHex(0x040507); R.toneMapping = keep.tm; S.background = keep.bg; R.xr.enabled = keep.xr; R.setRenderTarget(keep.t); rt.dispose(); pm.dispose(); }
  return { texture: out.texture, on(k) { S.environment = out.texture; S.environmentRotation.y = 0; S.environmentIntensity = k; }, dispose() { S.environment = keep.env; S.environmentRotation.y = keep.rot; S.environmentIntensity = keep.k; out.dispose(); } }; }

/* ================= pictures nobody would miss =================
   Some bump maps in the car files are one flat colour: they change nothing and cost a picture read on every painted pixel. And a few pictures are far larger than they can ever
   be seen. Both are swapped for the visit only. Returns the undo. */
const seen = new WeakMap();
const small = (img, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: w < 100 }); g.imageSmoothingQuality = 'high'; g.drawImage(img, 0, 0, w, h); return [c, g]; };
const flat = t => { if (!t?.image?.width) return false; if (seen.has(t)) return seen.get(t); let r = false; try { const [, g] = small(t.image, 64, 64), d = g.getImageData(0, 0, 64, 64).data; r = true; for (let i = 4; i < d.length; i++) if (Math.abs(d[i] - d[i & 3]) > 2) { r = false; break; } } catch (e) {} seen.set(t, r); return r; };
export function trim(t, max) { const w = t?.image?.width, h = t?.image?.height; if (!w || Math.max(w, h) <= max || t.isDataTexture || t.isRenderTargetTexture) return null; const k = max / Math.max(w, h); try { const n = new THREE.CanvasTexture(small(t.image, Math.round(w * k), Math.round(h * k))[0]); for (const p of ['wrapS', 'wrapT', 'magFilter', 'minFilter', 'anisotropy', 'colorSpace', 'flipY', 'channel', 'rotation', 'premultiplyAlpha', 'generateMipmaps']) n[p] = t[p]; n.repeat.copy(t.repeat); n.offset.copy(t.offset); n.center.copy(t.center); n.needsUpdate = true; return n; } catch (e) { return null; } }
export function lighten(mats) { const undo = []; let maps = 0, mb = 0; for (const m of new Set(mats)) { for (const k of ['normalMap', 'clearcoatNormalMap', 'bumpMap']) if (m[k] && flat(m[k])) { const t = m[k]; undo.push(() => { m[k] = t; m.needsUpdate = true; }); m[k] = null; m.needsUpdate = true; maps++; mb += t.image.width * t.image.height * 5.33 / 1e6; } if (/sill/.test(m.name)) for (const k of ['map', 'emissiveMap', 'alphaMap']) { const t = m[k], n = t && trim(t, 1024); if (n) { m[k] = n; undo.push(() => { m[k] = t; n.dispose(); }); mb += (t.image.width * t.image.height - n.image.width * n.image.height) * 5.33 / 1e6; } } } return { maps, mb, undo() { for (const f of undo) f(); } }; }

/* ================= the finish ================= */
// 1. reflections come from the point's own place in the room (a box correction, about ten instructions, no extra texture reads)
// 2. metallic paint: flakes a little over a millimetre across, each tilted its own way, that only exist while they are larger than a pixel. Further off they melt into the
//    paint's ordinary sheen, so they can never crawl or sparkle
// 3. the underside of a panel sees the floor and its own shadow, not the ceiling
const PARS = `
vec3 gbAt(){ return cameraPosition + (vec4(-vViewPosition, 0.) * viewMatrix).xyz; }
vec3 gbBox(vec3 d){ vec3 p = gbAt(), i = 1. / (d + vec3(1e-6)), a = (${v3(BOX.min)} - p) * i, b = (${v3(BOX.max)} - p) * i, m = max(a, b); float t = max(.0, min(min(m.x, m.y), m.z)); return normalize(p + d * t - ${v3(BOX.at)}); }
`;
const FLAKE = `
vec3 gbFl(vec3 c){ vec3 p = fract(c * vec3(.1031, .1130, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
`;
export const FLAKES = { value: 1 };   // the quality manager may switch the flakes off without rebuilding a shader
export function dress(mats, { flake = {} } = {}) { const done = [];
  for (const m of new Set(mats)) { if (!m.isMeshStandardMaterial) continue; const orig = m.onBeforeCompile, key = m.customProgramCacheKey, own = Object.prototype.hasOwnProperty.call(m, 'onBeforeCompile'), ownK = Object.prototype.hasOwnProperty.call(m, 'customProgramCacheKey'), k0 = key.call(m), fl = flake[m.uuid] || 0;
    const f = function (s, r) { orig.call(m, s, r); let q = s.fragmentShader; if (!q.includes('#include <envmap_physical_pars_fragment>')) return;
      const chunk = THREE.ShaderChunk.envmap_physical_pars_fragment.replace('textureCubeUV( envMap, envMapRotation * reflectVec, roughness )', 'textureCubeUV( envMap, envMapRotation * gbBox( reflectVec ), roughness )');
      q = q.replace('#include <envmap_physical_pars_fragment>', (fl ? 'uniform float uFl;' + FLAKE : '') + PARS + chunk);
      if (fl) s.uniforms.uFl = FLAKES; if (fl) q = q.replace('#include <lights_fragment_begin>', `{ vec3 fp = gbAt() * ${(1 / .0013).toFixed(1)}; float fw = max(length(fwidth(fp)), 1e-4), fk = smoothstep(1.35, .45, fw); if (fk * uFl > 0.) { vec3 fr = gbFl(floor(fp)); vec3 fd = normalize(normal + (fr - .5) * .85); float fs = step(.62, fr.x); vec3 rv = inverseTransformDirection(reflect(-normalize(vViewPosition), fd), viewMatrix); rv = gbBox(rv); float hot = smoothstep(.35, .95, rv.y) * fs; totalEmissiveRadiance += diffuseColor.rgb * hot * fk * ${fl.toFixed(2)} * envMapIntensity; } }\n#include <lights_fragment_begin>`);
      s.fragmentShader = q; };
    f.toString = () => String(orig); m.onBeforeCompile = f; m.customProgramCacheKey = () => k0 + '|gbroom' + (fl ? 'f' + fl : ''); m.needsUpdate = true; done.push([m, orig, key, own, ownK]); }
  return () => { for (const [m, a, b, own, ownK] of done) { if (own) m.onBeforeCompile = a; else delete m.onBeforeCompile; if (ownK) m.customProgramCacheKey = b; else delete m.customProgramCacheKey; m.needsUpdate = true; } }; }
