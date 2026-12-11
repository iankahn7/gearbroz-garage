/* GEAR BROZ sponsor manager: edit assets/sponsors/placements.json in the browser, check it, preview it in the garage,
   then publish by pasting it on GitHub. Static page: nothing is saved to a server. No 3D code here. */
import { resolve, validate, status, isOfficial, disclosure, addDays, today, PARTNERSHIP_TYPES, CAMPAIGN_TYPES, REASONS } from './sponsor-core.js';

const S = window.GB_SM, root = document.getElementById('sm');
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const KEY = 'gb_sponsor_draft', KEY_AT = 'gb_sponsor_draft_at';
let published = null, data = null, usingDraft = false;

const css = document.createElement('style');
css.textContent = `
.sm-bar{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0}
.sm-bar .btn{padding:11px 14px;font-size:.64rem}
.sm-note{padding:14px 16px;border:1px solid var(--line2);border-radius:var(--r);font-size:.88rem;margin:14px 0}
.sm-note.warn{border-color:rgba(255,181,71,.5);background:rgba(255,181,71,.07)}
.sm-stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:var(--r);overflow:hidden;margin:18px 0}
.sm-stats div{background:var(--panel);padding:14px}.sm-stats b{display:block;font-family:var(--display);font-style:italic;font-size:2rem;color:var(--white);line-height:1}.sm-stats span{font-size:.78rem;color:var(--muted)}
.sm-sec{margin-top:34px}.sm-sec>h2{font-family:var(--hud);font-size:.78rem;letter-spacing:.14em;text-transform:uppercase;color:var(--white);margin-bottom:12px}
.sm-t{width:100%;border-collapse:collapse;font-size:.86rem}.sm-t th,.sm-t td{padding:10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}.sm-t th{font-family:var(--hud);font-size:.6rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.sm-wrap{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r)}
.pill{display:inline-block;font-family:var(--hud);font-size:.56rem;letter-spacing:.12em;text-transform:uppercase;padding:3px 7px;border-radius:3px;background:#2a3140;color:#dbe3f0;margin:0 4px 4px 0}
.pill.live{background:#1f7a4d;color:#fff}.pill.scheduled{background:#2b4e8f;color:#fff}.pill.expired,.pill.unconfirmed{background:#7a2f2f;color:#fff}.pill.inactive{background:#3a3f4a}.pill.demo{background:#ffb547;color:#120c02}.pill.off{background:#9fe3ff;color:#05070c}
.sm-acts{display:flex;flex-wrap:wrap;gap:6px}.sm-acts button{font-family:var(--hud);font-size:.58rem;letter-spacing:.12em;text-transform:uppercase;background:transparent;border:1px solid var(--line2);color:var(--white);padding:6px 8px;border-radius:3px;cursor:pointer}
.sm-issues li{font-size:.86rem;padding:6px 0;border-bottom:1px solid var(--line);list-style:none}.sm-issues .error{color:#ff8a8a}.sm-issues .warn{color:#ffcf85}.sm-issues .info{color:var(--muted)}
dialog.sm-d{width:min(760px,96vw);max-height:92vh;background:#0a0e16;color:var(--text);border:1px solid var(--line2);border-radius:var(--r);padding:0}
dialog.sm-d::backdrop{background:rgba(0,0,0,.7)}
.sm-d form{padding:24px}.sm-d h2{font-family:var(--display);font-style:italic;font-size:2rem;color:var(--white);text-transform:uppercase}
.sm-g{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}.sm-g .full{grid-column:1/-1}
.sm-d .field{margin-top:12px}.sm-d .check{margin-top:12px}.sm-d select,.sm-d input,.sm-d textarea{width:100%}
.sm-foot{display:flex;gap:10px;justify-content:flex-end;margin-top:20px;position:sticky;bottom:0;background:#0a0e16;padding-top:12px}
@media (max-width:640px){.sm-g{grid-template-columns:1fr}}`;
document.head.appendChild(css);

