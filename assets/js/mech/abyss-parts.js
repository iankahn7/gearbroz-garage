// ABYSS (Ian's Mustang GT): how the car's surfaces divide into transforming parts.
// Car space: +x front, +y up, +z = car's left. Coordinates come from the garage's mustang.glb.
const AXLE_F = 1.36, AXLE_R = -1.38;
const side = c => (c.z >= 0 ? 'L' : 'R');

export function classifyMustang({ c, mesh, mat }) {
  const az = Math.abs(c.z);
  // wheels, tyres, brakes: by nearest axle and side
  if (/Wheel|Caliper|Gum/.test(mesh) || mat === 'gb_wheel' || mat === 'gb_tire' || mat === 'gb_caliper')
    return (c.x > 0 ? 'wheelF' : 'wheelR') + side(c);
  // cabin interior, floor pan, steering wheel, exhaust run under the car
  if (/^Cube\.?00[24]|^Circle_Black|^rUMPF\.?005/.test(mesh)) return 'cockpit';
  if (/^Cube\.?003/.test(mesh)) return 'rearcabin';
  if (/^rUMPF\.?002/.test(mesh) || (c.y < 0.40 && az < 0.80 && c.x > -1.95 && c.x < 1.75)) return 'floor';
  // front fascia: bumper, grille, headlights, lip, pony badge
  if (c.x > 1.78 && c.y < 0.86) return 'fascia' + side(c);
  // rear bumper, diffuser, exhaust tips
  if (c.x < -1.92 && c.y < 0.70) return 'rbumper' + side(c);
  // trunk lid, spoiler, taillight panel, rear badge
  if (c.x < -1.45 && c.y > 0.66 && az < 0.86) return 'trunk';
  // greenhouse: roof, pillars, all glass above the beltline
  if (c.y > 0.97 && c.x < 0.86 && c.x > -1.9) return c.x > -0.4 ? 'cabinF' : 'cabinB';
  // hood halves
  if (c.x > 0.62 && c.y > 0.80 && az < 0.70) return 'hood' + side(c);
  // front fenders (with the arch liners)
  if (c.x > 0.62) return 'fender' + side(c);
  // doors and mirrors
  if (c.x > -0.78) return 'door' + side(c);
  // rear quarters
  return 'quarter' + side(c);
}
// every threshold used above, so each cut is an exact straight seam
export const MUSTANG_CUTS = [
  { axis: 'z', v: 0 }, { axis: 'x', v: 1.78 }, { axis: 'x', v: 0.62 }, { axis: 'x', v: -0.78 }, { axis: 'x', v: -1.45 }, { axis: 'x', v: -1.92 }, { axis: 'x', v: 0.86 }, { axis: 'x', v: -1.9 },
  { axis: 'y', v: 0.86 }, { axis: 'y', v: 0.80 }, { axis: 'y', v: 0.97 }, { axis: 'y', v: 0.66 }, { axis: 'y', v: 0.70 },
  { axis: 'x', v: -0.4 }, { axis: 'z', v: 0.70 }, { axis: 'z', v: -0.70 }, { axis: 'z', v: 0.86 }, { axis: 'z', v: -0.86 }
];
export { AXLE_F, AXLE_R };
