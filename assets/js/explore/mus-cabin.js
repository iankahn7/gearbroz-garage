// Mustang cabin: attaches to the car and turns the shared car state into light, moving parts and displays.
// Source: scripts/mustang (Blender/Python generators). Four light answers are baked per vertex: daylight through the glass, each
// overhead lamp, and the ambient lamps in the footwells, cupholders and door pulls, so every light falls with real shadows at no runtime cost.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clusterDisplay, syncDisplay } from '/assets/js/explore/mus-displays.js';

const A = '/assets/cabin-mus/', B = '/assets/cabin/', V = '?v=2';
const PLACEHOLDER = /^(Cube002|Cube003|Cube004|Circle)_/;
export const CABIN_LAYER = 1, PLACEHOLDER_LAYER = 2;
const GAIN = 1.5, FILL = [.41, .425, .45], WARM = [1.0, .88, .70];
const FINE = /^(w_|k_|btn_|tg_|knob_|rock_|sw_|lock_|mirpad|mirsel|ihandle|lever_|vanity|sh_release|tiltlever|paddle)/;   // too small to matter from outside

// colour (linear), roughness, metalness, env response, floor of visible light
const PAL = {
  satin: [.55, .555, .57, .27, 1, 1.15, .02], chrome: [.80, .81, .83, .16, 1, .42, .02], metal_dark: [.05, .05, .055, .5, .8, 1.2, .04], gloss: [.008, .008, .009, .14, 0, 1.1, 0], rubber: [.018, .018, .018, .75, 0, 1.2, .10], buckle_red: [.55, .02, .015, .45, 0, 1.4, .10], red_ring: [.62, .03, .03, .35, .5, 1.3, .06],
  plastic_satin: [.040, .040, .043, .44, 0, 1.6, .09], headliner_l: [.055, .055, .058, .92, 0, 1.4, .15], needle_dark: [.02, .02, .022, .42, 0, 1.6, .30], hubcap: [.16, .16, .17, .40, .2, 1.5, .30], screen: [.01, .01, .012, .1, 0, 1, 0], felt: [.026, .026, .029, 1, 0, 1, .20], mirror: [.85, .87, .9, .03, 1, 1.1, .2],
};
const LOOK = {
  leather_white: { c: [.72, .698, .662], rough: .50, env: 1.5, n: 'leather_n', ns: .26, floor: .02 }, leather_perf: { c: [.71, .688, .652], rough: .56, env: 1.5, n: 'perf_n', ns: .6, map: 'perf_a', floor: .02 }, leather_black: { c: [.031, .031, .033], rough: .50, env: 1.6, n: 'leather_n', ns: .5, floor: .08, two: 1 },
  plastic_black: { c: [.034, .034, .036], rough: .62, env: 1.6, n: 'plastic_n', ns: .5, floor: .09, two: 1 }, alu: { c: [.50, .505, .515], rough: .50, metal: 1, env: 1.05, n: 'brush_n', ns: .14, r: 'brush_r', floor: .03 },
  carpet: { c: [.020, .020, .022], rough: 1, env: 1.6, n: 'carpet_n', ns: 1, map: 'carpet_a', floor: .14, two: 1 }, mat_blue: { c: [.018, .095, .42], rough: .58, env: 1.8, n: 'quilt_n', ns: .9, map: 'quilt_a', floor: .22 }, headliner: { c: [.045, .045, .048], rough: .96, env: 1.5, n: 'carpet_n', ns: .3, floor: .16 },
  webbing: { c: [.030, .030, .032], rough: .82, env: 1.5, n: 'carpet_n', ns: .5, floor: .10, two: 1 }, grille: { c: [.028, .028, .030], rough: .62, env: 1.5, map: 'grille_a', floor: .08 }, stitch: { c: [.62, .61, .59], rough: .8, env: 1.6, floor: .14, stitch: 1 }, stitch_w: { c: [.70, .68, .64], rough: .8, env: 1.6, floor: .14, stitch: 1 }, stitch_k: { c: [.16, .16, .165], rough: .8, env: 1.6, floor: .10, stitch: 1 },
  mirror: { c: [.18, .19, .21], rough: .03, metal: 1, env: 1.1, floor: .25 }, lamp_L: { c: [.46, .45, .42], rough: .35, env: 1.2, floor: .08, lamp: 'L' }, lamp_R: { c: [.46, .45, .42], rough: .35, env: 1.2, floor: .08, lamp: 'R' },
};
const SRGB = new Set(['perf_a', 'carpet_a', 'quilt_a', 'grille_a', 'stitch', 'dials', 'ui']);
const TEX = { leather_n: B, perf_n: B, perf_a: B, plastic_n: B, brush_n: B, brush_r: B, carpet_n: B, carpet_a: B, quilt_n: B, quilt_a: B, grille_a: B, stitch: B, dials: B, ui: B };

