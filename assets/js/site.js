/* GEAR BROZ shared analytics + attribution. Loaded on every page, including the garage. No dependencies. */
(function () {
  var cfg = window.GB_CONFIG || {};
  var store = {
    get: function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  // Attribution: first touch is kept forever, last touch updates on every tagged visit.
  var q = new URLSearchParams(location.search), keys = ['source', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'ref', 'company'];
  var touch = {}; keys.forEach(function (k) { var v = q.get(k); if (v) touch[k] = v.slice(0, 80); });
  if (Object.keys(touch).length) {
    touch.landing = location.pathname; touch.at = new Date().toISOString();
    if (!store.get('gb_first')) store.set('gb_first', touch);
    store.set('gb_last', touch);
  }
  function attribution() {
    var f = store.get('gb_first') || {}, l = store.get('gb_last') || {};
    return {
      source: l.source || l.utm_source || f.source || f.utm_source || (document.referrer ? new URL(document.referrer).hostname : 'direct'),
      first_source: f.source || f.utm_source || null, campaign: l.utm_campaign || null, company: l.company || f.company || null, landing: f.landing || null
    };
  }

  // Muted format-preview videos: load and play only while on screen (and never with reduced motion).
  (function () {
    var vids = document.querySelectorAll('video[data-autoplay]'); if (!vids.length || !('IntersectionObserver' in window)) return;
    var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { var v = e.target;
      if (e.isIntersecting && !still) { if (!v.src) v.src = v.getAttribute('data-src'); var p = v.play(); if (p && p.catch) p.catch(function () {}); } else if (!e.isIntersecting && v.src) v.pause(); }); }, { threshold: .35 });
    vids.forEach(function (v) { io.observe(v); });
  })();

  // ?internal=1 marks this browser as GEAR BROZ testing traffic (excluded from sponsor reports); ?internal=0 clears it.
  if (q.get('internal') === '1') store.set('gb_internal', true); else if (q.get('internal') === '0') store.set('gb_internal', null);

  // PostHog loads only when a project key is set in site.config.json.
  var queue = [];
  function track(event, props) {
    var p = Object.assign({ page: location.pathname }, attribution(), props || {});
    if (store.get('gb_internal')) p.internal = true;
    if (window.posthog && window.posthog.capture) window.posthog.capture(event, p); else queue.push([event, p]);
    if (window.GB_DEBUG) console.log('[gb]', event, p);
  }
  if (cfg.posthogKey) {
    var s = document.createElement('script'); s.async = true;
    s.src = cfg.posthogHost.replace('.i.posthog.com', '-assets.i.posthog.com') + '/static/array.js';
    s.onload = function () {
      if (!window.posthog) return;
      window.posthog.init(cfg.posthogKey, { api_host: cfg.posthogHost, person_profiles: 'identified_only', capture_pageview: true });
      var a = attribution(); window.posthog.register({ gb_source: a.source, gb_first_source: a.first_source, gb_company: a.company });
      queue.splice(0).forEach(function (e) { window.posthog.capture(e[0], e[1]); });
    };
    document.head.appendChild(s);
  }

  // Declarative tracking: <a data-track="event_name" data-pkg="launch-pack">
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-track]'); if (!el) return;
    track(el.getAttribute('data-track'), { pkg: el.getAttribute('data-pkg') || undefined, label: (el.textContent || '').trim().slice(0, 60) });
  });

  // Carry ?source= through internal sales links so direct Muse links keep attribution in the URL too.
  var src = q.get('source');
  if (src) document.querySelectorAll('a[href*="/partners"],a[href*="/checkout"],a[href*="/consulting"],a[href*="/portfolio"]').forEach(function (a) {
    try { var u = new URL(a.href, location.href); if (u.origin === location.origin && !u.searchParams.has('source')) { u.searchParams.set('source', src); a.href = u.toString(); } } catch (e) {}
  });

  // Menu: closes on a tap outside, on Escape, and when a link in it is chosen.
  var menu = document.querySelector('details.menu');
  if (menu) { document.addEventListener('click', function (e) { if (menu.open && (!menu.contains(e.target) || e.target.closest('.menu-panel a'))) menu.open = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); } }); }

  // Copy with a fallback for in-app browsers that block the clipboard API.
  function copy(t) {
    function old() { var a = document.createElement('textarea'), ok = false; a.value = t; a.style.cssText = 'position:fixed;opacity:0;font-size:16px'; document.body.appendChild(a); a.select(); try { ok = document.execCommand('copy'); } catch (e) {} a.remove(); return ok; }
    try { if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(t).then(function () { return true; }, old); } catch (e) {}
    return Promise.resolve(old());
  }
  // Instagram's and TikTok's built-in browsers sometimes swallow email links. If nothing opened, offer the address instead.
  var toast = null;
  function mailHelp(addr) { if (toast) toast.remove(); toast = document.createElement('div'); toast.className = 'gb-toast'; toast.setAttribute('role', 'status');
    var s = document.createElement('span'), b = document.createElement('button'); s.textContent = 'Email didn\u2019t open? Write to ' + addr; b.type = 'button'; b.textContent = 'Copy'; toast.appendChild(s); toast.appendChild(b); document.body.appendChild(toast);
    b.onclick = function () { copy(addr).then(function (ok) { b.textContent = ok ? 'Copied' : 'Select it'; }); }; var me = toast; setTimeout(function () { me.remove(); }, 9000); }
  if (window.matchMedia && matchMedia('(pointer: coarse)').matches) document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="mailto:"]'); if (!a) return; var left = false, gone = function () { left = true; };
    addEventListener('blur', gone, { once: true }); document.addEventListener('visibilitychange', gone, { once: true });
    setTimeout(function () { if (!left && !document.hidden) mailHelp(decodeURIComponent(a.getAttribute('href').slice(7).split('?')[0])); }, 1400);
  });

  // From the homepage, fetch the garage's code and opening picture once the page is idle, so the garage opens fast. Skipped on slow or metered connections.
  if (location.pathname === '/' && 'connection' in navigator ? !navigator.connection.saveData && navigator.connection.effectiveType === '4g' : location.pathname === '/') addEventListener('load', function () { setTimeout(function () {
    ['/assets/vendor/three-0.170.0.min.js?v=08fd7545', '/assets/vendor/three-addons-0.170.0.min.js?v=396aa7f6', '/assets/img/garage-poster-tall.webp'].forEach(function (u) { if (/poster/.test(u) && innerWidth > 820) return; var l = document.createElement('link'); l.rel = 'prefetch'; l.href = u; if (/\.js/.test(u)) l.as = 'script'; l.crossOrigin = /\.js/.test(u) ? 'anonymous' : null; if (!/\.js/.test(u)) l.removeAttribute('crossorigin'); document.head.appendChild(l); });
  }, 2500); });

  window.GB = { track: track, attribution: attribution, store: store, copy: copy };
})();
