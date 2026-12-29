// One live pair of jeans on the rack: cloth, detailed surface, hanger and shadow moving together. The page and the headset both drive this.
import { buildCloth } from '/assets/js/locker/jeans.js';
import { createCloth } from '/assets/js/locker/cloth.js';
const TAU = Math.PI * 2;
export async function createStage(S, { headset = false } = {}) {
  const { G, P, rack, RACK, light, item } = S, { THREE, renderer } = G, small = S.grid === 'lo' || headset, aniso = Math.min(16, renderer.capabilities.getMaxAnisotropy());
  const mats = await S.createMaterials(THREE, light, item, { weave: small ? 512 : 1024, wash: small ? 512 : 1024, art: small ? 512 : 1024, aniso: small ? 8 : aniso });
  let g; try { g = S.createGarment(THREE, P, { fine: small && !headset ? 3 : headset ? 2 : 3, mats, spec: item }); } catch (e) { mats.dispose(); throw e; }
  const cloth = createCloth(buildCloth(P), S.rest, { substeps: small ? 8 : 10 }); cloth.boxes.push(...rack.boxes); cloth.place({ x: 0, y: RACK.waist, z: 0, yaw: 0, tilt: 0 });
  const st = { g, mats, cloth, yaw: 0, spin: 0, goal: 0, out: 0, outV: 0, outGoal: 0, cost: 0, steps: 0 }; g.update(cloth.x); g.group.visible = false; rack.group.add(g.group);
  const t = renderer.getRenderTarget(); renderer.setRenderTarget(G.composer.renderTarget1); let c; try { g.group.visible = true; c = renderer.compileAsync(g.group, G.camera, G.scene); } finally { g.group.visible = false; renderer.setRenderTarget(t); } await Promise.race([c, new Promise(r => setTimeout(r, 5000))]).catch(() => {});
  // the hanger has weight too: it speeds up and slows down, and the waistband goes with it before the hems do
  function hang(h) { const a = Math.max(-95, Math.min(95, (st.goal - st.yaw) * 120 - st.spin * 21)); st.spin = Math.max(-8.5, Math.min(8.5, st.spin + a * h)); st.yaw += st.spin * h; if (Math.abs(st.goal - st.yaw) < 4e-4 && Math.abs(st.spin) < .004) { st.yaw = st.goal; st.spin = 0; }
    const b = (st.outGoal - st.out) * 9 - st.outV * 6; st.outV += b * h; st.out += st.outV * h; if (Math.abs(st.outGoal - st.out) < 2e-4 && Math.abs(st.outV) < .002) { st.out = st.outGoal; st.outV = 0; } cloth.hanger.z = st.out * RACK.pull; cloth.hanger.yaw = st.yaw; }
  const show = () => { rack.slide(st.out); rack.hanger.position.set(0, RACK.waist, cloth.hanger.z); rack.hanger.rotation.y = st.yaw; g.update(cloth.x); rack.group.updateMatrixWorld(true); light.draw(renderer); };
  let avg = 0; st.tick = dt => { const t0 = performance.now(), n = cloth.advance(dt, hang); if (n) { st.steps += n; show(); st.cost = performance.now() - t0; avg += (st.cost / n - avg) * .05; if (avg > 9 && cloth.substeps > 6 && st.steps > 90) { cloth.quality = cloth.substeps - 1; avg = 5; } } return n; }; // a slow device solves a little less, and never stops answering the hand
  st.swap = on => { g.group.visible = on; for (const m of g.meshes) if (m.userData.shade) on ? light.add(m) : light.remove(m); if (S.lite) { S.lite.group.visible = !on; for (const m of S.lite.meshes) if (m.userData.shade) on ? light.remove(m) : light.add(m); } show(); };
  st.show = show; st.turn = to => { st.goal = to + Math.round((st.yaw - to) / TAU) * TAU; }; st.still = () => cloth.asleep && st.yaw === st.goal && st.out === st.outGoal;
  st.home = () => { cloth.letGo(); st.goal = st.yaw = st.spin = st.out = st.outV = st.outGoal = 0; cloth.hanger.z = 0; cloth.hanger.yaw = 0; cloth.reset(); show(); };
  // a spot on the cloth, in the rack's frame, as it would be with the hanger at a given turn
  const M = new THREE.Matrix4(); st.spot = (k, yaw) => { g.frame(g.spots[k], 0, M); const p = new THREE.Vector3().setFromMatrixPosition(M), a = yaw - st.yaw; p.z -= cloth.hanger.z; p.applyAxisAngle(new THREE.Vector3(0, 1, 0), a); p.z += RACK.pull; return p; };
  st.dispose = () => { st.swap(false); g.dispose(); mats.dispose(); }; return st;
}
