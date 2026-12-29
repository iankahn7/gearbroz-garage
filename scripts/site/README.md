# Page sources

- `main.html` and `form.html`: the portfolio page.
- `build.py`: shared header, footer and head. `BASE` is the commit the other pages are rebuilt from.
- `whole.py`: rebuilds home, partners, the package pages and consulting, and puts the shared header and footer on the rest.

Set `R` in `build.py` to your copy of the site, run `python3 whole.py` from this folder, then `python3 scripts/stamp.py` from the site root before pushing.

The portfolio page that was live before this change: `scripts/archive/portfolio-2026-12-28.html.txt`, git tag `portfolio-before-2026-12-28`.

Films are in `assets/film/`. Each clip has an AV1 file, an H.264 file and a still. Names ending in `-m` are phone sizes.

The form's `data-key` takes a Web3Forms access key (safe to publish). Without one it uses FormSubmit, and if that fails the visitor gets a ready-written email.
