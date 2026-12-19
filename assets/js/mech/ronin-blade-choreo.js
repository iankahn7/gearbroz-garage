// RONIN · DUAL BLADE choreography. Story time in seconds; a speed ramp (RATE) maps it to real time.
// Frames:  body  = the robot's facing (x forward, y up, z robot's left), origin on the floor under the car.
//          chest = RONIN's chest bone (x forward, y up, z left). Sword poses live here, so the torso carries the arms.
// A sword pose is { grip, dir, up, pole }: where the hand's grip centre is, where the blade points, the blade's flat
// normal, and which way the elbow should point. psi is the wrist's spin around the flat normal; rev flips the sword
// in the fingers into a reverse grip. Arms are solved by IK from these, so the hands always hold the handles.
// Right-side values are written out; the left side is mirrored unless the choreography breaks symmetry.
const PI = Math.PI;
const mir = p => p && ({ grip: [p.grip[0], p.grip[1], -p.grip[2]], dir: [p.dir[0], p.dir[1], -p.dir[2]], up: [-p.up[0], -p.up[1], p.up[2]], pole: [p.pole[0], p.pole[1], -p.pole[2]] });

// ---------- sword poses (right hand, chest space) ----------
const P = {
  // on the back: handle up behind the right shoulder, blade housing running down toward the left hip
  mount:   { grip: [-1.02, 1.06, -.6],  dir: [-.04, -.9, .42],  up: [1, 0, .05],    pole: [.15, .7, -.7] },
  pulled:  { grip: [-.7, 1.5, -.95],    dir: [-.3, -.55, .78],  up: [.9, -.3, .2],  pole: [-.1, .6, -.8] },
  over:    { grip: [-.05, 1.62, -1.25], dir: [-.55, .55, .62],  up: [.75, .55, .2], pole: [-.3, .35, -1] },
  vee:     { grip: [.42, 1.02, -1.62],  dir: [.25, .78, -.58],  up: [1, -.1, .2],   pole: [-.35, -.3, -1] },
  // spin planes lean out at the top and swing out at the back, so the blade passes outside the forearm
  spin:    { grip: [.78, .1, -1.95],  dir: [1, .02, .5],      up: [-.45, .34, .77],   pole: [-.35, -1, -.3] },
  eightA:  { grip: [.9, .22, -1.72],    dir: [1, .1, .5],       up: [-.45, -.34, .77],  pole: [-.3, -1, -.35] },
  eightB:  { grip: [.85, .18, -2.15],  dir: [1, -.1, .6],      up: [-.63, .2, .75],    pole: [-.3, -1, -.35] },
  cross:   { grip: [1.08, .3, -.5],     dir: [.42, .66, .62],   up: [1, -.25, -.4], pole: [-.25, -.75, -1] },
  whip:    { grip: [.62, .82, -2.2],     dir: [1, .1, .7],       up: [-.63, .28, .63],   pole: [-.1, -.45, -1] },
  // behind-the-back sweep (right sword only)
  sweep1:  { grip: [.1, -.25, -1.7],    dir: [-.6, -.05, -.8],  up: [0, 1, 0],      pole: [-.2, -.6, -1] },
  sweep2:  { grip: [-1.0, -.35, -.75],  dir: [-.25, -.05, 1],   up: [0, 1, 0],      pole: [-.6, -.3, -1] },
  // dir is where a forward grip would point; with rev = ±1 the blade lies back along the forearm
  revLow:  { grip: [.95, -.25, -1.5],   dir: [.85, .42, .4],    up: [0, .45, .9],   pole: [-.4, -.9, -.4] },
  windup:  { grip: [.48, 1.38, -1.12],  dir: [-.35, .78, -.52], up: [.85, .3, -.1], pole: [-.2, .2, -1] },
  slashMid:{ grip: [.98, .62, -.8],     dir: [1, .18, .08],     up: [.1, .9, -.3],  pole: [-.3, -.4, -1] },
  slash:   { grip: [1.05, -.3, -.3],    dir: [.3, -.9, .3],     up: [.9, .3, .05],  pole: [-.3, -.9, -.5] },
  // final stance: right blade thrust forward, left blade (reverse grip) laid back along the forearm
  standR:  { grip: [1.2, -.42, -.85], dir: [.9, .34, .1],   up: [0, .15, 1],    pole: [-.4, -1, -.3] },
  standL:  { grip: [.42, -.6, 1.3],     dir: [.85, .3, -.42],   up: [0, -.6, .8],   pole: [-.5, -1, .25] }
};

