// ABYSS choreography: brutal, loud, deliberate. Times in seconds; total 8.8 s.
// Bone weights: 0 = folded in the car, 1 = standing, 2 = hero stance.
const PI = Math.PI;
export const DURATION = 8.8;

export const BONES = {
  root:   [[2.0, 4.9, 0, 1, 'heavy'], [6.35, 7.4, 1, 2, 'settle']],
  spine:  [[3.3, 5.0, 0, 1, 'heavy'], [6.4, 7.5, 1, 2, 'settle']],
  chest:  [[3.5, 5.2, 0, 1, 'heavy'], [6.4, 7.5, 1, 2, 'settle']],
  neck:   [[4.9, 5.8, 0, 1, 'snap'], [7.1, 8.0, 1, 2, 'smooth']],
  head:   [[5.2, 6.2, 0, 1, 'snap'], [7.2, 8.2, 1, 2, 'smooth']],
  shoulderL: [[4.3, 5.4, 0, 1, 'lock'], [6.5, 7.4, 1, 2, 'settle']], shoulderR: [[4.4, 5.5, 0, 1, 'lock'], [6.5, 7.4, 1, 2, 'settle']],
  upperArmL: [[2.9, 4.5, 0, 1, 'heavy'], [6.5, 7.6, 1, 2, 'settle']], upperArmR: [[3.0, 4.6, 0, 1, 'heavy'], [6.5, 7.6, 1, 2, 'settle']],
  forearmL: [[3.3, 4.9, 0, 1, 'heavy'], [6.5, 7.6, 1, 2, 'settle']], forearmR: [[3.4, 5.0, 0, 1, 'heavy'], [6.5, 7.6, 1, 2, 'settle']],
  handL: [[3.9, 4.9, 0, 1, 'smooth'], [6.6, 7.4, 1, 2, 'settle']], handR: [[4.0, 5.0, 0, 1, 'smooth'], [6.6, 7.4, 1, 2, 'settle']],
  thighL: [[2.4, 4.3, 0, 1, 'heavy'], [6.4, 7.3, 1, 2, 'settle']], thighR: [[2.5, 4.4, 0, 1, 'heavy'], [6.4, 7.3, 1, 2, 'settle']],
  shinL: [[2.7, 4.4, 0, 1, 'heavy'], [6.4, 7.3, 1, 2, 'settle']], shinR: [[2.8, 4.5, 0, 1, 'heavy'], [6.4, 7.3, 1, 2, 'settle']],
  footL: [[3.4, 4.3, 0, 1, 'lock'], [6.4, 7.3, 1, 2, 'settle']], footR: [[3.5, 4.4, 0, 1, 'lock'], [6.4, 7.3, 1, 2, 'settle']],
  toeL: [[3.7, 4.3, 0, 1, 'lock']], toeR: [[3.8, 4.4, 0, 1, 'lock']]
};
// finger curl: 1 = tucked, .1 = open, .85 = fist
export const CURL = { L: [[0, 0, 1, 1], [4.2, 4.9, 1, .12, 'smooth'], [6.6, 7.2, .12, .85, 'snap']], R: [[0, 0, 1, 1], [4.3, 5.0, 1, .12, 'smooth'], [6.65, 7.25, .12, .85, 'snap']] };
// the stomp: root rises, then drives down into the hero stance
export const STOMP = { t0: 6.35, up: .2, peak: 6.62, hit: 6.92, settle: 7.5 };

