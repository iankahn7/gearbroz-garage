// MechRig for RONIN (Andre's BRZ): the same mechanical vocabulary as ABYSS, rebuilt lighter.
// Slimmer carbon-fibre limbs, low-profile shoulders, a flat-four "boxer" energy core and a sleek helmet.
import * as THREE from 'three';
import { AbyssRig, boneTable, E, V } from './abyss-rig.js';
import { plate, profile, drum, ring, rod, bolt, Kit } from './mech-geo.js';
const PI = Math.PI;

function carbonTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  x.fillStyle = '#0c0d0f'; x.fillRect(0, 0, 128, 128);
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const g = x.createLinearGradient(i * 16, j * 16, i * 16 + 16, j * 16 + 16), on = (i + j) % 2;
    g.addColorStop(0, on ? '#24272c' : '#131417'); g.addColorStop(1, on ? '#141518' : '#272a30'); x.fillStyle = g; x.fillRect(i * 16, j * 16, 16, 16); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 6); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
export function roninMaterials(paint) {
  return {
    titan: new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: carbonTexture(), metalness: .25, roughness: .32, clearcoat: 1, clearcoatRoughness: .12 }),
    gun: new THREE.MeshPhysicalMaterial({ color: 0x2d3036, metalness: .85, roughness: .3 }),
    chrome: new THREE.MeshPhysicalMaterial({ color: 0xc4c9d1, metalness: 1, roughness: .18, envMapIntensity: .55 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x0b0b0c, roughness: .8 }),
    visor: new THREE.MeshPhysicalMaterial({ color: 0x050506, metalness: .5, roughness: .06, clearcoat: 1 }),
    accent: new THREE.MeshPhysicalMaterial({ color: 0xc8101c, metalness: .2, roughness: .3, clearcoat: 1 }),
    eye: new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .18, .14).multiplyScalar(6) }),
    core: new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .25, .12).multiplyScalar(1.5) }),
    blade: new THREE.MeshPhysicalMaterial({ color: 0x9aa0a8, metalness: 1, roughness: .14, clearcoat: 1, clearcoatRoughness: .05, envMapIntensity: .9 }),
    bladeDark: new THREE.MeshPhysicalMaterial({ color: 0x15161a, metalness: .9, roughness: .22, clearcoat: 1 }),
    edge: new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .12, .08).multiplyScalar(5), toneMapped: true }),
    wrap: new THREE.MeshStandardMaterial({ color: 0x141416, roughness: .7 }),
    paint
  };
}

