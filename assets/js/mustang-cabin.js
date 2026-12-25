// Mustang GT Premium cabin: loads after the car, replaces the flat placeholder interior, and drives the instruments.
// Source: scripts/mustang-cabin (Blender/Python generators). Light inside the cabin is baked per vertex, so nothing here runs per frame.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const BASE = '/assets/cabin/', V = '?v=1';
const PLACEHOLDER = /^(Cube002|Cube003|Cube004|Circle)_/;
export const CABIN_LAYER = 1, PLACEHOLDER_LAYER = 2;   // the floor mirror keeps drawing the light placeholder

const GAIN = 1.7;   // window light reaching the cabin, relative to the baked share
const FILL = [.41, .425, .45];   // soft, even daylight arriving through the glass; only the cabin materials see it
// how each surface answers light: [roughness, env response, normal strength]
const LOOK = {
  leather_white: { rough: .50, env: 1.55, n: 'leather_n', ns: .26 },
  leather_perf: { rough: .56, env: 1.55, n: 'perf_n', ns: .6, map: 'perf_a' },
  leather_black: { rough: .47, env: 1.7, n: 'leather_n', ns: .55 },
  plastic_black: { rough: .60, env: 1.7, n: 'plastic_n', ns: .55 },
  plastic_satin: { rough: .44, env: 1.7, n: 'plastic_n', ns: .22 },
  alu: { rough: .55, env: 1.05, n: 'brush_n', ns: .14, r: 'brush_r' },
  satin: { rough: .27, env: 1.25 }, chrome: { rough: .16, env: .36 }, mirror: { rough: .03, env: 1.2 },
  carpet: { rough: 1, env: 1.6, floor: .13, n: 'carpet_n', ns: 1, map: 'carpet_a' },
  mat_blue: { rough: .58, env: 1.9, floor: .42, n: 'quilt_n', ns: .9, map: 'quilt_a' },
  headliner: { rough: .96, env: 1.5, n: 'carpet_n', ns: .35 }, headliner_l: { rough: .92, env: 1.5, n: 'carpet_n', ns: .35 },
  webbing: { rough: .8, env: 1.5, n: 'carpet_n', ns: .5 }, grille: { rough: .6, env: 1.5, map: 'grille_a' },
  gloss: { rough: .14, env: 1.2 }, stitch: { rough: .8, floor: .26, env: 1.6, stitch: 1 }, stitch_w: { rough: .8, floor: .26, env: 1.6, stitch: 1 }, stitch_k: { rough: .8, floor: .2, env: 1.6, stitch: 1 },
};
const COLOR_MAPS = new Set(['perf_a', 'carpet_a', 'quilt_a', 'grille_a', 'stitch', 'dials', 'ui']);

const texLoader = new THREE.TextureLoader();
function tex(name, aniso) {
  return new Promise(res => texLoader.load(BASE + name + '.webp' + V, t => {
    t.flipY = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; if (COLOR_MAPS.has(name)) t.colorSpace = THREE.SRGBColorSpace; res(t);
  }, undefined, () => res(null)));
}

