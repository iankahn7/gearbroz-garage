/* GEAR BROZ contact page. Every "reach out" button lands here with ?pkg=<id>. It writes an email for the visitor; no payment is taken anywhere on the site. */
(function () {
  var C = window.GB_CONTACT, root = document.getElementById('co'), q = new URLSearchParams(location.search), id = q.get('pkg') || '', offer = Object.prototype.hasOwnProperty.call(C.offers, id) ? C.offers[id] : null;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var track = function (e, p) { if (window.GB) GB.track(e, Object.assign({ pkg: id || 'general' }, p || {})); };
  var mail = function (subject, body) { return 'mailto:' + C.email + '?subject=' + encodeURIComponent(subject) + (body ? '&body=' + encodeURIComponent(body) : ''); };
  var about = offer ? offer.name : 'Working together', LABEL = { company: 'Company', name: 'Name', email: 'Email', link: 'Website or product link', message: 'Message' };
  function field(name, label, type, req, extra) {
    var input = type === 'textarea' ? '<textarea name="' + name + '" id="f-' + name + '"' + (req ? ' required' : '') + '></textarea>' : '<input name="' + name + '" id="f-' + name + '" type="' + type + '"' + (req ? ' required' : '') + (extra || '') + '>';
    return '<div class="field"><label for="f-' + name + '">' + esc(label) + (req ? '' : ' <span class="muted">(optional)</span>') + '</label>' + input + '</div>';
  }
  var side = offer ? '<aside class="summary-box"><h2 style="font-size:1.15rem">' + esc(offer.name) + '</h2><ul class="list">' + offer.deliverables.map(function (d) { return '<li>' + esc(d) + '</li>'; }).join('') + '</ul>' +
      '<div class="row"><span>Price</span><b>' + esc(offer.priceLabel) + (offer.billing === 'monthly' ? ' / month' : '') + '</b></div>' +
      (offer.garage ? '<div class="row"><span>Garage placement</span><b style="text-align:right">' + esc(offer.garage) + '</b></div>' : '') +
      (offer.timeline ? '<div class="row"><span>Timeline</span><b style="text-align:right">' + esc(offer.timeline) + '</b></div>' : '') +
      '<p class="small muted" style="margin-top:14px">We agree the scope with you in writing first, then send an invoice. See our <a href="' + C.base + 'terms">service terms</a>.</p></aside>'
    : '<aside class="summary-box"><h2 style="font-size:1.15rem">What we do</h2><ul class="list"><li>Automotive videos, filmed on our own cars</li><li>Product placement in our 3D garage</li><li>Growth strategy and audits with Ian</li><li>Custom work for dealers and parts brands</li></ul><p class="small" style="margin-top:14px"><a href="' + C.base + 'partners">See campaigns</a> · <a href="' + C.base + 'consulting">See consulting</a></p></aside>';
  root.innerHTML = '<div class="co-grid"><div><h1 class="display chrome" style="font-size:clamp(2.4rem,6vw,3.6rem);margin:0 0 14px">' + (offer ? esc(offer.name) : 'Reach out') + '</h1><p class="lead">' + (offer ? esc(offer.summary) + ' ' : '') + 'Tell us what you have in mind and we\'ll reply by email.</p>' +
    '<div class="ctas" style="margin:20px 0 4px"><a class="btn btn-ghost" href="' + esc(mail(about)) + '" data-track="contact_email" data-pkg="' + esc(id) + '">Email us directly</a><a class="btn btn-ghost" href="https://www.instagram.com/gearbrozofficial/" target="_blank" rel="noopener" data-track="contact_instagram" data-pkg="' + esc(id) + '">Message us on Instagram</a></div>' +
    '<form id="ask">' + field('name', 'Your name', 'text', true, ' autocomplete="name"') + field('company', 'Company', 'text', false, ' autocomplete="organization"') + field('email', 'Email', 'email', true, ' autocomplete="email" autocapitalize="off"') +
    field('link', 'Website or product link', 'text', false, ' autocomplete="url" inputmode="url" autocapitalize="off"') + field('message', offer && offer.kind === 'call' ? 'What do you want to work on?' : 'What do you want to promote or build?', 'textarea', true) +
    '<button class="btn btn-primary btn-block" style="margin-top:20px" type="submit">Write my email</button><p class="small muted" style="margin-top:10px">This opens your email app with your answers filled in, addressed to <b>' + esc(C.email) + '</b>.</p></form></div>' + side + '</div>';
  track('contact_viewed');
  var form = document.getElementById('ask'), KEY = 'gb_ask_' + id;
  // keep what was typed if the visitor leaves and comes back in the same tab
  var v = null; try { v = JSON.parse(sessionStorage.getItem(KEY)); } catch (e) {} if (v) [].forEach.call(form.elements, function (el) { if (el.name && el.name in v) el.value = v[el.name]; });
  form.addEventListener('input', function () { var o = {}; [].forEach.call(form.elements, function (el) { if (el.name) o[el.name] = el.value; }); try { sessionStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} });
  form.addEventListener('submit', function (e) {
    e.preventDefault(); var fd = new FormData(form), body = '', a = window.GB ? GB.attribution() : {}, subject = about + (fd.get('company') ? ' (' + fd.get('company') + ')' : '');
    fd.forEach(function (val, k) { if (val) body += LABEL[k] + ': ' + val + '\n'; }); body += 'About: ' + about + '\n' + (a.source ? 'Source: ' + a.source + '\n' : '');
    track('contact_requested'); location.href = mail(subject, body);
    var h = form.querySelector('.mail-help'); if (!h) { h = document.createElement('div'); h.className = 'mail-help'; h.setAttribute('role', 'status'); form.appendChild(h); }
    // browsers inside social apps may not open an email app, so the answers can always be copied
    h.innerHTML = '<b>Check your email app and press send.</b><p class="small" style="margin-top:6px">If nothing opened, copy your answers and email them to <b>' + esc(C.email) + '</b>.</p><div class="ctas"><button type="button" class="btn btn-ghost">Copy my answers</button></div>';
    var b = h.querySelector('button'); b.onclick = function () { GB.copy('To: ' + C.email + '\nSubject: ' + subject + '\n\n' + body).then(function (ok) { b.textContent = ok ? 'Copied' : 'Copy blocked here'; }); };
    h.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  });
})();
