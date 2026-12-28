// Andre's BRZ: exterior materials. Kept apart from the Mustang's so neither car can restyle the other.
import * as THREE from 'three';
import { ceilingFill } from '/assets/js/explore/ceiling.js';

const DIR = '/assets/cabin-brz/';
let shared = null;
function weave() { // one carbon weave for every fitted part; stored coordinates count 24 mm / 256; the texture holds 16 tows across 32 mm, so every mip level stays even
  if (shared) return shared;
  const L = new THREE.TextureLoader(), t = (n, srgb) => { const x = L.load(DIR + n + '.webp?v=2'); x.wrapS = x.wrapT = THREE.RepeatWrapping; x.repeat.set(192, 192); x.anisotropy = 8; if (srgb) x.colorSpace = THREE.SRGBColorSpace; return x; };
  return shared = { n: t('carbon_n'), a: t('carbon_a', true) };
}

// the showroom floor is dark: parts that face down should not mirror the bright studio ground of the lighting image
const FLOOR = `#include <aomap_fragment>
  { vec3 fR = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); float fk = mix(.10, 1., smoothstep(-.30, .30, fR.y)); reflectedLight.indirectSpecular *= fk;
    #ifdef USE_CLEARCOAT
      vec3 cN = inverseTransformDirection(reflect(-geometryViewDir, geometryClearcoatNormal), viewMatrix); clearcoatSpecularIndirect *= mix(.10, 1., smoothstep(-.30, .30, cN.y));
    #endif
    vec3 fN = inverseTransformDirection(geometryNormal, viewMatrix); reflectedLight.indirectDiffuse *= mix(.35, 1., smoothstep(-.9, .2, fN.y)); }`;
const overFloor = (m, k = 1) => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', FLOOR + `\n  reflectedLight.indirectSpecular *= ${k.toFixed(3)};\n  #ifdef USE_CLEARCOAT\n    clearcoatSpecularIndirect *= ${k.toFixed(3)};\n  #endif`); }; m.customProgramCacheKey = () => 'overfloor' + k; return m; };

// white paint next to a dark floor: keep it bright, but stop the sills and lower doors from glowing
const overPaint = m => { m.onBeforeCompile = s => { ceilingFill(m, s); s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', `#include <aomap_fragment>
  { vec3 fN = inverseTransformDirection(geometryNormal, viewMatrix), fR = reflect(-geometryViewDir, geometryNormal); fR = inverseTransformDirection(fR, viewMatrix); float dn = smoothstep(-.55, .25, fN.y), dr = smoothstep(-.35, .12, fR.y);
    reflectedLight.indirectDiffuse *= mix(.42, 1., dn); reflectedLight.indirectSpecular *= mix(.18, 1., dr); clearcoatSpecularIndirect *= mix(.18, 1., dr); }`); }; m.customProgramCacheKey = () => 'gbpaint'; return m; };

// heat tint measured in metres back from the lip: burnt blue, violet, a narrow straw band, then bare steel
function tipMaterial() {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, metalness: 1, roughness: .13, envMapIntensity: 1.7, side: THREE.DoubleSide }); m.name = 'gb_tip'; m.defines = { ...m.defines, USE_UV: '' };
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
    float hs = vUv.x + .0012 * sin(vUv.y * 37.7) + .0008 * sin(vUv.y * 88.);
    vec3 steel = vec3(.66, .65, .63), straw = vec3(.78, .47, .15), violet = vec3(.26, .055, .36), blue = vec3(.012, .055, .52), edge = vec3(.010, .030, .30);
    vec3 heat = mix(edge, blue, smoothstep(.000, .007, hs)); heat = mix(heat, violet, smoothstep(.017, .0235, hs)); heat = mix(heat, straw, smoothstep(.0235, .0285, hs)); heat = mix(heat, steel, smoothstep(.029, .0375, hs));
    diffuseColor.rgb = heat;`).replace('#include <aomap_fragment>', FLOOR + `\n    reflectedLight.indirectSpecular += material.specularColor * .035;`); };
  m.customProgramCacheKey = () => 'gbtip'; return m;
}