const S = { L: 1, R: -1 };
// Part docking: where every car panel ends up, local to a skeleton bone in its standing pose.
// pop: small release movement in car space. hinge: car-space rotation (deg) about a point. travel: [start, end] of the move to the bone.
export const DOCKS = {};
for (const [s, k] of Object.entries(S)) {
  const o = s === 'L' ? 'R' : 'L';
  Object.assign(DOCKS, {
    ['fascia' + s]: { bone: 'chest', p: [.5, .1, .48 * k], r: [0, 0, 0], pop: [.1, -.02, .16 * k], popT: [1.15, 1.6], travel: [4.3, 5.7], lift: .5, close: { off: [.18, 0, .3 * k], t: [5.75, 6.25] } },
    ['hood' + s]: { bone: 'thigh' + s, p: [.25, -.5, .03 * k], r: [0, 0, -PI / 2], pop: [0, .05, 0], popT: [.95, 1.2], hinge: { p: [1.36, .95, .72 * k], axis: [1, 0, 0], deg: 70 * k, t: [1.2, 2.0] }, travel: [2.9, 4.3], lift: .7 },
    ['door' + s]: { bone: 'forearm' + s, p: [0, -.42, .27 * k], r: [0, 0, -PI / 2], pop: [0, 0, .05 * k], popT: [1.0, 1.25], hinge: { p: [.62, .6, 1.0 * k], axis: [0, 1, 0], deg: 65 * k, t: [1.3, 2.1] }, travel: [3.7, 5.1], lift: .4 },
    ['wheelF' + s]: { bone: 'shoulder' + s, p: [0, .02, .36 * k], r: [0, 0, 0], pop: [0, -.03, .06 * k], popT: [1.3, 1.6], spin: { turns: 3, t: [0.0, 2.6] }, travel: [4.0, 5.3], lift: .9 },
    ['fender' + s]: { bone: 'shoulder' + s, p: [-.16, .24, .06 * k], r: [0, 0, 0], pop: [0, .08, .07 * k], popT: [1.4, 1.9], travel: [4.1, 5.4], lift: .8 },
    ['wheelR' + s]: { bone: 'shin' + s, p: [-.06, -.4, .3 * k], r: [0, 0, 0], pop: [0, -.03, .06 * k], popT: [1.5, 1.8], spin: { turns: -3, t: [0.0, 2.8] }, travel: [2.7, 4.0], lift: .3 },
    ['quarter' + s]: { bone: 'shin' + s, p: [.16, -.42, -.07 * k], r: [0, 0, -PI / 2], pop: [-.05, .06, .08 * k], popT: [1.55, 2.0], travel: [2.8, 4.2], lift: .5 },
    ['rbumper' + s]: { bone: 'foot' + s, p: [.2, .02, .08 * k], r: [0, PI / 2 * k, 0], pop: [-.12, 0, .08 * k], popT: [1.7, 2.1], travel: [3.0, 4.2], lift: .3 },
  });
}
Object.assign(DOCKS, {
  trunk: { bone: 'root', p: [-.6, -.1, 0], r: [0, 0, .22], pop: [-.04, .08, 0], popT: [1.6, 2.0], hinge: { p: [-1.45, 1.0, 0], axis: [0, 0, 1], deg: -35, t: [2.0, 2.6] }, travel: [3.3, 4.7], lift: .6 },
  cabinF: { bone: 'chest', p: [-.6, .28, 0], r: [0, 0, PI / 2 - .2], pop: [.05, .14, 0], popT: [1.5, 2.1], travel: [3.9, 5.5], lift: 1.0 },
  cabinB: { bone: 'spine', p: [-.58, .3, 0], r: [0, 0, PI / 2 + .12], pop: [-.05, .12, 0], popT: [1.6, 2.2], travel: [3.6, 5.2], lift: .8 },
  // the floor pan and exhaust run stow into the chassis while still hidden under the body
  floor: { bone: 'root', stow: .9 },
  // seats, dash and rear interior sink into the chassis behind tinted glass before the doors open
  cockpit: { bone: 'root', stow: 1.3, sink: [.75, 1.3, .42] },
  rearcabin: { bone: 'root', stow: 1.3, sink: [.8, 1.3, .38] },
});

// Camera keys [t, position, target, fov]: forward sequence
export const CAM_FWD = [
  [0.0, null, null, null],
  [1.1, [4.3, .85, 2.9], [1.3, .6, .35], 30],
  [2.6, [5.6, .7, 5.0], [0, .9, 0], 34],
  [4.3, [7.6, 1.6, 6.2], [0, 2.0, 0], 40],
  [5.9, [7.6, 2.7, 6.8], [0, 2.6, 0], 40],
  [6.9, [7.0, .75, 5.2], [.2, 2.5, 0], 44],
  [8.8, [4.8, .85, 8.4], [0, 2.4, 0], 44]
];
// reverse sequence, evaluated on time running from DURATION back to 0
export const CAM_REV = [
  [8.8, null, null, null],
  [6.4, [7.0, 2.2, 5.0], [0, 2.3, 0], 38],
  [3.6, [6.0, 1.0, 5.2], [0, 1.1, 0], 34],
  [1.2, [4.6, .9, 3.2], [1.0, .6, .2], 31],
  [0.0, 'home', 'home', 'home']
];

