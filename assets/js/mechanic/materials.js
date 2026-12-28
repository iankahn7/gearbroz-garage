// Surfaces for the engine models. Every part is a closed solid, and that is what makes real sections possible: where a cutting plane removes the near
// side of a solid, the inside of its far wall comes into view. Those pixels are drawn as the flat cut face instead: lit with the plane's own direction and
// finished like freshly machined metal. The cut is always exact, needs no extra drawing passes and works the same on hundreds of moving copies.
import * as THREE from 'three';

// colour, metalness, roughness, cast grain, colour on the cut face, classroom paint colour
export const KINDS = {
  cast: [0xaeb2b6, .82, .52, 1, 0xd5d8db, 0xc9352b], castX: [0x9da1a6, .8, .55, 1, 0xd0d3d6, 0xb5462f], machined: [0xcfd3d7, 1, .27, 0, 0xe2e4e6, 0x7aa0c8], forged: [0xa9a39b, .95, .36, .25, 0xd9d5cf, 0x4f7fd0], steel: [0xb4b8bd, 1, .33, 0, 0xdadde0, 0x4f7fd0], steelbright: [0xd6d9dc, 1, .2, 0, 0xe4e6e8, 0x7aa0c8],
  camsteel: [0xc3bfb8, 1, .25, 0, 0xdcd8d2, 0x3f9f6b], iron: [0x7f8083, .85, .5, .4, 0xb2b3b6, 0x6d7683], piston: [0xc9cbcd, .92, .34, .15, 0xe0e2e4, 0xd9b23c], forgedlight: [0xbfc3c7, .92, .38, .2, 0xdfe1e3, 0x8fb0a0], bronze: [0xb0843f, .95, .34, 0, 0xd8a656, 0xd08a2f], bearing: [0xb9b2a4, .95, .24, 0, 0xd7b06a, 0xd08a2f],
  valve: [0xc8ccd2, 1, .24, 0, 0xe0e3e6, 0x3e9bd6], valvex: [0xa79c90, 1, .33, 0, 0xd8cdbf, 0xc05a36], spring: [0x7f96b8, .95, .28, 0, 0xc8d3e2, 0x5e78c8], springblue: [0x2c5fb8, .5, .4, 0, 0x9fb4d8, 0x2c5fb8], chain: [0x8d8576, 1, .32, 0, 0xc9c1b2, 0x8d8576],
  plastic: [0x191b1e, .05, .55, .6, 0x3b3f45, 0x3a4048], plasticblack: [0x131417, .05, .5, .5, 0x33363c, 0x30343b], plasticlight: [0xb9a77c, 0, .5, .2, 0xd6c69a, 0xd6c69a], rubber: [0x101113, 0, .82, .3, 0x2a2c30, 0x2a2c30], gasket: [0x59606b, .7, .45, 0, 0x9aa3b0, 0x2f7f86], copper: [0xb86a3c, 1, .3, 0, 0xe39a63, 0xd07a3c], ceramic: [0xcdbf9f, 0, .85, .8, 0xe3d8bf, 0xe3d8bf],
  exhaust: [0x8f8378, 1, .42, .3, 0xc7bbae, 0xa15a3c], filter: [0xc4ccd6, .3, .4, 0, 0xc9ccd1, 0xc9ccd1], filterpaper: [0x6e5d43, 0, .85, .3, 0xa89066, 0xa89066], pleat: [0x8e2622, 0, .85, .2, 0xb5453f, 0xb5453f], pleatw: [0xd9d3c0, 0, .9, .2, 0xe8e2d0, 0xe8e2d0], wire: [0x1c1d20, .1, .55, 0, 0xc9824a, 0xc9824a], tankplastic: [0x25282c, 0, .6, .3, 0x4a4f56, 0x4a4f56],
  beltmark: [0x3d4148, 0, .7, 0, 0x3d4148, 0x3d4148],
  finmat: [0x7f858b, .8, .55, 0, 0xb0b5ba, 0xb0b5ba], caliper: [0x3b3e43, .55, .45, .3, 0x9a9da2, 0x9a9da2], glass: [0x20262c, .1, .08, 0, 0x7fa6b8, 0x7fa6b8], water: [0x1fb9d6, 0, .18, 0, 0x27c9e6, 0x27c9e6], oilfill: [0xd99a17, 0, .2, 0, 0xf0b428, 0xf0b428],
};