// RONIN's blade: an original mech katana. Curved steel with a dark spine, a red-hot energy edge and a channel of light
// down the fuller, a stepped hexagonal guard with vent fins, and a wrapped grip. Built along +Y from the guard.
function bladeShape(L, w0, w1, curve) {
  const sp = [], ed = []; const N = 18;
  for (let i = 0; i <= N; i++) { const u = i / N, y = u * L, bend = curve * u * u, w = w0 + (w1 - w0) * u;
    sp.push([bend, y]); ed.push([bend + w * (u > .86 ? (1 - u) / .14 : 1), y]); }
  const tip = [curve + .0, L + .18];
  return { spine: sp, edge: ed, tip };
}
function sword() {
  const L = 2.5, S = bladeShape(L, .2, .14, -.22), g = new THREE.Group(), blade = new THREE.Group(), hilt = new Kit(), bk = new Kit();
  // blade body (steel) and spine (dark) as two extruded outlines
  const body = [...S.spine.map(([x, y]) => [x + .045, y]), S.tip, ...[...S.edge].reverse().map(([x, y]) => [x - .0, y])].map(([x, y]) => [x, y]);
  bk.add('blade', profile([...S.spine.map(([x, y]) => [x + .04, y]), S.tip, ...[...S.edge].reverse()].reverse(), .045, .012))
    .add('bladeDark', profile([...S.spine.map(([x, y]) => [x, y]), S.tip, ...[...S.spine].reverse().map(([x, y]) => [x + .05, y])], .062, .01))
    // glowing cutting edge, a hair proud of the steel on both faces
    .add('edge', profile([...S.edge.map(([x, y]) => [x + .006, y]), [S.tip[0] + .004, S.tip[1] + .004], ...[...S.edge].reverse().map(([x, y]) => [x - .026, y])], .05, 0))
    // light channel down the fuller, both faces
    .add('edge', profile([...S.spine.slice(1, 15).map(([x, y]) => [x + .085, y]), ...S.spine.slice(1, 15).reverse().map(([x, y]) => [x + .1, y])], .056, 0));
  bk.build(MATS, blade); blade.traverse(o => { if (o.isMesh) o.userData.mech = 'sword'; });
  // habaki collar, stepped hexagonal guard with swept vent fins, wrapped grip, pommel
  hilt.add('chrome', plate(.2, .09, .09, { cut: .02, bevel: .01 }), { p: [.06, .02, 0] })
    .add('gun', drum(.2, .05, 6), { p: [.06, -.06, 0] }).add('accent', drum(.16, .07, 6), { p: [.06, -.06, 0], r: [0, PI / 6, 0] })
    .add('chrome', ring(.205, .02, .03, 6), { p: [.06, -.06, 0] });
  for (const k of [1, -1]) hilt.add('accent', profile([[0, 0], [.2, .05], [.32, .2], [.22, .12], [0, .06]], .03, .006), { p: [.06 + k * .14, -.07, 0], r: [0, k > 0 ? 0 : PI, 0] });
  hilt.add('wrap', rod(.042, .5, 10), { p: [.06, -.34, 0] });
  for (let i = 0; i < 6; i++) hilt.add('accent', ring(.046, .01, .018, 10), { p: [.06, -.13 - i * .085, 0] });
  hilt.add('chrome', drum(.052, .07, 12), { p: [.06, -.62, 0] }).add('edge', rod(.018, .02, 8), { p: [.06, -.665, 0] });
  hilt.build(MATS, g); g.add(blade);
  const tip = new THREE.Object3D(); tip.position.set(S.tip[0], S.tip[1], 0); blade.add(tip);
  return { g, blade, tip };
}
let MATS = null;