async function load() {
  const r = await fetch(S.base + S.path + '?v=' + Date.now(), { cache: 'no-store' }); published = await r.json();
  let draft = null; try { draft = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
  data = clone(published); usingDraft = false;
  render(draft);
}
const clone = o => JSON.parse(JSON.stringify(o));
function save() { data.updated = today(); try { localStorage.setItem(KEY, JSON.stringify(data)); localStorage.setItem(KEY_AT, new Date().toLocaleString()); } catch (e) {} usingDraft = true; render(); }
const json = () => JSON.stringify(data, null, 2) + '\n';

function render(pendingDraft) {
  const now = Date.now(), r = resolve(data, now), issues = validate(data, now), slots = data.slots || [];
  const counts = { live: 0, scheduled: 0, expired: 0, inactive: 0, unconfirmed: 0 }; for (const p of data.placements) counts[status(p, now)]++;
  const conflicts = r.hidden.filter(h => h.reason === 'competing-brand' || h.reason === 'slot-taken').length;
  const showing = Object.fromEntries(r.live.map(p => [p.slot, p]));
  const expired = data.placements.filter(p => p.active && status(p, now) === 'expired');
  root.innerHTML = `<span class="hud">Internal tool · not linked from the site</span><h1 class="display chrome" style="font-size:clamp(2.4rem,6vw,3.6rem);margin:10px 0 12px">Garage sponsor manager</h1>
    <p class="lead">Add, schedule and switch off product placements in the 3D garage. Changes stay in this browser as a draft until you publish them.</p>
    ${pendingDraft ? `<div class="sm-note warn">You have an unpublished draft from ${esc(localStorage.getItem(KEY_AT) || 'earlier')}. <button class="btn btn-ghost btn-sm" id="useDraft">Open draft</button> <button class="btn btn-ghost btn-sm" id="dropDraft">Discard it</button></div>` : ''}
    ${usingDraft ? `<div class="sm-note warn"><b>Editing a draft.</b> The live garage still shows the published file. Publish: download or copy the JSON, then paste it into <a href="https://github.com/${S.repo}/edit/main/${S.path}" target="_blank" rel="noopener">${esc(S.path)} on GitHub</a> and commit. The garage picks it up within about 10 minutes, with no rebuild.</div>` : ''}
    <div class="sm-stats"><div><b>${counts.live}</b><span>Live (${r.live.length} showing)</span></div><div><b>${counts.scheduled}</b><span>Scheduled</span></div><div><b>${counts.expired}</b><span>Ended</span></div><div><b>${counts.inactive}</b><span>Inactive</span></div><div><b>${counts.unconfirmed}</b><span>Waiting on confirmation</span></div><div><b>${data.placements.filter(p => p.demo).length}</b><span>Demos</span></div><div><b>${slots.length - Object.keys(showing).length}</b><span>Open slots</span></div><div><b>${conflicts}</b><span>Category conflicts</span></div></div>
    <div class="sm-bar"><button class="btn btn-primary" id="add">Add placement</button>
      <button class="btn btn-ghost" id="deexp" ${expired.length ? '' : 'disabled'}>Deactivate ended (${expired.length})</button>
      <a class="btn btn-ghost" id="prev" href="${S.base}garage?draft=1&products=1" target="_blank" rel="noopener">Preview draft in garage</a>
      <button class="btn btn-ghost" id="dl">Download JSON</button><button class="btn btn-ghost" id="cp">Copy JSON</button>
      <a class="btn btn-ghost" href="https://github.com/${S.repo}/edit/main/${S.path}" target="_blank" rel="noopener">Open file on GitHub</a>
      ${usingDraft ? '<button class="btn btn-ghost" id="reset">Back to published</button>' : ''}</div>
    <div class="sm-sec"><h2>Checks</h2>${issues.length ? `<ul class="sm-issues">${issues.map(i => `<li class="${i.level}"><b>${esc(i.level.toUpperCase())}</b> · ${esc(i.id)} · ${esc(i.msg)}</li>`).join('')}</ul>` : '<p class="small muted">No problems found.</p>'}</div>
    <div class="sm-sec"><h2>Placements</h2><div class="sm-wrap"><table class="sm-t"><thead><tr><th>Status</th><th>Brand · product</th><th>Slot</th><th>Type</th><th>Dates</th><th></th></tr></thead><tbody>
      ${data.placements.map((p, i) => { const st = status(p, now), hid = r.hidden.find(h => h.p.id === p.id);
        return `<tr><td><span class="pill ${st}">${esc(st)}</span>${p.demo ? '<span class="pill demo">Demo</span>' : ''}${isOfficial(p) ? '<span class="pill off">Official</span>' : ''}${p.relationshipConfirmed ? '<span class="pill">Confirmed</span>' : ''}${hid && st === 'live' ? `<div class="small" style="color:#ffcf85">${esc(REASONS[hid.reason])}</div>` : ''}</td>
        <td><b style="color:var(--white)">${esc(p.brand)}</b><br>${esc(p.product)}<div class="small muted">${esc(p.id)}</div></td><td>${esc((slots.find(s => s.id === p.slot) || {}).label || p.slot)}</td>
        <td>${esc(PARTNERSHIP_TYPES[p.partnershipType] || p.partnershipType)}<div class="small muted">${esc((p.campaign || {}).type || '')}${p.package ? ' · ' + esc(p.package) : ''}</div></td>
        <td>${esc((p.campaign || {}).start || '—')} → ${esc((p.campaign || {}).end || 'no end')}</td>
        <td><div class="sm-acts"><button data-a="edit" data-i="${i}">Edit</button><button data-a="dup" data-i="${i}">Duplicate</button><button data-a="tog" data-i="${i}">${p.active ? 'Deactivate' : 'Activate'}</button><button data-a="del" data-i="${i}">Delete</button></div></td></tr>`; }).join('')}
    </tbody></table></div></div>
    <div class="sm-sec"><h2>Placement inventory</h2><div class="sm-wrap"><table class="sm-t"><thead><tr><th>Slot</th><th>Where</th><th>Category</th><th>Showing now</th></tr></thead><tbody>
      ${slots.map(s => `<tr><td><b style="color:var(--white)">${esc(s.label)}</b><div class="small muted">${esc(s.id)}${s.note ? ' · ' + esc(s.note) : ''}</div></td><td>${s.zone === 'vehicle' ? (s.car === 'mustang' ? 'On the Mustang' : 'On the BRZ') : 'Garage ' + esc(s.fixture ? s.fixture.type : '')}</td><td>${esc(s.category)}</td>
        <td>${showing[s.id] ? `${esc(showing[s.id].brand)} · ${esc(showing[s.id].product)} ${showing[s.id].demo ? '<span class="pill demo">Demo</span>' : ''}` : '<span class="muted">Open</span>'}</td></tr>`).join('')}
    </tbody></table></div><p class="note">Rules: only confirmed partners and labeled demos appear. A placement shows between its start and end dates while it's active. One placement per slot, and two different brands never share a category. "Official" titles appear only for confirmed paid or recurring partners. New slot positions are added in the JSON by GEAR BROZ.</p></div>`;
  const $ = id => document.getElementById(id);
  if ($('useDraft')) $('useDraft').onclick = () => { data = JSON.parse(localStorage.getItem(KEY)); usingDraft = true; render(); };
  if ($('dropDraft')) $('dropDraft').onclick = () => { localStorage.removeItem(KEY); render(); };
  if ($('reset')) $('reset').onclick = () => { data = clone(published); usingDraft = false; localStorage.removeItem(KEY); render(); };
  $('add').onclick = () => edit(-1);
  $('deexp').onclick = () => { expired.forEach(p => p.active = false); save(); };
  $('prev').onclick = () => { try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) {} };
  $('dl').onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([json()], { type: 'application/json' })); a.download = 'placements.json'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); };
  $('cp').onclick = async e => { try { await navigator.clipboard.writeText(json()); e.target.textContent = 'Copied'; } catch (er) { e.target.textContent = 'Copy failed'; } };
  root.querySelectorAll('[data-a]').forEach(b => b.onclick = () => { const i = +b.dataset.i, p = data.placements[i];
    if (b.dataset.a === 'edit') edit(i);
    if (b.dataset.a === 'dup') { const c = clone(p); c.id = p.id + '-copy'; c.active = false; data.placements.splice(i + 1, 0, c); save(); }
    if (b.dataset.a === 'tog') { p.active = !p.active; save(); }
    if (b.dataset.a === 'del' && confirm(`Delete ${p.brand} · ${p.product} from the draft?`)) { data.placements.splice(i, 1); save(); } });
}