// sword pose timeline per hand: [story time, pose] (cubic through the poses)
const R_SEQ = [[0, 'mount'], [2.06, 'mount'], [2.2, 'pulled'], [2.32, 'over'], [2.5, 'vee'], [3.05, 'vee'], [3.3, 'spin'], [3.95, 'spin'],
  [4.12, 'eightA'], [4.3, 'eightB'], [4.48, 'eightA'], [4.62, 'cross'], [4.86, 'cross'], [5.05, 'whip'], [5.35, 'whip'],
  [5.5, 'sweep1'], [5.7, 'sweep2'], [5.86, 'sweep1'], [6.0, 'revLow'], [6.12, 'revLow'], [6.26, 'windup'], [6.33, 'slashMid'], [6.4, 'slash'], [6.55, 'slash'], [6.95, 'standR'], [8.6, 'standR']];
const L_SEQ = [[0, 'mount'], [2.06, 'mount'], [2.2, 'pulled'], [2.32, 'over'], [2.5, 'vee'], [3.05, 'vee'], [3.3, 'spin'], [3.95, 'spin'],
  [4.12, 'eightA'], [4.3, 'eightB'], [4.48, 'eightA'], [4.62, 'cross'], [4.86, 'cross'], [5.05, 'whip'], [5.35, 'whip'],
  [5.55, 'guardL'], [5.85, 'guardL'], [6.0, 'revLow'], [6.12, 'revLow'], [6.26, 'windup'], [6.33, 'slashMid'], [6.4, 'slash'], [6.55, 'slash'], [6.95, 'standL'], [8.6, 'standL']];
// left-hand poses that are not mirrors of the right
const L_ONLY = {
  guardL: { grip: [1.15, -.05, .95], dir: [.95, .35, -.15], up: [0, -.2, 1], pole: [-.3, -1, .45] },
  standL: P.standL
};
// the cross and the slash must cross, not mirror into each other: the left blade sits just behind the right
const L_TWEAK = { cross: { grip: [1.0, .26, .5] }, slash: { grip: [1.0, -.36, .32] }, whip: { grip: [.62, .86, 2.34] } };

function poseFor(side, name) {
  if (side === 'R') return P[name];
  if (L_ONLY[name]) return L_ONLY[name];
  const m = mir(P[name]); if (L_TWEAK[name]) Object.assign(m, L_TWEAK[name]); return m;
}
// a pose held across two keys eases to rest at both ends (no overshoot while it holds)
const swordTracks = (side, seq) => {
  const out = { grip: [], dir: [], up: [], pole: [] };
  seq.forEach(([t, n], i) => { const p = poseFor(side, n), hold = (seq[i - 1] && seq[i - 1][1] === n) || (seq[i + 1] && seq[i + 1][1] === n) || HOLD.has(n);
    for (const k of Object.keys(out)) out[k].push([t, p[k], hold ? 'h' : undefined]); });
  return out;
};
// poses that are extremes of a move (the arm stops there before reversing)
const HOLD = new Set(['mount', 'cross']);

