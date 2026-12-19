// MechRig for ABYSS (Ian's Mustang): an original heavyweight skeleton that folds inside the car.
// Robot space while standing: +x forward, +y up, +z robot's left (= car's left).
import * as THREE from 'three';
import { plate, profile, drum, ring, nozzle, ibeam, rod, Kit, Piston } from './mech-geo.js';

const E = (x, y, z) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'XYZ'));
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const PI = Math.PI;

// Bone table: parent, folded pose (inside the car), standing pose, hero pose (end of the sequence).
// pos/rot are local to the parent bone.
const SIDE = { L: 1, R: -1 };
function boneTable() {
  const T = {
    root:   { parent: null, fold: [V(0.12, 0.50, 0), E(0, 0, -PI / 2)], stand: [V(0, 2.08, 0), E(0, 0, 0)], hero: [V(-.04, 1.96, 0), E(0, 0, -.06)] },
    spine:  { parent: 'root', fold: [V(0, .08, 0), E(0, 0, 0)], stand: [V(0, .18, 0), E(0, 0, -.05)], hero: [V(0, .18, 0), E(0, 0, -.12)] },
    chest:  { parent: 'spine', fold: [V(0, .56, 0), E(0, 0, 0)], stand: [V(0, .80, 0), E(0, 0, 0)], hero: [V(0, .80, 0), E(0, 0, -.04)] },
    neck:   { parent: 'chest', fold: [V(0, .34, 0), E(0, 0, 0)], stand: [V(0, .56, 0), E(0, 0, .04)], hero: [V(0, .56, 0), E(0, 0, .1)] },
    head:   { parent: 'neck', fold: [V(0, -.26, 0), E(0, 0, 0)], stand: [V(0, .14, 0), E(0, 0, 0)], hero: [V(0, .14, 0), E(0, 0, .06)] },
  };
  for (const [s, k] of Object.entries(SIDE)) {
    Object.assign(T, {
      ['shoulder' + s]: { parent: 'chest', fold: [V(0, .30, .60 * k), E(0, 0, 0)], stand: [V(0, .40, 1.12 * k), E(0, 0, 0)], hero: [V(0, .40, 1.14 * k), E(0, 0, 0)] },
      ['upperArm' + s]: { parent: 'shoulder' + s, fold: [V(0, 0, .17 * k), E(0, 0, 0)], stand: [V(0, 0, .17 * k), E(-.16 * k, 0, .10)], hero: [V(0, 0, .17 * k), E(-.34 * k, 0, -.08)] },
      ['forearm' + s]:  { parent: 'upperArm' + s, fold: [V(0, -.92, 0), E(.1 * k, 0, 2.92)], stand: [V(0, -.92, 0), E(0, 0, .55)], hero: [V(0, -.92, 0), E(.12 * k, 0, .95)] },
      ['hand' + s]:     { parent: 'forearm' + s, fold: [V(0, -.88, 0), E(0, 0, 0)], stand: [V(0, -.88, 0), E(0, 0, .08)], hero: [V(0, -.88, 0), E(0, 0, .2)] },
      ['thigh' + s]:    { parent: 'root', fold: [V(0, -.12, .44 * k), E(0, 0, 0)], stand: [V(0, -.12, .46 * k), E(-.13 * k, 0, .22)], hero: [V(0, -.12, .48 * k), E(-.24 * k, 0, .36)] },
      ['shin' + s]:     { parent: 'thigh' + s, fold: [V(0, -.96, 0), E(0, 0, 0)], stand: [V(0, -.96, 0), E(0, 0, -.5)], hero: [V(0, -.96, 0), E(0, 0, -.72)] },
      ['foot' + s]:     { parent: 'shin' + s, fold: [V(0, -.86, 0), E(0, 0, -PI / 2)], stand: [V(0, -.86, 0), E(.13 * k, 0, .28)], hero: [V(0, -.86, 0), E(.24 * k, 0, .42)] },
      ['toe' + s]:      { parent: 'foot' + s, fold: [V(.18, -.12, 0), E(0, 0, .9)], stand: [V(.18, -.12, 0), E(0, 0, 0)], hero: [V(.18, -.12, 0), E(0, 0, 0)] },
    });
  }
  return T;
}

