// RONIN (Andre's BRZ): how the car's surfaces divide into transforming parts.
// Car space: +x front, +y up, +z = car's left. The BRZ is one mesh, so parts are found by material and position.
const side = c => (c.z >= 0 ? 'L' : 'R');
const WHEEL = new Set(['gb_tire', 'gb_rim', 'gb_disc', 'gb_caliper']);

export function classifyBRZ({ c, mat }) {
  const az = Math.abs(c.z);
  if (WHEEL.has(mat)) return (c.x > 0 ? 'wheelF' : 'wheelR') + side(c);
  // interior, engine bay and chassis surfaces (one dark material in this model)
  if (mat === 'gb_light_grey') {
    if (c.y < 0.32 && az < 0.78) return 'floor';
    if (az < 0.72 && c.x > -1.35 && c.x < 0.92 && c.y > 0.3) return 'cockpit';
  }
  if (c.y < 0.30 && az < 0.78 && c.x > -1.8 && c.x < 1.7) return 'floor';
  if (c.x > 1.70 && c.y < 0.80) return 'fascia' + side(c);
  if (c.x < -1.75 && c.y < 0.64) return 'rbumper' + side(c);
  if (c.x < -1.30 && c.y > 0.64 && az < 0.84) return 'trunk';
  if (c.y > 0.92 && c.x < 0.95 && c.x > -1.68) return c.x > -0.35 ? 'cabinF' : 'cabinB';
  if (c.x > 0.55 && c.y > 0.72 && az < 0.66) return 'hood' + side(c);
  if (c.x > 0.55) return 'fender' + side(c);
  if (c.x > -0.75) return 'door' + side(c);
  return 'quarter' + side(c);
}
export const BRZ_CUTS = [
  { axis: 'z', v: 0 }, { axis: 'x', v: 1.70 }, { axis: 'x', v: 0.55 }, { axis: 'x', v: -0.75 }, { axis: 'x', v: -1.30 }, { axis: 'x', v: -1.75 }, { axis: 'x', v: -0.35 }, { axis: 'x', v: 0.95 }, { axis: 'x', v: -1.68 },
  { axis: 'y', v: 0.80 }, { axis: 'y', v: 0.72 }, { axis: 'y', v: 0.92 }, { axis: 'y', v: 0.64 },
  { axis: 'z', v: 0.66 }, { axis: 'z', v: -0.66 }, { axis: 'z', v: 0.84 }, { axis: 'z', v: -0.84 }
];