export class RoninRig extends AbyssRig {
  table() {
    const T = boneTable(), set = (n, k, pos, rot) => { if (pos) T[n][k][0] = pos; if (rot) T[n][k][1] = rot; };
    // low-profile shoulders, a longer stride and an asymmetric fighting stance for the hero pose
    set('shoulderL', 'stand', V(0, .34, .94)); set('shoulderR', 'stand', V(0, .34, -.94));
    set('shoulderL', 'hero', V(0, .34, .96)); set('shoulderR', 'hero', V(0, .34, -.96));
    set('root', 'stand', V(0, 2.12, 0)); set('root', 'hero', V(-.08, 1.78, 0), E(0, -.42, -.16));
    set('spine', 'hero', null, E(0, -.16, -.14)); set('chest', 'hero', null, E(0, -.1, -.06)); set('head', 'hero', null, E(0, .38, .02)); set('neck', 'hero', null, E(0, -.1, .08));
    set('thighL', 'hero', null, E(-.18, 0, .95)); set('shinL', 'hero', null, E(0, 0, -1.15)); set('footL', 'hero', null, E(.12, 0, .22));
    set('thighR', 'hero', null, E(.16, 0, -.42)); set('shinR', 'hero', null, E(0, 0, -.62)); set('footR', 'hero', null, E(-.08, 0, 1.0));
    // right arm low at the side, the sword angled down and forward in a ready guard
    set('upperArmR', 'hero', null, E(.3, 0, .5)); set('forearmR', 'hero', null, E(.1, 0, .7)); set('handR', 'hero', null, E(0, 0, .2));
    set('upperArmL', 'hero', null, E(-.5, 0, -.35)); set('forearmL', 'hero', null, E(-.1, 0, .75)); set('handL', 'hero', null, E(0, 0, .1));
    return T;
  }
  build() {
    super.build();
    const B = this.bones, M = this.mats;
    // lighter frame: slim the limbs and torso
    const slim = { thighL: [.78, .78], thighR: [.78, .78], shinL: [.78, .8], shinR: [.78, .8], upperArmL: [.78, .78], upperArmR: [.78, .78], forearmL: [.8, .78], forearmR: [.8, .78], chest: [.92, .86], root: [.9, .84], shoulderL: [.8, .8], shoulderR: [.8, .8] };
    for (const [n, [sx, sz]] of Object.entries(slim)) for (const o of B[n].children) if (o.isMesh) o.scale.set(sx, 1, sz);
    // swap the V8 for a flat-four boxer core: two opposed glowing cylinders across the chest
    for (const o of [...B.chest.children]) if (o.isMesh && o.userData.mech === 'core') o.removeFromParent();
    const core = new Kit();
    for (const k of [1, -1]) core.add('core', rod(.055, .2, 16), { p: [.34, .2, k * .16], r: [PI / 2, 0, 0] }).add('chrome', ring(.065, .012, .03, 16), { p: [.34, .2, k * .27], r: [PI / 2, 0, 0] });
    core.add('gun', drum(.07, .14, 16), { p: [.34, .2, 0], r: [PI / 2, 0, 0] }).add('accent', plate(.5, .05, .04, { cut: .02 }), { p: [.32, -.06, 0], r: [0, PI / 2, 0] });
    core.build(M, B.chest);
    // racing-red accent stripes on the thighs and forearms
    for (const s of ['L', 'R']) { new Kit().add('accent', plate(.05, .6, .2, { cut: .02 }), { p: [.12, -.5, 0] }).build(M, B['thigh' + s]);
      new Kit().add('accent', plate(.05, .5, .18, { cut: .02 }), { p: [.14, -.42, 0] }).build(M, B['forearm' + s]); }
    this.buildSword();
  }
  // RONIN's sword sits in the right fist; setSword(0..1) draws it: the hilt appears, then the blade extends and ignites
  buildSword() {
    MATS = this.mats; const { g, blade, tip } = sword(); MATS = null;
    // held point-down at the right side, the blade angled slightly forward, in the hero pose
    const ld = new THREE.Vector3(-.2943, -.8857, .359); g.quaternion.set(.0623, .1748, .969, .1631).normalize(); g.position.set(-.05, -.34, 0).addScaledVector(ld, .36);
    this.bones.handR.add(g); this.sword = g; this.blade = blade; this.swordTip = tip; this.edgeBase = this.mats.edge.color.clone(); this.setSword(0);
  }
  setSword(k) {
    if (!this.sword) return; this.sword.visible = k > 0;
    const h = Math.min(1, k * 4), b = Math.max(0, Math.min(1, (k - .2) / .8));
    this.sword.scale.setScalar(.4 + .6 * h); this.blade.scale.set(1, Math.max(.001, b), 1);
    this.mats.edge.color.copy(this.edgeBase).multiplyScalar(b < 1 ? .4 + 2.6 * b : 1);
  }
  buildHead() {
    const M = this.mats, H = this.bones.head, k = new Kit(), side = [1, -1];
    k.add('titan', plate(.3, .3, .28, { cut: .1, bevel: .03 }), { p: [-.03, .16, 0], r: [0, PI / 2, 0] })
      // white face mask with a sharp chin, from the car's paint
      .add('paint', profile([[-.15, .07], [.15, .07], [.13, -.06], [0, -.17], [-.13, -.06]], .07, .01), { p: [.13, .1, 0], r: [0, PI / 2, 0] })
      // single visor slit
      .add('visor', profile([[-.16, .03], [.16, .03], [.14, -.015], [-.14, -.015]], .05, .006), { p: [.155, .21, 0], r: [0, PI / 2, 0] })
      .add('eye', profile([[-.14, .008], [0, .018], [.14, .008], [.13, -.004], [0, .004], [-.13, -.004]], .02, 0), { p: [.185, .21, 0], r: [0, PI / 2, 0] })
      // brow ridge and a red centre crest
      .add('paint', profile([[-.17, 0], [.17, 0], [.13, .06], [-.13, .06]], .1, .01), { p: [.12, .27, 0], r: [-.25, PI / 2, 0] })
      .add('accent', profile([[-.18, 0], [.12, 0], [.22, .03], [.02, .09], [-.18, .05]], .025, .006), { p: [-.02, .32, 0] })
      .add('chrome', ring(.13, .015, .025), { p: [0, -.02, 0] });
    // swept horn fins
    for (const z of side) k.add('paint', profile([[0, 0], [.06, .02], [.02, .34], [-.04, .36]], .022, .005), { p: [.08, .3, z * .1], r: [z * .5, 0, -.55] })
      .add('titan', profile([[0, .1], [.14, .05], [.17, -.1], [0, -.12]], .025, .006), { p: [.02, .14, z * .16] });
    k.build(M, H);
  }
}
