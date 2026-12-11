/* GEAR BROZ sponsor placements: the rules shared by the 3D garage and the sponsor manager.
   No dependencies and no 3D code, so the manager page stays lightweight. */

export const PARTNERSHIP_TYPES = { paid: 'Paid placement', recurring: 'Recurring partnership', gifted: 'Gifted product', affiliate: 'Affiliate product' };
export const CAMPAIGN_TYPES = { temporary: 'Temporary: fixed start and end dates', recurring: 'Recurring: runs until cancelled', evergreen: 'Evergreen: no end date' };

/* 'YYYY-MM-DD' in the viewer's local time. End dates run to the end of that day. */
export function day(s, end) {
  if (!s) return null; const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s)); if (!m) return NaN;
  return new Date(+m[1], +m[2] - 1, +m[3], end ? 23 : 0, end ? 59 : 0, end ? 59 : 0, end ? 999 : 0).getTime();
}
export function addDays(s, n) { const t = day(s); if (!t || isNaN(t)) return ''; const d = new Date(t + n * 864e5 + 36e5 * 2); return d.toISOString().slice(0, 10); }
export const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };

/* live | scheduled | expired | inactive | unconfirmed */
export function status(p, now = Date.now()) {
  if (!p.active) return 'inactive';
  if (!p.demo && p.relationshipConfirmed !== true) return 'unconfirmed';
  const c = p.campaign || {}, s = day(c.start), e = day(c.end, true);
  if (s && now < s) return 'scheduled';
  if (e && now > e) return 'expired';
  return 'live';
}

/* "Official ___ partner" only for confirmed, paid relationships. Never for demos. */
export const isOfficial = p => p.relationshipConfirmed === true && !p.demo && (p.partnershipType === 'paid' || p.partnershipType === 'recurring');

/* External links must be https. Anything else is dropped. */
export function safeUrl(u) { try { const x = new URL(u); return x.protocol === 'https:' ? x.href : ''; } catch (e) { return ''; } }

export function tag(p) { if (p.demo) return 'Demo'; return { paid: 'Paid partner', recurring: 'Paid partner', gifted: 'Gifted', affiliate: 'Affiliate' }[p.partnershipType] || 'Sponsored'; }

/* FTC-style disclosure, shown next to the product. A custom disclosure in the JSON wins, except for demos. */
export function disclosure(p) {
  const aff = safeUrl(p.affiliateUrl) ? 'Affiliate link: GEAR BROZ may earn a commission if you buy through it, at no extra cost to you.' : '';
  if (p.demo) return 'Demonstration placement. This is not a real brand, product or partnership.';
  if (p.disclosure && String(p.disclosure).trim()) return String(p.disclosure).trim();
  const b = p.brand || 'This brand';
  const t = { paid: `Paid placement. ${b} pays GEAR BROZ to feature this product.`, recurring: `Paid partnership. ${b} pays GEAR BROZ to feature this product.`, gifted: `Gifted product. ${b} gave this product to GEAR BROZ at no cost.`, affiliate: '' }[p.partnershipType] || '';
  return [t, aff].filter(Boolean).join(' ') || 'GEAR BROZ has a commercial relationship with this brand.';
}

/* What shows in the garage right now: live, confirmed (or demo), one placement per slot,
   and no two different brands in the same product category. */
export function resolve(data, now = Date.now()) {
  const slots = Object.fromEntries((data.slots || []).map(s => [s.id, s]));
  const live = [], hidden = [];
  const rank = (a, b) => (b.priority || 0) - (a.priority || 0) || (day(a.campaign && a.campaign.start) || 0) - (day(b.campaign && b.campaign.start) || 0);
  const cands = [];
  for (const p of data.placements || []) {
    const st = status(p, now);
    if (st !== 'live') hidden.push({ p, reason: st });
    else if (!slots[p.slot]) hidden.push({ p, reason: 'unknown-slot' });
    else cands.push(p);
  }
  const bySlot = new Set(), byCat = new Map();
  for (const p of cands.sort(rank)) {
    const cat = String(p.category || slots[p.slot].category || '').toLowerCase();
    if (bySlot.has(p.slot)) { hidden.push({ p, reason: 'slot-taken' }); continue; }
    const holder = cat && byCat.get(cat);
    if (holder && holder.brand !== p.brand) { hidden.push({ p, reason: 'competing-brand', with: holder.id }); continue; }
    bySlot.add(p.slot); if (cat && !holder) byCat.set(cat, p);
    live.push(Object.assign({}, p, { category: cat, slotDef: slots[p.slot] }));
  }
  return { slots, live, hidden };
}