export function abyssMaterials(paint) {
  const glow = new THREE.MeshBasicMaterial({ color: new THREE.Color(.55, .82, 1).multiplyScalar(7) });
  return {
    titan: new THREE.MeshPhysicalMaterial({ color: 0x15171b, metalness: .85, roughness: .36, clearcoat: .35, clearcoatRoughness: .3 }),
    gun: new THREE.MeshPhysicalMaterial({ color: 0x2b2f36, metalness: .9, roughness: .27 }),
    chrome: new THREE.MeshPhysicalMaterial({ color: 0xc9ced6, metalness: 1, roughness: .16, envMapIntensity: .55 }),
    rubber: new THREE.MeshStandardMaterial({ color: 0x0b0b0c, roughness: .8 }),
    visor: new THREE.MeshPhysicalMaterial({ color: 0x030405, metalness: .5, roughness: .08, clearcoat: 1 }),
    eye: glow,
    core: new THREE.MeshBasicMaterial({ color: new THREE.Color(.45, .75, 1).multiplyScalar(5) }),
    paint
  };
}

export { boneTable, E, V };
export class AbyssRig {
  constructor(parent, mats) {
    this.mats = mats; this.T = this.table(); this.bones = {}; this.root = null; this.pistons = []; this.fingers = { L: [], R: [] };
    this.group = new THREE.Group(); this.group.name = 'abyss'; parent.add(this.group);
    for (const [name, b] of Object.entries(this.T)) {
      const o = new THREE.Object3D(); o.name = name; this.bones[name] = o;
      (b.parent ? this.bones[b.parent] : this.group).add(o);
    }
    this.root = this.bones.root;
    this.build(); this.pose({});
  }
  table() { return boneTable(); }
  // w: per-bone blend 0 (folded) .. 1 (standing) .. 2 (hero). Missing bones use w.default (0).
  pose(w) {
    for (const [name, b] of Object.entries(this.T)) {
      const t = w[name] ?? w.default ?? 0, o = this.bones[name];
      if (t <= 1) { o.position.lerpVectors(b.fold[0], b.stand[0], t); o.quaternion.slerpQuaternions(b.fold[1], b.stand[1], t); }
      else { const u = t - 1; o.position.lerpVectors(b.stand[0], b.hero[0], u); o.quaternion.slerpQuaternions(b.stand[1], b.hero[1], u); }
    }
  }
  curl(s, v) { for (const f of this.fingers[s]) f.joints.forEach((j, i) => { j.rotation.z = -v * (i === 0 ? .9 : 1.25) * f.k; }); }
  update() { this.group.updateMatrixWorld(true); for (const p of this.pistons) p.update(); }
  // lowest world-space point of the feet, to keep the mech on the floor
  footFloor() { let m = 9; for (const s of ['L', 'R']) for (const n of ['foot', 'toe']) { const b = this.bones[n + s]; for (const q of b.userData.sole || []) { const v = q.clone(); b.localToWorld(v); m = Math.min(m, v.y); } } return m; }