const VARY = /* glsl */`centroid varying vec3 vE; varying vec3 vL; varying float vI; flat varying vec3 vCamE;`;   // vCamE: the eye that is drawing, in engine space. Two eyes in a headset each need their own
const CUT = /* glsl */`
#define uCamE vCamE
uniform vec4 uPl0, uPl1; uniform float uNP; uniform float uPaint, uGhostK; uniform float uCut, uGhost, uSel, uGrain; uniform vec3 uHi, uCapA, uCapB; uniform mat3 uE2W;
bool gCap; vec3 gCapP, gCapN; float gCov, gBehind;
void sectionCut() { gCap = false; gCov = 1.; gBehind = 0.; if (uCut < .5 || uNP < .5) return;
  float d0 = dot(uPl0.xyz, vE) + uPl0.w, d1 = uNP > 1.5 ? dot(uPl1.xyz, vE) + uPl1.w : 1e4, d = min(d0, d1); float w = max(fwidth(d), 1e-4); gCov = clamp(.5 - d / w, 0., 1.); if (gCov < .02) discard; gBehind = -d;
  if (!gl_FrontFacing) { float c0 = dot(uPl0.xyz, uCamE) + uPl0.w, c1 = uNP > 1.5 ? dot(uPl1.xyz, uCamE) + uPl1.w : 1e4, t = 2.; vec3 n = uPl0.xyz; // where the sight line leaves the removed part
    if (d0 < 0. && c0 > 0.) t = c0 / (c0 - d0); if (uNP > 1.5 && d1 < 0. && c1 > 0.) { float t1 = c1 / (c1 - d1); if (t1 < t) { t = t1; n = uPl1.xyz; } }
    if (t < 1.) { gCap = true; gCapP = mix(uCamE, vE, t); gCapN = n; } else if (d < 0.) discard; } }`; // the back of a solid that no cut opened can never be seen
const NOISE = /* glsl */`
float h31(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vn(vec3 p) { vec3 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y), mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }`;