const TURN = 2 * PI;
// wrist spin (right; the left spins the opposite way), grip flip and blade extension
const R_SCALAR = {
  // whole turns only: a pose's blade direction is meant literally once the spin settles
  psi: [[0, 0], [3.05, 0], [3.95, -2 * TURN, 'h'], [4.08, -2.08 * TURN], [4.62, -3 * TURN, 'h'], [5.05, -3 * TURN, 'h'], [5.4, -5 * TURN, 'h'], [8.6, -5 * TURN]],
  // a quick flip into reverse grip, back out for the slash; the left keeps the reverse grip into the final stance
  rev: [[0, 0], [5.92, 0, 'h'], [6.03, -1, 'h'], [6.1, -1, 'h'], [6.22, 0, 'h'], [8.6, 0]],
  ext: [[0, 0], [2.37, 0, 'h'], [2.6, 1, 'h'], [8.6, 1]],
  ik: [[0, 0], [1.66, 0, 'h'], [2.02, 1, 'h'], [8.6, 1]],
  emerge: [[0, 0], [1.1, 0, 'h'], [1.4, 1, 'h'], [8.6, 1]],
};
const L_SCALAR = {
  psi: R_SCALAR.psi.map(([t, v, f]) => [t, -v, f]),
  rev: [[0, 0], [5.92, 0, 'h'], [6.03, 1, 'h'], [6.1, 1, 'h'], [6.22, 0, 'h'], [6.98, 0, 'h'], [7.2, 1, 'h'], [8.6, 1]],
  ext: [[0, 0], [2.41, 0, 'h'], [2.64, 1, 'h'], [8.6, 1]],
  ik: R_SCALAR.ik, emerge: [[0, 0], [1.16, 0, 'h'], [1.46, 1, 'h'], [8.6, 1]]
};

