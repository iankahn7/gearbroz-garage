/* GEAR BROZ film pages: clips, filming styles, gear gate, campaign ideas, journey, inquiry form. No dependencies.
   Clips are still images until they are near the screen. A phone plays one at a time, a desktop up to three. */
(function () {
  'use strict';
  var d = document, w = window, root = d.documentElement, body = d.body;
  var $ = function (s, r) { return (r || d).querySelector(s); }, $$ = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };
  var mq = function (s) { return w.matchMedia ? matchMedia(s) : { matches: false }; };
  var phone = mq('(max-width:760px)'), calm = mq('(prefers-reduced-motion: reduce)'), conn = navigator.connection || {}, touch = mq('(pointer:coarse)').matches;
  var track = function (e, p) { if (w.GB) GB.track(e, p); };
  var el = function (tag, cls, html) { var n = d.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html; return n; };
  var I = {
    play: '<path d="M7 4.5v15l12-7.5z" fill="currentColor" stroke="none"/>', pause: '<path d="M8 5v14M16 5v14"/>',
    on: '<path d="M4 9.5v5h4l5 4v-13l-5 4z"/><path d="M16.5 9a4.5 4.5 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11"/>', off: '<path d="M4 9.5v5h4l5 4v-13l-5 4z"/><path d="M17 9.5l5 5M22 9.5l-5 5"/>',
    full: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>', prev: '<path d="M15 5l-7 7 7 7"/>', next: '<path d="M9 5l7 7-7 7"/>'
  };
  var svg = function (k) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + I[k] + '</svg>'; };

  /* ---------- which file: AV1 where the device decodes it well, H.264 everywhere else ---------- */
  var ext = '.h264.mp4';
  var ready = (function () {
    var t = d.createElement('video'), type = 'video/mp4; codecs="av01.0.08M.08"';
    if (!t.canPlayType || !t.canPlayType(type)) return Promise.resolve();
    if (!navigator.mediaCapabilities || !navigator.mediaCapabilities.decodingInfo) return Promise.resolve();
    return navigator.mediaCapabilities.decodingInfo({ type: 'file', video: { contentType: type, width: 1600, height: 900, bitrate: 2500000, framerate: 30 } })
      .then(function (r) { if (r.supported && r.smooth && (r.powerEfficient || !mq('(pointer:coarse)').matches)) ext = '.av1.mp4'; }).catch(function () {});
  })();

  /* ---------- clips ---------- */
  var clips = [], seq = 0, loud = null;
  var still = function () { return calm.matches || conn.saveData; };

  function Clip(box) {
    var c = this; c.box = box; c.ratio = 0; c.near = false; c.held = false; c.want = still() ? false : true; c.used = 0; box._clip = c;
    c.name = box.getAttribute('data-clip'); c.tall = box.getAttribute('data-tall'); c.small = box.hasAttribute('data-small');
    c.hasSound = box.hasAttribute('data-sound'); clips.push(c);
    box.addEventListener('click', function (e) { if (e.target.closest('button,a')) return; if (c.hasSound && !c.paused()) c.sound(!c.isLoud()); else c.toggle(); });
  }
  Clip.prototype = {
    file: function () { var n = phone.matches && this.tall ? this.tall : this.name; if (phone.matches && this.small) n += '-m'; return '/assets/film/' + n; },
    load: function () {
      var c = this; if (c.v) return c.v;
      var v = c.v = d.createElement('video'); v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); v.setAttribute('aria-hidden', 'true'); v.tabIndex = -1; v.preload = 'auto'; v.disableRemotePlayback = true;
      v.addEventListener('timeupdate', function first() { if (v.currentTime > 0) { v.classList.add('on'); v.removeEventListener('timeupdate', first); } });
      ['play', 'pause', 'volumechange'].forEach(function (e) { v.addEventListener(e, function () { c.paint(); }); });
      v.addEventListener('error', function () { if (/av1/.test(v.src)) { v.src = c.file() + '.h264.mp4'; if (c.active) c.go(); } });
      v.addEventListener('webkitendfullscreen', function () { v.controls = false; if (c.active) c.go(); });
      v.src = c.file() + ext; c.box.appendChild(v); return v;
    },
    go: function () { var c = this, p = c.load().play(); c.used = ++seq; if (p && p.catch) p.catch(function () { if (!c.v.muted) { c.v.muted = true; c.v.play().catch(function () {}); } c.paint(); }); },
    stop: function () { if (this.v && !this.v.paused) this.v.pause(); },
    drop: function () { var v = this.v; if (!v) return; v.pause(); v.removeAttribute('src'); v.load(); v.remove(); this.v = null; this.paint(); },
    paused: function () { return !this.v || this.v.paused; },
    isLoud: function () { return !!this.v && !this.v.muted; },
    toggle: function () { var c = this; if (c.paused()) { c.want = true; c.held = true; c.go(); schedule(); } else { c.want = false; c.stop(); } },
    sound: function (on) {
      var c = this; if (on && loud && loud !== c) loud.sound(false);
      var v = c.load(); v.muted = !on; loud = on ? c : (loud === c ? null : loud); if (on) { v.volume = 1; c.want = true; c.held = true; c.go(); track('clip_sound', { clip: c.name }); schedule(); } c.paint();
    },
    full: function () {
      var c = this, v = c.load(); if (c.hasSound) c.sound(true); else { c.want = true; c.go(); }
      if (v.requestFullscreen) v.requestFullscreen().catch(function () {}); else if (v.webkitEnterFullscreen) { try { v.webkitEnterFullscreen(); } catch (e) { v.addEventListener('loadedmetadata', function () { try { v.webkitEnterFullscreen(); } catch (x) {} }, { once: true }); } }
      track('clip_fullscreen', { clip: c.name });
    },
    swap: function (name, sound) { var c = this, was = c.want; c.sound(false); c.drop(); c.name = name; c.hasSound = !!sound; c.want = was; if (c.want && c.ratio > .2) c.go(); c.paint(); },
    controls: function (host, opt) {
      var c = this, mk = function (cls, fn) { var b = el('button', 'cbtn ' + cls); b.type = 'button'; b.addEventListener('click', function (e) { e.stopPropagation(); fn(); }); host.appendChild(b); return b; };
      if (opt.play) c.bPlay = mk('ico', function () { c.toggle(); });
      c.bSound = mk('', function () { c.sound(!c.isLoud()); });
      if (opt.full) { c.bFull = mk('ico', function () { c.full(); }); c.bFull.innerHTML = svg('full'); c.bFull.setAttribute('aria-label', 'Full screen'); c.bFull.title = 'Full screen'; }
      c.label = opt.label || ''; c.paint();
    },
    paint: function () {
      var c = this, p = c.paused(), l = c.isLoud();
      if (c.bPlay) { var s = p ? 'play' : 'pause'; if (c.bPlay._s !== s) { c.bPlay._s = s; c.bPlay.innerHTML = svg(s); c.bPlay.setAttribute('aria-label', (p ? 'Play' : 'Pause') + c.label); c.bPlay.title = p ? 'Play' : 'Pause'; } }
      if (c.bSound) { c.bSound.hidden = !c.hasSound; var t = l ? 'on' : 'off'; if (c.bSound._s !== t) { c.bSound._s = t; c.bSound.innerHTML = svg(t) + '<span>' + (l ? 'Sound on' : touch ? 'Tap for sound' : 'Play sound') + '</span>'; c.bSound.setAttribute('aria-pressed', String(l)); } }
      if (c.onpaint) c.onpaint();
    }
  };
  d.addEventListener('fullscreenchange', function () { var f = d.fullscreenElement; clips.forEach(function (c) { if (c.v) { c.v.controls = c.v === f; c.v.style.objectFit = c.v === f ? 'contain' : ''; } }); });

  var queued = false;
  function schedule() { if (queued) return; queued = true; requestAnimationFrame(function () { queued = false; run(); }); }
  function run() {
    if (d.hidden) return;
    var max = phone.matches || (navigator.deviceMemory && navigator.deviceMemory < 4) ? 1 : 3;
    var on = clips.filter(function (c) { return c.want && c.ratio >= (c.v && !c.v.paused ? .3 : .5) && c.box.offsetParent !== null; });
    on.sort(function (a, b) { return (b === loud) - (a === loud) || (b.held && b.ratio > .5) - (a.held && a.ratio > .5) || (Math.abs(b.ratio - a.ratio) > .04 ? b.ratio - a.ratio : center(a) - center(b)); });
    var play = on.slice(0, max);
    clips.forEach(function (c) {
      c.active = play.indexOf(c) > -1;
      if (c.active) { if (c.paused()) c.go(); } else { if (c === loud && c.ratio < .3) c.sound(false); c.stop(); }
    });
    // Let go of films that are far away or simply old, so memory stays flat on phones.
    var held = clips.filter(function (c) { return c.v && !c.active; }).sort(function (a, b) { return b.used - a.used; });
    held.forEach(function (c, i) { if (i >= (phone.matches ? 2 : 4) || !c.near) c.drop(); });
  }
  function center(c) { var r = c.box.getBoundingClientRect(); return Math.abs(r.left + r.width / 2 - innerWidth / 2) + Math.abs(r.top + r.height / 2 - innerHeight / 2); }

  $$('.clip[data-clip]').forEach(function (b) { new Clip(b); });
  if ('IntersectionObserver' in w) {
    var near = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target._clip.near = e.isIntersecting; }); schedule(); }, { rootMargin: '120% 60%' });
    var seen = new IntersectionObserver(function (es) { es.forEach(function (e) { var c = e.target._clip; c.ratio = e.isIntersecting ? e.intersectionRatio : 0; if (!c.ratio) c.held = false; }); ready.then(schedule); }, { threshold: [0, .2, .3, .5, .6, .75, .9, 1] });
    var begin = function () { clips.forEach(function (c) { near.observe(c.box); seen.observe(c.box); }); };
    if (d.readyState === 'complete') begin(); else w.addEventListener('load', begin); // still frames and text first, films after
  }
  d.addEventListener('visibilitychange', function () { if (d.hidden) clips.forEach(function (c) { c.stop(); }); else schedule(); });

  /* hero, garage and gallery controls */
  $$('.clip[data-role=hero],.clip[data-role=garage]').forEach(function (b) { var h = el('div', 'clip-ctl'); (b.getAttribute('data-role') === 'hero' ? b.parentNode : b).appendChild(h); b._clip.controls(h, { play: true, full: b.getAttribute('data-role') === 'garage', label: ' film' }); });
  $$('.st-rail .clip').forEach(function (b) { var h = el('div', 'clip-ctl'), n = $('figcaption b', b.parentNode), side = el('div', 'st-ctl-l'); b.appendChild(h); b._clip.controls(h, { play: true, full: true, label: n ? ': ' + n.textContent : '' }); });

  var rail = $('[data-rail]'), rc = $('[data-railctl]');
  if (rail && rc) {
    var step = function (n) { var f = $('figure', rail); rail.scrollBy({ left: n * (f.offsetWidth + 14), behavior: calm.matches ? 'auto' : 'smooth' }); };
    var pb = el('button', 'cbtn ico', svg('prev')), nb = el('button', 'cbtn ico', svg('next')); pb.type = nb.type = 'button'; pb.setAttribute('aria-label', 'Previous films'); nb.setAttribute('aria-label', 'More films');
    pb.addEventListener('click', function () { step(-1); }); nb.addEventListener('click', function () { step(1); }); rc.appendChild(pb); rc.appendChild(nb);
    var ends = function () { pb.disabled = rail.scrollLeft < 8; nb.disabled = rail.scrollLeft > rail.scrollWidth - rail.clientWidth - 8; pb.style.opacity = pb.disabled ? .35 : ''; nb.style.opacity = nb.disabled ? .35 : ''; };
    rail.addEventListener('scroll', ends, { passive: true }); w.addEventListener('resize', ends); ends();
  }

  /* arrow keys for a tab list */
  function keys(list, items, pick) {
    list.addEventListener('keydown', function (e) {
      var i = items.indexOf(d.activeElement), k = e.key, n = -1; if (i < 0) return;
      if (k === 'ArrowDown' || k === 'ArrowRight') n = (i + 1) % items.length; else if (k === 'ArrowUp' || k === 'ArrowLeft') n = (i + items.length - 1) % items.length; else if (k === 'Home') n = 0; else if (k === 'End') n = items.length - 1;
      if (n > -1) { e.preventDefault(); items[n].focus(); pick(n); }
    });
  }

  /* ---------- filming styles ---------- */
  var stage = $('[data-stage]');
  if (stage) {
    var sc = $('.clip', stage)._clip, tabs = $$('[role=tab]', stage), nm = $('[data-stage-name]', stage), im = $('img', stage);
    sc.controls($('[data-ctl]', stage), { play: true, full: true, label: ' film' });
    var pickCat = function (i) {
      var t = tabs[i], n = t.getAttribute('data-cat'); if (t.getAttribute('aria-selected') === 'true') return;
      tabs.forEach(function (x, j) { x.setAttribute('aria-selected', String(j === i)); x.tabIndex = j === i ? 0 : -1; });
      nm.textContent = t.getAttribute('data-vehicle'); im.src = '/assets/film/' + n + '.webp'; im.alt = t.getAttribute('data-alt'); sc.swap(n, t.hasAttribute('data-sound')); sc.held = true; schedule(); track('film_style', { style: t.textContent });
    };
    tabs.forEach(function (t, i) { t.addEventListener('click', function () { pickCat(i); }); }); keys($('.st-cats', stage), tabs, pickCat);
  }

  /* ---------- gear gate ---------- */
  var shift = $('[data-shift]');
  if (shift) {
    var gears = $$('.st-gears .gear', shift), gt = $$('[role=tab]', shift), knob = $('[data-knob]', shift), nx = $('[data-next]', shift), ord = ['1st', '2nd', '3rd', '4th', '5th'], cur = 0, anim = null;
    var pos = [[16.67, 20], [16.67, 80], [50, 20], [50, 80], [83.33, 20]], at = function (p) { return { left: p[0] + '%', top: p[1] + '%' }; };
    var gear = function (n, first) {
      var a = pos[cur], b = pos[n];
      gears.forEach(function (g, i) { g.classList.toggle('on', i === n); }); gt.forEach(function (t, i) { t.setAttribute('aria-selected', String(i === n)); t.tabIndex = i === n ? 0 : -1; });
      if (!first && !calm.matches && knob.animate) { if (anim) anim.cancel(); var path = a[0] === b[0] ? [at(a), at(b)] : [at(a), at([a[0], 50]), at([b[0], 50]), at(b)]; anim = knob.animate(path, { duration: path.length > 2 ? 460 : 280, easing: 'cubic-bezier(.4,.1,.3,1)' }); }
      Object.assign(knob.style, at(b)); knob.textContent = n + 1; cur = n;
      nx.hidden = false; nx.textContent = n < 4 ? 'Shift to ' + ord[n + 1] + ': ' + $('h3', gears[n + 1]).textContent : 'Build My Growth Plan'; if (!first) track('growth_stage', { stage: $('h3', gears[n]).textContent });
    };
    gt.forEach(function (t, i) { t.addEventListener('click', function () { gear(i); }); }); keys($('[role=tablist]', shift), gt, gear);
    nx.addEventListener('click', function () { if (cur < 4) { gear(cur + 1); if (phone.matches) { var y = shift.getBoundingClientRect(); if (y.top < 0) shift.scrollIntoView({ block: 'start', behavior: calm.matches ? 'auto' : 'smooth' }); } } else $('#plan').scrollIntoView({ behavior: calm.matches ? 'auto' : 'smooth' }); });
    gear(0, true);
  }

  /* ---------- campaign ideas ---------- */
  var ideas = $('[data-ideas]');
  if (ideas) {
    var film = $('[data-idea-film]', ideas), fc = $('.clip', film)._clip, li = $$('ol>li', ideas), slim = mq('(max-width:860px)');
    var place = function () { var on = $('li.on .st-idea-body', ideas); if (slim.matches && on) on.insertBefore(film, on.firstChild); else ideas.insertBefore(film, ideas.firstChild); };
    var idea = function (n, first) {
      li.forEach(function (x, i) { x.classList.toggle('on', i === n); $('button', x).setAttribute('aria-expanded', String(i === n)); }); place();
      if (first) return; var name = li[n].getAttribute('data-clip'); $('img', film).src = '/assets/film/' + name + '.webp'; fc.swap(name, false); fc.held = true; schedule(); track('campaign_idea', { idea: $('.n', li[n]).textContent });
    };
    li.forEach(function (x, i) { $('button', x).addEventListener('click', function () { if (!x.classList.contains('on')) idea(i); }); }); idea(0, true);
    (slim.addEventListener ? slim.addEventListener('change', place) : 0);
  }

  /* ---------- the road ---------- */
  var road = $('[data-road]');
  if (road) {
    var car = el('li', 'car', '<svg viewBox="0 0 54 24" width="54" height="24" aria-hidden="true"><rect x="1" y="2" width="52" height="20" rx="8" fill="#3f8cff"/><path d="M1 9.4h52M1 14.6h52" stroke="#0a0d14" stroke-width="3.4"/><path d="M34 4.6c4 4.4 4 10.4 0 14.8l-7-1.8c1.6-3.4 1.6-7.8 0-11.2z" fill="#0a0d14"/><path d="M11 6.6c-1.8 3.4-1.8 7.4 0 10.8l5-1.4c-1-2.6-1-5.4 0-8z" fill="#0a0d14"/></svg>'); car.setAttribute('aria-hidden', 'true'); road.appendChild(car);
    var stops = $$('li:not(.car)', road);
    var drive = function () {
      var r = road.getBoundingClientRect(), down = phone.matches, h = innerHeight, p;
      if (down) p = (h * .62 - r.top) / r.height; else p = (h * .92 - r.top) / (h * .62);
      p = Math.max(0, Math.min(1, p)); if (calm.matches) p = 1;
      var len = down ? r.height - 40 : stops[6].offsetLeft + stops[6].offsetWidth - 54; car.style.transform = down ? 'translateY(' + (p * len + 20) + 'px) rotate(90deg)' : 'translateX(' + (p * len + 27) + 'px)';
      stops.forEach(function (s) { s.classList.toggle('lit', down ? s.offsetTop <= p * len + 34 : s.offsetLeft <= p * len + 30); });
    }, dq = false;
    var onS = function () { if (!dq) { dq = true; requestAnimationFrame(function () { dq = false; drive(); }); } };
    w.addEventListener('scroll', onS, { passive: true }); w.addEventListener('resize', onS); drive();
  }

  /* arriving on a link such as /portfolio#plan: go straight there, and stay there once fonts have settled */
  var goal = location.hash.length > 1 && d.getElementById(location.hash.slice(1)), moved = false;
  if (goal) { var jump = function () { if (!moved) goal.scrollIntoView({ behavior: 'instant', block: 'start' }); }; ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (e) { w.addEventListener(e, function () { moved = true; }, { once: true, passive: true }); }); jump(); w.addEventListener('load', jump); if (d.fonts && d.fonts.ready) d.fonts.ready.then(jump); }
  w.addEventListener('load', function () { setTimeout(function () { root.classList.add('settled'); }, 300); });

  /* ---------- header and phone bar ---------- */
  var hero = $('.st-hero'), bar = $('[data-bar]'), plan = $('#plan');
  if ('IntersectionObserver' in w) {
    if (hero && body.classList.contains('film')) { var sentinel = el('i'); sentinel.style.cssText = 'position:absolute;top:0;left:0;width:1px;height:60px;pointer-events:none'; body.appendChild(sentinel); new IntersectionObserver(function (e) { body.classList.toggle('scrolled', !e[0].isIntersecting); }).observe(sentinel); }
    if (bar && hero) { var hv = true, pv = false, upd = function () { bar.classList.toggle('show', !hv && !pv); }; new IntersectionObserver(function (e) { hv = e[0].isIntersecting; upd(); }).observe(hero); if (plan) new IntersectionObserver(function (e) { pv = e[0].isIntersecting; upd(); }, { rootMargin: '99999px 0px 0px 0px' }).observe(plan); }
  }
  $$('details.menu a[href*="#"]').forEach(function (a) { a.addEventListener('click', function () { a.closest('details').open = false; }); });

  /* ---------- analytics screenshots: add entries to /assets/proof/proof.json and they appear here ---------- */
  var proof = $('[data-proof]');
  if (proof && proof.hasAttribute('data-src')) fetch(proof.getAttribute('data-src')).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (!j || !j.items || !j.items.length) return;
    j.items.forEach(function (x) { var f = el('figure'), i = new Image(), c = el('figcaption'); i.loading = 'lazy'; i.src = x.image; i.alt = x.alt || ''; c.textContent = x.caption || ''; f.appendChild(i); f.appendChild(c); proof.appendChild(f); }); proof.hidden = false;
  }).catch(function () {});

  /* ---------- pain points carry into the form ---------- */
  var pains = $$('[data-pains] input'), form = $('#planForm'), count = $('[data-pain-count]');
  var chal = function () { return form ? $$('input[name=Challenges]', form) : []; }, auto = {};
  function carry() {
    var on = pains.filter(function (p) { return p.checked; }), want = {}; on.forEach(function (p) { want[p.getAttribute('data-map')] = 1; });
    if (count) count.textContent = on.length ? (on.length === 1 ? '1 selected. It is' : on.length + ' selected. They are') + ' in your request.' : '';
    chal().forEach(function (c) { if (want[c.value] && !c.checked) { c.checked = true; auto[c.value] = 1; } else if (!want[c.value] && auto[c.value]) { c.checked = false; delete auto[c.value]; } });
  }
  pains.forEach(function (p) { p.addEventListener('change', carry); }); if (pains.length) carry();

  /* ---------- the form ---------- */
  if (form) {
    var MAIL = 'gearbrozofficial@gmail.com', t0 = Date.now(), send = $('[data-send]', form), status = $('[data-status]', form), done = $('[data-done]'), busy = false;
    form.noValidate = true;
    var q = new URLSearchParams(location.search), topic = q.get('about');
    var known = { 'creative-test': 'Creative Pilot video package', 'launch-pack': 'Growth Accelerator video package', monthly: 'Monthly content partnership', division: 'Automotive growth partnership', 'garage-partnership': 'Placement in the 3D garage', consulting: 'Growth consulting', software: 'Interactive 3D or custom software' };
    if (topic && known[topic]) { var big = $('#f-big'); if (big && !big.value) big.value = 'I\'m asking about: ' + known[topic] + '.\n'; if (topic === 'software') chal().forEach(function (c) { if (/interactive/.test(c.value)) c.checked = true; }); }
    var rules = {
      'f-name': function (v) { return v.length < 2 ? 'Add your name.' : ''; },
      'f-co': function (v) { return v.length < 2 ? 'Add your dealership or company.' : ''; },
      'f-role': function (v) { return v.length < 2 ? 'Add your position, for example General Manager.' : ''; },
      'f-email': function (v) { return !v ? 'Add an email address so we can reply.' : /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? '' : 'Check the email address. It should look like name@dealership.com.'; },
      'f-phone': function (v) { return v && v.replace(/\D/g, '').length < 7 ? 'That phone number looks too short.' : ''; },
      'f-web': function (v) { return v && !/^(https?:\/\/)?[^\s\/]+\.[^\s]{2,}$/i.test(v) ? 'Check the website address, for example yourdealership.com.' : ''; }
    };
    var val = function (id) { return $('#' + id).value.trim(); };
    var mark = function (id) { var f = $('#' + id), m = rules[id](f.value.trim()), p = $('.ferr', f.parentNode); p.id = id + '-e'; p.textContent = m; p.hidden = !m; f.setAttribute('aria-invalid', String(!!m)); if (m) f.setAttribute('aria-describedby', p.id); else f.removeAttribute('aria-describedby'); return !m; };
    Object.keys(rules).forEach(function (id) { var f = $('#' + id); f.addEventListener('blur', function () { if (f.value.trim() || f.getAttribute('aria-invalid') === 'true') mark(id); }); f.addEventListener('input', function () { if (f.getAttribute('aria-invalid') === 'true') mark(id); }); });
    var started = false; form.addEventListener('focusin', function () { if (!started) { started = true; track('plan_form_start'); } });
    var gather = function () {
      var o = { Name: val('f-name'), 'Dealership or company': val('f-co'), Position: val('f-role'), email: val('f-email'), Phone: val('f-phone'), Website: val('f-web'), Instagram: val('f-ig') };
      o['Wants to change'] = chal().filter(function (c) { return c.checked; }).map(function (c) { return c.value; }).join(', ');
      o['Biggest marketing challenge'] = val('f-big'); o['Vehicles or products to prioritize'] = val('f-what'); o['Monthly marketing budget'] = val('f-budget');
      o['Also ticked on the page'] = pains.filter(function (p) { return p.checked; }).map(function (p) { return p.value; }).join(', ');
      var a = w.GB ? GB.attribution() : {}; o['Came from'] = [a.source, a.campaign, a.company].filter(Boolean).join(', ');
      Object.keys(o).forEach(function (k) { if (!o[k]) delete o[k]; }); return o;
    };
    var fail = function (why) {
      var o = gather(), text = Object.keys(o).map(function (k) { return (k === 'email' ? 'Email' : k) + ': ' + o[k]; }).join('\n');
      status.textContent = ''; var p = el('p'); p.textContent = why + ' Nothing you typed is lost. Send it as an email instead, or try again.'; var c = el('div', 'ctas'), m = el('a', 'btn btn-primary'), y = el('button', 'btn btn-ghost');
      m.textContent = 'Open it as an email'; m.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent('Growth plan request: ' + (o['Dealership or company'] || o.Name || '')) + '&body=' + encodeURIComponent(text); m.addEventListener('click', function () { track('plan_form_mailto'); });
      y.type = 'button'; y.textContent = 'Copy my answers'; y.addEventListener('click', function () { (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(function () { y.textContent = 'Copied'; }).catch(function () { y.textContent = 'Copy not available'; }); });
      c.appendChild(m); c.appendChild(y); status.appendChild(p); status.appendChild(c); status.hidden = false;
    };
    var load = function (on) { busy = on; send.setAttribute('aria-disabled', String(on)); send.innerHTML = on ? '<i class="spin" aria-hidden="true"></i><span>Sending your request</span>' : '<span>Request My Dealership Growth Plan</span>'; };
    // Two delivery routes to the same inbox. Web3Forms goes first when data-key holds an access key; FormSubmit is the other. If both fail, the visitor gets a ready-written email.
    var post = function (url, data, ms) {
      var ctl = 'AbortController' in w ? new AbortController() : null, tm = setTimeout(function () { if (ctl) ctl.abort(); }, ms);
      return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data), signal: ctl ? ctl.signal : undefined })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok || String(j.success) !== 'true') throw new Error(j.message || (j.body && j.body.message) || 'HTTP ' + r.status); }); })
        .then(function () { clearTimeout(tm); }, function (e) { clearTimeout(tm); throw e; });
    };
    var deliver = function (o) {
      var title = 'Growth plan request: ' + o['Dealership or company'], key = form.getAttribute('data-key');
      var second = function (ms) { return post('https://formsubmit.co/ajax/' + MAIL, Object.assign({ _subject: title, _template: 'table', _captcha: 'false' }, o), ms).then(function () { return 'formsubmit'; }); };
      if (!key) return second(14000);
      return post('https://api.web3forms.com/submit', Object.assign({ access_key: key, subject: title, from_name: 'gearbrozofficial.com', replyto: o.email }, o), 14000).then(function () { return 'web3forms'; }, function () { return second(9000); });
    };
    var ok = function (o) { form.hidden = true; $('[data-done-text]', done).textContent = 'Thanks, ' + o.Name.split(' ')[0] + '. Ian or Andre will read this and reply to ' + o.email + '.\nIf that address is wrong, email ' + MAIL + ' and we\'ll fix it.'; done.hidden = false; done.focus({ preventScroll: true }); done.scrollIntoView({ block: 'center', behavior: calm.matches ? 'auto' : 'smooth' }); };
    form.addEventListener('submit', function (e) {
      e.preventDefault(); if (busy) return; status.hidden = true;
      var bad = Object.keys(rules).filter(function (id) { return !mark(id); });
      var any = chal().some(function (c) { return c.checked; }) || val('f-big'), ce = $('#e-chal'); ce.hidden = !!any; ce.textContent = any ? '' : 'Pick at least one, or describe it in your own words.';
      if (bad.length || !any) { var f = !any && !bad.length ? chal()[0] : $('#' + bad[0]); f.focus({ preventScroll: true }); f.scrollIntoView({ block: 'center', behavior: calm.matches ? 'auto' : 'smooth' }); track('plan_form_invalid', { fields: bad.join(',') }); return; }
      var o = gather();
      if ($('#f-hp').value || Date.now() - t0 < 4000) { ok(o); return; } // filled the hidden field, or finished faster than a person can
      load(true); track('plan_form_try');
      deliver(o).then(function (via) { load(false); track('plan_form_sent', { via: via }); ok(o); })
        .catch(function (x) { load(false); track('plan_form_error', { message: String(x && x.message).slice(0, 80) }); if (w.console) console.warn('Growth plan form:', x && x.message); fail(navigator.onLine === false ? 'You\'re offline, so the request didn\'t go through.' : 'The request didn\'t go through.'); });
    });
  }
})();
