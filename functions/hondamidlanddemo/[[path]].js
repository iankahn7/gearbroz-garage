// Classic Honda showroom demo at /hondamidlanddemo (unlisted, not indexed, not in navigation).
// Reuses the garage page (/garage) from this same deployment and swaps in the scene from _scene.js.
// Optional password: set DEMO_USER and DEMO_PASSWORD in Cloudflare Pages > Settings > Variables and Secrets.
// With them unset, anyone with the link can view it.
import { SCENE, BRAND, SHOWROOM, LINKS } from './_scene.js';

const BASE = '/hondamidlanddemo';
const COOKIE = 'gb_hondademo';
const PRIVATE = {
  'X-Robots-Tag': 'noindex, nofollow, noarchive, nosnippet',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
};

// Unlisted link: the showroom only opens at /hondamidlanddemo/<key>. Only the key's SHA-256 is stored here.
const LINK_KEY_SHA256 = 'f948ead1a959261ba6e2608626a8292a3e5c2300a4211472a8d4f61ccec22a7a';

export async function onRequest({ request, env }) {
  const url = new URL(request.url);
  const parts = url.pathname.slice(BASE.length).split('/').filter(Boolean);
  const key = parts.shift() || '';
  if (!(await same(await sha256(key), LINK_KEY_SHA256))) return notFound(env, url);
  const base = BASE + '/' + key;
  const sub = '/' + parts.join('/');
  const gated = !!(env.DEMO_USER && env.DEMO_PASSWORD);
  if (gated && sub === '/login' && request.method === 'POST') return login(request, env, url, base);
  if (gated && sub === '/logout') return redirect(base, clearCookie());
  if (gated && !(await authed(request, env))) return page(401, 'Private preview', loginHtml('', base));
  if (sub !== '/') return redirect(base);
  return showroom(env, url);
}

/* ---------- showroom: the live garage page with this scene ---------- */
async function showroom(env, url) {
  const src = await env.ASSETS.fetch(new URL('/garage', url));
  if (!src.ok) return new Response('The showroom could not be loaded. Try again in a minute.', { status: 502, headers: PRIVATE });
  const json = JSON.stringify(SCENE).replace(/</g, '\\u003c');
  const out = new HTMLRewriter()
    .on('title', { element: e => e.setInnerContent(BRAND.pageTitle) })
    .on('meta[name="description"], meta[property^="og:"], meta[name^="twitter:"]', { element: e => e.remove() })
    .on('head', { element: e => e.append(
      `<meta name="robots" content="noindex, nofollow, noarchive"><link rel="stylesheet" href="/assets/showroom/honda/showroom.css"><script>window.GB_SCENE=${json};window.GB_SHOWROOM=${JSON.stringify(SHOWROOM)}</script><script src="/assets/showroom/honda/showroom.js" defer></script>`, { html: true }) })
    .on('#loader img', { element: e => e.remove() })
    .on('#loader h1', { element: e => e.setInnerContent(BRAND.name) })
    .on('#loadtxt', { element: e => e.setInnerContent('Opening the showroom') })
    .on('a.brand', { element: e => { e.removeAttribute('href'); e.setInnerContent(`<div><b class="chrome">${BRAND.name}</b><div class="hud">${BRAND.tagline}</div></div>`, { html: true }); } })
    .on('a.workbtn', { element: e => { e.setAttribute('href', LINKS.TEST_DRIVE); e.setAttribute('target', '_blank'); e.setAttribute('rel', 'noopener'); e.removeAttribute('data-track'); e.setAttribute('data-cta', 'test_drive'); e.setAttribute('data-place', 'top_bar'); e.setInnerContent('Request a test drive <span aria-hidden="true">→</span>', { html: true }); } })
    .on('#tMusic, #musicDock, #select, script#garage-data', { element: e => e.remove() })
    .on('#tInspect span', { element: e => e.setInnerContent('Features') })
    .on('.credits', { element: e => e.setInnerContent(BRAND.credits, { html: true }) })
    .on('body', { element: e => e.append(`<div class="demo-flag" role="note">${BRAND.disclosure}</div>`, { html: true }) })
    .transform(new Response(src.body, { headers: { 'Content-Type': 'text/html; charset=utf-8' } }));
  const h = new Headers(out.headers); for (const [k, v] of Object.entries(PRIVATE)) h.set(k, v);
  h.set('Cache-Control', 'private, no-store');
  return new Response(out.body, { status: 200, headers: h });
}