function patch(sh) {
  Object.assign(sh.uniforms, this.userData.u);
  sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>\n${VARY}\nuniform mat4 uW2E;`).replace('#include <project_vertex>', `#include <project_vertex>
    vec4 wE = vec4(transformed, 1.); vI = -1.;
    #ifdef USE_INSTANCING
      wE = instanceMatrix * wE; vI = float(gl_InstanceID);
    #endif
    vE = (uW2E * modelMatrix * wE).xyz; vL = position; vCamE = (uW2E * vec4(cameraPosition, 1.)).xyz;`);
  sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${VARY}\n${CUT}\n${NOISE}`)
    .replace('#include <clipping_planes_fragment>', `sectionCut();`)
    .replace('#include <color_fragment>', `#include <color_fragment>
      if (gCap) { diffuseColor.rgb = mix(uCapA, uCapB, uPaint); }`)
    .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
      float gN = uGrain > 0. ? vn(vL * 1.1) : .5; float lod = 1. - clamp(length(fwidth(vL)) * .55, 0., 1.);
      if (gCap) { roughnessFactor = mix(mix(.36, .30, step(.5, metalness)), .5, uPaint); } else roughnessFactor = clamp(roughnessFactor + (gN - .5) * .22 * uGrain * lod, .06, 1.);`)
    .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
      if (gCap) metalnessFactor *= mix(.86, .12, uPaint);`)
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      if (gCap) { vec3 nw = normalize(uE2W * gCapN); normal = normalize((viewMatrix * vec4(nw, 0.)).xyz); vec3 q = gCapP; float a = dot(q, abs(gCapN.x) > .5 ? vec3(0., .94, .34) : vec3(.94, .34, .1)); float fw = fwidth(a); normal = normalize(normal + (vec3(.6, .8, 0.) * sin(a * 5.2) * .035 + vec3(-.8, .6, 0.) * sin(a * 1.7 + 1.) * .02) * clamp(1. - fw * 1.2, 0., 1.) * (1. - uPaint * .8)); }
      else if (uGrain > 0. && lod > .02) { vec3 g = vec3(vn(vL * 1.1 + vec3(.4, 0., 0.)), vn(vL * 1.1 + vec3(0., .4, 0.)), vn(vL * 1.1 + vec3(0., 0., .4))) - gN; normal = normalize(normal - g * .42 * uGrain * lod); }`)
    .replace('#include <opaque_fragment>', `
      if (!gCap && uCut > .5 && uNP > .5) outgoingLight *= mix(1., .42, smoothstep(0., 120., gBehind));           // depth inside the opening
      float fr = 1. - abs(dot(normalize(normal), normalize(vViewPosition))); float on = (uSel < -.5 || abs(uSel - vI) < .5) ? 1. : 0.;
      outgoingLight += uHi * on * (gCap ? .55 : (.16 + 1.15 * pow(fr, 2.2)));
      if (gCap) outgoingLight = max(outgoingLight, diffuseColor.rgb * mix(.42, .62, uPaint));                          // cut faces stay readable from below too
      if (uGhost > .001) { if (!gCap && !gl_FrontFacing && uGhost > .6) discard; float e = pow(fr, 2.5); vec3 gc = mix(vec3(.08, .20, .34), vec3(.42, .72, 1.), e); outgoingLight = mix(outgoingLight, gCap ? outgoingLight : gc * (.35 + e * 1.3) + uHi * on * .5, uGhost); diffuseColor.a *= mix(1., gCap ? .82 : .014 * uGhostK + e * .30 * uGhostK + max(uHi.b, uHi.r) * on * .12, uGhost); }
      else diffuseColor.a *= gCov;
      #include <opaque_fragment>`);
}

export function makeMaterial(kind, shared, { mobile = false } = {}) {
  const k = KINDS[kind] || KINDS.steel, m = new THREE.MeshStandardMaterial({ color: k[0], metalness: k[1], roughness: k[2], side: THREE.FrontSide, envMapIntensity: 1 }); m.forceSinglePass = true;
  m.userData.u = { ...shared, uCut: { value: 1 }, uGhost: { value: 0 }, uSel: { value: -1 }, uGrain: { value: mobile ? 0 : k[3] }, uHi: { value: new THREE.Color(0, 0, 0) }, uCapA: { value: new THREE.Color(k[4]) }, uCapB: { value: new THREE.Color(k[5]) } };
  m.alphaToCoverage = true; m.onBeforeCompile = patch; m.customProgramCacheKey = () => 'gb-mechanic-2'; if (kind === 'water' || kind === 'oilfill') { m.polygonOffset = true; m.polygonOffsetFactor = -1.5; m.polygonOffsetUnits = -2; } return m;
}

// Burning, compressed and fresh gas. Same closed-solid trick, so a section shows the charge filling the cylinder up to the cut
export function gasMaterial(shared) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...shared, uGasCut: { value: 1 }, uTime: { value: 0 }, uAll: { value: 1 } },
    vertexShader: `attribute vec4 iCol; attribute vec3 iPlug; attribute vec3 iFl; varying vec4 vC; varying vec3 vP, vF, vN, vV; centroid varying vec3 vE; flat varying vec3 vCamE; uniform mat4 uW2E; void main() { vec4 w = modelMatrix * instanceMatrix * vec4(position, 1.); vE = (uW2E * w).xyz; vCamE = (uW2E * vec4(cameraPosition, 1.)).xyz; vC = iCol; vP = iPlug; vF = iFl; vec4 mv = viewMatrix * w; vV = -mv.xyz; vN = normalize((viewMatrix * vec4(mat3(modelMatrix) * (mat3(instanceMatrix) * normal), 0.)).xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `varying vec4 vC; varying vec3 vP, vF, vN, vV; centroid varying vec3 vE; flat varying vec3 vCamE; uniform vec4 uPl0, uPl1; uniform float uNP, uTime, uAll;