export async function load(G, { quality = 1 } = {}) {
  const car = G.CARS.mustang, body = car.children[0], aniso = Math.min(8, G.renderer.capabilities.getMaxAnisotropy()), TL = new THREE.TextureLoader(), dispose = [];
  const tex = n => new Promise(r => TL.load(TEX[n] + n + '.webp' + V, t => { t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (SRGB.has(n)) t.colorSpace = THREE.SRGBColorSpace; dispose.push(t); r(t); }, undefined, () => r(null)));
  const names = Object.keys(TEX);
  const [gltf, meta, ...tx] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/mustang-cabin.glb' + V), fetch(A + 'cabin.json' + V).then(r => r.json()), ...names.map(tex)]);
  const T = Object.fromEntries(names.map((n, i) => [n, tx[i]]));
  const scaled = (t, k) => { if (!t || k === 1) return t; const c = t.clone(); c.repeat.set(k, k); c.needsUpdate = true; dispose.push(c); return c; };

  /* ---- shared light uniforms ---- */
  const U = { uMap: { value: new THREE.Vector2(0, 0) }, uDay: { value: 1 }, uAmb: { value: new THREE.Vector3() }, uDr: { value: new THREE.Vector2() }, uCar: { value: new THREE.Vector3() }, uHi: { value: new THREE.Matrix4() }, uHs: { value: new THREE.Vector3(1, 1, 1) }, uHk: { value: 0 }, uHd: { value: 0 } };
  const pal = meta.palette.map(n => PAL[n]), glsl = v => (+v).toFixed(5);
  const palFn = `void gbPal(float i, out vec3 c, out vec4 p) { ${pal.map((p, i) => `${i ? 'else ' : ''}if (i < ${i}.5) { c = vec3(${p.slice(0, 3).map(glsl)}); p = vec4(${p.slice(3).map(glsl)}); }`).join('\n')} else { c = vec3(.03); p = vec4(.6,0.,1.,0.); } }`;
  function shade(m, floor = 0, palette = false) {
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 cabinLight; varying vec4 vCabin; varying vec3 vWp; ${palette ? 'attribute float _pal; varying vec3 vPc; varying vec4 vPp; ' + palFn : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvCabin = cabinLight * cabinLight; ${palette ? 'gbPal(_pal, vPc, vPp);' : ''}`).replace('#include <project_vertex>', '#include <project_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vCabin; varying vec3 vWp; uniform vec2 uMap; uniform float uDay; uniform vec3 uAmb; uniform vec2 uDr; uniform vec3 uCar; uniform mat4 uHi; uniform vec3 uHs; uniform float uHk; uniform float uHd; ${palette ? 'varying vec3 vPc; varying vec4 vPp;' : ''}`);
      if (palette) s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb = vPc;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vPp.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vPp.y;');
      // the selected control: a soft wash inside its own outline and a fine line around it
      s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if (uHk > 0.) { vec3 hq = (uHi * vec4(vWp, 1.)).xyz; float he = uHd > .5 ? uHs.x - length(hq.xy) : min(uHs.x - abs(hq.x), uHs.y - abs(hq.y)); if (he > 0. && abs(hq.z) < uHs.z) { float hw = max(length(fwidth(hq.xy)), 1e-6); totalEmissiveRadiance += vec3(.07, .42, .85) * uHk * (.16 + .95 * (1. - smoothstep(1.0, 2.3, he / hw))); } }`);
      s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', `
      float fl = ${palette ? 'vPp.w' : glsl(floor)}, ek = ${palette ? 'vPp.z' : '1.'};
      float cab = max(vCabin.x * ${glsl(GAIN)}, fl); /* daylight coming in through an open door */ vec3 dq = vWp - uCar, dN = inverseTransformDirection(geometryNormal, viewMatrix); float dk = dq.z < 0. ? uDr.x : uDr.y; cab += dk * .20 * smoothstep(.10, .75, abs(dq.z)) * saturate(.18 + .82 * dN.z * sign(dq.z) + .25 * dN.y); cab *= uDay; cab = cab / (1. + .35 * cab);
      float lampSum = dot(vCabin.yz, uMap); vec3 warm = vec3(${WARM.map(glsl)}) * lampSum + uAmb * vCabin.w * 1.15;
      reflectedLight.indirectDiffuse *= cab;
      vec3 fill = vec3(${FILL.map(glsl)}) * cab + warm;
      reflectedLight.indirectDiffuse += material.diffuseColor * fill;
      float ca = clamp(cab * 1.6, 0., 1.), cNV = saturate(dot(geometryNormal, geometryViewDir));
      reflectedLight.indirectSpecular *= ek * mix(1., .55, metalnessFactor) * saturate(pow(cNV + ca, exp2(-16. * material.roughness - 1.)) - 1. + ca);
      // what a polished part would mirror in here: a bright band of glass, a dark roof above and a dark floor below
      vec3 cR = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); float cs = .05 + material.roughness * .55;
      float band = smoothstep(-.12 - cs, .10 + cs, cR.y) * (1. - .86 * smoothstep(.42 - cs, .62 + cs, cR.y)) * mix(.42, 1., smoothstep(.05 - cs, .55 + cs, abs(cR.x * cR.x - cR.z * cR.z) / max(cR.x * cR.x + cR.z * cR.z, 1e-3)));
      float lampHi = smoothstep(.55 - cs, .98, cR.y);
      reflectedLight.indirectSpecular += EnvironmentBRDF(geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness) * (vec3(${FILL.map(glsl)}) * cab * (.07 + .11 * metalnessFactor + 1.35 * band) + warm * (.12 + 1.6 * lampHi)) * (1. + .5 * metalnessFactor);`); };
    m.customProgramCacheKey = () => 'muscab' + floor + palette; return m;
  }

  /* ---- live displays ---- */
  const cluster = clusterDisplay(quality > .7 ? 1.5 : 1, aniso), syncd = syncDisplay(quality > .7 ? 1.25 : 1, aniso); dispose.push(cluster.tex.info, cluster.tex.prnds, cluster.tex.tell, syncd.tex); const own = {};
  const MAT = new Map(), lit = []; let ownLamps = { L: null, R: null };
  const screen = (t, k, o = {}) => { const m = shade(new THREE.MeshStandardMaterial({ color: 0x040405, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: k, roughness: .16, envMapIntensity: .75, ...o }), 0); return m; };
  const material = src => {
    const n = src.name, k = src.userData.uv || 1, id = n; if (MAT.has(id)) return MAT.get(id); let m; const L = LOOK[n];
    if (n === 'palette') m = shade(new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide }), 0, true);
    else if (n === 'info') m = own.info = screen(cluster.tex.info, 0, { roughness: .18, envMapIntensity: .5 }); else if (n === 'prnds') m = own.strip = screen(cluster.tex.prnds, 1, { roughness: .2, envMapIntensity: .4 }); else if (n === 'sync') m = own.sync = screen(syncd.tex, 0, { roughness: .12, envMapIntensity: .8 });
    else if (n === 'dial') m = own.dial = shade(new THREE.MeshStandardMaterial({ color: 0xffffff, map: T.dials, emissive: 0xffffff, emissiveMap: T.dials, emissiveIntensity: 0, roughness: .55, envMapIntensity: 1.6 }), .10);
    else if (n === 'tell') { m = new THREE.MeshBasicMaterial({ map: cluster.tex.tell, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, color: 0xd8d8d8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); }
    else if (n === 'halo') m = own.halo = shade(new THREE.MeshStandardMaterial({ color: 0x0a0a0c, emissive: 0xffffff, emissiveIntensity: 0, roughness: .4, side: THREE.DoubleSide }), 0);
    else if (n === 'needle') m = own.needle = shade(new THREE.MeshStandardMaterial({ color: 0xff3a10, emissive: 0xff3408, emissiveIntensity: 0, roughness: .5, envMapIntensity: 1.6 }), .14);
    else if (n === 'lens') m = shade(new THREE.MeshStandardMaterial({ color: 0, roughness: .04, envMapIntensity: .55, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), 0);
    else if (n === 'sill') m = own.sill = shade(new THREE.MeshStandardMaterial({ color: 0xffffff, map: T.ui, emissive: 0xf2f6ff, emissiveMap: T.ui, emissiveIntensity: 0, transparent: true, depthWrite: false, roughness: .4, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), .05);
    else if (n === 'decal') { m = shade(new THREE.MeshStandardMaterial({ color: 0xffffff, map: T.ui, emissive: 0xffffff, emissiveMap: T.ui, emissiveIntensity: 0, transparent: true, depthWrite: false, roughness: .6, envMapIntensity: 1.6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), .12); lit.push([m, .42]); }
    else { const two = L.two ? THREE.DoubleSide : THREE.FrontSide;
      m = L.sheen ? new THREE.MeshPhysicalMaterial({ sheen: .35, sheenRoughness: .6, sheenColor: new THREE.Color(0x5c5c66) }) : new THREE.MeshStandardMaterial(); m.setValues({ color: new THREE.Color().setRGB(...L.c), metalness: L.metal || 0, roughness: L.rough, envMapIntensity: L.env, side: two }); shade(m, L.floor);
      if (L.n && T[L.n]) { m.normalMap = scaled(T[L.n], k); m.normalScale.set(L.ns, L.ns); } if (L.map && T[L.map]) m.map = scaled(T[L.map], k); if (L.r && T[L.r]) m.roughnessMap = scaled(T[L.r], k);
      if (L.stitch) { m.map = scaled(T.stitch, k); m.alphaTest = .32; m.polygonOffset = true; m.polygonOffsetFactor = m.polygonOffsetUnits = -1; }
      if (L.lamp) { m.emissive.set(0xffe0b4); m.emissiveIntensity = 0; ownLamps[L.lamp] = m; } }
    m.name = 'cabin_' + n; MAT.set(id, m); return m; };

  /* ---- scene graph ---- */
  const cabin = new THREE.Group(); cabin.name = 'mustang-cabin'; const N = {}, fine = [], occ = [];
  while (gltf.scene.children.length) cabin.add(gltf.scene.children[0]);
  cabin.traverse(o => { const m = /^n_(.+)$/.exec(o.name); if (m) { N[m[1]] = o; o.userData.home = { p: o.position.clone(), q: o.quaternion.clone() }; if (FINE.test(m[1])) fine.push(o); } });
  const pick = [];
  cabin.traverse(o => { if (!o.isMesh) return; const g = o.geometry; if (g.attributes.color) { g.setAttribute('cabinLight', g.attributes.color); g.deleteAttribute('color'); }
    o.material = material(o.material); o.userData.car = o.userData.cabin = true; o.castShadow = o.receiveShadow = false; o.layers.set(CABIN_LAYER); o.updateMatrix(); o.matrixAutoUpdate = false; if (o.material.transparent) o.renderOrder = o.material === own.lens || o.material.name === 'cabin_lens' ? -1 : o.material.name === 'cabin_tell' ? -1.5 : -2; pick.push(o); });
  // the front corners of the footwell carpet reached past the bulkhead: tuck them back under it, out of sight from the seats and from the engine bay
  { const v = new THREE.Vector3(), i = new THREE.Matrix4(); cabin.updateMatrixWorld(true);
    cabin.traverse(o => { if (!o.isMesh || !/carpet/.test(o.material.name)) return; const P = o.geometry.attributes.position; i.copy(o.matrixWorld).invert();
      for (let k = 0; k < P.count; k++) { v.fromBufferAttribute(P, k).applyMatrix4(o.matrixWorld); if (v.x > .79 && v.y > .78 && Math.abs(v.z) > .55) { v.y = .78; v.applyMatrix4(i); P.setXYZ(k, v.x, v.y, v.z); P.needsUpdate = true; } } }); }
  for (const [n, d] of Object.entries(meta.nodes)) if (N[n]) N[n].userData.axis = d.axis && new THREE.Vector3().fromArray(d.axis).normalize();

  /* ---- belts across the seats, shown while buckled: a strap laid along points measured on the seat surface ---- */
  const straps = {}; for (const [q, z0] of [['L', -.385], ['R', .385]]) { const sg = q === 'L' ? 1 : -1, seat = N['seat_' + q], sp = meta.nodes['seat_' + q]?.p || [0, 0, 0], P = [], I = [], F = [], O = [], UVs = [];
    const lay = (pts, nrm) => { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0] - sp[0], p[1] - sp[1], z0 + sg * (p[2] + .385) - sp[2])), false, 'centripetal'), n = 48, L = c.getLength(), nv = new THREE.Vector3(...nrm).normalize(), b = P.length / 3; for (let i = 0; i <= n; i++) { const p = c.getPointAt(i / n), t = c.getTangentAt(i / n), w = t.clone().cross(nv).normalize(), m = w.clone().cross(t).normalize(); for (const e of [-1, 1]) { P.push(p.x + w.x * .0235 * e, p.y + w.y * .0235 * e, p.z + w.z * .0235 * e); O.push(m.x, m.y, m.z); UVs.push(e * .5 + .5, i / n * L * 20); F.push(.42, 0, 0, .12); } if (i < n) { const k = b + i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } } };
    lay([[-.72, 1.09, -.715], [-.54, 1.075, -.675], [-.38, 1.045, -.63], [-.275, .985, -.575], [-.262, .90, -.49], [-.238, .84, -.45], [-.206, .78, -.41], [-.188, .72, -.36], [-.166, .66, -.31], [-.145, .60, -.25], [-.128, .56, -.155], [-.13, .55, -.105]], [.9, .35, 0]);
    lay([[-.13, .55, -.105], [-.115, .585, -.165], [-.10, .515, -.225], [-.09, .478, -.30], [-.085, .476, -.42], [-.095, .482, -.52], [-.12, .60, -.575], [-.135, .60, -.635], [-.17, .47, -.668], [-.22, .36, -.672]], [.2, 1, 0]);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(O, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(UVs, 2)); g.setAttribute('cabinLight', new THREE.Float32BufferAttribute(F, 4)); g.setIndex(I); const mat = MAT.get('webbing'); const m = straps[q] = new THREE.Mesh(g, mat); m.name = 'strap_' + q; m.visible = false; m.userData.cabin = m.userData.car = true; m.layers.set(CABIN_LAYER); m.matrixAutoUpdate = false; seat.add(m); }

  /* ---- small state lamps: indicator lights beside the switches ---- */
  const LEDS = {}, ledGeo = new THREE.PlaneGeometry(1, 1); dispose.push(ledGeo);
  function led(id, ctlId, dx, dy, w, h, color, lift = .0016) { const c = meta.controls.find(q => q.id === ctlId); if (!c) return; const X = new THREE.Vector3(...c.X), Y = new THREE.Vector3(...c.Y), Z = X.clone().cross(Y), node = N[c.node] || cabin, np = new THREE.Vector3(...(meta.nodes[c.node]?.p || [0, 0, 0]));
    const m = new THREE.MeshBasicMaterial({ color: 0x0a0a0a, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), q = new THREE.Mesh(ledGeo, m); q.matrixAutoUpdate = false; const o = new THREE.Vector3(...c.o).addScaledVector(X, dx * c.w).addScaledVector(Y, dy * c.h).addScaledVector(Z, lift).sub(np);
    q.matrix.makeBasis(X.multiplyScalar(w), Y.multiplyScalar(h), Z).setPosition(o); q.layers.set(CABIN_LAYER); q.userData.cabin = q.userData.car = true; q.visible = false; node.add(q); m.color.set(color).multiplyScalar(1.6); LEDS[id] = q; dispose.push(m); }

  /* ---- swap with the flat placeholder ---- */
  G.camera.layers.enable(CABIN_LAYER); if (G.refl?.camera) G.refl.camera.layers.enable(PLACEHOLDER_LAYER);
  const holder = new THREE.Group(); holder.add(cabin); try { await G.renderer.compileAsync(holder, G.camera, G.scene); } catch (e) {}
  const placeholders = []; body.traverse(o => { if (o.isMesh && !o.userData.cabin && PLACEHOLDER.test(o.name)) { o.layers.set(PLACEHOLDER_LAYER); o.userData.cabinPlaceholder = true; placeholders.push(o); } });
  car.userData.cabin = cabin; if (car.userData.onCabin) car.userData.onCabin(cabin); else car.add(cabin);

  return { group: cabin, nodes: N, straps, meta, materials: MAT, uniforms: U, lit, lamps: ownLamps, leds: LEDS, led, cluster, syncd, meshes: pick, fine, ...own,
    lod(near) { for (const o of fine) o.visible = near; },
    dispose() { cabin.removeFromParent(); for (const o of placeholders) { o.layers.set(0); o.userData.cabinPlaceholder = false; } car.userData.cabin = null; cabin.traverse(o => o.isMesh && o.geometry.dispose()); for (const m of MAT.values()) m.dispose(); for (const d of dispose) d?.dispose?.(); } };
}
