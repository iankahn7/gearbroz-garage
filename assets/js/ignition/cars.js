// Where things are on each car, in metres in the car's own space: x forward, y up from the floor, z toward the passenger side.
// Tips were measured on the garage models: centre of each opening, its radius, and a point a hand's width inside the pipe where the gas is let go.
export const CARS = {
  mustang: { name: 'Mustang GT', who: 'Ian', exhaust: 'Roush', flag: '🇺🇸', engine: [1.38, .72, 0], airbox: [1.72, .80, -.44], seat: -.40,
    tips: [{ p: [-2.27, .306, -.703], lip: -2.30, r: .046, bank: 0 }, { p: [-2.31, .306, -.5955], lip: -2.345, r: .046, bank: 0 }, { p: [-2.31, .306, .5955], lip: -2.345, r: .046, bank: 1 }, { p: [-2.27, .306, .703], lip: -2.30, r: .046, bank: 1 }],
    rear: -2.40, lamps: [[-2.27, .82, -.64, .24], [-2.27, .82, .64, .24]], bay: { lo: [.98, .40, -.42], hi: [1.80, .99, .42], pivot: [1.38, .52, 0] },
    // how it moves. V8 lengthwise on soft mounts: rolls against the crank, long lazy rock at idle
    move: { mount: 5.4, mountD: .16, idle: .00055, order: 1.5, roll: 1.15, body: .30, bodyHz: 1.9, bodyD: .24, tip: .0016, tipHz: 13, crank: .9 },
    cams: { rear34: [[-5.15, .52, 2.75], [-1.55, .56, .10], 32], rear: [[-6.1, .60, 0], [-1.6, .56, 0], 30], tip: [[-3.12, .44, 1.36], [-2.36, .325, .60], 34], ground: [[-4.35, .13, 1.15], [-2.0, .52, .28], 40], watch: [[-4.9, .46, .95], [-1.9, .52, .28], 34] } },
  brz: { name: 'Subaru BRZ', who: 'Andre', exhaust: 'MBRP', flag: '🇯🇵', engine: [1.22, .55, 0], airbox: [1.60, .68, -.24], seat: -.38,
    tips: [{ p: [-1.975, .2955, -.4475], lip: -2.07, r: .054, bank: 0 }, { p: [-1.975, .2955, .4475], lip: -2.07, r: .054, bank: 1 }],
    rear: -2.15, lamps: [[-1.95, .80, -.62, .22], [-1.95, .80, .62, .22]], bay: { lo: [.90, .34, -.40], hi: [1.62, .86, .40], pivot: [1.22, .50, 0] },
    // boxer: the pistons cancel each other, so little shake, quick and fine
    move: { mount: 8.2, mountD: .2, idle: .00030, order: 1, roll: .52, body: .13, bodyHz: 2.4, bodyD: .28, tip: .0010, tipHz: 17, crank: .6 },
    cams: { rear34: [[-4.75, .50, 2.55], [-1.35, .54, .08], 32], rear: [[-5.7, .58, 0], [-1.4, .54, 0], 30], tip: [[-2.92, .42, 1.12], [-2.08, .315, .44], 34], ground: [[-4.05, .13, 1.05], [-1.75, .50, .24], 40], watch: [[-4.6, .44, .85], [-1.65, .50, .22], 34] } },
};
// what the listener hears depends on where they stand. c: camera in car space
export function perspective(car, c, { hood = 0, seat = 0, open = 0, off = [0, 0, 0], fade = 1 } = {}) {
  const R = CARS[car], L = R.tips.filter(t => t.bank === 0), Q = R.tips.filter(t => t.bank === 1), mean = a => a.reduce((s, t) => [s[0] + (t.p[0] - .06) / a.length, s[1] + t.p[1] / a.length, s[2] + t.p[2] / a.length], [0, 0, 0]), add = p => [p[0] + off[0], p[1] + off[1], p[2] + off[2]], d = Math.hypot(c.x - .1, c.z) || 1, k = Math.min(1, Math.max(0, ((c.x - .1) / d + 1) / 2)), front = k * k * (3 - 2 * k), l = mean(L), r = mean(Q);
  return { front, tip: Math.min(Math.hypot(c.x - l[0], c.y - l[1], c.z - l[2]), Math.hypot(c.x - r[0], c.y - r[1], c.z - r[2])), hood, seat, open, fade, tips: [add(l), add(r)], engine: add(R.engine), airbox: add(R.airbox) };
}