#define uCamE vCamE
${NOISE}
      vec4 burn(vec3 p) { float r = distance(p, vP), e = vF.x, n = vn(p * .11 + vec3(0., uTime * .6, 0.)) - .5, edge = e + n * e * .22, k = 1. - smoothstep(edge - 7., edge + 2., r); vec3 hot = mix(vec3(1., .20, .02), vec3(1., .56, .10), clamp(1. - r / max(e, 1.), 0., 1.)); vec3 c = mix(vC.rgb, hot * (.62 + vF.y * .75), k * step(.5, e)); float rim = step(.5, e) * exp(-pow((r - edge) / 3.2, 2.)) * vF.z; return vec4(c + vec3(1., .50, .12) * rim * 1.1, mix(vC.a, max(vC.a, .55 + .40 * vF.y), k * step(.5, e))); }
      void main() { float d0 = dot(uPl0.xyz, vE) + uPl0.w, d1 = uNP > 1.5 ? dot(uPl1.xyz, vE) + uPl1.w : 1e4; bool cut = uNP > .5; if (cut && min(d0, d1) > 0.) discard; vec3 p = vE; float a; 
        if (!gl_FrontFacing) { if (!cut) discard; float c0 = dot(uPl0.xyz, uCamE) + uPl0.w, c1 = uNP > 1.5 ? dot(uPl1.xyz, uCamE) + uPl1.w : 1e4, t = 2.; if (d0 < 0. && c0 > 0.) t = c0 / (c0 - d0); if (uNP > 1.5 && d1 < 0. && c1 > 0.) t = min(t, c1 / (c1 - d1)); if (t >= 1.) discard; p = mix(uCamE, vE, t); a = 1.; }
        else { float f = 1. - abs(dot(normalize(vN), normalize(vV))); a = .55 + .45 * f; }
        vec4 c = burn(p); if (c.a < .004) discard; gl_FragColor = vec4(c.rgb * (1. + (uAll - 1.) * .06), min(1., c.a * a * uAll)); }` });
}

// Which part is under the pointer: the same cut, painted as a number
export function pickMaterial() {
  return new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uId: { value: 0 }, uPl0: { value: new THREE.Vector4() }, uPl1: { value: new THREE.Vector4() }, uNP: { value: 0 }, uW2E: { value: new THREE.Matrix4() } },
    vertexShader: `varying vec3 vE; flat varying float vI; uniform mat4 uW2E; void main() { vec4 p = vec4(position, 1.); vI = 0.;\n#ifdef USE_INSTANCING\np = instanceMatrix * p; vI = float(gl_InstanceID);\n#endif\nvec4 w = modelMatrix * p; vE = (uW2E * w).xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying vec3 vE; flat varying float vI; uniform float uId, uNP; uniform vec4 uPl0, uPl1; void main() { if (uNP > .5) { float d = dot(uPl0.xyz, vE) + uPl0.w; if (uNP > 1.5) d = min(d, dot(uPl1.xyz, vE) + uPl1.w); if (d > 0.) discard; } gl_FragColor = vec4(mod(uId, 256.) / 255., floor(uId / 256.) / 255., mod(vI, 256.) / 255., 1.); }` });
}

// soft boxes for the reflections, built once. No pictures are downloaded
export function studio(renderer) {
  const s = new THREE.Scene(), box = (w, h, x, y, z, c, i) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  s.background = new THREE.Color(.17, .185, .21); box(8, 6, 1, 8, 1, 0xffffff, 4.2); box(4, 9, 9, 2.5, 5, 0xf4f8ff, 4.6); box(4, 9, -9, 3, 4, 0xfff4e8, 3.6); box(9, 2.4, 0, 3.6, -9, 0xcfe0ff, 3.4); box(9, 1.6, 0, 2.2, 9.5, 0xffffff, 2.6); box(16, 16, 0, -6, 0, 0x59626e, .55); box(1.4, 8, 7, 1, -7, 0xaccbff, 3.6);
  const g = new THREE.PMREMGenerator(renderer), t = g.fromScene(s, .035); g.dispose(); s.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); return t;
}
