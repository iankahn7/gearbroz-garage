// BRZ cabin: loads on demand, attaches to the car and turns the shared car state into light, moving parts and displays.
// Source: scripts/brz (Blender/Python generators). Three light answers are baked per vertex: daylight through the glass
// and each overhead map light, so the courtesy lights fall on bolsters and sills with real shadows at no runtime cost.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clusterDisplay, starDisplay, climateDisplay, CL } from '/assets/js/explore/brz-displays.js';

const A = '/assets/cabin-brz/', B = '/assets/cabin/', V = '?v=1';
const PLACEHOLDER = 'gb_light_grey';
export const CABIN_LAYER = 1, PLACEHOLDER_LAYER = 2;
const GAIN = 1.5, FILL = [.41, .425, .45], WARM = [1.0, .80, .56];
const FINE = /^(ihandle|locktab|mirrorknob|sw_win|lever_|fold_|mirrortab|vanity|collar|dimmer|knob_|heat_|btn_|tiltlever|doorswitch)/;   // too small to matter from outside

// colour (linear), roughness, metalness, env response, floor of visible light
const PAL = {
  satin: [.52, .525, .54, .30, 1, 1.05, .02], satin_dk: [.20, .205, .22, .34, 1, 1.0, .02], chrome: [.78, .79, .81, .16, 1, .5, .02], metal_dark: [.07, .07, .076, .48, .6, 1.2, .05], panel_silver: [.30, .305, .315, .40, .75, 1, .02],
  panel_grey: [.080, .082, .088, .44, .35, 1.2, .02], knurl: [.16, .163, .17, .40, .9, 1.1, .02], gloss: [.008, .008, .009, .14, 0, 1.1, 0], void: [.003, .003, .0035, .9, 0, .2, 0], rubber: [.018, .018, .018, .78, 0, 1.2, .02],
  buckle_red: [.62, .04, .015, .45, 0, 1.4, .10], badge: [.006, .012, .034, .22, .3, 1.3, .06], key_red: [.45, .02, .02, .4, 0, 1.4, .10], key_blue: [.02, .07, .38, .4, 0, 1.4, .10], decal_w: [.75, .75, .75, .5, 0, 1.4, .10], felt: [.014, .014, .015, 1, 0, 1, .02],
  headliner_l: [.040, .040, .043, .95, 0, 1.4, .06], plastic_satin: [.036, .036, .039, .44, 0, 1.5, .03], red: [.50, .018, .015, .5, 0, 1.5, .08], mirror: [.85, .87, .9, .03, 1, 1.1, .2],
};
const LOOK = {
  leather_black: { c: 0x2c2c2d, rough: .50, env: 1.6, n: 'leather_n', ns: .5, floor: .03 }, soft: { c: 0x2f2f30, rough: .66, env: 1.45, n: 'leather_n', ns: .35, floor: .03 },
  suede: { c: 0x2a2a2d, rough: .97, env: 1.7, map: 'suede_a', sheen: 1, floor: .04 }, suede_perf: { c: 0x29292c, rough: .97, env: 1.7, map: 'suede_a', n: 'perf_n', ns: .28, sheen: 1, floor: .05 },
  plastic_black: { c: 0x2b2b2c, rough: .63, env: 1.55, n: 'plastic_n', ns: .5, floor: .03, two: 1 }, grille: { c: 0x2a2a2b, rough: .62, env: 1.5, map: 'grille_a', floor: .03 },
  carpet: { c: 0x232326, rough: 1, env: 1.5, n: 'carpet_n', ns: 1, map: 'carpet_a', floor: .07 }, floormat: { c: 0x29292b, rough: 1, env: 1.5, n: 'carpet_n', ns: 1, map: 'carpet_a', floor: .08 },
  headliner: { c: 0x323234, rough: .96, env: 1.45, n: 'carpet_n', ns: .3, floor: .05 }, webbing: { c: 0x2c2c2e, rough: .82, env: 1.5, n: 'carpet_n', ns: .5, floor: .04, two: 1 },
  alu: { c: 0xbfc0c3, rough: .40, metal: 1, env: .95, n: 'brush_n', ns: .14, r: 'brush_r', floor: .10 }, stitch_r: { c: 0xd2231c, rough: .75, env: 1.5, floor: .16, stitch: 1 }, stitch_k: { c: 0x3a3a3c, rough: .8, env: 1.5, floor: .1, stitch: 1 },
  mirror: { c: 0x70767e, rough: .03, metal: 1, env: 1.1, floor: .25 }, lamp_L: { c: 0xb8b6b0, rough: .35, env: 1.2, floor: .08, lamp: 'L' }, lamp_R: { c: 0xb8b6b0, rough: .35, env: 1.2, floor: .08, lamp: 'R' },
};
const SRGB = new Set(['perf_a', 'carpet_a', 'grille_a', 'stitch', 'suede_a', 'ui']);
const TEX = { leather_n: B, perf_n: B, perf_a: B, plastic_n: B, brush_n: B, brush_r: B, carpet_n: B, carpet_a: B, grille_a: B, stitch: B, suede_a: A, ui: A };

