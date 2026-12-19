// RONIN choreography: fast, precise, fluid, aggressive. Times in seconds; total 7.4 s.
// Bone weights: 0 = folded in the car, 1 = standing, 2 = fighting stance.
const PI = Math.PI;
export const DURATION = 7.4;

export const BONES = {
  root:   [[1.5, 3.6, 0, 1, 'heavy'], [5.0, 6.1, 1, 2, 'settle']],
  spine:  [[2.4, 3.8, 0, 1, 'snap'], [5.0, 6.1, 1, 2, 'settle']],
  chest:  [[2.5, 3.9, 0, 1, 'snap'], [5.0, 6.1, 1, 2, 'settle']],
  neck:   [[3.5, 4.2, 0, 1, 'snap'], [5.5, 6.3, 1, 2, 'smooth']],
  head:   [[3.7, 4.4, 0, 1, 'snap'], [5.6, 6.4, 1, 2, 'smooth']],
  shoulderL: [[3.1, 3.9, 0, 1, 'lock'], [5.0, 6.0, 1, 2, 'settle']], shoulderR: [[3.15, 3.95, 0, 1, 'lock'], [5.0, 6.0, 1, 2, 'settle']],
  upperArmL: [[2.1, 3.4, 0, 1, 'snap'], [5.0, 6.0, 1, 2, 'settle']], upperArmR: [[2.15, 3.45, 0, 1, 'snap'], [5.0, 5.9, 1, 2, 'settle']],
  forearmL: [[2.4, 3.6, 0, 1, 'snap'], [5.0, 6.0, 1, 2, 'settle']], forearmR: [[2.45, 3.65, 0, 1, 'snap'], [5.05, 5.9, 1, 2, 'settle']],
  handL: [[2.9, 3.6, 0, 1, 'smooth'], [5.1, 5.9, 1, 2, 'settle']], handR: [[2.95, 3.65, 0, 1, 'smooth'], [5.1, 5.9, 1, 2, 'settle']],
  thighL: [[1.8, 3.2, 0, 1, 'snap'], [5.0, 5.9, 1, 2, 'settle']], thighR: [[1.85, 3.25, 0, 1, 'snap'], [5.0, 5.9, 1, 2, 'settle']],
  shinL: [[2.0, 3.3, 0, 1, 'snap'], [5.0, 5.9, 1, 2, 'settle']], shinR: [[2.05, 3.35, 0, 1, 'snap'], [5.0, 5.9, 1, 2, 'settle']],
  footL: [[2.6, 3.3, 0, 1, 'lock'], [5.0, 5.9, 1, 2, 'settle']], footR: [[2.65, 3.35, 0, 1, 'lock'], [5.0, 5.9, 1, 2, 'settle']],
  toeL: [[2.8, 3.3, 0, 1, 'lock']], toeR: [[2.85, 3.35, 0, 1, 'lock']]
};
export const CURL = { L: [[0, 0, 1, 1], [3.0, 3.6, 1, .1, 'snap'], [5.2, 5.6, .1, .9, 'snap']], R: [[0, 0, 1, 1], [3.05, 3.65, 1, .1, 'snap'], [5.15, 5.55, .1, .9, 'snap']] };
// a leap into the stance instead of a stomp
export const STOMP = { t0: 4.75, up: .55, peak: 5.12, hit: 5.45, settle: 6.1 };
// full turn while rising out of the car
export const SPIN = { t0: 1.9, t1: 3.7, turns: 1 };
// the sword is drawn after the landing: hilt first, then the blade extends and its edge ignites
export const SWORD = { t0: 6.05, t1: 6.75 };

