/* GEAR BROZ garage: sponsored product placements.
   Loaded only by /garage, after the cars are on screen. Reads assets/sponsors/placements.json at runtime,
   so placements can be added, scheduled or switched off without rebuilding the garage. */
import { resolve, disclosure, tag, isOfficial, safeUrl, eventProps } from './sponsor-core.js';

const CSS = `
.tool .sp-count{min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:#1d64ff;color:#fff;font-size:.58rem;display:inline-flex;align-items:center;justify-content:center;letter-spacing:0}
.tool.on .sp-count{background:#05070c;color:#fff}
.sp-pin{position:absolute;left:0;top:0;pointer-events:auto;cursor:pointer;display:none;align-items:center;gap:8px;transition:opacity .3s;border:0;background:none;padding:0;color:inherit;font:inherit}
.sp-pin i{width:14px;height:14px;border-radius:50%;background:#1d64ff;box-shadow:0 0 0 4px rgba(29,100,255,.28),0 0 16px rgba(63,125,255,.9);flex:none;margin:-7px 0 0 -7px;animation:sppulse 2.2s infinite}
.sp-pin span{font-family:var(--hud);font-weight:600;font-size:.58rem;letter-spacing:.14em;text-transform:uppercase;color:#fff;background:rgba(6,8,12,.78);border:1px solid rgba(63,125,255,.5);padding:3px 7px;white-space:nowrap;margin-top:-7px}
.sp-pin span em{font-style:normal;color:#ffb547;margin-right:6px}
.sp-pin.dim{opacity:.35}
@keyframes sppulse{0%,100%{box-shadow:0 0 0 4px rgba(29,100,255,.28),0 0 16px rgba(63,125,255,.9)}50%{box-shadow:0 0 0 9px rgba(29,100,255,.08),0 0 22px rgba(63,125,255,.7)}}
.panel.prod{width:min(420px,100vw)}
.sp-disc{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;margin:0 44px 16px 0;border:1px solid rgba(255,181,71,.35);background:rgba(255,181,71,.07);font-size:.8rem;line-height:1.45;color:#e9dcc6}
.sp-disc.real{border-color:rgba(160,180,220,.25);background:rgba(255,255,255,.04);color:#c3cbda}
.sp-tag{flex:none;font-family:var(--hud);font-weight:600;font-size:.56rem;letter-spacing:.14em;text-transform:uppercase;padding:3px 7px;background:#ffb547;color:#120c02}
.sp-tag.real{background:#e8edf5;color:#05070c}
.sp-k{color:var(--muted);margin-bottom:10px}
.sp-k.off{color:#9fe3ff}
.sp-brand{display:flex;align-items:center;gap:10px;margin-bottom:4px}
.sp-brand img{max-height:30px;max-width:120px}
.sp-mono{width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:var(--hud);font-weight:600;font-size:.7rem;color:#05070c;background:var(--a,#cbd5e1)}
.sp-brand b{font-size:1rem}
.panel.prod h3{margin-top:6px}
.sp-photo{position:relative;margin:4px 0 16px;aspect-ratio:1/.78;border:1px solid var(--line);background:radial-gradient(circle at 50% 46%,color-mix(in srgb,var(--a,#3f7dff) 30%,transparent),transparent 62%),linear-gradient(180deg,#0c111b,#05070b);display:flex;align-items:center;justify-content:center;overflow:hidden}
.sp-photo img{max-width:78%;max-height:86%;object-fit:contain;filter:drop-shadow(0 18px 24px rgba(0,0,0,.6))}
.sp-photo.cover img{max-width:none;max-height:none;width:100%;height:100%;object-fit:cover}
.sp-photo .sp-tag{position:absolute;left:10px;top:10px}
.sp-block{margin-top:16px;padding-top:14px;border-top:1px solid var(--line)}
.sp-block .hud{color:var(--muted);display:block;margin-bottom:6px}
.sp-row{display:flex;justify-content:space-between;gap:14px;padding:10px 0;border-top:1px solid var(--line);font-size:.88rem;margin-top:14px}
.sp-row .hud{color:var(--muted);padding-top:2px}
.sp-row b{text-align:right;font-weight:600}
.sp-code{display:flex;align-items:center;gap:10px;margin-top:16px;padding:10px 12px;border:1px dashed rgba(160,180,220,.4)}
.sp-code .hud{color:var(--muted)}
.sp-code b{flex:1;font-family:var(--hud);letter-spacing:.12em;font-size:.9rem}
.sp-code button{font-family:var(--hud);font-size:.6rem;letter-spacing:.14em;text-transform:uppercase;background:transparent;color:#fff;border:1px solid var(--line);padding:7px 10px;cursor:pointer}
.panel.prod .btns{margin-top:18px}
.panel.prod .btn{cursor:pointer;background:transparent;width:100%}
.panel.prod .btn.primary{background:#1d64ff;border-color:#1d64ff;color:#fff}
.sp-links{display:flex;flex-direction:column;gap:6px;margin-top:14px;font-size:.86rem}
.sp-links a{color:#9fb8e8}
.sp-fine{margin-top:18px;font-size:.74rem !important;color:#7d889c !important;line-height:1.5}
.sp-pitch{display:block;margin-top:18px;padding:12px 14px;border:1px solid rgba(63,125,255,.4);background:rgba(29,100,255,.08);color:#dfe8ff;text-decoration:none;font-size:.85rem}
.sp-pitch b{color:#fff}
.sp-list{display:flex;flex-direction:column;gap:8px;margin-top:16px}
.sp-item{display:flex;gap:12px;align-items:center;text-align:left;width:100%;padding:10px;border:1px solid var(--line);background:rgba(255,255,255,.02);color:inherit;cursor:pointer;font:inherit}
.sp-item:hover{border-color:rgba(255,255,255,.3);background:rgba(255,255,255,.05)}
.sp-item .th{width:54px;height:54px;flex:none;display:flex;align-items:center;justify-content:center;background:radial-gradient(circle,color-mix(in srgb,var(--a,#3f7dff) 30%,transparent),transparent 70%),#080b12;border:1px solid var(--line)}
.sp-item .th img{max-width:86%;max-height:86%}
.sp-item div{display:flex;flex-direction:column;gap:2px;min-width:0}
.sp-item b{font-size:.92rem}
.sp-item small{color:var(--muted);font-size:.78rem}
.sp-item .sp-tag{align-self:flex-start;margin-bottom:3px}
.sp-back{position:fixed;left:50%;transform:translateX(-50%);top:max(76px,calc(env(safe-area-inset-top) + 64px));z-index:6;display:none;font-family:var(--hud);font-weight:600;font-size:.66rem;letter-spacing:.14em;text-transform:uppercase;padding:11px 16px;background:rgba(10,12,18,.8);border:1px solid rgba(255,255,255,.35);color:#fff;cursor:pointer;backdrop-filter:blur(10px)}
.sp-back.on{display:block}
.sp-modal{position:fixed;inset:0;z-index:30;background:rgba(2,3,5,.86);display:none;align-items:center;justify-content:center;padding:20px;flex-direction:column;gap:10px}
.sp-modal.on{display:flex}
.sp-vbox{position:relative;width:min(960px,100%);aspect-ratio:16/9;background:#000;border:1px solid var(--line)}
.sp-vbox video,.sp-vbox iframe{width:100%;height:100%;border:0;display:block}
.sp-vx{position:absolute;top:-46px;right:0;width:38px;height:38px;background:transparent;border:1px solid rgba(255,255,255,.4);color:#fff;cursor:pointer;font-size:1rem}
.sp-vcap{color:#8b96ab;font-size:.8rem;max-width:960px;text-align:center}
.sp-draft{position:fixed;left:50%;transform:translateX(-50%);top:max(76px,calc(env(safe-area-inset-top) + 64px));z-index:6;font-family:var(--hud);font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;padding:8px 12px;background:#ffb547;color:#120c02}
.sp-toast{position:fixed;left:50%;bottom:110px;transform:translateX(-50%);z-index:31;background:#fff;color:#05070c;font-family:var(--hud);font-size:.66rem;letter-spacing:.14em;text-transform:uppercase;padding:9px 14px;opacity:0;transition:opacity .25s;pointer-events:none}
.sp-toast.on{opacity:1}
#spec{transition:opacity .3s}.sp-focus #spec{opacity:0;pointer-events:none}
@media (max-width:820px){.sp-pin span{display:none}.sp-disc{margin-right:40px}}
`;