export async function load(G, { quality = 1 } = {}) {
  const car = G.CARS.brz, body = car.children[0], aniso = Math.min(8, G.renderer.capabilities.getMaxAnisotropy()), TL = new THREE.TextureLoader(), dispose = [];
  const tex = n => new Promise(r => TL.load(TEX[n] + n + '.webp' + V, t => { t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (SRGB.has(n)) t.colorSpace = THREE.SRGBColorSpace; dispose.push(t); r(t); }, undefined, () => r(null)));
  const names = Object.keys(TEX);
  const [gltf, meta, ...tx] = await Promise.all([new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/brz-cabin.glb' + V), fetch(A + 'cabin.json' + V).then(r => r.json()), ...names.map(tex)]);
  const T = Object.fromEntries(names.map((n, i) => [n, tx[i]]));
  const scaled = (t, k) => { if (!t || k === 1) return t; const c = t.clone(); c.repeat.set(k, k); c.needsUpdate = true; dispose.push(c); return c; };

  /* ---- shared light uniforms ---- */
  const U = { uMap: { value: new THREE.Vector2(0, 0) }, uDay: { value: 1 }, uHi: { value: new THREE.Matrix4() }, uHs: { value: new THREE.Vector3(1, 1, 1) }, uHk: { value: 0 }, uHd: { value: 0 } };
  const pal = meta.palette.map(n => PAL[n]), glsl = v => (+v).toFixed(5);
  const palFn = `void gbPal(float i, out vec3 c, out vec4 p) { ${pal.map((p, i) => `${i ? 'else ' : ''}if (i < ${i}.5) { c = vec3(${p.slice(0, 3).map(glsl)}); p = vec4(${p.slice(3).map(glsl)}); }`).join('\n')} else { c = vec3(.03); p = vec4(.6,0.,1.,0.); } }`;
  function shade(m, floor = 0, palette = false) {
    m.onBeforeCompile = s => { Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec3 cabinLight; varying vec3 vCabin; varying vec3 vWp; ${palette ? 'attribute float _pal; varying vec3 vPc; varying vec4 vPp; ' + palFn : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvCabin = cabinLight * cabinLight; ${palette ? 'gbPal(_pal, vPc, vPp);' : ''}`).replace('#include <project_vertex>', '#include <project_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vCabin; varying vec3 vWp; uniform vec2 uMap; uniform float uDay; uniform mat4 uHi; uniform vec3 uHs; uniform float uHk; uniform float uHd; ${palette ? 'varying vec3 vPc; varying vec4 vPp;' : ''}`);
      if (palette) s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.rgb = vPc;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vPp.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vPp.y;');
      // the selected control: a soft wash inside its own outline and a fine line around it
      s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
      if (uHk > 0.) { vec3 hq = (uHi * vec4(vWp, 1.)).xyz; float he = uHd > .5 ? uHs.x - length(hq.xy) : min(uHs.x - abs(hq.x), uHs.y - abs(hq.y)); if (he > 0. && abs(hq.z) < uHs.z) { float hw = max(length(fwidth(hq.xy)), 1e-6); totalEmissiveRadiance += vec3(.07, .42, .85) * uHk * (.16 + .95 * (1. - smoothstep(1.0, 2.3, he / hw))); } }`);
      s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', `
      float fl = ${palette ? 'vPp.w' : glsl(floor)}, ek = ${palette ? 'vPp.z' : '1.'};
      float cab = max(vCabin.x * ${glsl(GAIN)}, fl) * uDay; cab = cab / (1. + .35 * cab);
      float lampSum = dot(vCabin.yz, uMap); vec3 warm = vec3(${WARM.map(glsl)}) * lampSum;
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
    m.customProgramCacheKey = () => 'brzcab' + floor + palette; return m;
  }

  /* ---- live displays ---- */
  const cluster = clusterDisplay(quality > .7 ? 1.75 : 1.25, aniso), star = starDisplay(quality > .7 ? 1.25 : 1, aniso), clim = climateDisplay(aniso); dispose.push(cluster.tex, star.tex, ...clim.tex);
  const MAT = new Map(), lit = []; let ownLamps = { L: null, R: null };
  const screen = (t, k, o = {}) => { const m = shade(new THREE.MeshStandardMaterial({ color: 0x040405, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: k, roughness: .16, envMapIntensity: .75, ...o }), 0); return m; };
  const material = src => {
    const n = src.name, k = src.userData.uv || 1, id = n; if (MAT.has(id)) return MAT.get(id); let m; const L = LOOK[n];
    if (n === 'palette') m = shade(new THREE.MeshStandardMaterial({ color: 0xffffff, side: THREE.DoubleSide }), 0, true);
    else if (n === 'cluster') m = screen(cluster.tex, 1.0, { roughness: .22, envMapIntensity: .45 });
    else if (n === 'star') m = screen(star.tex, .95, { roughness: .12 });
    else if (/^clim/.test(n)) m = screen(clim.tex[+n[4]], 1.15, { roughness: .10 });
    else if (n === 'decal') { m = shade(new THREE.MeshStandardMaterial({ color: 0xffffff, map: T.ui, emissive: 0xffffff, emissiveMap: T.ui, emissiveIntensity: 0, transparent: true, depthWrite: false, roughness: .6, envMapIntensity: 1.6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), .12); lit.push([m, .42]); }
    else { const two = L.two ? THREE.DoubleSide : THREE.FrontSide;
      m = L.sheen ? new THREE.MeshPhysicalMaterial({ sheen: .35, sheenRoughness: .6, sheenColor: new THREE.Color(0x5c5c66) }) : new THREE.MeshStandardMaterial(); m.setValues({ color: L.c, metalness: L.metal || 0, roughness: L.rough, envMapIntensity: L.env, side: two }); shade(m, L.floor);
      if (L.n && T[L.n]) { m.normalMap = scaled(T[L.n], k); m.normalScale.set(L.ns, L.ns); } if (L.map && T[L.map]) m.map = scaled(T[L.map], k); if (L.r && T[L.r]) m.roughnessMap = scaled(T[L.r], k);
      if (L.stitch) { m.map = scaled(T.stitch, k); m.alphaTest = .32; m.polygonOffset = true; m.polygonOffsetFactor = m.polygonOffsetUnits = -1; }
      if (L.lamp) { m.emissive.set(0xffe0b4); m.emissiveIntensity = 0; ownLamps[L.lamp] = m; } }
    m.name = 'cabin_' + n; MAT.set(id, m); return m; };

  /* ---- scene graph ---- */
  const cabin = new THREE.Group(); cabin.name = 'brz-cabin'; const N = {}, fine = [], occ = [];
  while (gltf.scene.children.length) cabin.add(gltf.scene.children[0]);
  cabin.traverse(o => { const m = /^n_(.+)$/.exec(o.name); if (m) { N[m[1]] = o; o.userData.home = { p: o.position.clone(), q: o.quaternion.clone() }; if (FINE.test(m[1])) fine.push(o); } });
  const pick = [];
  cabin.traverse(o => { if (!o.isMesh) return; const g = o.geometry; if (g.attributes.color) { g.setAttribute('cabinLight', g.attributes.color); g.deleteAttribute('color'); }
    o.material = material(o.material); o.userData.car = o.userData.cabin = true; o.castShadow = o.receiveShadow = false; o.layers.set(CABIN_LAYER); o.updateMatrix(); o.matrixAutoUpdate = false; if (o.material.transparent) o.renderOrder = -2; pick.push(o); });
  // the front corners of the footwell reached up to the hood: tuck them under the bulkhead, out of sight from the seats and from the engine bay
  { const v = new THREE.Vector3(), i = new THREE.Matrix4(); cabin.updateMatrixWorld(true);
    cabin.traverse(o => { if (!o.isMesh || !/carpet|plastic_black/.test(o.material.name)) return; const P = o.geometry.attributes.position; i.copy(o.matrixWorld).invert();
      for (let k = 0; k < P.count; k++) { v.fromBufferAttribute(P, k).applyMatrix4(o.matrixWorld); if (v.x > .69 && v.y > .735 && Math.abs(v.z) > .58) { v.y = .735; v.applyMatrix4(i); P.setXYZ(k, v.x, v.y, v.z); P.needsUpdate = true; } } }); }
  for (const [n, d] of Object.entries(meta.nodes)) if (N[n]) N[n].userData.axis = d.axis && new THREE.Vector3().fromArray(d.axis).normalize();

  /* ---- small state lamps: indicator lights beside the switches ---- */
  const LEDS = {}, ledGeo = new THREE.PlaneGeometry(1, 1); dispose.push(ledGeo);
  function led(id, ctlId, dx, dy, w, h, color, lift = .0016) { const c = meta.controls.find(q => q.id === ctlId); if (!c) return; const X = new THREE.Vector3(...c.X), Y = new THREE.Vector3(...c.Y), Z = X.clone().cross(Y), node = N[c.node] || cabin, np = new THREE.Vector3(...(meta.nodes[c.node]?.p || [0, 0, 0]));
    const m = new THREE.MeshBasicMaterial({ color: 0x0a0a0a, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }), q = new THREE.Mesh(ledGeo, m); q.matrixAutoUpdate = false; const o = new THREE.Vector3(...c.o).addScaledVector(X, dx * c.w).addScaledVector(Y, dy * c.h).addScaledVector(Z, lift).sub(np);
    q.matrix.makeBasis(X.multiplyScalar(w), Y.multiplyScalar(h), Z).setPosition(o); q.layers.set(CABIN_LAYER); q.userData.cabin = q.userData.car = true; q.visible = false; node.add(q); m.color.set(color).multiplyScalar(1.6); LEDS[id] = q; dispose.push(m); }

  /* ---- swap with the flat placeholder ---- */
  G.camera.layers.enable(CABIN_LAYER); if (G.refl?.camera) G.refl.camera.layers.enable(PLACEHOLDER_LAYER);
  const holder = new THREE.Group(); holder.add(cabin); try { await G.renderer.compileAsync(holder, G.camera, G.scene); } catch (e) {}
  const placeholders = []; body.traverse(o => { if (o.isMesh && !o.userData.cabin && o.material.name === PLACEHOLDER) { o.layers.set(PLACEHOLDER_LAYER); o.userData.cabinPlaceholder = true; placeholders.push(o); } });
  car.userData.cabin = cabin; if (car.userData.onCabin) car.userData.onCabin(cabin); else car.add(cabin);

  return { group: cabin, nodes: N, meta, materials: MAT, uniforms: U, lit, lamps: ownLamps, leds: LEDS, led, cluster, star, clim, meshes: pick, fine, CL,
    lod(near) { for (const o of fine) o.visible = near; },
    dispose() { cabin.removeFromParent(); for (const o of placeholders) { o.layers.set(0); o.userData.cabinPlaceholder = false; } car.userData.cabin = null; cabin.traverse(o => o.isMesh && o.geometry.dispose()); for (const m of MAT.values()) m.dispose(); for (const d of dispose) d?.dispose?.(); } };
}
