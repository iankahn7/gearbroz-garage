# GEAR BROZ — gearbrozofficial.com

**This repo is GEAR BROZ only.** It has nothing to do with WATERJON (`iankahn7/waterjon-website`, waterjon.com).
Never edit, deploy or copy secrets, Stripe links or config between the two. Only touch both sites if Ian explicitly asks for both.

This repo is **public**: everything in it, including this file, is visible to anyone. Never put secrets here.

## Before any change

1. `pwd` ends in `gearbroz-garage` and `git remote get-url origin` is `https://github.com/iankahn7/gearbroz-garage`.
2. The request is about GEAR BROZ (garage, partners, sponsorships, consulting, academy, shop, checkout). If it mentions WATERJON, music, releases or shows, stop: wrong repo.
3. `git pull` on `main` before starting.

## Business and brand

- GEAR BROZ: engineering-led automotive creative studio, Albuquerque, co-founded by Ian and Andre.
- Offers: automotive short-form content, Gen Z / UGC ads, growth consulting, conversion optimization, interactive virtual-garage sponsorship placements, and the GEAR BROZ Creator Academy (kept separate from B2B offers).
- Business email: gearbrozofficial@gmail.com. Clients so far include Traxion and Precision Auto Films NM.
- Look: dark garage, chrome display type (`.display.chrome`), HUD labels (`.hud`). Styles in `assets/css/site.css`.

## Architecture

Static HTML/CSS/JS, no framework, **no build step**. Served from the repo root. Clean URLs (`/partners` → `partners.html`).

| Route | File | Notes |
|---|---|---|
| `/` | `index.html` | Homepage |
| `/garage` | `garage.html` | Interactive Three.js garage (CDN importmap, three@0.170.0), `assets/*.glb`, `studio_1k.hdr` |
| `/partners` | `partners.html`, `partners/*.html` | Premium B2B sales portal + package pages (creative-test, launch-pack, monthly) |
| `/consulting` | `consulting.html` | Growth consulting |
| `/academy` | `academy.html` | Creator Academy (future) |
| `/shop` | `shop.html` | Affiliate products |
| `/checkout` | `checkout.html` + `assets/js/checkout.js` | Package select → scope → Stripe Payment Link |
| `/garage-sponsors` | `garage-sponsors.html` + `sponsor-manager.js` | Internal sponsor placement editor |
| `/portfolio`, `/terms`, `404.html` | | |

- **Performance rule:** only `garage.html` may load Three.js, `.glb`/`.hdr` files or `garage-sponsors.js`. Sales pages (`/`, `/partners*`, `/consulting`, `/academy`, `/shop`, `/checkout`) must never import them; use static images (e.g. `garage-placement-preview.webp`) instead.
- Sponsorship placements: `assets/sponsors/placements.json`, read at runtime by `garage-sponsors.js` (loaded by the garage after the cars render). Validate with the sponsor manager before publishing. Every placement needs a disclosure.
- Shared analytics: `assets/js/site.js` (`data-track` attributes). PostHog loads only if `window.GB_CONFIG.posthogKey` is set (currently not set).
- All internal links are root-relative (`/partners`, `/assets/...`). Old `/gearbroz-garage/*` paths 301 to the root via `_redirects`.

## Hosting and deployment

- Target: **Cloudflare Pages** project `gearbroz` in the separate **GEAR BROZ** Cloudflare account (not the WATERJON "Default account").
  - Production branch: `main` → https://gearbrozofficial.com (+ `www`)
  - Every other branch → preview URL `https://<branch>.gearbroz.pages.dev`
  - Build command: *(none)*. Build output directory: `/` (repo root).
- Legacy: GitHub Pages at iankahn7.github.io/gearbroz-garage, retired once the domain is live.

## Development commands

```bash
python3 -m http.server 8080        # then open http://localhost:8080/  (clean URLs need .html locally, or use wrangler)
npx wrangler pages dev .           # matches Cloudflare Pages: clean URLs and _redirects
```

No test suite. Before committing: load every changed page, check the console, confirm `/partners` etc. make no requests to `three`, `.glb` or `.hdr` (DevTools → Network), and validate any JSON you touched (`python3 -m json.tool assets/sponsors/placements.json`).

## Publishing workflow

1. Branch from `main` (e.g. `update/sponsorship-packages`), make the change, preview locally.
2. Push the branch → Cloudflare Pages builds a preview URL. Share it with Ian.
3. **Production needs Ian's approval** unless he said "publish" / "push it live" in the request. Then merge to `main`.
4. Verify: Cloudflare (GEAR BROZ account → Workers & Pages → gearbroz → Deployments) shows success, and https://gearbrozofficial.com shows the change.

## Stripe

- Dedicated GEAR BROZ Stripe account only. Never use or reference WATERJON's Stripe.
- Checkout uses **Stripe Payment Links** (public `buy.stripe.com/...` URLs), configured in the `window.GB_CHECKOUT` JSON in `checkout.html` (`mode`, `offers.<id>.link`). Package prices and deliverables also appear in `partners.html`, `partners/*.html` and `window.GB_SM` in `garage-sponsors.html`; keep them in sync.
- Currently `"mode":"test"` with `test_` links. Switching to live links is a production financial change: only with Ian's explicit approval.
- No Stripe secret keys are needed or allowed in this repo. If a server-side Stripe feature is ever added, use Cloudflare Pages encrypted secrets named `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` (values never in git).

## Environment variables (names only)

None in use today. Future: `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET`, `POSTHOG_KEY`. Set them in Cloudflare Pages → Settings → Variables and Secrets.

## Safety

- Never commit secrets, API keys, `.dev.vars` or customer data.
- Don't purchase services, change Stripe mode or enable paid features without Ian's approval.
- Don't touch WATERJON's Cloudflare account, DNS, repo or Stripe.