const BAG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>';

export async function init(G) {
  const { THREE, scene, camera, controls, renderer, CARS } = G;
  const $ = s => document.querySelector(s);
  const q = new URLSearchParams(location.search);
  const BASE = new URL('../../', import.meta.url).pathname;           // site root, e.g. /
  const asset = p => /^https?:/i.test(p) ? p : BASE + String(p).replace(/^\//, '');
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  /* ---------- data ---------- */
  const draft = q.get('draft') === '1';
  let data;
  try {
    if (draft) data = JSON.parse(localStorage.getItem('gb_sponsor_draft') || 'null');
    if (!data) { const r = await fetch(BASE + 'assets/sponsors/placements.json?v=' + Math.floor(Date.now() / 3e5), { cache: 'no-cache' }); if (!r.ok) throw new Error(r.status); data = await r.json(); }
  } catch (e) { console.warn('[sponsors] no placements', e); return; }
  const { live } = resolve(data);
  const inquiry = BASE + (data.inquiryPath || 'partners');
  const track = (name, p, extra) => { if (draft || !window.GB) return; GB.track(name, Object.assign(p ? eventProps(p) : {}, extra || {})); };
  track('garage_visit', null, { products_live: live.length, demo_products: live.filter(p => p.demo).length, device: G.isMobile ? 'mobile' : 'desktop', entry: q.get('product') ? 'product_link' : q.get('products') ? 'products_link' : 'direct' });
  if (!live.length) return;

  const style = document.createElement('style'); style.textContent = CSS; document.head.appendChild(style);
  if (draft) document.body.insertAdjacentHTML('beforeend', '<div class="sp-draft">Draft preview · not published · no tracking</div>');
  document.body.insertAdjacentHTML('beforeend', '<button class="sp-back" id="spBack">← Back to the cars</button><div class="sp-modal" id="spModal" role="dialog" aria-modal="true"><div class="sp-vbox" id="spVbox"></div><p class="sp-vcap" id="spVcap"></p></div><div class="sp-toast" id="spToast"></div>');
  const btn = document.createElement('button'); btn.className = 'tool'; btn.id = 'tProducts'; btn.title = 'Featured products';
  btn.innerHTML = `${BAG}<span>Products</span><b class="sp-count">${live.length}</b>`;
  $('.tools').insertBefore(btn, $('#tFull'));

  /* ---------- 3D display fixtures (real product photos or display cards; no guessed 3D products) ---------- */
  await Promise.race([Promise.all(['800 italic 64px "Barlow Condensed"', '600 24px "Chakra Petch"'].map(f => document.fonts.load(f))), new Promise(r => setTimeout(r, 1500))]).catch(() => {});
  const WALLS = { back: { n: new THREE.Vector3(0, 0, 1), pos: at => new THREE.Vector3(at, 0, -17.55), rotY: 0 }, left: { n: new THREE.Vector3(1, 0, 0), pos: at => new THREE.Vector3(-19.55, 0, at), rotY: Math.PI / 2 } };
  const RES = G.isMobile ? 512 : 768;
  const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,255,255,.9)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const items = [], pickables = [], occluders = [];
  const loadImg = src => new Promise(res => { if (!src) return res(null); const im = new Image(); im.crossOrigin = 'anonymous'; im.decoding = 'async'; im.onload = () => res(im); im.onerror = () => res(null); im.src = asset(src); });

  function drawCard(p, img, w, h) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), s = w / 768, acc = p.accent || '#3f7dff';
    const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#0d121d'); bg.addColorStop(1, '#04060a'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    const rg = g.createRadialGradient(w / 2, h * .38, 10, w / 2, h * .38, w * .62); rg.addColorStop(0, acc + '88'); rg.addColorStop(1, acc + '00'); g.fillStyle = rg; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(255,255,255,.04)'; g.lineWidth = 1; for (let x = 0; x < w; x += 48 * s) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    if (img) { const bx = w * .1, by = h * .1, bw = w * .8, bh = h * .52, k = Math.min(bw / img.width, bh / img.height); const iw = img.width * k, ih = img.height * k;
      g.fillStyle = 'rgba(0,0,0,.45)'; g.beginPath(); g.ellipse(w / 2, by + bh - 6 * s, iw * .42, 16 * s, 0, 0, Math.PI * 2); g.fill();
      g.drawImage(img, bx + (bw - iw) / 2, by + (bh - ih) / 2, iw, ih); }
    else { g.fillStyle = acc; g.font = `800 italic ${150 * s}px "Barlow Condensed", Impact, sans-serif`; g.textAlign = 'center'; g.fillText(String(p.brand || '').split(/\s+/).map(x => x[0]).join('').slice(0, 3).toUpperCase(), w / 2, h * .42); }
    // tags
    const pill = (txt, x, y, fill, ink) => { g.font = `600 ${22 * s}px "Chakra Petch", monospace`; const tw = g.measureText(txt).width + 26 * s; g.fillStyle = fill; g.fillRect(x, y, tw, 38 * s); g.fillStyle = ink; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(txt, x + 13 * s, y + 20 * s); return tw; };
    pill(tag(p).toUpperCase(), 34 * s, 34 * s, p.demo ? '#ffb547' : '#e8edf5', '#05070c');
    g.font = `600 ${19 * s}px "Chakra Petch", monospace`; g.fillStyle = 'rgba(200,210,225,.7)'; g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillText((p.slotDef.category || '').replace(/-/g, ' ').toUpperCase(), w - 34 * s, 53 * s);
    // text block
    g.textAlign = 'left'; g.textBaseline = 'alphabetic'; let y = h * .72;
    if (isOfficial(p)) { g.font = `600 ${20 * s}px "Chakra Petch", monospace`; g.fillStyle = '#9fe3ff'; g.fillText(p.slotDef.officialTitle.toUpperCase(), 44 * s, y - 40 * s); }
    g.font = `600 ${24 * s}px "Chakra Petch", monospace`; g.fillStyle = acc; g.fillText(String(p.brand).toUpperCase(), 44 * s, y); y += 70 * s;
    g.font = `800 italic ${66 * s}px "Barlow Condensed", Impact, sans-serif`; g.fillStyle = '#f1f4f9';
    const words = String(p.product).toUpperCase().split(' '); let line = '', lines = [];
    for (const wd of words) { const t = line ? line + ' ' + wd : wd; if (g.measureText(t).width > w - 88 * s && line) { lines.push(line); line = wd; } else line = t; } lines.push(line);
    for (const l of lines.slice(0, 2)) { g.fillText(l, 44 * s, y); y += 62 * s; }
    g.font = `600 ${21 * s}px "Chakra Petch", monospace`; g.fillStyle = '#5b8dff'; g.fillText((G.isMobile ? 'TAP' : 'CLICK') + ' TO EXPLORE  →', 44 * s, h - 48 * s);
    // LED edge
    g.strokeStyle = 'rgba(235,242,255,.9)'; g.lineWidth = 5 * s; g.strokeRect(10 * s, 10 * s, w - 20 * s, h - 20 * s);
    g.strokeStyle = acc + '66'; g.lineWidth = 14 * s; g.strokeRect(20 * s, 20 * s, w - 40 * s, h - 40 * s);
    return c;
  }
  function drawBanner(p, img, w, h) {
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), s = w / 480;
    g.fillStyle = '#05070b'; g.fillRect(0, 0, w, h);
    if (img) { const k = Math.max(w / img.width, h / img.height); g.drawImage(img, (w - img.width * k) / 2, (h - img.height * k) / 2, img.width * k, img.height * k); }
    else { g.fillStyle = p.accent || '#3f7dff'; g.font = `800 italic ${90 * s}px "Barlow Condensed", Impact`; g.textAlign = 'center'; g.fillText(String(p.brand).toUpperCase(), w / 2, h / 2); }
    g.font = `600 ${22 * s}px "Chakra Petch", monospace`; const txt = tag(p).toUpperCase(), tw = g.measureText(txt).width + 26 * s;
    g.fillStyle = p.demo ? '#ffb547' : '#e8edf5'; g.fillRect((w - tw) / 2, 40 * s, tw, 38 * s); g.fillStyle = '#05070c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, 60 * s);
    return c;
  }

  function buildFixture(p) {
    const fx = p.slotDef.fixture, W = WALLS[fx.wall]; if (!W) return null;
    const banner = fx.type === 'banner', w = fx.w || (banner ? 1.6 : 2.2), h = fx.h || (banner ? 4.0 : 3.0), y = fx.y || (banner ? 3.45 : 1.9);
    const center = W.pos(fx.at).setY(y).addScaledVector(W.n, banner ? .38 : 0);
    const grp = new THREE.Group(); grp.position.copy(center); grp.rotation.y = W.rotY; scene.add(grp);
    const cw = banner ? (G.isMobile ? 320 : 480) : RES, ch = Math.round(cw * h / w);
    const tex = new THREE.CanvasTexture(banner ? drawBanner(p, null, cw, ch) : drawCard(p, null, cw, ch)); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
    let face;
    if (banner) {
      const geo = new THREE.PlaneGeometry(w, h, 1, 24), pa = geo.attributes.position; for (let i = 0; i < pa.count; i++) pa.setZ(i, Math.sin(pa.getY(i) * 2.2) * .035); geo.computeVertexNormals();
      face = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0xffffff, emissiveIntensity: .78, roughness: .92, side: THREE.DoubleSide }));
      const rod = new THREE.MeshStandardMaterial({ color: 0x15171b, metalness: .8, roughness: .3 });
      for (const yy of [h / 2 + .03, -h / 2 - .03]) { const r = new THREE.Mesh(new THREE.CylinderGeometry(.022, .022, w + .16, 10), rod); r.rotation.z = Math.PI / 2; r.position.y = yy; grp.add(r); }
      const cable = new THREE.MeshBasicMaterial({ color: 0x2a2e36 });
      for (const xx of [-w / 2 + .05, w / 2 - .05]) { const cb = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, 6 - (y + h / 2), 4), cable); cb.position.set(xx, h / 2 + (6 - (y + h / 2)) / 2, 0); grp.add(cb); }
      const halo = new THREE.Mesh(new THREE.PlaneGeometry(w * 2.6, h * 1.5), new THREE.MeshBasicMaterial({ map: glowTex, color: new THREE.Color(p.accent || '#3f7dff').multiplyScalar(.5), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      halo.position.z = -.37; grp.add(halo);
    } else {
      const frame = new THREE.Mesh(new THREE.BoxGeometry(w + .16, h + .16, .1), new THREE.MeshStandardMaterial({ color: 0x0b0d11, metalness: .75, roughness: .32, envMapIntensity: .7 }));
      frame.position.z = .05; grp.add(frame); pickables.push(frame); frame.userData.sp = p.id;
      face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(1.05, 1.05, 1.08) }));
      face.position.z = .102;
      const halo = new THREE.Mesh(new THREE.PlaneGeometry(w * 2.3, h * 1.55), new THREE.MeshBasicMaterial({ map: glowTex, color: new THREE.Color(p.accent || '#3f7dff').multiplyScalar(.42), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      halo.position.z = .004; grp.add(halo);
      const spill = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.9, 2.2), new THREE.MeshBasicMaterial({ map: glowTex, color: new THREE.Color(p.accent || '#3f7dff').multiplyScalar(.22), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      spill.rotation.x = -Math.PI / 2; spill.position.set(0, -y + .008, 1.0); grp.add(spill);
    }
    grp.add(face); face.userData.sp = p.id; pickables.push(face);
    const it = { p, kind: 'fixture', grp, face, tex, w, h, banner, center, normal: W.n.clone(), cw, ch, box: new THREE.Box3().setFromObject(grp) };
    loadImg(p.image).then(img => { if (!img) return; try { const cv = banner ? drawBanner(p, img, cw, ch) : drawCard(p, img, cw, ch); tex.image = cv; tex.needsUpdate = true; G.wake?.(400); } catch (e) { console.warn('[sponsors] image', p.id, e); } });
    if (p.model) it.wantModel = true;
    return it;
  }

  /* ---------- floor display: a full-size 3D model on a lit plinth, for a partner whose product we have ----------
     placement.floor = { model, at: [x, z], face: [x, z] (which way the display looks), front: [x, z] (the model's best side), w, h } */
  function buildFloor(p) {
    const f = p.floor, n = new THREE.Vector3(f.face[0], 0, f.face[1]).normalize(), grp = new THREE.Group(); grp.position.set(f.at[0], 0, f.at[1]); scene.add(grp);
    const R = f.radius || 1.15, acc = new THREE.Color(p.accent || '#3f7dff');
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(R, R + .03, .09, 72), new THREE.MeshStandardMaterial({ color: 0x24272d, metalness: .55, roughness: .42, envMapIntensity: .5 })); disc.position.y = .045; grp.add(disc);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(R + .01, .012, 8, 96), new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .98, .95).multiplyScalar(1.7) })); ring.rotation.x = Math.PI / 2; ring.position.y = .088; grp.add(ring);
    const flat = (size, color, op, y, add) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: glowTex, color, opacity: op, transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending })); m.rotation.x = -Math.PI / 2; m.position.y = y; grp.add(m); return m; };
    flat(R * 4.4, acc.clone().multiplyScalar(.3), 1, .008, true); flat(R * 1.9, 0xb8c4d8, .3, .0925, true);
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(4.2, 3.6), new THREE.MeshBasicMaterial({ map: glowTex, color: new THREE.Color(.13, .15, .19), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); halo.position.copy(n).multiplyScalar(-1.3).setY(1.0); halo.rotation.y = Math.atan2(n.x, n.z); grp.add(halo);
    disc.userData.sp = p.id; pickables.push(disc);
    const it = { p, kind: 'fixture', floor: true, grp, w: f.w || 1.9, h: f.h || 1.7, center: new THREE.Vector3(f.at[0], .85, f.at[1]), normal: n }; disc.userData.spItem = it;
    setTimeout(async () => { try {
      const g = await (await getLoader()).loadAsync(asset(f.model)), m = g.scene, bb = new THREE.Box3().setFromObject(m), c = bb.getCenter(new THREE.Vector3());
      m.position.set(-c.x, -bb.min.y, -c.z); const h = new THREE.Group(); h.add(m); h.position.y = .09; h.rotation.y = Math.atan2(n.x, n.z) - Math.atan2(f.front[0], f.front[1]);
      m.traverse(o => { if (o.isMesh) { o.userData.sp = p.id; o.userData.spItem = it; o.material.envMapIntensity = 1.5; pickables.push(o); } }); grp.add(h); it.ready = true; G.wake?.(800);
    } catch (e) { console.warn('[sponsors] floor model', p.id, e); } }, 600);
    return it;
  }
  // step out of the shot when the camera passes behind the display (zoomed-out orbits and robot cinematics)
  const fA = new THREE.Vector3(), fB = new THREE.Vector3();
  function floorClear(it) { if (focused) return true; fA.copy(it.center).sub(camera.position); fB.copy(controls.target).sub(camera.position); const d = fA.length(); return d > 2.2 && !(d < fB.length() && fA.angleTo(fB) < .5); }

  /* ---------- vehicle placements: hotspots on the real car models ---------- */
  const pinLayer = $('#hots');
  const entries = live.flatMap(p => p.floor && p.floor.model ? [{ p, floor: true }, { p, poster: true }] : [{ p }]);
  for (const { p, floor, poster } of entries) {
    const s = p.slotDef; let it;
    if (floor) it = buildFloor(p);
    else if (s.zone === 'garage' && s.fixture) it = buildFixture(p);
    else if (s.car && s.point) it = { p, kind: 'vehicle', car: s.car, point: new THREE.Vector3(...s.point), normal: new THREE.Vector3(...(s.normal || [0, 1, 0])).normalize() };
    if (!it) continue; if (poster) it.poster = true;
    const pin = document.createElement('button'); pin.className = 'sp-pin'; pin.setAttribute('aria-label', `${p.brand} ${p.product}`);
    pin.innerHTML = `<i></i><span>${p.demo ? '<em>Demo</em>' : ''}${esc(p.brand)}</span>`;
    pin.onclick = e => { e.stopPropagation(); track('product_hotspot_click', p, { method: 'pin' }); openProduct(it, 'pin'); };
    pinLayer.appendChild(pin); it.pin = pin; items.push(it);
  }
  for (const id of ['mustang', 'brz']) occluders.push({ get car() { return CARS[id]; } }); // either car may still be on its way
  for (const [x, z] of [[-12, -14], [12, -14], [-16, 10]]) occluders.push({ box: new THREE.Box3(new THREE.Vector3(x - .4, 0, z - .4), new THREE.Vector3(x + .4, 6, z + .4)) });

  /* ---------- 3D product models, only when a partner supplies a licensed one ---------- */
  let gltf;
  async function getLoader() {
    if (!gltf) { const [{ GLTFLoader }, { MeshoptDecoder }] = await Promise.all([import('three/addons/loaders/GLTFLoader.js'), import('three/addons/libs/meshopt_decoder.module.js')]); gltf = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); }
    return gltf;
  }
  async function loadModel(it) {
    if (it.modelLoading || !it.p.model) return; it.modelLoading = true;
    try {
      await getLoader();
      const g = await gltf.loadAsync(asset(it.p.model)), m = g.scene, bb = new THREE.Box3().setFromObject(m), size = bb.getSize(new THREE.Vector3()), k = (it.p.modelSize || (it.kind === 'fixture' ? 1.1 : .3)) / Math.max(size.x, size.y, size.z);
      m.scale.setScalar(k); m.position.sub(bb.getCenter(new THREE.Vector3()).multiplyScalar(k));
      const holder = new THREE.Group(); holder.add(m); m.traverse(o => { if (o.isMesh) { o.userData.sp = it.p.id; pickables.push(o); } });
      if (it.kind === 'fixture') { holder.position.set(0, -it.h * .12, .7); it.grp.add(holder); it.spin = holder; }
      else { holder.position.copy(it.point).add(new THREE.Vector3(...(it.p.modelOffset || [0, 0, 0]))); CARS[it.car].add(holder); }
    } catch (e) { console.warn('[sponsors] model', it.p.id, e); }
  }

  /* ---------- picking ---------- */
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let down = null;
  const carBox = new THREE.Box3(), hitV = new THREE.Vector3();
  const pick = (e, precise) => { if (G.exploring?.()) return null; const r = renderer.domElement.getBoundingClientRect(); ndc.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(pickables, false)[0]; if (!hit) return null;
    if (precise) { const carHit = ray.intersectObjects(Object.values(CARS).filter(c => c.visible), true)[0]; if (carHit && carHit.distance < hit.distance) return null; }
    else for (const c of Object.values(CARS)) { if (!c.visible) continue; carBox.setFromObject(c); const b = ray.ray.intersectBox(carBox, hitV); if (b && b.distanceTo(ray.ray.origin) < hit.distance) return null; }
    return hit.object.userData.spItem || items.find(i => i.p.id === hit.object.userData.sp && !i.floor) || null; };
  renderer.domElement.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
  renderer.domElement.addEventListener('pointerup', e => { if (!down) return; const moved = Math.hypot(e.clientX - down.x, e.clientY - down.y), dt = performance.now() - down.t; down = null;
    if (moved > 7 || dt > 650) return; const it = pick(e, true); if (!it) return; track('product_hotspot_click', it.p, { method: '3d' }); openProduct(it, '3d'); });
  let hoverT = 0, hovered = null;
  if (!G.isMobile) renderer.domElement.addEventListener('pointermove', e => { const n = performance.now(); if (n - hoverT < 70 || e.buttons) return; hoverT = n;
    const it = pick(e); if (it !== hovered) { if (hovered && hovered.face) hovered.face.material.color.setScalar(1.05); hovered = it; if (it && it.face) it.face.material.color.setScalar(1.32); renderer.domElement.style.cursor = it ? 'pointer' : ''; } });

  /* ---------- focus camera on a product, and back ---------- */
  const back = $('#spBack'); let focused = null;
  const LIMITS = { min: controls.minDistance, max: controls.maxDistance };
  function exitFocus() { if (!focused) return false; focused = null; document.body.classList.remove('sp-focus'); G.focus = false; back.classList.remove('on');
    controls.minDistance = LIMITS.min; controls.maxDistance = LIMITS.max; controls.minAzimuthAngle = -Infinity; controls.maxAzimuthAngle = Infinity; return true; }
  G.exitFocus = exitFocus;
  back.onclick = () => { exitFocus(); const C = G.cams(); G.camTo(...(G.getMode() === 'both' ? C.both : C.single), 1500); };
  async function focusOn(it) {
    controls.autoRotate = false; G.focus = true; focused = it; document.body.classList.toggle('sp-focus', it.kind === 'fixture');
    if (it.kind === 'vehicle') {
      const mode = G.getMode(); if (!(mode === it.car || mode === 'both') || !CARS[it.car]?.visible) { await G.select(it.car); if (!CARS[it.car]) return; G.focus = true; focused = it; if (pbody.dataset.sp === it.p.id && !panel.classList.contains('open')) { panel.classList.add('open', 'prod'); openId = it.p.id; openT = performance.now(); openP = it.p; } /* switching cars closes the panel; a direct product link needs it back */ }
      const wp = CARS[it.car].localToWorld(it.point.clone()), wn = it.normal.clone().transformDirection(CARS[it.car].matrixWorld);
      controls.minDistance = 1.2; controls.maxDistance = 8; controls.minAzimuthAngle = -Infinity; controls.maxAzimuthAngle = Infinity;
      const cam = wp.clone().addScaledVector(wn, G.isMobile ? 4.2 : 3.4).add(new THREE.Vector3(0, .5, 0)); cam.y = Math.max(cam.y, .35);
      await G.camTo(cam.toArray(), wp.toArray(), 1500);
    } else {
      // frame the whole display, and on desktop nudge it left so the product panel doesn't cover it
      const vf = THREE.MathUtils.degToRad(camera.fov), asp = innerWidth / innerHeight;
      const dist = Math.max(it.h * 1.55 / (2 * Math.tan(vf / 2)), it.w * 1.6 / (2 * Math.tan(vf / 2) * asp));
      const right = new THREE.Vector3(it.normal.z, 0, -it.normal.x);
      const panelShift = innerWidth > 820 ? (Math.min(420, innerWidth) / innerWidth) * dist * Math.tan(vf / 2) * asp : 0;
      const tgt = it.center.clone().addScaledVector(right, panelShift);
      const cam = tgt.clone().addScaledVector(it.normal, dist).add(new THREE.Vector3(0, .15, 0));
      const az = Math.atan2(it.normal.x, it.normal.z);
      controls.minDistance = 2; controls.maxDistance = dist + 4;
      await G.camTo(cam.toArray(), tgt.toArray(), 1700);
      if (focused === it) { controls.minAzimuthAngle = az - 1.0; controls.maxAzimuthAngle = az + 1.0; }
      if (it.wantModel) loadModel(it);
    }
    if (focused === it) back.classList.add('on');
    if (it.kind === 'vehicle' && it.p.model) loadModel(it);
  }

  /* ---------- product panel ---------- */
  const panel = $('#panel'), pbody = $('#pbody'); let openId = null, openT = 0, openP = null;
  const mono = p => String(p.brand || '?').split(/\s+/).filter(w => /[A-Za-z0-9]/.test(w[0])).map(w => w[0]).join('').slice(0, 2).toUpperCase();
  function linkAttrs(p) { return `target="_blank" rel="noopener noreferrer${p.demo ? '' : ' sponsored'}" referrerpolicy="strict-origin-when-cross-origin"`; }
  function closeTrack() { if (openId) { track('product_panel_close', openP, { dwell_ms: Math.round(performance.now() - openT) }); openId = null; openP = null; } }
  function openProduct(it, method) {
    if (openId && openId !== it.p.id) closeTrack();
    const p = it.p, aff = safeUrl(p.affiliateUrl), site = safeUrl(p.url), primary = aff || site, video = p.videoUrl ? (safeUrl(p.videoUrl) || (/^assets\//.test(p.videoUrl) ? asset(p.videoUrl) : '')) : '';
    const off = isOfficial(p), acc = p.accent || '#3f7dff';
    pbody.innerHTML = `${p.demo ? `<div class="sp-disc"><span class="sp-tag">${esc(tag(p))}</span><span>${esc(disclosure(p))}</span></div>` : ''}
      <div class="hud sp-k ${off ? 'off' : ''}">${esc(off ? p.slotDef.officialTitle : p.slotDef.label)}</div>
      <div class="sp-brand" style="--a:${esc(acc)}">${p.brandLogo ? `<img src="${esc(asset(p.brandLogo))}" alt="${esc(p.brand)} logo">` : `<span class="sp-mono">${esc(mono(p))}</span>`}<b>${esc(p.brand)}</b></div>
      <h3 class="chrome">${esc(p.product)}</h3>
      ${p.image ? `<div class="sp-photo" style="--a:${esc(acc)}"><img src="${esc(asset(p.image))}" alt="${esc(p.brand + ' ' + p.product)}">${p.demo ? '<span class="sp-tag">Demo product</span>' : ''}</div>` : ''}
      ${p.description ? `<p>${esc(p.description)}</p>` : ''}
      ${p.experience ? `<div class="sp-block"><span class="hud">Our experience</span><p>${esc(p.experience)}</p></div>` : ''}
      ${p.compatibility ? `<div class="sp-row"><span class="hud">${esc(p.compatibilityLabel || 'Fits')}</span><b>${esc(p.compatibility)}</b></div>` : ''}
      ${p.discountCode ? `<div class="sp-code"><span class="hud">Code</span><b>${esc(p.discountCode)}</b><button type="button" id="spCopy">Copy</button></div>` : ''}
      <div class="btns">${primary ? `<a class="btn primary" id="spExplore" href="${esc(primary)}" ${linkAttrs(p)}>Explore product ↗</a>` : ''}
        ${video ? `<button type="button" class="btn" id="spWatch">Watch our review ▶</button>` : ''}</div>
      ${(aff && site) || (p.relatedContent || []).length ? `<div class="sp-links">${aff && site ? `<a href="${esc(site)}" ${linkAttrs(p)} id="spSite">Visit the ${esc(p.brand)} website ↗</a>` : ''}${(p.relatedContent || []).filter(r => safeUrl(r.url)).map((r, i) => `<a href="${esc(safeUrl(r.url))}" target="_blank" rel="noopener noreferrer" data-rc="${i}">${esc(r.label || 'Related GEAR BROZ content')} ↗</a>`).join('')}</div>` : ''}
      <p class="sp-fine">${esc(disclosure(p))} Links open in a new tab, so the garage stays where you left it.</p>
      <a class="sp-pitch" href="${esc(inquiry)}" data-track="garage_inquiry_click"><b>Want your product in the garage?</b> See partnership options →</a>`;
    panel.classList.add('open', 'prod'); pbody.dataset.sp = p.id; openId = p.id; openT = performance.now(); openP = p;
    track('product_panel_open', p, { method });
    const ex = $('#spExplore'); if (ex) ex.onclick = () => track(aff ? 'product_affiliate_click' : 'product_website_click', p, { url: primary, cta: 'explore_product' });
    const si = $('#spSite'); if (si) si.onclick = () => track('product_website_click', p, { url: site, cta: 'brand_website' });
    pbody.querySelectorAll('[data-rc]').forEach(a => a.onclick = () => track('related_content_click', p, { url: a.href }));
    const cp = $('#spCopy'); if (cp) cp.onclick = () => { copyText(p.discountCode); cp.textContent = 'Copied'; toast('Code copied'); track('discount_code_copy', p, { code: p.discountCode }); };
    const wv = $('#spWatch'); if (wv) wv.onclick = () => openVideo(p, video);
    if (method !== 'list-keep') focusOn(it);
  }
  function copyText(t) { // clipboard API when allowed, textarea fallback otherwise; never blocks the page
    try { if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).catch(() => fallback()); return; } } catch (e) {}
    fallback(); function fallback() { const ta = document.createElement('textarea'); ta.value = t; ta.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (e) {} ta.remove(); } }
  const toast = t => { const el = $('#spToast'); el.textContent = t; el.classList.add('on'); setTimeout(() => el.classList.remove('on'), 1400); };
  // Track how long a product panel stayed open, however it was closed.
  new MutationObserver(() => {
    const isOpen = panel.classList.contains('open') && pbody.dataset.sp === openId;
    if (openId && !isOpen) { track('product_panel_close', openP, { dwell_ms: Math.round(performance.now() - openT) }); openId = null; openP = null; }
    if ((!panel.classList.contains('open') || !pbody.dataset.sp) && panel.classList.contains('prod')) panel.classList.remove('prod');
  }).observe(panel, { attributes: true, attributeFilter: ['class'] });
  new MutationObserver(() => { if (!pbody.querySelector('.sp-fine,.sp-list')) { delete pbody.dataset.sp; if (panel.classList.contains('prod')) panel.classList.remove('prod'); if (openId) { track('product_panel_close', openP, { dwell_ms: Math.round(performance.now() - openT) }); openId = null; } } }).observe(pbody, { childList: true });
  addEventListener('keydown', e => { if (e.key === 'Escape') { if ($('#spModal').classList.contains('on')) closeVideo(); else panel.classList.remove('open'); } });

  /* ---------- review video ---------- */
  let vState = null;
  function openVideo(p, url) {
    const m = $('#spModal'), box = $('#spVbox'), yt = /(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/shorts\/)([\w-]{6,})/.exec(url), vm = /vimeo\.com\/(\d+)/.exec(url);
    track('product_video_open', p, { video_url: url });
    if (!yt && !vm && !/\.(mp4|webm|m4v)(\?|$)/i.test(url)) { window.open(url, '_blank', 'noopener'); return; }
    box.innerHTML = '<button class="sp-vx" id="spVx" aria-label="Close video">✕</button>' + (yt ? `<iframe src="https://www.youtube-nocookie.com/embed/${yt[1]}?autoplay=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen title="Review video"></iframe>`
      : vm ? `<iframe src="https://player.vimeo.com/video/${vm[1]}?autoplay=1" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="Review video"></iframe>` : `<video controls playsinline autoplay preload="metadata" src="${esc(url)}"></video>`);
    $('#spVcap').textContent = p.demo ? 'Demo clip: garage footage standing in for a GEAR BROZ review video.' : `${p.brand} · ${p.product}`;
    m.classList.add('on'); $('#spVx').onclick = closeVideo; m.onclick = e => { if (e.target === m) closeVideo(); };
    const v = box.querySelector('video'); vState = { p, marks: new Set(), played: false };
    if (v) {
      v.addEventListener('play', () => { if (!vState.played) { vState.played = true; track('product_video_play', p); } });
      v.addEventListener('timeupdate', () => { if (!v.duration) return; const pct = v.currentTime / v.duration * 100; for (const mk of [25, 50, 75]) if (pct >= mk && !vState.marks.has(mk)) { vState.marks.add(mk); track('product_video_progress', p, { percent: mk }); } });
      v.addEventListener('ended', () => track('product_video_complete', p));
    }
  }
  function closeVideo() { $('#spModal').classList.remove('on'); $('#spVbox').innerHTML = ''; vState = null; }

  /* ---------- products list ---------- */
  let listMode = false;
  function openList() {
    closeTrack();
    const order = items.filter(i => !i.poster).sort((a, b) => (a.kind === b.kind ? 0 : a.kind === 'vehicle' ? -1 : 1));
    pbody.innerHTML = `<div class="hud sp-k">Featured in the garage</div><h3 class="chrome">Products</h3>
      <p>Tap a product to fly to it. ${order.some(i => i.p.demo) ? 'Demo placements are labeled. They show how a real partner would appear.' : ''}</p>
      <div class="sp-list">${order.map((it, i) => `<button type="button" class="sp-item" data-i="${items.indexOf(it)}" style="--a:${esc(it.p.accent || '#3f7dff')}"><span class="th">${it.p.image ? `<img src="${esc(asset(it.p.image))}" alt="">` : ''}</span><div><span class="sp-tag ${it.p.demo ? '' : 'real'}">${esc(tag(it.p))}</span><b>${esc(it.p.brand)}</b><small>${esc(it.p.product)} · ${esc(it.kind === 'vehicle' ? (it.car === 'mustang' ? 'On the Mustang' : 'On the BRZ') : 'In the garage')}</small></div></button>`).join('')}</div>
      <a class="sp-pitch" href="${esc(inquiry)}" data-track="garage_inquiry_click"><b>Feature your product here.</b> See partnership options →</a>`;
    pbody.dataset.sp = 'list'; panel.classList.add('open', 'prod');
    pbody.querySelectorAll('.sp-item').forEach(b => b.onclick = () => openProduct(items[+b.dataset.i], 'list'));
    track('products_list_open', null, { products_live: live.length });
  }
  btn.onclick = () => { listMode = !listMode; btn.classList.toggle('on', listMode); if (listMode) openList(); else if (pbody.dataset.sp === 'list') panel.classList.remove('open'); };

  /* ---------- per frame: pins, banner sway, model spin; 4x a second: measured impressions ---------- */
  const v = new THREE.Vector3(), camDir = new THREE.Vector3(), tmp = new THREE.Vector3(), corners = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
  const IMP = new Map(); let acc = 0, ready = false; setTimeout(() => ready = true, 800);
  const carBoxes = () => occluders.map(o => o.box || (o.car && o.car.visible ? new THREE.Box3().setFromObject(o.car) : null)).filter(Boolean);
  function viewable(it) {
    if (it.kind === 'vehicle') return it.pin.style.display === 'flex' && !it.pin.classList.contains('dim');
    tmp.copy(camera.position).sub(it.center); if (tmp.dot(it.normal) < .3) return false;
    const hw = it.w / 2, hh = it.h / 2, right = new THREE.Vector3(it.normal.z, 0, -it.normal.x);
    let minX = 1e9, minY = 1e9, maxX = -1e9, maxY = -1e9, behind = false;
    [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(([a, b], i) => { corners[i].copy(it.center).addScaledVector(right, a * hw).add(tmp.set(0, b * hh, 0)).project(camera); if (corners[i].z > 1) behind = true;
      const x = (corners[i].x * .5 + .5) * innerWidth, y = (-corners[i].y * .5 + .5) * innerHeight; minX = Math.min(minX, x); maxX = Math.max(maxX, x); minY = Math.min(minY, y); maxY = Math.max(maxY, y); });
    if (behind || maxY - minY < 40) return false;
    const vis = Math.max(0, Math.min(maxX, innerWidth) - Math.max(minX, 0)) * Math.max(0, Math.min(maxY, innerHeight) - Math.max(minY, 0)), area = (maxX - minX) * (maxY - minY);
    if (vis / area < .5) return false;
    // occlusion by the cars or pillars (bounding boxes, so this errs toward counting fewer impressions)
    ray.set(camera.position, tmp.copy(it.center).sub(camera.position).normalize()); const d = camera.position.distanceTo(it.center);
    for (const b of carBoxes()) { const hit = ray.ray.intersectBox(b, v); if (hit && camera.position.distanceTo(hit) < d - .2) return false; }
    return true;
  }
  G.onFrame((now, dt) => {
    const busy = G.busy(), mode = G.getMode(), showPins = (listMode || G.inspect()) && !busy; camera.getWorldDirection(camDir);
    for (const it of items) {
      if (it.floor) it.grp.visible = floorClear(it);
      if (it.spin) it.spin.rotation.y += dt * .0005;
      let p3;
      if (it.kind === 'vehicle') { const car = CARS[it.car]; if (!showPins || !car || !car.visible || !(mode === it.car || mode === 'both')) { it.pin.style.display = 'none'; continue; }
        p3 = v.copy(it.point); car.localToWorld(p3); tmp.copy(it.normal).transformDirection(car.matrixWorld); it.pin.classList.toggle('dim', tmp.dot(camDir) > .1); }
      else { if (!listMode || busy) { it.pin.style.display = 'none'; continue; } p3 = v.copy(it.center).add(tmp.set(0, it.h / 2 + .25, 0)); it.pin.classList.remove('dim'); }
      p3.project(camera); if (p3.z > 1 || Math.abs(p3.x) > 1.05 || Math.abs(p3.y) > 1.05) { it.pin.style.display = 'none'; continue; }
      it.pin.style.display = 'flex'; it.pin.style.transform = `translate(${(p3.x * .5 + .5) * innerWidth}px, ${(-p3.y * .5 + .5) * innerHeight}px)`;
    }
    acc += dt; if (acc < 250) return; const step = acc; acc = 0;
    if (!ready || document.hidden || $('#loader')) return;
    for (const it of items) {
      if (it.poster || (it.floor && (!it.ready || !it.grp.visible))) continue; // one impression per product, counted on the floor display
      const st = IMP.get(it.p.id) || { t: 0, fired: false }; IMP.set(it.p.id, st); if (st.fired) continue;
      if (viewable(it)) { st.t += step; if (st.t >= 1000) { st.fired = true; track('product_impression', it.p, { view: it.kind === 'vehicle' ? 'hotspot' : '3d_display', rule: 'min 50% on screen, 40px tall, 1s continuous, once per visit' }); if (it.wantModel) loadModel(it); } }
      else st.t = 0;
    }
  });

  /* ---------- deep links: ?product=<id> opens a product, ?products=1 opens the list ---------- */
  const deep = q.get('product') && items.find(i => i.p.id === q.get('product'));
  if (deep) setTimeout(() => { track('product_hotspot_click', deep.p, { method: 'deeplink' }); openProduct(deep, 'deeplink'); }, 1600);
  else if (q.get('products') === '1') setTimeout(() => btn.click(), 1600);
  G.sponsors = { items, openProduct: id => { const it = items.find(i => i.p.id === id); if (it) openProduct(it, 'api'); }, impressions: IMP };
}