// baked irradiance scales the environment light, and dims reflections the closed roof would block
function bakeShade(m, floor = 0) {
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 cabinLight; varying vec3 vCabin;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvCabin = cabinLight * cabinLight;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vCabin;').replace('#include <aomap_fragment>', `
      vec3 cab = max(vCabin * ${GAIN.toFixed(3)}, vec3(${floor.toFixed(3)})); cab = cab / (1. + .35 * cab);
      reflectedLight.indirectDiffuse *= cab;
      vec3 fill = vec3(${FILL.join(', ')}) * cab;
      reflectedLight.indirectDiffuse += material.diffuseColor * fill;
      float ca = clamp(dot(cab, vec3(.333)) * 1.6, 0., 1.);
      float cNV = saturate(dot(geometryNormal, geometryViewDir));
      reflectedLight.indirectSpecular *= mix(1., .55, metalnessFactor) * saturate(pow(cNV + ca, exp2(-16. * material.roughness - 1.)) - 1. + ca);
      
      // what a polished part would mirror in here: a bright band of glass, a dark roof above and a dark floor below
      vec3 cR = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); float cs = .05 + material.roughness * .55;
      float band = smoothstep(-.12 - cs, .10 + cs, cR.y) * (1. - .86 * smoothstep(.42 - cs, .62 + cs, cR.y)) * mix(.42, 1., smoothstep(.05 - cs, .55 + cs, abs(cR.x * cR.x - cR.z * cR.z) / max(cR.x * cR.x + cR.z * cR.z, 1e-3)));
      reflectedLight.indirectSpecular += EnvironmentBRDF(geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness) * fill * (.07 + .11 * metalnessFactor + 1.35 * band) * (1. + .5 * metalnessFactor);`);
  };
  m.customProgramCacheKey = () => 'cabin' + floor; return m;
}

export async function load(G) {
  const car = G.CARS.mustang, aniso = Math.min(8, G.renderer.capabilities.getMaxAnisotropy());
  const names = ['leather_n', 'perf_n', 'perf_a', 'plastic_n', 'brush_n', 'brush_r', 'carpet_n', 'carpet_a', 'quilt_n', 'quilt_a', 'stitch', 'grille_a', 'dials', 'ui'];
  const [gltf, meta, ...tx] = await Promise.all([
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/assets/mustang-cabin.glb' + V),
    fetch(BASE + 'cabin.json' + V).then(r => r.json()), ...names.map(n => tex(n, aniso))]);
  const T = Object.fromEntries(names.map((n, i) => [n, tx[i]]));
  const scaled = (t, k) => { if (!t || k === 1) return t; const c = t.clone(); c.repeat.set(k, k); c.needsUpdate = true; return c; };
  const info = makeInfo(aniso), lit = [], MAT = new Map();

  const material = src => {
    if (MAT.has(src.name)) return MAT.get(src.name);
    const n = src.name, L = LOOK[n], k = src.userData.uv || 1; let m;
    if (n === 'dial') { m = bakeShade(new THREE.MeshStandardMaterial({ color: 0xffffff, map: T.dials, emissive: 0xffffff, emissiveMap: T.dials, emissiveIntensity: 0, roughness: .55, envMapIntensity: 1.6 }), .13); lit.push([m, .78]); }
    else if (n === 'info') { m = bakeShade(new THREE.MeshStandardMaterial({ color: 0x050506, emissive: 0xffffff, emissiveMap: info.tex, emissiveIntensity: 0, roughness: .16, envMapIntensity: .9 })); lit.push([m, 1.0]); }
    else if (n === 'panel') { m = bakeShade(new THREE.MeshStandardMaterial({ color: 0x050506, emissive: 0xffffff, emissiveMap: T.ui, emissiveIntensity: 0, roughness: .16, envMapIntensity: 1.1 })); lit.push([m, .85]); }
    else if (n === 'decal') { m = bakeShade(new THREE.MeshStandardMaterial({ color: 0xffffff, map: T.ui, emissive: 0xffffff, emissiveMap: T.ui, emissiveIntensity: 0, transparent: true, depthWrite: false, roughness: .6, envMapIntensity: 1.7, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), .10); lit.push([m, .38]); }
    else if (n === 'needle') { m = bakeShade(new THREE.MeshStandardMaterial({ color: 0xff3a10, emissive: 0xff3408, emissiveIntensity: 0, roughness: .5, envMapIntensity: 1.6 }), .16); lit.push([m, 1.7]); }
    else if (n === 'needle_dark' || n === 'hubcap') m = bakeShade(new THREE.MeshStandardMaterial({ color: n === 'hubcap' ? 0x77787c : 0x26262a, roughness: .42, envMapIntensity: 1.6 }), .34);
    else if (n === 'lens') m = bakeShade(new THREE.MeshStandardMaterial({ color: 0, roughness: .04, envMapIntensity: .55, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    else {
      m = bakeShade(new THREE.MeshStandardMaterial({ color: src.color, metalness: src.metalness, roughness: L?.rough ?? src.roughness, envMapIntensity: L?.env ?? 1.6, side: /plastic_black|leather_black|carpet|stitch|webbing/.test(n) ? THREE.DoubleSide : THREE.FrontSide }), L?.floor || 0);
      if (L?.n && T[L.n]) { m.normalMap = scaled(T[L.n], k); m.normalScale.set(L.ns, L.ns); }
      if (L?.map && T[L.map]) m.map = scaled(T[L.map], k);
      if (L?.r && T[L.r]) m.roughnessMap = scaled(T[L.r], k);
      if (L?.stitch) { m.map = scaled(T.stitch, k); m.alphaTest = .32; m.polygonOffset = true; m.polygonOffsetFactor = -1; m.polygonOffsetUnits = -1; }
      if (n === 'lampw') { m.emissive.set(0xffe2b8); m.emissiveIntensity = 0; }
    }
    m.name = 'cabin_' + n; MAT.set(n, m); return m;
  };

  const cabin = new THREE.Group(); cabin.name = 'mustang-cabin'; const needles = {};
  gltf.scene.updateMatrixWorld(true); const meshes = []; gltf.scene.traverse(o => { if (o.isMesh) meshes.push(o); });
  for (const o of meshes) {
    const g = o.geometry; if (g.attributes.color) { g.setAttribute('cabinLight', g.attributes.color); g.deleteAttribute('color'); }
    let host = null; for (let p = o; p; p = p.parent) if (/^needle_/.test(p.name)) { host = p.name.match(/^needle_[a-z]+/)[0]; break; }
    const mesh = new THREE.Mesh(g, material(o.material)); mesh.name = 'cabin_' + (o.name || ''); mesh.matrixAutoUpdate = false; mesh.matrix.copy(o.matrixWorld);
    mesh.userData.car = true; mesh.userData.cabin = true; mesh.castShadow = mesh.receiveShadow = false; mesh.layers.set(CABIN_LAYER);
    if (mesh.material.transparent) mesh.renderOrder = mesh.material.name === 'cabin_lens' ? -1 : -2;   // before the window glass
    if (host) { const N = meta.needles[host]; if (!needles[host]) { const piv = new THREE.Group(); piv.name = host; piv.position.fromArray(N.pivot); piv.userData.axis = new THREE.Vector3().fromArray(N.axis).normalize(); needles[host] = piv; cabin.add(piv); }
      mesh.matrix.premultiply(new THREE.Matrix4().makeTranslation(-N.pivot[0], -N.pivot[1], -N.pivot[2])); needles[host].add(mesh); }
    else cabin.add(mesh);
  }

  // ---- instruments: printed ticks and needles share meta.cal
  const st = { power: false, rpm: 0, mph: 0, coolant: 0, fuel: 0, gear: 'P', odometer: null };
  const point = (id, dial, v) => { const c = meta.cal[dial], u = THREE.MathUtils.clamp((v - c.v0) / (c.v1 - c.v0), 0, 1), a = c.a0 + (c.a1 - c.a0) * u; needles[id].quaternion.setFromAxisAngle(needles[id].userData.axis, -THREE.MathUtils.degToRad(a)); };
  const DEMO = { coolant: 0, fuel: .75 };   // display values only, not read from the real car
  const api = {
    group: cabin, needles, meta, state: st, materials: MAT,
    set(p = {}) {
      Object.assign(st, p); const on = st.power;
      for (const [m, i] of lit) m.emissiveIntensity = on ? i : 0;
      point('needle_tach', 'tach', on ? st.rpm : 0); point('needle_speed', 'speed', on ? st.mph : 0);
      point('needle_coolant', 'coolant', on ? (p.coolant ?? (st.coolant || DEMO.coolant)) : 0); point('needle_fuel', 'fuel', on ? (p.fuel ?? (st.fuel || DEMO.fuel)) : 0);
      if (on) info.draw(st);
    },
  };
  api.set({});

  // ---- swap: warm the shaders first so the change never stalls a frame
  G.camera.layers.enable(CABIN_LAYER); if (G.refl?.camera) G.refl.camera.layers.enable(PLACEHOLDER_LAYER);
  const holder = new THREE.Group(); holder.add(cabin);
  try { await G.renderer.compileAsync(holder, G.camera, G.scene); } catch (e) {}
  car.traverse(o => { if (o.isMesh && !o.userData.cabin && PLACEHOLDER.test(o.name)) { o.layers.set(PLACEHOLDER_LAYER); o.userData.cabinPlaceholder = true; } });
  car.userData.cabin = cabin;
  if (car.userData.onCabin) car.userData.onCabin(cabin); else car.add(cabin);
  return api;
}

// 4.2-inch display and the separate gear strip, drawn only when a value changes
function makeInfo(aniso) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 780; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso;
  const F = '"Helvetica Neue", Arial, "Liberation Sans", sans-serif'; let key = '';
  const line = (y, a = .9) => { const l = g.createLinearGradient(60, 0, 820, 0); l.addColorStop(0, 'rgba(120,150,255,.25)'); l.addColorStop(.45, `rgba(225,232,255,${a})`); l.addColorStop(1, 'rgba(120,150,255,0)'); g.fillStyle = l; g.fillRect(60, y, 820, 5); };
  return { tex: t, draw(s) {
    const odo = s.odometer == null ? '------' : String(Math.round(s.odometer)).padStart(6, '0'), k = s.gear + odo; if (k === key) return; key = k;
    g.fillStyle = '#000'; g.fillRect(0, 0, 1024, 780); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#eef2ff';
    // compass-style menu glyph
    g.save(); g.translate(104, 66); g.strokeStyle = '#dfe6ff'; g.lineWidth = 6; g.strokeRect(-22, -17, 44, 34); g.fillStyle = '#dfe6ff'; for (const [x, y, r] of [[0, -34, 0], [0, 34, Math.PI], [-42, 0, -Math.PI / 2], [42, 0, Math.PI / 2]]) { g.save(); g.translate(x, y); g.rotate(r); g.beginPath(); g.moveTo(-14, 7); g.lineTo(14, 7); g.lineTo(0, -8); g.fill(); g.restore(); } g.restore();
    g.font = `500 62px ${F}`; g.fillText('Main Menu', 172, 68); line(112);
    g.fillStyle = '#eef2ff'; g.font = `400 53px ${F}`; ['Gauge Mode', 'Trip/Fuel', 'Track Apps\u2122', 'Driver Assist', 'Settings'].forEach((x, i) => g.fillText(x, 78, 160 + i * 70));
    g.strokeStyle = '#eef2ff'; g.lineWidth = 6; g.beginPath(); g.roundRect(62, 126, 800, 66, 10); g.stroke(); g.font = `400 58px ${F}`; g.fillText('>', 812, 160);
    line(490); g.fillStyle = '#eef2ff'; g.font = `400 50px ${F}`; g.fillText(odo, 70, 542); g.font = `400 40px ${F}`; g.fillText('mi', 78 + 6 * 28, 545);
    // gear strip occupies the lower band of the canvas
    g.textAlign = 'center'; g.font = `700 104px Montserrat, ${F}`; 'PRNDS'.split('').forEach((l, i) => { g.fillStyle = l === s.gear ? '#ffa22a' : '#e9edf6'; g.fillText(l, 190 + i * 161, 690); });
    t.needsUpdate = true;
  } };
}
