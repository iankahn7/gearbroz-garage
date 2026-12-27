// Light from the showroom ceiling on painted panels, faded in only while a visitor looks down into an engine bay.
// At zero (every other view) the paint is exactly what it was.
export function ceilingFill(mat, s) {
  s.uniforms.uCeil = mat.userData.uCeil ??= { value: 0 };
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vCw;').replace('#include <project_vertex>', '#include <project_vertex>\nvCw = (modelMatrix * vec4(transformed, 1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vCw; uniform float uCeil;').replace('#include <aomap_fragment>', `#include <aomap_fragment>
  if (uCeil > 0.) { vec3 kN = inverseTransformDirection(geometryNormal, viewMatrix), kR = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); float kt = (5.4 - vCw.y) / max(kR.y, .02); vec2 kq = vCw.xz + kR.xz * kt; float kb = kq.y - clamp(floor(kq.y / 1.25 + .5), -3., 3.) * 1.25, up = smoothstep(.02, .25, kR.y) * smoothstep(6.3, 5.5, abs(kq.x));
    reflectedLight.indirectDiffuse += material.diffuseColor * uCeil * .62 * smoothstep(-.15, 1., kN.y);
    #ifdef USE_CLEARCOAT
      clearcoatSpecularIndirect += vec3(uCeil * up * (.05 * exp(-kb * kb / .016) + .012 * smoothstep(4.3, 3.6, abs(kq.y))));
    #endif
  }`);
}