const S = { L: 1, R: -1 };
export const DOCKS = {};
for (const [s, k] of Object.entries(S)) {
  Object.assign(DOCKS, {
    // headlights ride high on the chest, angled out
    ['fascia' + s]: { bone: 'chest', p: [.4, .36, .48 * k], r: [0, -.28 * k, 0], pop: [.1, -.02, .12 * k], popT: [.8, 1.2], travel: [3.1, 4.2], lift: .5, close: { off: [.14, 0, .22 * k], t: [4.2, 4.6] } },
    // hood halves flip up and sweep back into twin back fins
    ['hood' + s]: { bone: 'chest', p: [-.5, .32, .34 * k], r: [-.5 * k, 0, PI / 2 + .75], pop: [0, .04, 0], popT: [.6, .85], hinge: { p: [1.13, .85, .66 * k], axis: [1, 0, 0], deg: 75 * k, t: [.85, 1.5] }, travel: [2.9, 4.1], lift: .9 },
    // doors swing out, then armour the outer thighs
    ['door' + s]: { bone: 'thigh' + s, p: [.02, -.5, .2 * k], r: [0, 0, -PI / 2], pop: [0, 0, .05 * k], popT: [.7, .9], hinge: { p: [.55, .55, .96 * k], axis: [0, 1, 0], deg: 70 * k, t: [.95, 1.6] }, travel: [2.2, 3.4], lift: .5 },
    // low-profile shoulder caps from the front fenders
    ['fender' + s]: { bone: 'shoulder' + s, p: [-.04, .2, .08 * k], r: [0, 0, .25], pop: [0, .07, .06 * k], popT: [1.0, 1.4], travel: [3.0, 4.0], lift: .7 },
    // front wheels on the hips, rear wheels on the calves
    ['wheelF' + s]: { bone: 'root', p: [-.02, -.16, .64 * k], r: [0, 0, 0], pop: [0, -.03, .06 * k], popT: [1.0, 1.25], spin: { turns: 4, t: [0.0, 2.2] }, travel: [2.2, 3.4], lift: .6 },
    ['wheelR' + s]: { bone: 'shin' + s, p: [-.07, -.38, .25 * k], r: [0, 0, 0], pop: [0, -.03, .06 * k], popT: [1.1, 1.35], spin: { turns: -4, t: [0.0, 2.3] }, travel: [2.1, 3.2], lift: .3 },
    // rear quarters wrap the calves around the rear wheels
    ['quarter' + s]: { bone: 'shin' + s, p: [.09, -.42, .05 * k], r: [0, 0, -PI / 2], pop: [-.04, .05, .07 * k], popT: [1.1, 1.5], travel: [2.2, 3.3], lift: .4 },
    ['rbumper' + s]: { bone: 'foot' + s, p: [.16, .02, .05 * k], r: [0, PI / 2 * k, 0], pop: [-.1, 0, .07 * k], popT: [1.2, 1.5], travel: [2.3, 3.4], lift: .3 },
  });
}
Object.assign(DOCKS, {
  // ducktail and taillights as a rear tail plate
  trunk: { bone: 'root', p: [-.55, -.06, 0], r: [0, 0, .32], pop: [-.04, .07, 0], popT: [1.2, 1.5], hinge: { p: [-1.3, .95, 0], axis: [0, 0, 1], deg: -32, t: [1.5, 2.0] }, travel: [2.5, 3.7], lift: .6 },
  cabinF: { bone: 'chest', p: [-.5, .16, 0], r: [0, 0, PI / 2 - .22], pop: [.04, .12, 0], popT: [1.1, 1.6], travel: [2.9, 4.2], lift: .9 },
  cabinB: { bone: 'spine', p: [-.46, .32, 0], r: [0, 0, PI / 2 + .1], pop: [-.04, .1, 0], popT: [1.2, 1.7], travel: [2.7, 4.0], lift: .7 },
  floor: { bone: 'root', stow: .7 },
  cockpit: { bone: 'root', stow: 1.0, sink: [.5, 1.0, .4] },
});