// ---------- body ----------
// root offset (body frame) and absolute local rotations for the torso chain; feet are ankle targets in the body frame
const HERO_ROOT = [0, -.42, -.16];
export const DRAW = {
  end: 8.6, grab: { R: 2.06, L: 2.06 }, cam: true,
  tracks: {
    mix:      [[0, 0], [.45, 1, 'h'], [8.6, 1]],
    legIK:    [[0, 0], [.4, 1, 'h'], [8.6, 1]],
    'root.p': [[0, [0, 0, 0]], [.4, [.02, -.16, .1], 'h'], [1.0, [.02, -.14, 0]], [1.6, [0, -.06, 0], 'h'], [2.06, [-.04, -.04, 0]], [2.5, [.02, .02, 0], 'h'],
               [3.3, [0, -.06, 0]], [3.95, [0, -.04, -.03]], [4.62, [.06, -.06, 0], 'h'], [5.05, [0, -.04, .05]], [5.6, [-.05, -.12, .12]], [6.0, [0, -.08, 0]],
               [6.3, [-.08, .04, 0], 'h'], [6.44, [.12, -.24, 0]], [6.75, [.05, -.52, -.05], 'h'], [7.0, [.03, -.5, -.05], 'h'], [8.6, [.03, -.5, -.05]]],
    'root.r': [[0, HERO_ROOT], [.4, [0, -.42, -.14]], [1.6, [0, -.42, -.04], 'h'], [2.5, [0, -.42, .04], 'h'], [3.6, [0, -.5, 0]], [4.62, [0, -.42, -.02], 'h'],
               [5.2, [.04, -.3, -.04]], [5.65, [0, -.05, -.08]], [6.0, [0, -.42, -.06]], [6.3, [0, -.52, .06], 'h'], [6.44, [0, -.3, -.2]],
               [6.8, [0, -.78, -.22], 'h'], [8.6, [0, -.78, -.2]]],
    spine:    [[0, [0, -.16, -.14]], [.4, [0, 0, -.32], 'h'], [1.0, [0, 0, -.26]], [1.6, [0, 0, -.06], 'h'], [2.5, [0, 0, .08], 'h'], [3.6, [0, .12, -.04]],
               [4.0, [0, -.12, -.04]], [4.62, [0, 0, .02], 'h'], [5.2, [.06, .2, -.06]], [5.65, [0, .42, -.08]], [6.0, [0, 0, -.06]], [6.3, [0, -.1, .14], 'h'],
               [6.44, [0, .16, -.3]], [6.8, [0, .2, -.24], 'h'], [8.6, [0, .2, -.22]]],
    chest:    [[0, [0, -.1, -.06]], [.4, [0, 0, -.28], 'h'], [1.0, [0, 0, -.2]], [1.6, [0, 0, .02], 'h'], [2.5, [0, 0, .1], 'h'], [3.6, [.05, .1, 0]],
               [4.0, [-.05, -.1, 0]], [4.62, [0, 0, .04], 'h'], [5.2, [-.06, .16, 0]], [5.65, [0, .3, -.04]], [6.0, [0, 0, 0]], [6.3, [0, -.08, .12], 'h'],
               [6.44, [0, .12, -.22]], [6.8, [0, .16, -.12], 'h'], [8.6, [0, .16, -.1]]],
    neck:     [[0, [0, -.1, .08]], [.4, [0, 0, -.1], 'h'], [1.6, [0, 0, .02], 'h'], [6.44, [0, 0, .02]], [6.8, [0, 0, -.1], 'h'], [7.1, [0, 0, -.12], 'h'], [7.7, [0, 0, .04], 'h'], [8.6, [0, 0, .04]]],
    // head: down while it wakes, up as the eyes light; tracks the blades; lowered after the finisher, then slowly up to the camera
    head:     [[0, [0, .38, .02]], [.4, [0, .06, -.42], 'h'], [.7, [0, .04, -.4]], [1.4, [0, 0, .04], 'h'], [2.06, [0, -.1, .12]], [2.5, [0, 0, .1], 'h'],
               [3.6, [0, -.3, -.05]], [4.0, [0, .3, -.05]], [4.62, [0, 0, .02], 'h'], [5.4, [0, -.25, -.02]], [5.75, [0, -.55, -.05]], [6.0, [0, 0, 0]],
               [6.44, [0, -.18, -.18]], [6.8, [0, -.3, -.42], 'h'], [7.15, [0, -.3, -.42], 'h'], [7.9, [0, -.32, .1], 'h'], [8.6, [0, -.32, .1]]],
    // shoulder armour shifts into its combat position with a hard mechanical lock
    'sh.p':   [[0, [0, 0, 0]], [1.0, [0, 0, 0], 'h'], [1.18, [-.06, .09, .06], 'h'], [8.6, [-.06, .09, .06]]],
    'sh.r':   [[0, [0, 0, 0]], [1.0, [0, 0, 0], 'h'], [1.18, [.16, 0, -.08], 'h'], [8.6, [.16, 0, -.08]]],
    // feet (ankle targets, body frame) [x, y, z, yaw, flat]. The right foot steps in from the hero stance, both re-plant for the low stance
    footL:    [[0, [.29, .285, .763, 0, 0]], [.4, [.29, .285, .763, 0, 1], 'h'], [6.44, [.29, .285, .78, 0, 1], 'h'], [6.58, [-.2, .62, .86, .3, 1]], [6.72, [-.95, .285, .95, .55, 1], 'h'], [8.6, [-.95, .285, .95, .55, 1]]],
    footR:    [[0, [-1.417, .646, -.656, 0, 0]], [.08, [-1.3, .7, -.7, 0, .2]], [.24, [-.6, .75, -.76, -.05, .8]], [.4, [-.05, .285, -.68, -.1, 1], 'h'], [5.5, [-.05, .285, -.68, -.1, 1], 'h'],
               [5.62, [-.1, .5, -.86, -.15, 1]], [5.76, [-.3, .285, -.92, -.25, 1], 'h'], [6.44, [-.3, .285, -.92, -.25, 1], 'h'], [6.56, [.4, .7, -.9, -.3, 1]], [6.7, [1.0, .285, -.82, -.35, 1], 'h'], [8.6, [1.0, .285, -.82, -.35, 1]]],
    eye:      [[0, 1], [.3, .12, 'h'], [.8, .12, 'h'], [.95, 2.2], [1.25, 1.1, 'h'], [6.36, 1.1], [6.42, 2.0], [6.9, 1, 'h'], [7.6, 1.0], [7.85, 1.8], [8.2, 1.2, 'h'], [8.6, 1.2]],
    core:     [[0, 1], [.4, .4, 'h'], [1.0, .6], [2.36, 1.2], [2.6, 2.4], [3.2, 1.3, 'h'], [8.6, 1.3]],
    // fingers: open hands, then each finger flexes in turn, then they close on the handles
    curlL:    [[0, .82], [.5, .3, 'h'], [1.5, .3, 'h'], [1.85, .15, 'h'], [2.06, .98, 'h'], [8.6, .98]],
    curlR:    [[0, .82], [.5, .3, 'h'], [1.5, .3, 'h'], [1.85, .15, 'h'], [2.06, .98, 'h'], [8.6, .98]],
    flex:     [[0, 0], [.55, 0, 'h'], [.8, 1, 'h'], [1.45, 1, 'h'], [1.6, 0, 'h'], [8.6, 0]],
    trail:    [[0, 0], [2.6, 0, 'h'], [2.9, 1, 'h'], [6.26, 1], [6.38, 1.6, 'h'], [6.55, 1.4, 'h'], [7.3, 0, 'h'], [8.6, 0]],
    light:    [[0, 0], [2.37, 0], [2.6, 1], [8.6, 1]]
  },
  R: { ...swordTracks('R', R_SEQ), ...R_SCALAR },
  L: { ...swordTracks('L', L_SEQ), ...L_SCALAR },
  // playback speed: slow motion at ignition, a ramp through the cross and the whip, and on the finisher's impact
  rate: [[0, 1], [2.3, 1, 'h'], [2.4, .28, 'h'], [2.62, .28, 'h'], [2.78, 1, 'h'], [4.55, 1.05, 'h'], [4.66, .45, 'h'], [4.86, .45, 'h'], [4.98, 1.25, 'h'],
         [5.45, 1.2, 'h'], [5.6, 1, 'h'], [6.26, 1.1, 'h'], [6.34, .26, 'h'], [6.48, .26, 'h'], [6.62, 1, 'h'], [8.6, 1]],
  // camera: [story t, angle° around the robot (0 = in front, + toward its left), distance, height, look-at height, look-at z, fov]
  camera: [[0, 'from'], [.6, 18, 7.2, .6, 2.6, 0, 40], [1.7, 8, 6.4, .75, 2.95, 0, 40], [2.15, -30, 6.2, 1.4, 3.5, -1.0, 48], [2.62, -36, 5.8, 1.6, 3.7, -1.2, 50],
           [2.95, -25, 7.4, 1.5, 3.0, -.4, 50], [3.95, 22, 7.0, 1.2, 2.5, 0, 46], [4.62, 4, 6.3, 2.2, 3.2, 0, 46], [4.86, 0, 6.1, 2.3, 3.2, 0, 46],
           [5.3, 60, 7.0, 1.6, 2.5, 0, 46], [5.75, 135, 7.0, 1.8, 2.4, 0, 46], [6.15, 250, 7.2, 2.0, 2.6, 0, 48], [6.42, 292, 6.8, 1.3, 2.4, 0, 50],
           [7.0, 335, 7.0, 1.1, 2.0, 0, 46], [7.9, 402, 7.4, 1.05, 1.95, 0, 44], [8.6, 410, 7.4, 1.05, 1.95, 0, 44]],
  cues: [
    { t: .05, a: 'servo', o: [.6, 260, .07] }, { t: .1, a: 'hydraulic', o: [.5, .14] }, { t: .36, a: 'step', o: [.5] }, { t: .36, fx: 'dust', side: 'R' },
    { t: .85, a: 'charge', o: [.45, .12] }, { t: .92, fx: 'eyes' },
    { t: 1.0, a: 'servo', o: [.25, 700, .06] }, { t: 1.16, a: 'lock', o: [.28] },
    { t: 1.1, a: 'hydraulic', o: [.4, .2] }, { t: 1.12, a: 'servo', o: [.35, 520, .05] }, { t: 1.4, a: 'clank', o: [.3, 1.3] }, { t: 1.46, a: 'clank', o: [.26, 1.4] },
    { t: 1.7, a: 'servo', o: [.4, 380, .06] }, { t: 2.06, a: 'grip' }, { t: 2.12, a: 'whoosh', o: [.5, { gain: .3 }] },
    { t: 2.37, a: 'ignite', side: 'R' }, { t: 2.41, a: 'ignite', side: 'L' },
    { t: 4.72, a: 'clash' }, { t: 5.92, a: 'flip' }, { t: 6.14, a: 'flip' },
    { t: 5.95, a: 'riser', o: [.42, .22] }, { t: 6.27, a: 'whoosh', o: [.4, { gain: .42 }] }, { t: 6.38, a: 'finisher' },
    { t: 6.62, a: 'step', o: [.55] }, { t: 6.7, a: 'step', o: [.6] }, { t: 6.7, fx: 'dust', side: 'both' }, { t: 7.05, a: 'flip' },
    { t: 7.1, a: 'hydraulic', o: [.6, .12] }, { t: 7.25, a: 'servo', o: [.9, 300, .045] }, { t: 7.85, a: 'charge', o: [.35, .08] }
  ]
};

