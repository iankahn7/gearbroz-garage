/* GEAR BROZ checkout: select → confirm scope → Stripe-hosted checkout → onboarding. Runs only on /checkout. */
(function () {
  var C = window.GB_CHECKOUT, root = document.getElementById('co'), q = new URLSearchParams(location.search);
  var id = q.get('pkg') || '', offer = C.offers[id], status = q.get('status');
  /* Payment environment comes from the link itself, not a hand-set flag: Stripe test links contain /test_. In live mode a test link is never shown to customers. */
  var isTestLink = function (l) { return /^https:\/\/buy\.stripe\.com\/test_/.test(l || ''); };
  var live = C.mode === 'live';
  if (offer && live && isTestLink(offer.link)) offer.link = '';
  var testUI = offer ? (!live || isTestLink(offer.link)) : !live;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var track = function (e, p) { if (window.GB) GB.track(e, Object.assign({ pkg: id, value: offer && offer.price, billing: offer && offer.billing }, p || {})); };
  var mail = function (subject, body) { return 'mailto:' + C.email + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body || ''); };
  function steps(n) { return '<div class="co-steps">' + ['Select', 'Confirm scope', 'Secure checkout', 'Onboarding'].map(function (s, i) { return '<span class="' + (i <= n ? 'on' : '') + '">' + (i + 1) + '. ' + s + '</span>'; }).join('') + '</div>'; }
  function summary() {
    var rows = '<div class="row"><span>Package</span><b>' + esc(offer.name) + '</b></div>' +
      '<div class="row"><span>Price</span><b>' + esc(offer.priceLabel) + (offer.billing === 'monthly' && offer.kind !== 'proposal' ? ' / month' : '') + '</b></div>' +
      '<div class="row"><span>Billing</span><b>' + (offer.billing === 'custom' ? 'Custom, after proposal' : offer.billing === 'monthly' ? (offer.kind === 'proposal' ? 'Monthly, after proposal' : 'Recurring monthly') : 'One-time') + '</b></div>' +
      (offer.garage ? '<div class="row"><span>Garage placement</span><b style="text-align:right">' + esc(offer.garage) + '</b></div>' : '') +
      (offer.timeline ? '<div class="row"><span>Timeline</span><b style="text-align:right">' + esc(offer.timeline) + '</b></div>' : '');
    return '<aside class="summary-box"><span class="hud">Your selection</span><ul class="list">' + offer.deliverables.map(function (d) { return '<li>' + esc(d) + '</li>'; }).join('') + '</ul>' + rows +
      '<p class="small muted" style="margin-top:14px">Need an invoice, PO or W-9 instead? <a href="' + mail('Invoice request: ' + offer.name, 'Company:\nBilling contact:\nPO number (if any):\n') + '" data-track="invoice_requested" data-pkg="' + esc(id) + '">Request an invoice</a></p></aside>';
  }

  if (!offer) {
    root.innerHTML = steps(0) + '<h1 class="display chrome" style="font-size:clamp(2.4rem,6vw,3.6rem)">Pick a package</h1><p class="lead" style="margin:14px 0 24px">Choose a campaign or consulting offer to start.</p><div class="ctas"><a class="btn btn-primary" href="' + C.base + 'partners">See campaigns</a><a class="btn btn-ghost" href="' + C.base + 'consulting">See consulting</a></div>';
    return;
  }

  /* ---------- after payment ---------- */
  if (status === 'success') {
    track('checkout_success_page', { test: q.get('test') === '1' || testUI, session: q.get('session_id') || null });
    var isCall = offer.kind === 'call';
    root.innerHTML = steps(3) + '<div class="co-grid"><div>' +
      '<div class="okbox"><span class="hud" style="color:#7be3b0">' + (testUI ? 'Payment received (test mode)' : 'Thanks for your order') + '</span><h2 class="display chrome" style="margin-top:8px">You\'re in. Welcome to GEAR BROZ.</h2><p style="margin-top:10px">A receipt is on its way from Stripe. ' + (isCall ? 'Next, book your call time.' : 'Next, tell us about your product so we can plan your shoot.') + '</p></div>' +
      (isCall ? (C.bookingUrl ? '<a class="btn btn-primary" href="' + esc(C.bookingUrl) + '" target="_blank" rel="noopener" data-track="consult_booking_opened" data-pkg="' + esc(id) + '">Book your call time</a>' : '<p>We\'ll email you within one business day with times for your call.</p>') : '') +
      '<form id="onb" style="margin-top:10px"><span class="hud">Onboarding</span>' +
      field('company', 'Company', 'text', true) + field('name', 'Your name', 'text', true) + field('email', 'Email', 'email', true) +
      (isCall ? field('topic', 'What do you want to cover?', 'textarea', false) :
        field('product', 'Product name and link', 'text', true) + field('fit', 'Which car does it fit? (Mustang, BRZ, both, or universal)', 'text', false) +
        field('message', 'Key messages and any must-say claims or disclaimers', 'textarea', false) + field('guidelines', 'Brand guidelines or examples you like (links)', 'text', false) +
        field('deadline', 'Launch date or deadline', 'text', false) +
        (offer.garageLevel || addonWanted() ? '<p class="small muted" style="margin-top:18px"><b style="color:var(--white)">Garage placement.</b> ' + (offer.garageLevel === 'addon' ? 'You asked about the add-on, so we\'ll quote it by email. ' : '') + 'Email us product photos and your logo; we\'ll confirm the placement and its dates before it goes live.</p>' +
          field('garage_link', 'Product page link for the garage', 'text', false) + field('garage_code', 'Affiliate link or discount code (optional)', 'text', false) : '') +
        '<label class="check"><input type="checkbox" name="paid_usage"> We\'re interested in paid advertising usage (we\'ll quote it separately)</label>') +
      '<button class="btn btn-primary btn-block" style="margin-top:18px" type="submit">Send onboarding details</button><p class="small muted" style="margin-top:10px">This opens an email to ' + esc(C.email) + ' with your answers filled in.</p></form></div>' + summary() + '</div>';
    keep(); document.getElementById('onb').addEventListener('submit', function (e) {
      e.preventDefault(); var fd = new FormData(e.target), body = '';
      fd.forEach(function (v, k) { body += k + ': ' + (v === 'on' ? 'yes' : v) + '\n'; });
      body += 'package: ' + offer.name + '\nsession: ' + (q.get('session_id') || '') + '\n' + (addonWanted() ? 'garage add-on: requested a quote\n' : '');
      track('onboarding_submitted');
      if (C.onboardingFormUrl) { window.open(C.onboardingFormUrl, '_blank'); } else send(e.target, 'Onboarding: ' + offer.name + ' (' + (fd.get('company') || '') + ')', body);
    });
    return;
  }

  /* ---------- custom proposal offers ---------- */
  if (offer.kind === 'proposal') {
    track('proposal_viewed');
    root.innerHTML = steps(1) + '<div class="co-grid"><div><span class="hud">Custom proposal</span><h1 class="display chrome" style="font-size:clamp(2.4rem,6vw,3.6rem);margin:10px 0 14px">' + esc(offer.name) + '</h1>' +
      '<p class="lead">' + esc(offer.summary) + ' We send a written scope and price first. Nothing is charged until you approve it, then we invoice a deposit through Stripe.</p>' +
      '<form id="prop" style="margin-top:16px">' + field('company', 'Company', 'text', true) + field('name', 'Your name and role', 'text', true) + field('email', 'Work email', 'email', true) +
      field('site', 'Website', 'text', false) + field('goals', 'What do you want this partnership to achieve?', 'textarea', true) + field('budget', 'Monthly budget range', 'text', false) +
      '<button class="btn btn-primary btn-block" style="margin-top:18px" type="submit">' + esc(offer.cta || 'Request a proposal') + '</button><p class="small muted" style="margin-top:10px">Opens an email to ' + esc(C.email) + ' with your details.</p></form></div>' + summary() + '</div>';
    keep(); document.getElementById('prop').addEventListener('submit', function (e) {
      e.preventDefault(); var fd = new FormData(e.target), body = ''; fd.forEach(function (v, k) { body += k + ': ' + v + '\n'; });
      var a = window.GB ? GB.attribution() : {}; body += 'source: ' + (a.source || '') + '\n';
      track('proposal_requested'); send(e.target, 'Proposal request: ' + offer.name + ' (' + (fd.get('company') || '') + ')', body);
    });
    return;
  }

  /* ---------- confirm scope, then Stripe ---------- */
  track('checkout_viewed');
  var campaign = offer.kind === 'campaign' || offer.kind === 'retainer';
  var checks = campaign ? [
    'Our product is automotive-related: parts, accessories, car care, tech or apparel.',
    'If it\'s vehicle-specific, it fits a 2022 Mustang GT or a 2023 Subaru BRZ, or we\'ll confirm fit with you before shooting.',
    'We can ship a product sample to GEAR BROZ in Albuquerque, NM. You\'ll send the address after checkout.',
    'I understand organic usage is included and paid ad usage is licensed separately.',
    'I understand GEAR BROZ doesn\'t guarantee views, sales or specific results.'
  ] : ['I understand this is consulting and strategy, and results depend on how it\'s implemented.', 'I understand GEAR BROZ doesn\'t guarantee views, sales or specific results.'];
  if (offer.recurringTerms) checks.push('I agree to the recurring billing and cancellation terms below.');
  if (offer.garageLevel === 'term' || offer.garageLevel === 'ongoing') checks.push('I understand the virtual garage placement runs for my package\'s term, isn\'t permanent and has no guaranteed traffic or clicks.');
  root.innerHTML = (testUI && offer.link ? '<div class="testbar"><b>Test mode.</b> No real charges. Use Stripe\'s test card 4242 4242 4242 4242, any future date and any CVC.</div>' : '') +
    steps(1) + '<div class="co-grid"><div><span class="hud">Confirm scope and compatibility</span><h1 class="display chrome" style="font-size:clamp(2.4rem,6vw,3.6rem);margin:10px 0 14px">' + esc(offer.name) + '</h1>' +
    '<p class="lead">' + esc(offer.summary) + '</p>' +
    (campaign ? '<div class="terms-box"><h3>Usage rights</h3><ul><li>' + esc(C.usage.organic) + '</li><li>' + esc(C.usage.paid) + '</li><li>' + esc(C.usage.raw) + '</li></ul></div>' : '') +
    (offer.recurringTerms ? '<div class="terms-box"><h3>Recurring billing and cancellation</h3><ul>' + offer.recurringTerms.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul></div>' : '') +
    (offer.garageLevel && offer.garageLevel !== 'addon' ? '<div class="terms-box"><h3>Garage placement terms</h3><ul>' + C.garageTerms.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul></div>' : '') +
    '<form id="scope" style="margin-top:22px">' + checks.map(function (c, i) { return '<label class="check"><input type="checkbox" required name="c' + i + '"> <span>' + esc(c) + '</span></label>'; }).join('') +
    (offer.addOn ? '<label class="check addon"><input type="checkbox" name="garage_addon"> <span><b>' + esc(offer.addOn.label) + '</b> (optional). ' + esc(offer.addOn.note) + '</span></label>' : '') +
    field('email', 'Email for your receipt', 'email', true) + field('company', 'Company', 'text', true) +
    '<p class="err" id="err">Please confirm each item above to continue.</p>' +
    '<button class="btn btn-primary btn-block" style="margin-top:20px" type="submit">Continue to secure checkout →</button>' +
    '<p class="small muted" style="margin-top:12px">Payment is handled on Stripe\'s secure checkout. No account needed. See our <a href="' + C.base + 'terms">service terms</a>.</p></form></div>' + summary() + '</div>';
  keep(); var form = document.getElementById('scope');
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!form.checkValidity()) { document.getElementById('err').style.display = 'block'; form.reportValidity(); return; }
    var fd = new FormData(form), a = window.GB ? GB.attribution() : {};
    var addon = !!fd.get('garage_addon');
    var ref = (id + '__' + (a.source || 'direct') + '__' + (fd.get('company') || '') + (addon ? '__garage-addon' : '')).replace(/[^A-Za-z0-9_-]+/g, '-').slice(0, 190);
    try { sessionStorage.setItem('gb_garage_addon', addon ? '1' : ''); } catch (e) {}
    track('checkout_started', { company: fd.get('company'), garage_addon: addon });
    if (offer.link) {
      var u = new URL(offer.link); u.searchParams.set('prefilled_email', fd.get('email')); u.searchParams.set('client_reference_id', ref);
      location.href = u.toString();
    } else if (!live) {
      root.querySelector('button[type=submit]').outerHTML = '<div class="testbar" style="margin-top:20px">No Stripe Payment Link is connected for this package yet, so this is a simulated test payment.</div><a class="btn btn-primary btn-block" href="?pkg=' + encodeURIComponent(id) + '&status=success&test=1">Simulate a successful test payment</a>';
    } else {
      location.href = mail('Order request: ' + offer.name, 'Company: ' + (fd.get('company') || '') + '\nEmail: ' + (fd.get('email') || '') + '\n\nPlease send me an invoice for this package.\n');
    }
  });

  // These forms open the visitor's email app. Built-in browsers in social apps may not, so the answers can always be copied instead.
  function send(form, subject, body) {
    location.href = mail(subject, body);
    var h = form.querySelector('.mail-help'); if (!h) { h = document.createElement('div'); h.className = 'mail-help'; h.setAttribute('role', 'status'); form.appendChild(h); }
    h.innerHTML = '<b>Check your email app and press send.</b><p class="small" style="margin-top:6px">If nothing opened, copy your answers and email them to <b>' + esc(C.email) + '</b>.</p><div class="ctas"><button type="button" class="btn btn-ghost">Copy my answers</button></div>';
    var b = h.querySelector('button'); b.onclick = function () { GB.copy('To: ' + C.email + '\nSubject: ' + subject + '\n\n' + body).then(function (ok) { b.textContent = ok ? 'Copied' : 'Copy blocked here'; }); };
    h.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }
  // Keep what was typed if the visitor leaves for the garage or a terms page and comes back in the same tab.
  function keep() { [].forEach.call(root.querySelectorAll('form'), function (f) { var k = 'gb_form_' + id + '_' + f.id, v = null; try { v = JSON.parse(sessionStorage.getItem(k)); } catch (e) {}
    if (v) [].forEach.call(f.elements, function (el) { if (!el.name || !(el.name in v)) return; if (el.type === 'checkbox') el.checked = !!v[el.name]; else el.value = v[el.name]; });
    f.addEventListener('input', function () { var o = {}; [].forEach.call(f.elements, function (el) { if (el.name) o[el.name] = el.type === 'checkbox' ? el.checked : el.value; }); try { sessionStorage.setItem(k, JSON.stringify(o)); } catch (e) {} }); }); }
  function addonWanted() { try { return sessionStorage.getItem('gb_garage_addon') === '1'; } catch (e) { return false; } }
  function field(name, label, type, req) {
    var input = type === 'textarea' ? '<textarea name="' + name + '" id="f-' + name + '"' + (req ? ' required' : '') + '></textarea>' : '<input name="' + name + '" id="f-' + name + '" type="' + type + '"' + (req ? ' required' : '') + ({ email: ' autocomplete="email" autocapitalize="off"', company: ' autocomplete="organization"', name: ' autocomplete="name"', site: ' autocomplete="url" inputmode="url" autocapitalize="off"', garage_link: ' inputmode="url" autocapitalize="off"' }[name] || '') + '>';
    return '<div class="field"><label for="f-' + name + '">' + esc(label) + (req ? '' : ' <span class="muted">(optional)</span>') + '</label>' + input + '</div>';
  }
})();
