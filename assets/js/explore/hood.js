// Opening hoods and engine bays, shared by every car in the garage.
// A car supplies one config object (see mus-bay.js): files, hinge, angle, timing, camera points and component cards.
// The bay is fetched when it is first wanted, joins the scene only while the hood is off its latch, and leaves it again when the hood is shut.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), D2R = Math.PI / 180, io = t => t * t * (3 - 2 * t), soft = t => t * t * t * (t * (6 * t - 15) + 10), out = t => 1 - (1 - t) * (1 - t);
const LAYER = 1;   // seen by the visitor's camera, skipped by the floor mirror
const S = { pop: .075, up: .70, rod0: .66, rod1: .885 };   // where along the movement each stage begins and ends

/* ================= one material for every plain finish =================
   Each vertex carries a palette number and the light that reaches it with the hood open (solved offline, colour bounce included),
   so an engine bay with hundreds of parts draws in a single call. */
export function bayMaterials(G, meta, tex, paint) {
  const n = meta.palette.length, PA = [], PB = []; for (const p of meta.palette) { PA.push(new THREE.Vector4(p[0], p[1], p[2], p[3])); PB.push(new THREE.Vector4(p[4], p[5], p[6], p[7] || 1)); }
  const U = { uPA: { value: PA }, uPB: { value: PB }, uGrain: { value: tex.grain }, uOpen: { value: 0 }, uSky: { value: 1 }, uHi: { value: -1 }, uHk: { value: 0 }, uHinge: { value: new THREE.Vector4() }, uSpan: { value: new THREE.Vector4() }, uAt: { value: new THREE.Vector3() }, uLamp: { value: 0 }, uShk: { value: new THREE.Vector2() }, uShL: { value: new THREE.Vector3() }, uShH: { value: new THREE.Vector3(1, 1, 1) }, uShP: { value: new THREE.Vector3() } };
  const VS = `#include <common>\nuniform vec2 uShk; uniform vec3 uShL, uShH, uShP, uAt; attribute vec4 bl; varying vec3 vE; varying vec3 vWp; varying float vPid;`;
  const light = (pal, paintK) => `
    // light solved for the open hood; while it is still low, little of the ceiling reaches in here
    vec3 bE = vE * vE * 2. * mix(.10, 1., uOpen); float occ = dot(bE, vec3(.3, .5, .2)); bE = bE / (1. + .30 * occ) + .014;${pal ? ' bE *= vPB.w;' : ''}
    reflectedLight.indirectDiffuse = material.diffuseColor * bE * uSky * vec3(1., 1., 1.02) * ${pal ? '2.6' : '1.30'};
    vec3 bN = inverseTransformDirection(geometryNormal, viewMatrix), bR = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); float bNV = saturate(dot(geometryNormal, geometryViewDir)), bRo = material.roughness;
    float bAo = clamp(occ * 1.25, 0., 1.), so = saturate(pow(bNV + bAo, exp2(-16. * bRo - 1.)) - 1. + bAo);
    // polished parts mirror the dark liner of the raised hood, the light frame on the ceiling and a dark floor, not an open studio
    vec3 bp = vWp - uAt; float bs = .03 + bRo * (.55 + .75 * bRo); vec3 hn = vec3(uHinge.z, -uHinge.w, 0.); float hd = dot(hn, bR), ht = -dot(bp - vec3(uHinge.xy, 0.), hn) / (hd > 0. ? max(hd, 1e-3) : min(hd, -1e-3)); vec3 hp = bp + bR * ht - vec3(uHinge.xy, 0.); float hu = dot(hp.xy, vec2(uHinge.w, uHinge.z)), hs = bs * max(ht, .1);
    float hood = step(1e-3, ht) * smoothstep(-hs, hs, hu + .02) * (1. - smoothstep(uSpan.x - hs, uSpan.x + hs, hu)) * (1. - smoothstep(uSpan.y - hs, uSpan.y + hs, abs(hp.z)));
    float fl = smoothstep(-.12 - bs, .14 + bs, bR.y); vec3 spec = reflectedLight.indirectSpecular * so * mix(.10, 1., fl) * (1. - .90 * hood) * .80;
    float ct = (5.4 - vWp.y) / max(bR.y, .02); vec2 cq = vWp.xz + bR.xz * ct; float cw = .10 + bs * 5., cb = cq.y - clamp(floor(cq.y / 1.25 + .5), -3., 3.) * 1.25, ce = .3 + bs * min(ct, 12.);
    float up = smoothstep(.02, .25, bR.y), pane = smoothstep(6.3 + ce, 6.3 - ce, abs(cq.x)) * smoothstep(4. + ce, 4. - ce, abs(cq.y)) * up, bars = mix(exp(-cb * cb / (cw * cw)), 1.4 * cw, smoothstep(.35, .75, cw)) * (.16 / (.06 + cw)) * smoothstep(6.6, 5.4, abs(cq.x)) * up;
    vec3 bF = EnvironmentBRDF(geometryNormal, geometryViewDir, material.specularColor, material.specularF90, bRo); spec += bF * uSky * (bars * 3.0 * so * (1. - hood) + bE * mix(.35, 1., fl) * (1.0 + mix(3.9, 2.6, smoothstep(.25, .6, bRo)) * pane * (1. - .85 * hood)));
    reflectedLight.indirectSpecular = spec;
    #ifdef USE_CLEARCOAT
      vec3 cR = inverseTransformDirection(reflect(-geometryViewDir, geometryClearcoatNormal), viewMatrix); clearcoatSpecularIndirect *= so * mix(.08, 1., smoothstep(-.15, .15, cR.y)) * (1. - .92 * hood) * .85; clearcoatSpecularIndirect += vec3((.045 * bars + .022 * pane) * so * (1. - .9 * hood) * uSky);
    #endif
    if (uHk > 0. && abs(vPid - uHi) < .5) { float f = 1. - bNV; totalEmissiveRadiance += vec3(.07, .25, .50) * uHk * (.022 + .34 * f * f); }`;
  const FS = 'varying vec3 vE; varying vec3 vWp; varying float vPid; uniform float uOpen, uSky, uHi, uHk, uLamp; uniform vec4 uHinge, uSpan; uniform vec3 uAt;';
  function wire(m, key, { pal = false, extra = '', post = '' } = {}) {
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', VS + (pal ? `\nattribute vec4 _pp; uniform vec4 uPA[${n}]; uniform vec4 uPB[${n}]; varying vec4 vPA; varying vec4 vPB; varying vec3 vOp; varying vec3 vOn;` : '\nattribute vec4 _pp;')).replace('#include <begin_vertex>', `#include <begin_vertex>\nvE = bl.rgb; vPid = _pp.y; ${key === 'paint' ? '' : `if (uShk.x != 0. || uShk.y != 0.) { /* a running engine rocks on its mounts: roll and lift, fading out over the hoses around it */ vec3 q = (modelMatrix * vec4(position, 1.)).xyz - uAt, w3 = smoothstep(uShL - .05, uShL + .05, q) * (1. - smoothstep(uShH - .05, uShH + .05, q)); transformed += w3.x * w3.y * w3.z * vec3(0., uShk.y - uShk.x * (q.z - uShP.z), uShk.x * (q.y - uShP.y)) / length(modelMatrix[0].xyz); } `}${pal ? 'int pi = int(_pp.x + .5); vPA = uPA[pi]; vPB = uPB[pi]; vOp = position * length(modelMatrix[0].xyz); vOn = normal;' : ''}`).replace('#include <project_vertex>', '#include <project_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz;');
      let f = s.fragmentShader.replace('#include <common>', `#include <common>\n${FS}${pal ? ' varying vec4 vPA; varying vec4 vPB; varying vec3 vOp; varying vec3 vOn; uniform sampler2D uGrain; uniform mat3 normalMatrix;' : ''}`);
      if (pal) f = f.replace('#include <color_fragment>', `diffuseColor.rgb = vPA.rgb; vec3 gn = abs(vOn); vec2 gu = gn.y > gn.x && gn.y > gn.z ? vOp.xz : gn.x > gn.z ? vOp.zy : vOp.xy; vec3 gt = vec3(0., 0., 1.); if (vPB.y > .02) gt = texture2D(uGrain, gu * vPB.z).xyz * 2. - 1.;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vPA.w + (abs(gt.x) + abs(gt.y)) * .10 * vPB.y, .04, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vPB.x;')
        .replace('#include <normal_fragment_maps>', `{ vec2 g2 = gt.xy * vPB.y * .55; vec3 on = normalize(vOn); on += gn.y > gn.x && gn.y > gn.z ? vec3(g2.x, 0., g2.y) : gn.x > gn.z ? vec3(0., g2.y, g2.x) : vec3(g2.x, g2.y, 0.); normal = normalize(normalMatrix * on) * faceDirection; }`);
      f = f.replace('#include <aomap_fragment>', light(pal) + extra); if (post) f = f.replace('#include <opaque_fragment>', post + '\n#include <opaque_fragment>'); s.fragmentShader = f; };
    m.customProgramCacheKey = () => 'gbbay' + key + n; m.name = 'bay_' + key; return m; }
  const M = {
    bay: wire(new THREE.MeshStandardMaterial({ side: THREE.FrontSide }), 'bay', { pal: true }),
    paint: wire(new THREE.MeshPhysicalMaterial({ color: paint.color, metalness: paint.metal, roughness: paint.rough, clearcoat: .8, clearcoatRoughness: .10, side: THREE.FrontSide }), 'paint'),
    decal: wire(new THREE.MeshStandardMaterial({ map: tex.labels, transparent: true, depthWrite: false, roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 'decal'),
    // milky blow-moulded plastic: light soaks through it, so its shadows never go black
    bottle: wire(new THREE.MeshPhysicalMaterial({ color: new THREE.Color().setRGB(...(paint.bottle || [.70, .68, .56])), roughness: .36, clearcoat: .25, clearcoatRoughness: .3, transparent: true, opacity: .9 }), 'bottle', { extra: 'reflectedLight.indirectDiffuse += material.diffuseColor * vec3(1., .96, .86) * uSky * mix(.10, .20, uOpen) * (.55 + .45 * saturate(bN.y * .5 + .5));', post: 'diffuseColor.a = mix(.80, .99, pow(1. - saturate(dot(normal, normalize(vViewPosition))), 1.5));' }),
    window: wire(new THREE.MeshPhysicalMaterial({ color: 0x0a0c0e, roughness: .05, transparent: true, opacity: .20, depthWrite: false, clearcoat: 1, clearcoatRoughness: .03, side: THREE.DoubleSide }), 'window', { extra: 'reflectedLight.indirectSpecular += vec3(.05 * bars * (1. - hood) * uSky);' }) };
  return { M, U };
}

export function createHood(G, body, def, { snd, ui: host } = {}) {
  const node = body.getObjectByName(def.node || 'hood'), listeners = new Set(), H = def.hinge, hidden = [];
  if (!node) return null; if (def.hide) body.traverse(o => { if (o.isMesh && def.hide.test(o.name)) hidden.push(o); });
  let s = 0, v = 0, dir = 0, ang = 0, wob = 0, wobV = 0, bay = null, loading = null, on = false, meta = null, mats = null, sky0 = null, dead = false, lastKey = '', hiT = 0, hiWant = null; const rodQ = { a: new THREE.Vector3(), b: new THREE.Vector3(), o: new THREE.Vector3(...(def.rodBow || [.35, 0, 0])), t: new THREE.Vector3() };
  const say = (e, d) => { for (const f of listeners) f(e, d); };

  /* ---- the path: latch, lift past the final height, prop rod swings in, hood settles on the rod. Run backwards it shuts. ---- */
  const theta = k => k <= S.pop ? def.pop * out(k / S.pop) : k <= S.up ? def.pop + (def.open + def.over - def.pop) * soft((k - S.pop) / (S.up - S.pop)) : k <= S.rod1 ? def.open + def.over : def.open + def.over * (1 - io((k - S.rod1) / (1 - S.rod1)));
  const phi = k => io(clamp((k - S.rod0) / (S.rod1 - S.rod0), 0, 1));
  function pose() { ang = Math.max(0, theta(s) + (s > 0 && s < 1 || Math.abs(wob) > .002 ? wob : 0)); node.rotation.z = ang * D2R; if (bay) { const r = bay.rod, k = phi(s), d = rodQ.t.copy(rodQ.a).multiplyScalar(Math.sin((1 - k) * rodQ.w) / Math.sin(rodQ.w)).addScaledVector(rodQ.b, Math.sin(k * rodQ.w) / Math.sin(rodQ.w)).addScaledVector(rodQ.o, Math.sin(Math.PI * k)).normalize(); if (r) r.quaternion.setFromUnitVectors(rodQ.a, d); const U = mats.U; U.uOpen.value = io(clamp(ang / def.open, 0, 1)); U.uHinge.value.set(H[0], H[1], Math.sin(ang * D2R), Math.cos(ang * D2R)); } }
  function show(x) { if (on === x || (x && !bay)) return; on = x; if (x) { body.add(bay.group); node.add(bay.hood); } else { bay.group.removeFromParent(); bay.hood.removeFromParent(); } for (const o of hidden) o.visible = !x; G.shadows?.(); }

  /* ---- files ---- */
  function load() { if (bay || loading) return loading || Promise.resolve(bay); loading = (async () => {
    const TL = new THREE.TextureLoader(), aniso = Math.min(8, G.renderer.capabilities.getMaxAnisotropy()), t = (u, srgb) => new Promise(r => TL.load(u, x => { x.flipY = false; x.anisotropy = aniso; if (srgb) x.colorSpace = THREE.SRGBColorSpace; r(x); }, undefined, () => r(null)));
    const [gltf, m, labels, grain] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(def.files.model), fetch(def.files.meta).then(r => r.json()), t(def.files.labels, true), t('/assets/cabin/plastic_n.webp?v=2')]);
    if (dead) return null; meta = m; grain.wrapS = grain.wrapT = THREE.RepeatWrapping; mats = bayMaterials(G, meta, { labels, grain }, def.paint); const group = new THREE.Group(), N = {}, meshes = []; group.name = def.car + '-bay';
    for (const c of [...gltf.scene.children]) { const k = c.name.replace(/^b_/, ''); N[k] = c; c.traverse(o => { if (!o.isMesh) return; const g = o.geometry; g.setAttribute('bl', g.attributes.color); g.deleteAttribute('color'); const f = (o.material.name || '').replace(/^bay_/, ''); o.material.dispose(); o.material = mats.M[f] || mats.M.bay; o.layers.set(LAYER); o.userData.bay = o.userData.car = true; o.renderOrder = f === 'window' ? 4 : f === 'bottle' ? 3 : f === 'decal' ? 2 : 0; o.frustumCulled = true; meshes.push(o); }); }
    group.add(N.bay); if (N.rod) group.add(N.rod); const about = (c, p) => { const g = new THREE.Group(); g.position.fromArray(p); c.position.sub(g.position); g.add(c); return g; }; /* packing leaves its own offset on every node, so each moving part gets a clean pivot */ if (N.rod) { group.remove(N.rod); N.rod = about(N.rod, m.rod.p); group.add(N.rod); } const hood = about(N.hood, m.hinge); await pause(); if (dead) return null; hood.position.set(0, 0, 0); mats.U.uSpan.value.set(def.span[0], def.span[1], 0, 0);
    if (meta.rod) { rodQ.a.fromArray(meta.rod.stow).normalize(); rodQ.b.fromArray(meta.rod.up).normalize(); rodQ.w = Math.acos(clamp(rodQ.a.dot(rodQ.b), -1, 1)); }
    bay = { group, hood, rod: N.rod, meshes, tex: [labels, grain], parts: split(meshes) }; if (s > 0) show(true); pose(); await warm(); say('loaded'); return bay; })().catch(e => { console.warn('[hood]', e); loading = null; say('failed'); return null; }).finally(() => { loading = null; }); return loading; }
  // compile the shaders and send the geometry over before the hood is asked to move. The parts wait in a holder of their own meanwhile: drawing them
  // before their shaders are ready would stop the page, and compiling outside a render target would build the wrong version of them.
  const pause = () => new Promise(r => setTimeout(r, 16));
  async function warm() { const R = G.renderer, hold = new THREE.Group(), cam = G.camera.clone(), rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }), into = f => { const t = R.getRenderTarget(); R.setRenderTarget(rt); const r = f(); R.setRenderTarget(t); return r; }; cam.layers.enable(LAYER); if (!on) hold.add(bay.group, bay.hood);
    try { await into(() => R.compileAsync?.(on ? G.scene : hold, cam, G.scene)); for (const t of bay.tex) if (t) { R.initTexture(t); await pause(); }
      const sc = new THREE.Scene(), flat = new THREE.MeshBasicMaterial({ colorWrite: false }), view = new THREE.OrthographicCamera(); for (const m of bay.meshes) { const c = new THREE.Mesh(m.geometry, flat); c.frustumCulled = false; sc.add(c); into(() => R.render(sc, view)); sc.remove(c); await pause(); } flat.dispose(); } catch (e) {}
    if (!on) { bay.group.removeFromParent(); bay.hood.removeFromParent(); } rt.dispose(); }
  // one index list per component, sharing the vertices, for picking
  function split(meshes) { const P = {}; for (const o of meshes) { const a = o.geometry.attributes._pp, ix = o.geometry.index; if (!a) continue; const by = {}; for (let i = 0; i < ix.count; i += 3) { const p = a.getY(ix.getX(i)); if (p) (by[p] ??= []).push(ix.getX(i), ix.getX(i + 1), ix.getX(i + 2)); } for (const p in by) { const g = new THREE.BufferGeometry(); g.setAttribute('position', o.geometry.attributes.position); g.setIndex(by[p]); (P[meta.parts[p]] ??= []).push([g, o]); } } return P; }

  /* ---- movement ---- */
  const kick = x => { wobV += x; }; function go(d) { if (d > 0 && !bay) { say('wait'); load().then(b => { if (b && want > 0) go(1); }); want = 1; return; } want = d; if (dir === d || (d > 0 ? s >= 1 : s <= 0)) { if (d > 0 && s >= 1) say('open'); return; } if (d > 0 && s === 0) { snd?.play('hoodpop'); kick(5); } dir = d; if (d > 0) show(true); say(d > 0 ? 'opening' : 'closing'); }
  let want = 0;
  function step(dt) { if (dir || v || Math.abs(wob) + Math.abs(wobV) > 1e-3) { const sec = dir > 0 ? def.time.open : def.time.close, target = dir / sec, a = s; v += (target - v) * (1 - Math.exp(-dt * 13)); s = clamp(s + v * dt, 0, 1);
      if (dir > 0 && a < S.rod1 && s >= S.rod1) snd?.play('rod'); if (dir < 0 && a > S.rod1 && s <= S.rod1) snd?.play('rod');
      if (dir > 0 && s >= 1) { dir = v = 0; kick(-2.2); say('open'); } if (dir < 0 && s <= 0) { dir = v = 0; wob = 0; wobV = 2.4; snd?.play('hoodshut'); say('closed'); }
      // sheet metal gives a little when the latch lets go, when the rod takes the weight and when it lands
      wobV += (-wob * 420 - wobV * 17) * dt; wob += wobV * dt; if (Math.abs(wob) + Math.abs(wobV) * .05 < .004 && !dir) wob = wobV = 0; pose(); G.shadows?.(); if (!dir && s <= 0 && !wob) show(false); }
    if (mats) { sky0 ??= G.scene.environmentIntensity; mats.U.uSky.value = clamp(G.scene.environmentIntensity, .05, 1.4) * (G.nightLift ?? 1); body.getWorldPosition(mats.U.uAt.value); const U = mats.U, id = hiWant && meta ? meta.parts.indexOf(hiWant) : -1; if (id !== U.uHi.value) { if (U.uHk.value < .02 || id >= 0) { U.uHi.value = id; hiT = 0; if (id < 0) U.uHk.value = 0; } else U.uHk.value *= Math.exp(-dt * 12); } else if (id >= 0) { hiT += dt; U.uHk.value += ((hiT < .9 ? 1 : hold) - U.uHk.value) * (1 - Math.exp(-dt * 9)); } } }
  let hold = .55;
  function snap(x) { want = dir = v = wob = wobV = 0; s = x ? 1 : 0; if (x && !bay) s = 0; if (s) show(true); pose(); if (!s) show(false); say(s ? 'open' : 'closed'); }

  /* ---- things a camera must not pass through: the raised hood, the bay and the car around it ---- */
  const tmp = new THREE.Vector3(), sn = () => [Math.sin(ang * D2R), Math.cos(ang * D2R)];
  function shield(t, c, gap = .10) { // shorten the arm from t to c (car space) when the hood is in the way
    const [q, w] = sn(), nx = q, ny = -w, dt = (t.x - H[0]) * nx + (t.y - H[1]) * ny, dc = (c.x - H[0]) * nx + (c.y - H[1]) * ny; if (dt * dc < 0 || Math.abs(dc) < gap) { const k = dt * dc < 0 ? dt / (dt - dc) : 1, x = t.x + (c.x - t.x) * k - H[0], y = t.y + (c.y - t.y) * k - H[1], z = t.z + (c.z - t.z) * k, u = x * w + y * q; if (u > -.1 && u < def.span[0] + .08 && Math.abs(z) < def.span[1] + .08) { const sg = Math.sign(dt) || 1, need = (gap - sg * dc); if (need > 0) { if (dt * dc < 0) { const L = tmp.copy(c).sub(t), len = L.length(), cut = Math.max(.05, len * k - gap / Math.max(.2, Math.abs(dt - dc) / len)); c.copy(t).addScaledVector(L.normalize(), cut); } else { c.x += nx * need * sg; c.y += ny * need * sg; } } } }
    const f = def.floor(c.x, c.z); if (c.y < f) c.y = f; return c; }
  const hides = (p, c) => { const [q, w] = sn(), a = (p.x - H[0]) * q - (p.y - H[1]) * w, b = (c.x - H[0]) * q - (c.y - H[1]) * w; if (a * b >= 0) return false; const k = a / (a - b), x = p.x + (c.x - p.x) * k - H[0], y = p.y + (c.y - p.y) * k - H[1], z = p.z + (c.z - p.z) * k, u = x * w + y * q; return u > 0 && u < def.span[0] && Math.abs(z) < def.span[1]; };

  return { def, node, listeners, load, open: () => go(1), close: () => go(-1), toggle: () => go(want > 0 || (dir === 0 && s >= 1) ? -1 : 1), snap, step, shield, hides, set hold(x) { hold = x; }, highlight: id => { hiWant = id; }, get wanted() { return want > 0; }, get s() { return s; }, set s(x) { s = clamp(x, 0, 1); dir = v = 0; want = s > 0 ? 1 : 0; if (s > 0) show(true); pose(); if (!s) show(false); G.shadows?.(); }, get angle() { return ang; }, get moving() { return dir !== 0; }, get dir() { return dir; }, get shut() { return s <= 0 && !dir; }, get isOpen() { return s >= 1; }, get ready() { return !!bay; }, get bay() { return bay; }, get mats() { return mats; }, get meta() { return meta; }, get visible() { return on; }, theta, phi,
    unload() { if (!bay || s > 0) return; for (const o of bay.meshes) o.geometry.dispose(); for (const p of Object.values(bay.parts)) for (const [g] of p) g.dispose(); for (const m of Object.values(mats.M)) m.dispose(); for (const t of bay.tex) t?.dispose(); bay = mats = null; say('unloaded'); }, dispose() { dead = true; snap(0); this.unload(); } };
}