// tinted glass: the outside mirrors the studio, the inside faces a dark cabin and mostly lets you look through
export const innerDark = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', `#include <aomap_fragment>
  #ifdef FLIP_SIDED
    bool inner = true; // two-sided transparent parts are drawn in two passes, back faces first
  #else
    bool inner = !gl_FrontFacing;
  #endif
  if (inner) { reflectedLight.indirectSpecular *= .004; clearcoatSpecularIndirect *= .004; }
  reflectedLight.indirectSpecular = min(reflectedLight.indirectSpecular, vec3(1.6)); clearcoatSpecularIndirect = min(clearcoatSpecularIndirect, vec3(1.6));`); }; m.customProgramCacheKey = () => 'gbglass'; return m; };

// window panes: make every pane's front the outside of the car, so the shader can tell the two faces apart
export function faceOut(o) { const g = o.geometry, P = g.attributes.position, N = g.attributes.normal, I = g.index, a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), m = new THREE.Vector3(), out = new THREE.Vector3(); const nm = new THREE.Matrix3().getNormalMatrix(o.matrixWorld);
  const ix = new (I.array.constructor)(I.array), nn = new Float32Array(P.count * 3), flip = new Uint8Array(P.count); for (let i = 0; i < I.count; i += 3) { const [p, q, r] = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; a.fromBufferAttribute(P, p).applyMatrix4(o.matrixWorld); b.fromBufferAttribute(P, q).applyMatrix4(o.matrixWorld); c.fromBufferAttribute(P, r).applyMatrix4(o.matrixWorld); m.copy(a).add(b).add(c).divideScalar(3); out.set(m.x - Math.min(.1, Math.max(-.9, m.x)), m.y - .82, m.z * .8); n.copy(b).sub(a).cross(c.clone().sub(a)); if (n.dot(out) < 0) { ix[i + 1] = r; ix[i + 2] = q; } for (const k of [p, q, r]) { m.fromBufferAttribute(N, k).applyMatrix3(nm); if (m.dot(out) < 0) flip[k] = 1; } }
  for (let k = 0; k < P.count; k++) { const s = flip[k] ? -1 : 1; nn[k * 3] = N.getX(k) * s; nn[k * 3 + 1] = N.getY(k) * s; nn[k * 3 + 2] = N.getZ(k) * s; } g.setIndex(new THREE.BufferAttribute(ix, 1)); g.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); }

export function dressBRZ(root, { paintMat, light }) {
  const P = o => new THREE.MeshPhysicalMaterial(o), S = o => new THREE.MeshStandardMaterial(o), D = THREE.DoubleSide, w = weave();
  const glass = (hex, op) => innerDark(P({ color: hex, metalness: 0, roughness: .05, transparent: true, opacity: op, depthWrite: false, side: D, clearcoat: 1, clearcoatRoughness: .05 }));
  const M = {
    gb_paint: Object.assign(overPaint(paintMat(0xe9ebee, .12, .24)), { clearcoatRoughness: .06 }),
    gb_jamb: P({ color: 0xc9ccd0, metalness: .08, roughness: .34, clearcoat: .6, side: D, envMapIntensity: .8 }),
    gb_windshield: glass(0x0b1118, .20), gb_glass: glass(0x05080c, .60), gb_lens: glass(0x10161f, .16), gb_smoke: glass(0x08090b, .45),
    gb_tire: S({ color: 0x0b0b0c, roughness: .92, envMapIntensity: .5 }),
    gb_rim: P({ color: 0x3a3d42, metalness: .85, roughness: .30, clearcoat: .5 }),
    gb_caliper: S({ color: 0x4a4d52, metalness: .6, roughness: .45 }), gb_disc: S({ color: 0x8b8e93, metalness: .9, roughness: .4 }),
    gb_trim: P({ color: 0x08090a, metalness: .1, roughness: .38, clearcoat: .4 }),
    gb_light_grey: S({ color: 0x0d0e10, roughness: .8 }), gb_lining: S({ color: 0x07080a, roughness: .95, side: D, envMapIntensity: .3, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 4000 }),
    gb_under: S({ color: 0x0a0b0c, roughness: .9, side: D, envMapIntensity: .35 }), gb_seal: S({ color: 0x050506, roughness: .85, side: D, envMapIntensity: .5 }),
    gb_metal: S({ color: 0xa8abb0, metalness: 1, roughness: .2 }), gb_plate: S({ color: 0x9a9da2, metalness: 1, roughness: .34, side: D }),
    gb_mirror: S({ color: 0x70767e, metalness: 1, roughness: .03, envMapIntensity: 1.1 }), gb_badge: P({ color: 0x0b2f86, metalness: .35, roughness: .22, clearcoat: 1 }),
    gb_lampdark: P({ color: 0x0b0c0e, metalness: .3, roughness: .32, clearcoat: .5, side: D }),
    gb_carbon: overFloor(P({ color: 0x1b1c1f, map: w.a, normalMap: w.n, normalScale: new THREE.Vector2(.55, .55), metalness: .45, roughness: .42, clearcoat: 1, clearcoatRoughness: .15, side: D }), .55),
    gb_steel: overFloor(P({ color: 0xb9b6b0, metalness: 1, roughness: .24, side: D })), gb_tip: tipMaterial(),
  };
  // lamps. "light" adds to the garage Lights button; the driver's own switches take these over while the car is being explored
  const lamp = (o, c, base, on) => light(P(o), c, base, on);
  M.gb_lamp = lamp({ color: 0xd6dbe2, metalness: .9, roughness: .12, clearcoat: 1 }, 0xdde9ff, .02, 5);
  M.gb_drl = lamp({ color: 0xb9c0ca, metalness: .2, roughness: .25, clearcoat: 1 }, 0xe8f0ff, .04, 4.5);
  M.gb_taillight = P({ color: 0x8a0009, metalness: 0, roughness: .06, clearcoat: 1, transparent: true, opacity: .62, depthWrite: false, envMapIntensity: 1.2, side: D });
  M.gb_tail = lamp({ color: 0x3a0004, roughness: .3 }, 0xff0a12, .10, 5);
  M.gb_brake = lamp({ color: 0x4a0106, roughness: .25, clearcoat: 1 }, 0xff0a12, .03, .03);
  M.gb_amber = lamp({ color: 0xd8560a, roughness: .25, clearcoat: 1, side: D }, 0xff6a00, .02, 1.6);
  M.gb_turnL = lamp({ color: 0x8a5a20, metalness: .3, roughness: .25 }, 0xff7a08, 0, 0); M.gb_turnR = lamp({ color: 0x8a5a20, metalness: .3, roughness: .25 }, 0xff7a08, 0, 0);
  M.gb_reverse = lamp({ color: 0xb8bcc4, metalness: .4, roughness: .2 }, 0xffffff, 0, 0);
  // the painted opening: daylight reaches it only as far as its door is open, and the map lights spill onto it
  { const uMap = { value: new THREE.Vector2() }, uOpen = { value: new THREE.Vector2() }, uJi = { value: new THREE.Matrix4() }; root.userData.jamb = { uMap, uOpen, uJi };
    for (const [j, wall] of [[M.gb_jamb, 1], [M.gb_seal, 1], [M.gb_plate, 0]]) { j.onBeforeCompile = s => { s.uniforms.uMap = uMap; s.uniforms.uOpen = uOpen; s.uniforms.uJi = uJi;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vJp; uniform mat4 uJi;').replace('#include <project_vertex>', '#include <project_vertex>\nvJp = (uJi * modelMatrix * vec4(transformed, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vJp; uniform vec2 uMap; uniform vec2 uOpen;').replace('#include <aomap_fragment>', `#include <aomap_fragment>
        { float trim = ${wall} == 1 ? 1. - smoothstep(.768, .774, abs(vJp.z)) : 0.; trim *= 1. - smoothstep(.80, .86, vJp.y); trim *= step(-1.2, vJp.x); vec3 jN = inverseTransformDirection(geometryNormal, viewMatrix); float jo = vJp.x < -1.3 ? .5 : vJp.z < 0. ? uOpen.x : uOpen.y; float jk = mix(.035, .72, jo) * mix(.45, 1., smoothstep(.30, 1.05, vJp.y)) * mix(.55, 1., smoothstep(-.7, .4, jN.y));
          reflectedLight.indirectDiffuse *= jk * mix(1., .05, trim); reflectedLight.indirectSpecular *= jk * mix(1., .25, trim);
          #ifdef USE_CLEARCOAT
            clearcoatSpecularIndirect *= jk * mix(1., .15, trim);
          #endif
          for (int i = 0; i < 2; i++) { vec3 d = vec3(-.046, 1.22, i == 0 ? -.058 : .058) - vJp; float r2 = dot(d, d); reflectedLight.indirectDiffuse += material.diffuseColor * mix(1., .05, trim) * vec3(1., .80, .56) * (i == 0 ? uMap.x : uMap.y) * .34 * saturate(dot(jN, d) / sqrt(r2)) / (.18 + r2); } }`); }; j.customProgramCacheKey = () => 'gbjamb' + wall; } }
  for (const [k, m] of Object.entries(M)) m.name = k; // part identities (MECH MODE splits by material)
  root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh || !M[o.material.name]) return; o.material = M[o.material.name]; if (/^gb_(glass|windshield)$/.test(o.material.name)) faceOut(o); });
  root.userData.materials = M; return M;
}