/* ---------- auth ---------- */
const enc = new TextEncoder();
async function token(env) {
  const key = await crypto.subtle.importKey('raw', enc.encode(env.DEMO_PASSWORD), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', key, enc.encode('gb-hondademo-v1:' + env.DEMO_USER));
  return btoa(String.fromCharCode(...new Uint8Array(sig))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}
async function sha256(s) { return [...new Uint8Array(await crypto.subtle.digest('SHA-256', enc.encode(s)))].map(b => b.toString(16).padStart(2, '0')).join(''); }
async function notFound(env, url) { // looks like any other missing page
  const r = await env.ASSETS.fetch(new URL('/404', url)); const h = new Headers(r.headers); for (const [k, v] of Object.entries(PRIVATE)) h.set(k, v);
  h.set('Cache-Control', 'no-store'); return new Response(r.body, { status: 404, headers: h });
}
async function same(a, b) { // constant-time comparison of two strings via their hashes
  const [x, y] = await Promise.all([a, b].map(s => crypto.subtle.digest('SHA-256', enc.encode(String(s)))));
  const A = new Uint8Array(x), B = new Uint8Array(y); let d = 0; for (let i = 0; i < A.length; i++) d |= A[i] ^ B[i]; return d === 0;
}
async function authed(request, env) {
  const c = (request.headers.get('Cookie') || '').split(/;\s*/).find(s => s.startsWith(COOKIE + '='));
  return !!c && same(c.slice(COOKIE.length + 1), await token(env));
}
async function login(request, env, url, base) {
  const o = request.headers.get('Origin'); if (o && new URL(o).host !== url.host) return new Response('Forbidden', { status: 403, headers: PRIVATE });
  const f = await request.formData().catch(() => null);
  const ok = f && (await same(f.get('user') || '', env.DEMO_USER)) & (await same(f.get('password') || '', env.DEMO_PASSWORD));
  if (!ok) { await new Promise(r => setTimeout(r, 700)); return page(401, 'Private preview', loginHtml('That username or password is not right.', base)); }
  return redirect(base, `${COOKIE}=${await token(env)}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=604800`);
}
const clearCookie = () => `${COOKIE}=; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=0`;
function redirect(to, cookie) { const h = new Headers(PRIVATE); h.set('Location', to); h.set('Cache-Control', 'no-store'); if (cookie) h.set('Set-Cookie', cookie); return new Response(null, { status: 303, headers: h }); }
function page(status, _t, html) { const h = new Headers(PRIVATE); h.set('Content-Type', 'text/html; charset=utf-8'); h.set('Cache-Control', 'no-store'); return new Response(html, { status, headers: h }); }

function loginHtml(msg = '', base = BASE) {
  return `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive"><title>Private preview</title><link rel="stylesheet" href="/assets/css/fonts.css">
<style>*{box-sizing:border-box;margin:0}body{min-height:100vh;display:grid;place-items:center;background:#060708;color:#e8ecf2;font-family:Barlow,system-ui,sans-serif;padding:20px}
form{width:min(380px,100%);border:1px solid #23272e;background:#0c0e11;border-radius:10px;padding:28px}
.k{font-family:"Chakra Petch",monospace;font-size:.66rem;letter-spacing:.16em;text-transform:uppercase;color:#8892a6}
h1{font-family:"Barlow Condensed",sans-serif;font-style:italic;font-weight:800;font-size:2.1rem;line-height:.95;text-transform:uppercase;margin:8px 0 18px}
label{display:block;font-size:.8rem;color:#aab3c2;margin:12px 0 6px}input{width:100%;padding:12px;border-radius:6px;border:1px solid #2c313a;background:#07080a;color:#fff;font-size:1rem}
button{width:100%;margin-top:18px;padding:13px;border:0;border-radius:6px;background:#e8ecf2;color:#060708;font-weight:700;font-size:.95rem;cursor:pointer}
.err{color:#ff8a8a;font-size:.85rem;margin-top:12px}.foot{color:#6f7787;font-size:.74rem;line-height:1.4;margin-top:18px}</style></head>
<body><form method="post" action="${base}/login"><div class="k">Private preview</div><h1>${BRAND.name}<br>Showroom concept</h1>
<label for="u">Username</label><input id="u" name="user" autocomplete="username" required>
<label for="p">Password</label><input id="p" name="password" type="password" autocomplete="current-password" required>
<button>View the showroom</button>${msg ? `<p class="err">${msg}</p>` : ''}
<p class="foot">Unofficial demonstration by GEAR BROZ. Not affiliated with or endorsed by ${BRAND.name} or American Honda Motor Co., Inc.</p></form></body></html>`;
}
