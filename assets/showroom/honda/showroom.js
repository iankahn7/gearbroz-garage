/* Showroom analytics hooks for the Classic Honda demo.
   Sends events through GB.track (PostHog once a key is set) and window.dataLayer (GA4 / Tag Manager).
   Dealer links get UTM tags plus a session id, so leads that come from this page can be credited in the dealer's own reports. */
(function () {
  var V = window.GB_SHOWROOM || {};
  var base = { showroom: V.id, vehicle: V.vehicle, stock: V.stock, vin: V.vin };
  var sid = (function () { try { var s = sessionStorage.getItem('gb_sr_sid'); if (!s) { s = Math.random().toString(36).slice(2, 10) + Date.now().toString(36); sessionStorage.setItem('gb_sr_sid', s); } return s; } catch (e) { return 'na'; } })();
  var t0 = performance.now(), sent = {};
  window.dataLayer = window.dataLayer || [];
  function send(event, props) {
    var p = Object.assign({}, base, { session: sid, secs: Math.round((performance.now() - t0) / 1000) }, props || {});
    if (window.GB && GB.track) GB.track(event, p);
    window.dataLayer.push(Object.assign({ event: event }, p));
    if (/[?&]debug=1/.test(location.search)) console.log('[showroom]', event, p);
  }
  function once(event, props) { if (!sent[event]) { sent[event] = 1; send(event, props); } }
  window.GBShowroom = { track: send, session: sid };

  send('showroom_view', { referrer: document.referrer ? new URL(document.referrer).hostname : 'direct' });

  // Tag every outbound dealer link at click time and record the click.
  function tag(href, cta) {
    try { var u = new URL(href);
      u.searchParams.set('utm_source', 'gearbroz'); u.searchParams.set('utm_medium', '3d_showroom');
      u.searchParams.set('utm_campaign', V.campaign || 'showroom'); u.searchParams.set('utm_content', cta); u.searchParams.set('gb_sid', sid);
      return u.toString(); } catch (e) { return href; }
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-cta]');
    if (a) { a.href = tag(a.getAttribute('data-href') || a.href, a.getAttribute('data-cta')); send('showroom_cta_click', { cta: a.getAttribute('data-cta'), placement: a.getAttribute('data-place') || 'panel' }); return; }
    var h = e.target.closest && e.target.closest('#hots .hot');
    if (h) send('showroom_feature_open', { feature: (h.textContent || '').trim() });
    if (e.target.closest && e.target.closest('#tInspect')) send('showroom_features_toggle');
  }, true);
  // Remember the untagged URL so repeat clicks don't stack parameters.
  function prep() { document.querySelectorAll('a[data-cta]').forEach(function (a) { if (!a.getAttribute('data-href')) a.setAttribute('data-href', a.href); }); }
  new MutationObserver(prep).observe(document.documentElement, { childList: true, subtree: true }); prep();

  // Load time, first interaction and how far people turn the car.
  var wait = setInterval(function () {
    var G = window.GBG; if (!G || !G.controls) return; clearInterval(wait);
    send('showroom_ready', { load_ms: Math.round(performance.now() - t0) });
    var last = null, turned = 0, marks = [90, 180, 360, 720];
    G.controls.addEventListener('start', function () { once('showroom_engaged', { how: 'rotate_or_zoom' }); last = G.controls.getAzimuthalAngle(); });
    G.controls.addEventListener('change', function () {
      if (last === null) return; var a = G.controls.getAzimuthalAngle(), d = Math.abs(a - last); if (d > Math.PI) d = 2 * Math.PI - d; turned += d * 180 / Math.PI; last = a;
      while (marks.length && turned >= marks[0]) send('showroom_rotate', { degrees: marks.shift() });
    });
    G.controls.addEventListener('end', function () { last = null; });
    var zoomed = false; G.renderer.domElement.addEventListener('wheel', function () { if (!zoomed) { zoomed = true; send('showroom_zoom'); } }, { passive: true });
  }, 300);

  // Time actually spent looking (tab visible).
  var seen = 0, tick = setInterval(function () { if (document.visibilityState !== 'visible') return; seen += 5;
    [30, 60, 120, 300].forEach(function (s) { if (seen === s) send('showroom_time', { seconds: s }); }); if (seen > 300) clearInterval(tick); }, 5000);
})();