export const CAM_FWD = [
  [0.0, null, null, null],
  [0.9, [3.9, .8, 2.7], [1.2, .55, .3], 30],
  [2.0, [5.8, .8, 4.6], [0, .9, 0], 36],
  [3.4, [7.2, 1.8, 5.2], [0, 2.0, 0], 40],
  [4.6, [6.8, 2.4, 6.6], [0, 2.4, 0], 40],
  [5.5, [6.4, .7, 4.8], [.2, 2.2, 0], 44],
  [7.4, [3.2, .9, 8.2], [0, 2.2, 0], 44]
];
export const CAM_REV = [
  [7.4, null, null, null],
  [5.2, [7.0, 2.0, 5.2], [0, 2.2, 0], 40],
  [3.0, [6.0, 1.0, 5.0], [0, 1.1, 0], 36],
  [1.0, [4.4, .85, 3.0], [1.0, .55, .2], 31],
  [0.0, 'home', 'home', 'home']
];

export const CUES = [
  { t: 0.0, a: 'engine', o: { dur: 1.2, low: 55, high: 210, gain: .45 }, dir: 'f' },
  { t: 0.55, a: 'cascade', o: [.5, { gain: .2, from: 1.6, to: 3.4 }] }, { t: .6, a: 'clank', o: [.25, 1.6] }, { t: .75, a: 'clank', o: [.22, 1.9] },
  { t: 0.9, a: 'servo', o: [.6, 520] }, { t: 1.0, a: 'hydraulic', o: [.6, .22] },
  { t: 1.5, a: 'riser', o: [1.2, .16] }, { t: 1.8, a: 'cascade', o: [1.4, { gain: .22, from: 1.2, to: 3.6, rate: 40, spread: 1 }] },
  { t: 2.0, a: 'servo', o: [1.1, 640] }, { t: 2.3, a: 'vent', o: [.8, .1] },
  { t: 3.25, a: 'step', o: [.4], fx: 'touch' },
  { t: 3.4, a: 'cascade', o: [.9, { gain: .2, from: 2, to: 3.8, rate: 44 }] }, { t: 3.6, a: 'charge', o: [.9, .12] },
  { t: 4.3, fx: 'eyes', a: 'charge', o: [.4, .16] },
  { t: 4.55, a: 'riser', o: [.6, .18] }, { t: 4.8, a: 'whoosh', o: [.5, { gain: .22 }] },
  { t: 5.45, a: 'impact', o: [.8], fx: 'stomp' }, { t: 5.5, a: 'cascade', o: [.35, { gain: .2, from: 2.6, to: 3.2, rate: 50 }] },
  { t: 6.1, a: 'lock', o: [.25] }, { t: 6.4, a: 'vent', o: [1.0, .12] },
  { t: 6.05, a: 'charge', o: [.6, .14] }, { t: 6.2, a: 'whoosh', o: [.45, { gain: .26, pan: .3 }] }, { t: 6.6, a: 'clang', o: [.34, 2.4, .2], fx: 'blade' }, { t: 6.62, a: 'cascade', o: [.3, { gain: .14, from: 3.0, to: 3.8, rate: 60 }] }
];
export const CUES_REV = [
  { t: 6.7, a: 'whoosh', o: [.4, { gain: .2 }] }, { t: 6.3, a: 'clank', o: [.25, 2.2] },
  { t: 7.3, a: 'servo', o: [.6, 420] }, { t: 6.9, a: 'cascade', o: [.6, { gain: .2, from: 3.2, to: 1.8 }] },
  { t: 5.4, a: 'hydraulic', o: [.6, .3] }, { t: 4.4, fx: 'eyesOff', a: 'servo', o: [.6, 560] },
  { t: 4.0, a: 'cascade', o: [1.4, { gain: .22, from: 3.4, to: 1.3, rate: 40, spread: 1 }] }, { t: 3.3, a: 'step', o: [.4] },
  { t: 2.6, a: 'riser', o: [1.0, .14] }, { t: 1.6, a: 'cascade', o: [.6, { gain: .2, from: 2.8, to: 1.4 }] },
  { t: 1.2, a: 'lock', o: [.3] }, { t: .8, a: 'clank', o: [.3, 1.2] },
  { t: 0.55, a: 'engine', o: { dur: 1.3, low: 50, high: 230, gain: .5 }, fx: 'headlights' }
];