const BLANK = () => ({ id: '', slot: '', demo: false, active: true, relationshipConfirmed: false, brand: '', brandLogo: '', product: '', category: '', accent: '#3f7dff', description: '', experience: '', compatibility: '', image: '', model: '', url: '', affiliateUrl: '', discountCode: '', videoUrl: '', relatedContent: [], partnershipType: 'paid', package: '', campaign: { id: '', type: 'temporary', start: today(), end: '' }, priority: 0, disclosure: '' });
function edit(i) {
  const p = i >= 0 ? clone(data.placements[i]) : BLANK(), c = p.campaign || (p.campaign = {});
  const f = (k, label, type = 'text', v = p[k], extra = '') => `<div class="field ${type === 'textarea' ? 'full' : ''}"><label for="e-${k}">${label}</label>${type === 'textarea' ? `<textarea id="e-${k}" name="${k}" rows="3" ${extra}>${esc(v)}</textarea>` : `<input id="e-${k}" name="${k}" type="${type}" value="${esc(v)}" ${extra}>`}</div>`;
  const sel = (k, label, opts, v) => `<div class="field"><label for="e-${k}">${label}</label><select id="e-${k}" name="${k}">${opts.map(([val, t]) => `<option value="${esc(val)}" ${String(v) === String(val) ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></div>`;
  const d = document.createElement('dialog'); d.className = 'sm-d';
  d.innerHTML = `<form method="dialog"><h2>${i >= 0 ? 'Edit placement' : 'New placement'}</h2><div class="sm-g">
    ${f('id', 'ID (letters, numbers, dashes)', 'text', p.id, 'required pattern="[a-z0-9-]+"')}
    ${sel('slot', 'Slot', data.slots.map(s => [s.id, `${s.label} (${s.category})`]), p.slot)}
    ${f('brand', 'Brand', 'text', p.brand, 'required')}${f('product', 'Product', 'text', p.product, 'required')}
    ${f('category', 'Category (blank = slot category)', 'text', p.category)}${f('accent', 'Accent color', 'color', p.accent || '#3f7dff')}
    ${sel('partnershipType', 'Partnership type', Object.entries(PARTNERSHIP_TYPES), p.partnershipType)}
    ${sel('package', 'Package (optional)', [['', 'None']].concat(S.packages.map(x => [x.id, x.name])), p.package || '')}
    ${sel('ctype', 'Campaign', Object.entries(CAMPAIGN_TYPES), c.type)}${f('cid', 'Campaign ID (optional, for reports)', 'text', c.id || '')}
    ${f('start', 'Start date', 'date', c.start || '')}${f('end', 'End date (blank = no end)', 'date', c.end || '')}
    <div class="field full"><button type="button" class="btn btn-ghost btn-sm" id="e-90">Set end date 90 days after start</button></div>
    ${f('description', 'Short product description', 'textarea')}${f('experience', 'Our experience with it (honest, after real use)', 'textarea')}
    ${f('compatibility', 'Vehicle compatibility', 'text')}${f('discountCode', 'Discount code', 'text')}
    ${f('url', 'Brand website link (https)', 'url')}${f('affiliateUrl', 'Affiliate link (https)', 'url')}
    ${f('image', 'Product image (assets/sponsors/... or https)', 'text')}${f('brandLogo', 'Brand logo image (optional)', 'text')}
    ${f('videoUrl', 'Review video (YouTube, Vimeo, MP4 or a post link)', 'text')}${f('model', 'Licensed 3D model .glb (optional)', 'text')}
    ${f('related', 'Related GEAR BROZ content, one per line: Label | https://…', 'textarea', (p.relatedContent || []).map(r => `${r.label} | ${r.url}`).join('\n'))}
    ${f('disclosure', 'Custom disclosure (blank = automatic)', 'textarea', p.disclosure || '', `placeholder="${esc(disclosure(Object.assign({}, p, { disclosure: '' })))}"`)}
    ${f('priority', 'Priority (higher wins a category)', 'number', p.priority || 0)}
    <div class="full"><label class="check"><input type="checkbox" name="active" ${p.active ? 'checked' : ''}> <span>Active</span></label>
    <label class="check"><input type="checkbox" name="relationshipConfirmed" ${p.relationshipConfirmed ? 'checked' : ''}> <span>Partnership confirmed in writing. Required for real brands to appear.</span></label>
    <label class="check"><input type="checkbox" name="demo" ${p.demo ? 'checked' : ''}> <span>Demo placement (labeled as a demo everywhere)</span></label></div>
  </div><div class="sm-foot"><button type="button" class="btn btn-ghost" value="cancel" id="e-cancel">Cancel</button><button class="btn btn-primary" value="ok" id="e-ok">Save to draft</button></div></form>`;
  document.body.appendChild(d); d.showModal();
  const g = id => d.querySelector('#' + id);
  g('e-90').onclick = () => { if (g('e-start').value) g('e-end').value = addDays(g('e-start').value, 90); };
  g('e-cancel').onclick = () => { d.close(); d.remove(); };
  d.querySelector('form').onsubmit = e => {
    e.preventDefault(); const fd = new FormData(e.target), get = k => (fd.get(k) || '').trim();
    const id = get('id'); if (data.placements.some((x, j) => x.id === id && j !== i)) { alert('That ID is already used.'); return; }
    Object.assign(p, { id, slot: get('slot'), brand: get('brand'), product: get('product'), category: get('category'), accent: get('accent'), partnershipType: get('partnershipType'), package: get('package'),
      description: get('description'), experience: get('experience'), compatibility: get('compatibility'), discountCode: get('discountCode'), url: get('url'), affiliateUrl: get('affiliateUrl'),
      image: get('image'), brandLogo: get('brandLogo'), videoUrl: get('videoUrl'), model: get('model'), disclosure: get('disclosure'), priority: +get('priority') || 0,
      active: !!fd.get('active'), relationshipConfirmed: !!fd.get('relationshipConfirmed'), demo: !!fd.get('demo'),
      relatedContent: get('related').split('\n').map(l => l.split('|').map(x => x.trim())).filter(x => x[1]).map(([label, url]) => ({ label, url })),
      campaign: { id: get('cid'), type: get('ctype'), start: get('start'), end: get('end') } });
    if (i >= 0) data.placements[i] = p; else data.placements.push(p);
    d.close(); d.remove(); save();
  };
}
load().catch(e => { root.innerHTML += `<p class="err" style="display:block">Couldn't load ${esc(S.path)}: ${esc(e.message)}</p>`; });