export const REASONS = { inactive: 'Inactive', unconfirmed: 'Partnership not confirmed', scheduled: 'Scheduled', expired: 'Expired', 'unknown-slot': 'Unknown slot', 'slot-taken': 'Slot already taken', 'competing-brand': 'Competing brand in this category' };

/* Checks for the sponsor manager. level: error (fix before publishing), warn, info. */
export function validate(data, now = Date.now()) {
  const out = [], ids = new Set(), slots = new Set((data.slots || []).map(s => s.id));
  const add = (level, id, msg) => out.push({ level, id, msg });
  for (const p of data.placements || []) {
    const id = p.id || '(no id)';
    if (!p.id) add('error', id, 'Missing id.'); else if (ids.has(p.id)) add('error', id, 'Duplicate id.'); ids.add(p.id);
    for (const k of ['slot', 'brand', 'product']) if (!p[k]) add('error', id, `Missing ${k}.`);
    if (p.slot && !slots.has(p.slot)) add('error', id, `Slot "${p.slot}" doesn't exist.`);
    if (!PARTNERSHIP_TYPES[p.partnershipType]) add('error', id, 'Partnership type must be paid, recurring, gifted or affiliate.');
    const c = p.campaign || {};
    if (!CAMPAIGN_TYPES[c.type]) add('error', id, 'Campaign type must be temporary, recurring or evergreen.');
    if (!c.start) add('error', id, 'Missing campaign start date.'); else if (isNaN(day(c.start))) add('error', id, 'Start date must be YYYY-MM-DD.');
    if (c.end && isNaN(day(c.end))) add('error', id, 'End date must be YYYY-MM-DD.');
    if (c.type === 'temporary' && !c.end) add('error', id, 'Temporary campaigns need an end date.');
    if (c.start && c.end && day(c.end, true) < day(c.start)) add('error', id, 'End date is before the start date.');
    if (c.type === 'evergreen' && c.end) add('warn', id, 'Evergreen placements usually have no end date.');
    for (const k of ['url', 'affiliateUrl', 'videoUrl']) if (p[k] && !safeUrl(p[k]) && !(k === 'videoUrl' && /^assets\//.test(p[k]))) add('error', id, `${k} must be a full https:// link.`);
    if (!p.url && !p.affiliateUrl) add('warn', id, 'No website or affiliate link, so EXPLORE PRODUCT is hidden.');
    if (p.discountCode && !p.url && !p.affiliateUrl) add('warn', id, 'Discount code without a link.');
    if (!p.image && !p.model) add('warn', id, 'No product image or 3D model. A text display card is shown instead.');
    if (!p.demo && p.relationshipConfirmed !== true) add('warn', id, 'Hidden until relationshipConfirmed is true. Only confirmed partners appear in the garage.');
    if (p.demo && p.relationshipConfirmed) add('warn', id, 'Demo placements never count as confirmed partners.');
    if (p.active && status(p, now) === 'expired') add('info', id, 'Campaign has ended. It is already hidden; deactivate it to tidy up.');
  }
  const r = resolve(data, now);
  for (const h of r.hidden) if (h.reason === 'competing-brand' || h.reason === 'slot-taken') add('warn', h.p.id, `${REASONS[h.reason]}${h.with ? ` (${h.with} wins)` : ''}. Hidden.`);
  return out;
}

/* Properties attached to every sponsor analytics event, so reports group by brand and product. */
export function eventProps(p) {
  const s = p.slotDef || {};
  return { placement_id: p.id, slot_id: p.slot, brand: p.brand, product: p.product, partnership_type: p.partnershipType, campaign_type: (p.campaign || {}).type, campaign_id: (p.campaign || {}).id || null, category: p.category || s.category, zone: s.zone, car: s.car || null, demo: !!p.demo, official: isOfficial(p) };
}
