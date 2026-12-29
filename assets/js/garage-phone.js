/* GEAR BROZ garage on phones and tablets: the dock, sheets, touch extras, sharing, the Back button and recovery.
   Loaded by /garage after the first picture is up. Looks only; the cars, cabins and placements live in their own files. */
const I = {
  more: '<path d="M4 7h16M4 12h16M4 17h10"/>', share: '<path d="M12 15V3M7.500 7.500L12 3l4.500 4.500M5 12v8h14v-8"/>', vr: '<path d="M3 8.500h18v8.500h-5.500l-1.700-2.600a2.200 2.200 0 0 0-3.600 0L8.500 17H3z"/>',
  clean: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>', reset: '<path d="M3 12a9 9 0 1 0 3-6.700"/><path d="M3 4v5h5"/>', specs: '<path d="M4 6h10M4 12h16M4 18h7"/><circle cx="18" cy="6" r="2"/><circle cx="15" cy="18" r="2"/>',
  ig: '<rect x="4" y="4" width="16" height="16" rx="4"/><circle cx="12" cy="12" r="3.500"/><path d="M16.500 7.500h.01"/>', browser: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>'
};
const svg = k => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">${I[k]}</svg>`;
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export async function init(G, { START, DATA, remember, portrait }) {
  const $ = s => document.querySelector(s), body = document.body, cv = G.renderer.domElement, panel = $('#panel'), track = (e, p) => window.GB?.track?.(e, p);
  const phone = () => innerWidth <= 820 || innerHeight <= 480, touch = matchMedia('(pointer: coarse)').matches;
  // apps that open links in their own small browser: no full screen, sometimes no share menu, links that can't always open Mail
  const inApp = /Instagram|FBAN|FBAV|musical_ly|TikTok|BytedanceWebview|Snapchat|Twitter|Pinterest|LinkedInApp/i.test(navigator.userAgent);
  const active = () => (G.getMode() === 'brz' ? G.brz : G.getMode() === 'mustang' ? G.mus : null)?.explorer;

  /* ---------- short messages ---------- */
  const note = document.createElement('div'); note.className = 'gnote'; note.setAttribute('role', 'status'); body.append(note); let noteT = 0;
  const say = (t, ms = 3200) => { note.textContent = t; note.classList.add('on'); clearTimeout(noteT); noteT = setTimeout(() => note.classList.remove('on'), ms); };
  addEventListener('gb:note', e => say(e.detail));

  /* ---------- More ---------- */
  const more = document.createElement('button'); more.className = 'tool'; more.id = 'tMore'; more.type = 'button'; more.setAttribute('aria-expanded', 'false'); more.innerHTML = svg('more') + '<span>More</span>'; $('.tools').append(more);
  const sheet = document.createElement('section'); sheet.className = 'gsheet'; sheet.setAttribute('role', 'dialog'); sheet.setAttribute('aria-label', 'More'); sheet.inert = true;
  sheet.innerHTML = `<button class="gs-x" aria-label="Close">✕</button><div class="gs-in">${[['share', 'share', 'Send this car'], ['specs', 'specs', 'Build specs'], ['clean', 'clean', 'Clean view'], ['reset', 'reset', 'Reset camera'], ['vr', 'vr', 'VR and AR'], inApp ? ['browser', 'browser', 'Open in browser'] : ['ig', 'ig', 'Instagram']].map(([a, i, t]) => `<button type="button" data-a="${a}">${svg(i)}<span>${t}</span></button>`).join('')}</div>`;
  body.append(sheet);
  const openMore = v => { sheet.classList.toggle('open', v); sheet.inert = !v; more.classList.toggle('on', v); more.setAttribute('aria-expanded', v); if (v) panel.classList.remove('open'); };
  more.onclick = () => openMore(!sheet.classList.contains('open')); sheet.querySelector('.gs-x').onclick = () => openMore(false);
  const ACT = { share, specs, clean: () => clean(true), reset: () => G.reset(), vr: () => $('#xrBar button')?.click(), ig: () => { track('garage_instagram'); window.open('https://www.instagram.com/gearbrozofficial/', '_blank', 'noopener'); }, browser: async () => { await copy(link()); say('Link copied. Tap ••• at the top, then “Open in browser”.', 5200); } };
  sheet.addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (!b) return; openMore(false); ACT[b.dataset.a](); });

  /* ---------- sharing: a link that opens on the same car, inside or out ---------- */
  function link() { const u = new URL('/garage', location.origin), m = G.getMode(); u.searchParams.set('car', m); if (active()?.inCar) u.searchParams.set('view', 'inside'); if (G.lightsOn()) u.searchParams.set('lights', '1'); return u.toString(); }
  async function copy(t) { try { if (navigator.clipboard && isSecureContext) { await navigator.clipboard.writeText(t); return true; } } catch (e) {} const a = document.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;opacity:0;font-size:16px'; body.append(a); a.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (e) {} a.remove(); return ok; }
  async function share() { const url = link(), m = G.getMode(), name = m === 'both' ? 'the Mustang GT and the Subaru BRZ' : 'the ' + DATA.cars[m].name; track('garage_share', { car: m });
    if (navigator.share) { try { await navigator.share({ title: 'The GEAR BROZ Garage', text: `Walk around ${name} in 3D`, url }); return; } catch (e) { if (e.name === 'AbortError') return; } }
    if (await copy(url)) say('Link copied. Paste it anywhere.'); else { $('#pbody').innerHTML = `<h3 class="chrome">Share the garage</h3><p>Press and hold the link to copy it.</p><input class="gs-link" readonly value="${esc(url)}">`; panel.classList.add('open'); } }

  /* ---------- specs, which used to be hidden on phones ---------- */
  function specs() { const m = G.getMode(), list = m === 'both' ? ['mustang', 'brz'] : [m];
    $('#pbody').innerHTML = list.map(id => { const c = DATA.cars[id]; return `<div class="hud" style="color:var(--muted)">${esc(c.owner)}</div><h3 class="chrome">${esc(c.name)}</h3><ul class="gs-spec">${c.specs.map(s => `<li><span>${esc(s[0])}</span><b>${esc(s[1])}</b></li>`).join('')}</ul>`; }).join(''); panel.classList.add('open'); track('garage_specs', { car: m }); }
  $('#spec').addEventListener('click', () => { if (phone()) specs(); });

  /* ---------- clean view: just the car, with one clear way out ---------- */
  const out = document.createElement('button'); out.className = 'gclean'; out.type = 'button'; out.textContent = 'Exit clean view'; body.append(out);
  const root = document.documentElement, rq = root.requestFullscreen || root.webkitRequestFullscreen, full = () => document.fullscreenElement || document.webkitFullscreenElement;
  function clean(v) { body.classList.toggle('clean', v); if (v) { say('Drag to spin. Pinch to zoom.'); track('garage_clean_view'); if (rq && !full()) try { rq.call(root)?.catch?.(() => {}); } catch (e) {} } else if (full()) (document.exitFullscreen || document.webkitExitFullscreen).call(document); }
  out.onclick = () => clean(false); for (const n of ['fullscreenchange', 'webkitfullscreenchange']) document.addEventListener(n, () => { if (!full() && rq) body.classList.remove('clean'); });

  /* ---------- sheets slide up from the bottom; the picture moves up with them so the car stays in view ---------- */
  const isOpen = () => panel.classList.contains('open');
  function lift() { const o = isOpen() && phone(); body.classList.toggle('sheet-up', o); if (o) { const r = panel.getBoundingClientRect(); body.style.setProperty('--lift', portrait() ? `0px,${-Math.round(Math.max(0, panel.offsetHeight / 2 - innerHeight * .05))}px` : `${-Math.round(r.width / 2)}px,0px`); openMore(false); } }
  new MutationObserver(lift).observe(panel, { attributes: true, attributeFilter: ['class'] }); if (window.ResizeObserver) new ResizeObserver(() => isOpen() && lift()).observe(panel); panel.setAttribute('role', 'dialog'); $('#px').setAttribute('aria-label', 'Close');
  // while a sheet is up, dragging still turns the car, and a tap on the car puts the sheet away instead of pressing something underneath
  let guard = 0, start = null; G.tapGuard = () => performance.now() - guard < 80;
  cv.addEventListener('pointerdown', e => { start = { x: e.clientX, y: e.clientY, t: e.timeStamp }; }, true); // the moment of the touch itself, so a busy phone still reads taps right
  addEventListener('pointerup', e => { if (e.target !== cv || !start || Math.hypot(e.clientX - start.x, e.clientY - start.y) > 9 || e.timeStamp - start.t > 500) return;
    if (sheet.classList.contains('open')) { guard = performance.now(); openMore(false); } else if (isOpen() && phone()) { guard = performance.now(); $('#px').click(); } }, true);

  // swipe a sheet down to dismiss it
  let sw = null; const SH = '.panel.open,.gx-card.on,.gsheet.open';
  addEventListener('touchstart', e => { sw = null; if (e.touches.length > 1 || !phone() || !portrait()) return; const el = e.target.closest?.(SH); if (!el || e.target.closest('input,.acts,iframe')) return; const sc = e.target.closest('.in') || el; if (sc.scrollTop > 0) return; sw = { el, x: e.touches[0].clientX, y: e.touches[0].clientY, t: performance.now(), d: 0, on: false }; }, { passive: true });
  addEventListener('touchmove', e => { if (!sw) return; const dy = e.touches[0].clientY - sw.y, dx = e.touches[0].clientX - sw.x; if (!sw.on) { if (dy < -6 || Math.abs(dx) > 14) { sw = null; return; } if (dy < 8) return; sw.on = true; sw.el.style.transition = 'none'; } if (e.cancelable) e.preventDefault(); sw.d = Math.max(0, dy); sw.el.style.transform = `translateY(${sw.d}px)`; }, { passive: false });
  const drop = () => { if (!sw) return; const s = sw; sw = null; if (!s.on) return; s.el.style.transition = ''; s.el.style.transform = ''; if (s.d > 90 || s.d / (performance.now() - s.t) > .55) { (s.el === panel ? $('#px') : s.el.querySelector('.gx-x,.gs-x')).click(); } };
  addEventListener('touchend', drop, { passive: true }); addEventListener('touchcancel', drop, { passive: true });

  /* ---------- double tap: back to the opening view ---------- */
  let tapped = null;
  cv.addEventListener('pointerup', e => { if (e.pointerType === 'mouse' || !start || Math.hypot(e.clientX - start.x, e.clientY - start.y) > 12 || e.timeStamp - start.t > 350) { tapped = null; return; }
    const now = e.timeStamp; if (G.tapGuard() || performance.now() - (G.tapTaken || 0) < 60) { tapped = null; return; } // that tap belonged to a part of the car
    if (tapped && now - tapped.t < 340 && Math.hypot(e.clientX - tapped.x, e.clientY - tapped.y) < 36) { tapped = null; const X = active(); if (X?.inCar) X.recenter(); else if (!isOpen()) G.reset(); } else tapped = { x: e.clientX, y: e.clientY, t: now }; });
  // iOS only: stop its own page zoom from fighting a pinch on the car. Everywhere else on the page, zoom is left alone.
  for (const n of ['gesturestart', 'gesturechange']) cv.addEventListener(n, e => e.preventDefault(), { passive: false });

  /* ---------- the phone's Back button (or edge swipe) steps out of the car, a sheet or clean view before it leaves the garage ---------- */
  let pushed = false, ignore = false;
  const press = q => { const b = $(q); return b ? () => b.click() : null; };
  const layer = () => (G.locker?.on ? () => G.locker.back() : null) || press('.gp.on .c') || press('.xrc.on .x') || (G.media?.riding || G.media?.boxed ? () => G.media.exit() : null) || (body.classList.contains('gm-open') ? press('.gm [data-a=exit]') : null) || (body.classList.contains('clean') ? () => clean(false) : sheet.classList.contains('open') ? () => openMore(false) : isOpen() ? () => $('#px').click() : active() && active().mode !== 'orbit' ? () => (active().mode === 'bay' ? active().bayShut() : active().exit()) : null);
  if (touch && window.history?.pushState) {
    addEventListener('popstate', () => { if (ignore) { ignore = false; return; } if (!pushed) return; pushed = false; layer()?.(); });
    setInterval(() => { if (document.hidden) return; const l = !!layer(); if (l && !pushed) { pushed = true; history.pushState({ gb: 1 }, ''); } else if (!l && pushed) { pushed = false; ignore = true; history.back(); setTimeout(() => { ignore = false; }, 400); } }, 300);
  }

  /* ---------- graphics memory taken away by the phone ---------- */
  const veil = document.createElement('div'); veil.className = 'glost'; veil.innerHTML = '<p>One moment. Bringing the garage back.</p><button type="button">Reopen the garage</button>'; body.append(veil);
  addEventListener('gb:lost', e => { veil.classList.toggle('on', !!e.detail); veil.classList.toggle('stuck', e.detail === 'stuck'); }); veil.querySelector('button').onclick = () => { remember(); location.reload(); };

  /* ---------- first visit: say what this is, once ---------- */
  let seen = false; try { seen = localStorage.getItem('gb_seen') === '1'; } catch (e) {}
  if (touch && !seen && !START.inside) { say('Drag to spin. Pinch to zoom. Tap a door to open it.', 6500); const bye = () => { note.classList.remove('on'); try { localStorage.setItem('gb_seen', '1'); } catch (e) {} }; cv.addEventListener('pointerdown', bye, { once: true }); }

  // ?view=inside: straight into the driver's seat once the cabin has arrived
  if (START.inside) { const m = START.car, t0 = performance.now(), go = () => { if (G.getMode() !== m || performance.now() - t0 > 180000) return; const X = active(); if (X?.cab && !G.busy() && X.mode === 'orbit') X.enter(); else setTimeout(go, 250); }; go(); }
}