  build() {
    const M = this.mats, B = this.bones;
    const kit = () => new Kit();
    // pelvis (root)
    kit().add('titan', plate(.56, .36, .8, { cut: .1, bevel: .02 }), { p: [0, -.02, 0] })
      .add('gun', plate(.4, .14, .96, { cut: .05 }), { p: [-.04, .18, 0] })
      .add('titan', profile([[-.16, .1], [.16, .1], [.11, -.24], [-.11, -.24]], .5, .015), { p: [.2, -.14, 0], r: [0, PI / 2, 0] })
      .add('gun', drum(.18, .24), { p: [0, -.12, .44], r: [PI / 2, 0, 0] }).add('gun', drum(.18, .24), { p: [0, -.12, -.44], r: [PI / 2, 0, 0] })
      .add('chrome', ring(.27, .03, .05), { p: [0, .2, 0] })
      .bolts('chrome', [[.29, .08, .3], [.29, .08, -.3], [.29, -.1, .3], [.29, -.1, -.3]], .016)
      .build(M, B.root);
    // spine: vertebra stack and twin rails
    const sp = kit(); for (let i = 0; i < 5; i++) sp.add(i % 2 ? 'chrome' : 'gun', drum(.15 - i * .006, .07, 22), { p: [-.04, .06 + i * .15, 0] });
    sp.add('titan', ibeam(.82, .08, .1), { p: [-.12, 0, .2] }).add('titan', ibeam(.82, .08, .1), { p: [-.12, 0, -.2] }).build(M, B.spine);
    // chest: armoured core frame, V8 energy core, collar, shoulder rails, back vents
    const ch = kit()
      .add('titan', plate(1.04, .74, .62, { cut: .16, bevel: .025 }), { p: [-.04, .2, 0], r: [0, PI / 2, 0] })
      .add('gun', plate(.56, .6, .24, { cut: .08 }), { p: [.2, .14, 0], r: [0, PI / 2, 0] })
      .add('titan', profile([[-.32, -.2], [.32, -.2], [.4, .22], [.2, .38], [-.2, .38], [-.4, .22]], .16, .02), { p: [-.32, .2, 0], r: [0, PI / 2, 0] })
      .add('gun', ring(.27, .05, .07), { p: [0, .54, 0] }).add('chrome', ring(.23, .03, .05), { p: [0, .6, 0] }).add('gun', ring(.2, .05, .05), { p: [0, .66, 0] })
      .add('gun', drum(.21, .3), { p: [0, .4, .56], r: [PI / 2, 0, 0] }).add('gun', drum(.21, .3), { p: [0, .4, -.56], r: [PI / 2, 0, 0] })
      .add('titan', ibeam(.55, .1, .12), { p: [0, .4, .5], r: [PI / 2, 0, 0] }).add('titan', ibeam(.55, .1, .12), { p: [0, .4, -1.05], r: [PI / 2, 0, 0] });
    for (const z of [-.33, -.11, .11, .33]) ch.add('chrome', nozzle(.07, .2), { p: [-.38, .3, z], r: [0, 0, PI / 2] });
    // V8 core: two banks of four cylinders, 90 degrees apart, behind the chest plates
    for (const [bank, ang] of [[1, .7], [-1, -.7]]) for (let i = 0; i < 4; i++) {
      const y = .02 + i * .095, z = bank * .1;
      ch.add('core', rod(.034, .15, 12), { p: [.36, y, z + bank * .05], r: [ang, 0, 0] }).add('chrome', ring(.042, .01, .02, 14), { p: [.36, y, z + bank * .05], r: [ang, 0, 0] });
    }
    ch.add('gun', plate(.46, .46, .04, { cut: .07 }), { p: [.3, .18, 0], r: [0, PI / 2, 0] });
    ch.build(M, B.chest);
    // neck rings
    kit().add('gun', drum(.13, .3, 20), { p: [0, .02, 0] }).add('chrome', ring(.15, .02, .03), { p: [0, -.05, 0] }).add('chrome', ring(.15, .02, .03), { p: [0, .09, 0] }).build(M, B.neck);
    this.buildHead();
    for (const [s, k] of Object.entries(SIDE)) {
      // shoulder drum and yoke
      kit().add('gun', drum(.24, .32), { r: [PI / 2, 0, 0] }).add('titan', plate(.36, .5, .08, { cut: .1 }), { p: [0, -.08, .17 * k] })
        .bolts('chrome', [[.12, .1, .22 * k], [-.12, .1, .22 * k], [.12, -.24, .22 * k], [-.12, -.24, .22 * k]], .018, 'z').build(M, B['shoulder' + s]);
      // upper arm: I-beam with elbow drum
      kit().add('titan', ibeam(.76, .2, .22), { p: [0, -.84, 0] }).add('gun', plate(.24, .42, .2, { cut: .06 }), { p: [0, -.32, 0] })
        .add('gun', drum(.16, .3), { p: [0, -.92, 0], r: [PI / 2, 0, 0] }).add('chrome', ring(.13, .02, .03), { p: [0, -.92, .16 * k], r: [PI / 2, 0, 0] }).build(M, B['upperArm' + s]);
      // forearm: heavy frame with wrist drum
      kit().add('titan', plate(.34, .72, .34, { cut: .08, bevel: .02 }), { p: [0, -.42, 0] }).add('gun', plate(.2, .5, .4, { cut: .05 }), { p: [-.06, -.4, 0] })
        .add('gun', drum(.12, .26), { p: [0, -.86, 0], r: [PI / 2, 0, 0] })
        .bolts('chrome', [[.18, -.15, .1], [.18, -.15, -.1], [.18, -.7, .1], [.18, -.7, -.1]], .016).build(M, B['forearm' + s]);
      this.buildHand(s, k);
      // thigh: twin beams, knee drum
      kit().add('titan', ibeam(.82, .14, .22), { p: [.06, -.9, .06] }).add('titan', ibeam(.82, .14, .22), { p: [-.08, -.9, -.06] })
        .add('gun', plate(.3, .4, .3, { cut: .08 }), { p: [0, -.22, 0] }).add('gun', drum(.2, .36), { p: [0, -.96, 0], r: [PI / 2, 0, 0] })
        .add('titan', profile([[-.12, .12], [.14, .1], [.18, -.12], [-.1, -.16]], .3, .015), { p: [.16, -.96, 0] }).build(M, B['thigh' + s]);
      // shin: frame and ankle
      kit().add('titan', plate(.32, .74, .32, { cut: .07, bevel: .02 }), { p: [-.02, -.44, 0] }).add('gun', plate(.18, .56, .38, { cut: .05 }), { p: [-.12, -.42, 0] })
        .add('gun', drum(.14, .3), { p: [0, -.86, 0], r: [PI / 2, 0, 0] }).build(M, B['shin' + s]);
      // foot: heel block and articulated toe
      const ft = kit().add('titan', plate(.38, .16, .4, { cut: .05, bevel: .02 }), { p: [0, -.11, 0] }).add('gun', plate(.18, .22, .3, { cut: .05 }), { p: [-.02, -.01, 0] })
        .add('rubber', plate(.4, .03, .42, { cut: .04, bevel: .004 }), { p: [0, -.18, 0] }).build(M, B['foot' + s]);
      B['foot' + s].userData.sole = [V(-.2, -.195, .2), V(-.2, -.195, -.2), V(.18, -.195, .2), V(.18, -.195, -.2)];
      kit().add('titan', profile([[0, .04], [.3, .0], [.34, -.06], [0, -.07]], .4, .015), { p: [0, 0, 0] })
        .add('rubber', plate(.32, .02, .4, { cut: .02, bevel: .003 }), { p: [.16, -.075, 0] }).build(M, B['toe' + s]);
      B['toe' + s].userData.sole = [V(.33, -.085, .2), V(.33, -.085, -.2)];
      // hydraulics
      const P = (A, a, Bn, b, o) => this.pistons.push(new Piston(this.group, B[A], a, B[Bn], b, { mats: M, ...o }));
      P('chest', [.1, .3, .4 * k], 'upperArm' + s, [.1, -.55, 0], { r: .045, barrel: .42 });
      P('upperArm' + s, [-.12, -.2, 0], 'forearm' + s, [-.12, -.3, 0], { r: .04, barrel: .4 });
      P('root', [.18, -.05, .28 * k], 'thigh' + s, [.16, -.6, 0], { r: .05, barrel: .48 });
      P('thigh' + s, [-.14, -.3, 0], 'shin' + s, [-.14, -.35, 0], { r: .05, barrel: .45 });
      P('shin' + s, [.12, -.2, 0], 'foot' + s, [.12, .0, 0], { r: .035, barrel: .36 });
    }
    // abdominal hydraulics, pelvis to chest
    for (const z of [.22, -.22]) this.pistons.push(new Piston(this.group, B.root, [.16, .12, z], B.chest, [.2, -.05, z], { mats: M, r: .04, barrel: .4 }));
  }
  buildHead() {
    const M = this.mats, H = this.bones.head, k = new Kit();
    // skull and jaw
    k.add('titan', plate(.36, .34, .34, { cut: .1, bevel: .03 }), { p: [-.02, .16, 0], r: [0, PI / 2, 0] })
      .add('gun', profile([[-.17, .02], [.17, .02], [.13, -.1], [.05, -.16], [-.05, -.16], [-.13, -.1]], .1, .012), { p: [.15, .06, 0], r: [0, PI / 2, 0] })
      // visor band and eye slits
      .add('visor', profile([[-.17, .04], [.17, .04], [.15, -.03], [-.15, -.03]], .06, .008), { p: [.17, .2, 0], r: [0, PI / 2, 0] })
      .add('eye', profile([[-.15, .012], [-.03, .028], [-.02, .004], [-.14, -.008]], .02, 0), { p: [.205, .205, 0], r: [0, PI / 2, 0] })
      .add('eye', profile([[.15, .012], [.03, .028], [.02, .004], [.14, -.008]], .02, 0), { p: [.205, .205, 0], r: [0, PI / 2, 0] })
      // brow and crest, in the car's paint
      .add('paint', profile([[-.2, .02], [.2, .02], [.17, .08], [-.17, .08]], .12, .012), { p: [.16, .27, 0], r: [-.2, PI / 2, 0] })
      .add('paint', profile([[-.2, 0], [.18, 0], [.24, .05], [.08, .14], [-.2, .1]], .05, .01), { p: [0, .33, 0] })
      // cheek guards and swept fins
      .add('paint', profile([[0, .12], [.16, .06], [.2, -.12], [0, -.14]], .03, .008), { p: [.04, .12, .19] })
      .add('paint', profile([[0, .12], [.16, .06], [.2, -.12], [0, -.14]], .03, .008), { p: [.04, .12, -.19] })
      .add('titan', profile([[0, 0], [-.26, .16], [-.3, .12], [-.06, -.04]], .02, .006), { p: [-.08, .3, .14] })
      .add('titan', profile([[0, 0], [-.26, .16], [-.3, .12], [-.06, -.04]], .02, .006), { p: [-.08, .3, -.14] })
      .add('chrome', ring(.16, .02, .03), { p: [0, -.02, 0] });
    k.build(M, H);
  }
  buildHand(s, k) {
    const M = this.mats, hand = this.bones['hand' + s], kit = new Kit();
    kit.add('titan', plate(.2, .26, .26, { cut: .05, bevel: .015 }), { p: [0, -.12, 0] }).add('gun', drum(.07, .3, 16), { p: [.02, -.25, 0], r: [PI / 2, 0, 0] }).build(M, hand);
    const zs = [.09, .03, -.03, -.09], lens = [.11, .09, .075];
    for (let f = 0; f < 5; f++) {
      const thumb = f === 4, base = new THREE.Object3D();
      base.position.set(thumb ? .1 : .03, thumb ? -.12 : -.26, thumb ? -.1 * k : zs[f] * k); if (thumb) base.rotation.set(0, 0, .9);
      hand.add(base); const joints = []; let prev = base;
      const n = thumb ? 2 : 3;
      for (let i = 0; i < n; i++) {
        const j = new THREE.Object3D(); if (i) j.position.y = -lens[i - 1]; prev.add(j); joints.push(j);
        new Kit().add(i % 2 ? 'gun' : 'titan', plate(.05, lens[i], .05, { cut: .012, bevel: .006 }), { p: [0, -lens[i] / 2, 0] }).add('chrome', drum(.022, .055, 10), { r: [PI / 2, 0, 0] }).build(M, j);
        prev = j;
      }
      this.fingers[s].push({ joints, k: thumb ? .6 : 1 });
    }
  }
}