// ---------- sheath: an equally deliberate reverse flourish, from the combat stance back to the hero pose ----------
// built against the end of DRAW so it starts exactly where the combat idle is
const S_SEQ_R = [[0, 'standR'], [.5, 'spin'], [1.05, 'spin'], [1.3, 'vee'], [1.6, 'vee'], [1.8, 'over'], [1.95, 'pulled'], [2.12, 'mount'], [3.4, 'mount']];
const S_SEQ_L = [[0, 'standL'], [.5, 'spin'], [1.05, 'spin'], [1.3, 'vee'], [1.6, 'vee'], [1.8, 'over'], [1.95, 'pulled'], [2.12, 'mount'], [3.4, 'mount']];
const last = k => k[k.length - 1][1];
const holdFrom = (name, keys) => [[0, last(DRAW.tracks[name])], ...keys];
export const SHEATH = {
  end: 3.4, release: { R: 2.12, L: 2.12 }, cam: false,
  tracks: {
    mix: [[0, 1], [2.6, 1, 'h'], [3.4, 0, 'h']],
    legIK: [[0, 1], [2.6, 1, 'h'], [3.4, 0, 'h']],
    'root.p': holdFrom('root.p', [[.6, [0, -.06, 0], 'h'], [1.3, [0, .02, 0], 'h'], [2.12, [-.02, -.06, 0]], [2.5, [0, -.02, 0], 'h'], [3.4, [0, 0, 0]]]),
    'root.r': holdFrom('root.r', [[.6, [0, -.45, -.04], 'h'], [1.3, [0, -.42, .02], 'h'], [2.5, [0, -.42, -.08], 'h'], [3.4, HERO_ROOT]]),
    spine: holdFrom('spine', [[.6, [0, 0, -.04], 'h'], [1.3, [0, 0, .08], 'h'], [2.12, [0, 0, -.06]], [3.4, [0, -.16, -.14]]]),
    chest: holdFrom('chest', [[.6, [0, 0, 0], 'h'], [1.3, [0, 0, .1], 'h'], [2.12, [0, 0, -.04]], [3.4, [0, -.1, -.06]]]),
    neck: holdFrom('neck', [[.6, [0, 0, .02], 'h'], [3.4, [0, -.1, .08]]]),
    head: holdFrom('head', [[.6, [0, 0, .02], 'h'], [1.3, [0, 0, .14]], [1.7, [0, 0, .05], 'h'], [2.4, [0, .2, 0]], [3.4, [0, .38, .02]]]),
    'sh.p': holdFrom('sh.p', [[2.3, last(DRAW.tracks['sh.p']), 'h'], [2.6, [0, 0, 0], 'h'], [3.4, [0, 0, 0]]]),
    'sh.r': holdFrom('sh.r', [[2.3, last(DRAW.tracks['sh.r']), 'h'], [2.6, [0, 0, 0], 'h'], [3.4, [0, 0, 0]]]),
    footL: holdFrom('footL', [[.18, [-.5, .6, .9, .3, 1]], [.36, [.29, .285, .78, 0, 1], 'h'], [2.6, [.29, .285, .763, 0, 1], 'h'], [3.4, [.29, .285, .763, 0, 1]]]),
    footR: holdFrom('footR', [[.12, last(DRAW.tracks.footR), 'h'], [.26, [.45, .6, -.78, -.2, 1]], [.4, [-.05, .285, -.68, -.1, 1], 'h'], [2.5, [-.05, .285, -.68, -.1, 1], 'h'],
            [2.75, [-.8, .75, -.72, -.05, .7]], [3.0, [-1.417, .646, -.656, 0, 0], 'h'], [3.4, [-1.417, .646, -.656, 0, 0]]]),
    eye: [[0, 1.2], [1.6, 1.2], [1.8, 1.6], [2.3, 1, 'h'], [3.4, 1]],
    core: [[0, 1.3], [1.4, 1.3, 'h'], [1.7, .7], [3.4, 1]],
    curlL: [[0, .98], [2.12, .98, 'h'], [2.35, .5, 'h'], [3.4, .82]], curlR: [[0, .98], [2.12, .98, 'h'], [2.35, .5, 'h'], [3.4, .82]],
    flex: [[0, 0], [3.4, 0]],
    trail: [[0, 0], [.2, 1, 'h'], [1.2, 1, 'h'], [1.4, 0, 'h'], [3.4, 0]],
    light: [[0, 1], [1.32, 1, 'h'], [1.62, 0, 'h'], [3.4, 0]]
  },
  R: { ...swordTracks('R', S_SEQ_R), psi: [[0, last(R_SCALAR.psi)], [.42, last(R_SCALAR.psi), 'h'], [1.12, last(R_SCALAR.psi) - 2 * TURN, 'h'], [3.4, last(R_SCALAR.psi) - 2 * TURN]],
       rev: [[0, 0], [3.4, 0]], ext: [[0, 1], [1.34, 1, 'h'], [1.62, 0, 'h'], [3.4, 0]], ik: [[0, 1], [2.3, 1, 'h'], [2.85, 0, 'h'], [3.4, 0]], emerge: [[0, 1], [2.24, 1, 'h'], [2.55, 0, 'h'], [3.4, 0]] },
  L: { ...swordTracks('L', S_SEQ_L), psi: [[0, -last(R_SCALAR.psi)], [.42, -last(R_SCALAR.psi), 'h'], [1.12, -last(R_SCALAR.psi) + 2 * TURN, 'h'], [3.4, -last(R_SCALAR.psi) + 2 * TURN]],
       rev: [[0, 1], [.2, 1, 'h'], [.42, 0, 'h'], [3.4, 0]], ext: [[0, 1], [1.38, 1, 'h'], [1.66, 0, 'h'], [3.4, 0]], ik: [[0, 1], [2.3, 1, 'h'], [2.85, 0, 'h'], [3.4, 0]], emerge: [[0, 1], [2.28, 1, 'h'], [2.6, 0, 'h'], [3.4, 0]] },
  rate: [[0, 1], [3.4, 1]],
  cues: [
    { t: .05, a: 'servo', o: [.5, 420, .05] }, { t: .3, a: 'flip' }, { t: .36, a: 'step', o: [.4] }, { t: .4, a: 'step', o: [.45] },
    { t: 1.36, a: 'extinguish', side: 'R' }, { t: 1.4, a: 'extinguish', side: 'L' },
    { t: 1.75, a: 'whoosh', o: [.45, { gain: .22 }] }, { t: 2.12, a: 'grip' }, { t: 2.24, a: 'hydraulic', o: [.4, .18] }, { t: 2.5, a: 'lock', o: [.3] },
    { t: 2.75, a: 'step', o: [.4] }, { t: 3.0, a: 'vent', o: [.8, .08] }
  ]
};

export const BLADE_COLORS = { 'Electric blue': [.3, .62, 1], 'Crimson': [1, .12, .1], 'Emerald': [.18, 1, .45], 'Violet': [.62, .3, 1], 'Solar gold': [1, .72, .16], 'White': [.82, .9, 1] };
export const POSES = P;