// Sound and effect cues for the forward sequence. dir: which direction plays the cue (f, r, or both).
export const CUES = [
  { t: 0.0, a: 'engine', o: { dur: 1.5, low: 40, high: 135, gain: .55 }, dir: 'f' },
  { t: 0.15, fx: 'headlights', dir: 'f' }, { t: 0.2, fx: 'dim', dir: 'f' },
  { t: 0.95, a: 'clank', o: [.3, 1.3] }, { t: 1.0, a: 'clank', o: [.25, 1.6] }, { t: 1.15, a: 'clank', o: [.3, 1.1] },
  { t: 1.2, a: 'hydraulic', o: [.9, .25] }, { t: 1.3, a: 'servo', o: [.8, 380] }, { t: 1.5, a: 'clank', o: [.25, 1.4] }, { t: 1.6, fx: 'gap' },
  { t: 2.0, a: 'hydraulic', o: [1.2, .3] }, { t: 2.1, a: 'servo', o: [1.4, 260] }, { t: 2.4, a: 'vent', o: [1.2, .1] },
  { t: 2.9, a: 'servo', o: [1.2, 520] }, { t: 3.2, a: 'hydraulic', o: [1.0, .3] },
  { t: 4.0, a: 'lock', o: [.28], fx: 'sparks', at: 'rbumperL' }, { t: 4.1, a: 'lock', o: [.28], fx: 'sparks', at: 'rbumperR' },
  { t: 4.25, a: 'step', o: [.55], fx: 'touch' }, { t: 4.3, a: 'lock', o: [.25], fx: 'sparks', at: 'hoodL' },
  { t: 4.6, a: 'servo', o: [1.0, 640] }, { t: 4.9, a: 'charge', o: [1.4, .12] },
  { t: 5.05, a: 'lock', o: [.3], fx: 'sparks', at: 'doorL' }, { t: 5.15, a: 'lock', o: [.3], fx: 'sparks', at: 'doorR' },
  { t: 5.35, a: 'lock', o: [.35], fx: 'sparks', at: 'fenderL' }, { t: 5.45, a: 'lock', o: [.35], fx: 'sparks', at: 'fenderR' },
  { t: 5.5, a: 'hydraulic', o: [.7, .25] }, { t: 5.6, a: 'servo', o: [.6, 300] },
  { t: 6.05, fx: 'eyes', a: 'charge', o: [.5, .16] }, { t: 6.2, a: 'lock', o: [.4], fx: 'sparks', at: 'fasciaL' }, { t: 6.25, fx: 'sparks', at: 'fasciaR' },
  { t: 6.4, a: 'hydraulic', o: [.4, .35] },
  { t: 6.92, a: 'impact', o: [1.0], fx: 'stomp' },
  { t: 7.3, a: 'vent', o: [1.4, .14] }, { t: 7.55, a: 'lock', o: [.22] }, { t: 7.9, a: 'servo', o: [.5, 220] },
  // sci-fi layer: gear-shift chatter through each phase and a riser into the stomp
  { t: 0.9, a: 'cascade', o: [.55, { gain: .2, from: 1.4, to: 3 }] }, { t: 2.3, a: 'cascade', o: [1.6, { gain: .2, from: 1, to: 3.2, rate: 36, spread: 1 }] },
  { t: 2.2, a: 'riser', o: [1.6, .13] }, { t: 4.2, a: 'cascade', o: [1.5, { gain: .22, from: 1.6, to: 3.6, rate: 40, spread: 1 }] },
  { t: 5.4, a: 'riser', o: [1.45, .2] }, { t: 6.0, a: 'cascade', o: [.35, { gain: .2, from: 2.6, to: 3.4, rate: 50 }] }
];
export const CUES_REV = [
  { t: 8.7, a: 'servo', o: [.7, 300] }, { t: 8.4, a: 'hydraulic', o: [.8, .3] }, { t: 7.6, a: 'vent', o: [1.0, .12] },
  { t: 6.3, a: 'clank', o: [.3, 1.2] }, { t: 6.0, fx: 'eyesOff', a: 'servo', o: [.8, 480] }, { t: 5.5, a: 'hydraulic', o: [1.0, .3] },
  { t: 5.2, a: 'clank', o: [.3, 1.1] }, { t: 4.8, a: 'servo', o: [1.2, 360] }, { t: 4.3, a: 'step', o: [.5] }, { t: 4.0, a: 'hydraulic', o: [1.2, .3] },
  { t: 3.2, a: 'servo', o: [1.0, 260] }, { t: 2.6, a: 'hydraulic', o: [1.0, .25] }, { t: 2.0, a: 'clank', o: [.28, 1.3] },
  { t: 1.5, a: 'clank', o: [.3, 1.5] }, { t: 1.2, a: 'lock', o: [.3] }, { t: 1.0, a: 'clank', o: [.35, 1.0] },
  { t: 0.6, a: 'engine', o: { dur: 1.6, low: 36, high: 150, gain: .6 }, fx: 'headlights' }, { t: 0.3, fx: 'undim' },
  { t: 8.2, a: 'cascade', o: [.6, { gain: .2, from: 3.2, to: 1.8 }] }, { t: 5.6, a: 'cascade', o: [1.6, { gain: .22, from: 3.6, to: 1.2, rate: 38, spread: 1 }] },
  { t: 3.4, a: 'cascade', o: [1.2, { gain: .2, from: 3, to: 1.2 }] }, { t: 2.2, a: 'riser', o: [1.0, .12] }
];
