// Ian's Mustang: finishes for the opening doors, on top of the garage's own Mustang materials. The paint, stripes and wheels stay as they were.
import * as THREE from 'three';
import { innerDark, faceOut } from '/assets/js/explore/brz-materials.js';

export function dressDoors(root, { paintMat, light }) {
  const P = o => new THREE.MeshPhysicalMaterial(o), S = o => new THREE.MeshStandardMaterial(o), D = THREE.DoubleSide, BLUE = 0x0b63e8;
  const M = {
    gb_doorpaint: P({ color: BLUE, metalness: .35, roughness: .40, clearcoat: .45, clearcoatRoughness: .25, side: D, envMapIntensity: .7 }), gb_jamb: P({ color: BLUE, metalness: .45, roughness: .32, clearcoat: .7, side: D, envMapIntensity: .9 }),
    gb_seal: S({ color: 0x050506, roughness: .85, side: D, envMapIntensity: .5 }), gb_inner: S({ color: 0x060607, roughness: .8, side: D, envMapIntensity: .4 }), gb_plate: S({ color: 0x9a9da2, metalness: 1, roughness: .34, side: D }),
    gb_mirror: S({ color: 0x70767e, metalness: 1, roughness: .03, envMapIntensity: 1.1 }),
  };
  // cabin glass: the same tint as before from outside, without the milky glare from inside
  const pane = innerDark(P({ color: 0x0b1118, metalness: 0, roughness: .02, transparent: true, opacity: .38, envMapIntensity: 1.4, depthWrite: false, side: D, clearcoat: 1 }));
  { const uMap = { value: new THREE.Vector2() }, uOpen = { value: new THREE.Vector2() }, uDay = { value: 1 }, uJi = { value: new THREE.Matrix4() }; root.userData.jamb = { uMap, uOpen, uDay, uJi };   // daylight reaches the opening only as far as its door is open; cabin lights spill onto it
    for (const [j, wall] of [[M.gb_jamb, 1], [M.gb_seal, 1], [M.gb_plate, 0], [M.gb_inner, 0]]) { j.onBeforeCompile = s => { Object.assign(s.uniforms, { uMap, uOpen, uDay, uJi });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vJp; uniform mat4 uJi;').replace('#include <project_vertex>', '#include <project_vertex>\nvJp = (uJi * modelMatrix * vec4(transformed, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vJp; uniform vec2 uMap; uniform vec2 uOpen; uniform float uDay;').replace('#include <aomap_fragment>', `#include <aomap_fragment>
        { float trim = ${wall} == 1 ? 1. - smoothstep(.790, .800, abs(vJp.z)) : 0.; vec3 jN = inverseTransformDirection(geometryNormal, viewMatrix); float jo = vJp.z < 0. ? uOpen.x : uOpen.y; float jk = mix(.03, .80, jo) * mix(.42, 1., smoothstep(.28, 1.05, vJp.y)) * mix(.55, 1., smoothstep(-.7, .4, jN.y)) * uDay;
          reflectedLight.indirectDiffuse *= jk * mix(1., .05, trim); reflectedLight.indirectSpecular *= jk * mix(1., .25, trim);
          #ifdef USE_CLEARCOAT
            clearcoatSpecularIndirect *= jk * mix(1., .15, trim);
          #endif
          for (int i = 0; i < 2; i++) { vec3 d = vec3(-.045, 1.31, i == 0 ? -.040 : .040) - vJp; float r2 = dot(d, d); reflectedLight.indirectDiffuse += material.diffuseColor * mix(1., .05, trim) * vec3(1., .86, .68) * (i == 0 ? uMap.x : uMap.y) * .40 * saturate(dot(jN, d) / sqrt(r2)) / (.18 + r2); } }`); }; j.customProgramCacheKey = () => 'musjamb' + wall; } }
  for (const [k, m] of Object.entries(M)) m.name = k;
  root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh) return; const n = o.material.name;
    if (M[n]) o.material = M[n];
    else if (/^gb_tail[LR]\d$/.test(n)) { M[n] ??= Object.assign(light(o.material, 0xff0205, .6, 5), { name: n }); o.material = M[n]; }
    else if (/^gb_amber[LR]$/.test(n)) { M[n] ??= Object.assign(light(o.material, 0xff6a00, .2, 2), { name: n }); o.material = M[n]; }
    else if (/^rUMPF001_WindowGlass/.test(o.name)) { o.material = pane; pane.name = 'gb_glass'; faceOut(o); }
    else if (/^Light_LED/.test(o.name)) M.material = o.material; });
  root.userData.materials = M; return M;
}
