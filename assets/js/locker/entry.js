// THE LOCKER: a clothes rack beside the cars. This file is all a visitor loads at first, plus a light, still pair of jeans once the garage has settled.
// The cloth, the detailed jeans and the controls (view.js and what it needs) arrive only when somebody opens the rack.
const CSS = `body.lk-on .top .tools,body.lk-on #select,body.lk-on #spec,body.lk-on #mechBtn,body.lk-on .credits,body.lk-on .gd-b,body.lk-on #gmBtn,body.lk-on #xrBar,body.lk-on .ig,body.lk-on .gx-bar,body.lk-on .gx-keys,body.lk-on #hots,body.lk-on .gnote:not(.on){opacity:0!important;pointer-events:none!important;visibility:hidden}@media (max-width:820px){body.lk-on .top{opacity:0;visibility:hidden}}`;
const ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M4 21V4h16v17M4 8h16"/><path d="M9.500 8v2h5V8M9 10h6l1.500 8h-3.200L12 13.500 10.700 18H7.500z"/></svg>';
const later = f => (window.requestIdleCallback || (g => setTimeout(g, 300)))(f, { timeout: 4000 });

export function init(G) {
  if (G.isScene) return null; // a showroom page brings its own room
  const { THREE, scene, camera, renderer } = G, cv = renderer.domElement, $ = q => document.querySelector(q), api = { on: false, ready: null, group: null };
  const css = document.createElement('style'); css.textContent = CSS; document.head.append(css);
  const track = (n, p) => { if (window.GB) window.GB.track(n, p || {}); }; api.track = track;
  const blocked = () => api.on || G.focus || G.takeover || G.busy() || !!$('#mechBtn')?.matches('.robot,.busy') || /\bgx-(seat|in|fly|bay|close)\b|sp-focus|gm-open|xr-on|ig-film/.test(document.body.className);

  api.ready = new Promise(res => later(async () => { try {
    const cat = await (await fetch('/assets/locker/catalog.json', { cache: 'no-cache' })).json(), items = cat.items.filter(i => i.active); if (!items.length) return res(null);
    const [{ createLight }, { createRack, RACK }, { createMaterials }, J, { createGarment }] = await Promise.all(['light', 'rack', 'materials', 'jeans', 'garment'].map(n => import(`/assets/js/locker/${n}.js`)));
    const grid = G.isMobile ? 'lo' : 'hi', light = createLight(THREE, { size: G.isMobile ? 768 : 1536 }), rack = createRack(THREE, light, { mobile: G.isMobile }), yaw = Math.atan2(cat.rack.face[0], cat.rack.face[1]);
    rack.group.position.set(cat.rack.at[0], 0, cat.rack.at[1]); rack.group.rotation.y = yaw; rack.hanger.position.set(0, RACK.waist, 0); rack.group.updateMatrixWorld(true); light.aim(rack.group, yaw);
    const S = { G, api, cat, items, light, rack, RACK, yaw, grid, J, createMaterials, createGarment, item: items[0], lite: null, rest: null, P: J.createPattern(J.GRID[grid]) };
    try { // the jeans are optional: if a file is missing the rack still stands and the garage carries on
      const r = await fetch('/' + S.item.rest.replace('{grid}', grid)); if (!r.ok) throw new Error('rest shape ' + r.status); S.rest = Float32Array.from(new Int16Array(await r.arrayBuffer()), v => v / 20000); if (S.rest.length !== S.P.N * 3) throw new Error('rest shape does not match the pattern. Run scripts/locker/bake.mjs');
      const mats = await createMaterials(THREE, light, S.item, { lite: true, aniso: 8 }); S.lite = createGarment(THREE, S.P, { fine: 1, lite: true, mats, spec: S.item }); S.lite.mats = mats; S.lite.update(S.rest); S.lite.group.position.copy(rack.hanger.position); rack.group.add(S.lite.group); for (const m of S.lite.meshes) if (m.userData.shade) light.add(m);
    } catch (e) { console.warn('[locker] jeans', e); }
    const t = renderer.getRenderTarget(); renderer.setRenderTarget(G.composer.renderTarget1); let c; try { c = renderer.compileAsync(rack.group, camera, scene); } finally { renderer.setRenderTarget(t); } await Promise.race([c, new Promise(r => setTimeout(r, 4000))]).catch(() => {});
    scene.add(rack.group); rack.group.updateMatrixWorld(true); light.draw(renderer); api.group = rack.group; api.S = S; G.wake(500); button(); res(S); track('locker_ready', { items: items.length });
  } catch (e) { console.warn('[locker]', e); res(null); } }));

  /* ---------- a small button, so the rack never depends on aiming at it ---------- */
  function button() { const b = document.createElement('button'); b.className = 'tool'; b.id = 'tLocker'; b.type = 'button'; b.title = 'The Locker'; b.setAttribute('aria-label', 'Open The Locker'); b.innerHTML = ICON + '<span>Locker</span>'; const row = $('.tools'); row.insertBefore(b, $('#tProducts') || $('#tFull')); b.onclick = () => open('button'); api.button = b; }

  /* ---------- clicking the rack itself ---------- */
  const ray = new THREE.Raycaster(), m = new THREE.Vector2(), inv = new THREE.Matrix4(), o = new THREE.Vector3(), d = new THREE.Vector3(), r2 = new THREE.Ray(), jeans = new THREE.Box3(), whole = new THREE.Box3(), at = new THREE.Vector3(); let down = null, hoverT = 0, hot = false;
  function pick(e, sure) { if (!api.group?.visible || blocked()) return null; m.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(m, camera); inv.copy(api.group.matrixWorld).invert(); r2.copy(ray.ray).applyMatrix4(inv); jeans.set(o.set(-.37, .42, -.12), d.set(.37, 1.56, .12)); const j = api.S.lite && r2.intersectBox(jeans, at); whole.set(o.set(-.53, 0, -.25), d.set(.53, 1.87, .25)); if (!j && !r2.intersectBox(whole, at)) return null; const far = at.applyMatrix4(api.group.matrixWorld).distanceTo(ray.ray.origin);
    if (sure) { ray.far = far; const c = ray.intersectObjects(Object.values(G.CARS).filter(c => c.visible), true).length; ray.far = Infinity; if (c) return null; } return j ? 'jeans' : 'rack'; }
  addEventListener('pointerdown', e => { down = e.target === cv && e.isPrimary ? { x: e.clientX, y: e.clientY, t: performance.now() } : null; }, true);
  addEventListener('pointerup', e => { const q = down; down = null; if (!q || e.target !== cv || api.on || Math.hypot(e.clientX - q.x, e.clientY - q.y) > 8 || performance.now() - q.t > 600 || G.tapGuard?.()) return; const h = pick(e, true); if (!h) return; G.tapTaken = performance.now(); setTimeout(() => open(h), 0); }, true); // tapTaken tells the cars and the product displays that this tap is spoken for
  if (!G.isMobile) cv.addEventListener('pointermove', e => { const n = performance.now(); if (n - hoverT < 90 || e.buttons || api.on) return; hoverT = n; const h = !!pick(e, true); if (h !== hot) { hot = h; cv.style.cursor = h ? 'pointer' : ''; if (h) load(); } });

  /* ---------- opening ---------- */
  let mod = null, view = null; const load = () => mod ??= import('/assets/js/locker/view.js').catch(e => { mod = null; throw e; });
  async function open(how = 'api') { if (blocked() || !api.S) return false; api.on = true; try { const v = await load(); view ??= v.createView(api.S); await view.open(how); return true; } catch (e) { console.warn('[locker]', e); api.on = false; view?.release?.(); G.note?.('The Locker didn’t open. Check your connection and try again.'); return false; } }
  api.open = open; api.close = now => view?.close(now); api.back = () => view?.back(); Object.defineProperty(api, 'view', { get: () => view });

  /* ---------- in the garage: step out of the shot when the camera circles behind the rack, and make room for a robot ---------- */
  const c = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3();
  G.onFrame(() => { const g = api.group; if (!g || api.on || G.takeover) return; c.copy(g.position).setY(.95); a.copy(c).sub(camera.position); b.copy(G.controls.target).sub(camera.position); const l = a.length(), hide = l < 1.7 || (l < b.length() && a.angleTo(b) < .55) || !!$('#mechBtn')?.matches('.robot,.busy'); if (g.visible === hide) { g.visible = !hide; G.wake(200); } });

  // inside the headset the same rack, jeans and cloth are handed to controllers and hands
  api.xr = async (X, o) => { const S = api.S; if (!S?.lite || X.ar) return null; const { createLockerXR } = await import('/assets/js/locker/xr.js'); return createLockerXR(X, S, o); };
  return api;
}
