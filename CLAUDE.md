# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Thai-language game walkthroughs and controller manuals, served as static files on GitHub Pages. Product context is in `PRODUCT.md`, the visual system in `DESIGN.md` (with `.impeccable/design.json` as its machine-readable sidecar), and the data format in `schema.md`.

## Commands

```sh
python3 build.py bayonetta3                          # guides/bayonetta3/data.json -> guides/bayonetta3/<data.output>
python3 build.py controllers/t50/data.json           # controller manuals: pass the path
python3 build.py bayonetta3 --check                  # validate data.json only
python3 build.py guides/ffx/data.json -o /tmp/x.html # build elsewhere

# rebuild every page (required after ANY change under template/ or build.py)
for d in guides/*/data.json controllers/*/data.json; do python3 build.py "$d"; done

python3 -m pytest -q tests                           # all tests (stdlib unittest; one test shells out to `node --test`)
python3 -m pytest -q tests/test_home_catalog.py -k accent   # a single test
```

`build.py` is stdlib-only Python. There is no package manager, bundler or linter. The README's `review/test.py` / `/workspace/...` paths do not exist in this repo.

## Architecture

**Build model.** `build.py` validates a `data.json` (`validate()`), renders it (`render()`) into `template/page.html` by `{{placeholder}}` substitution, and writes ONE self-contained HTML file next to the data. CSS and JS are inlined:
- CSS = `style.css` (+ `map.css` if `has_feat()`: world map, areas, unlocks, spoilers) (+ `blocks.css` if `has_ext()`: boss, branch, endings, keyed tables, routes, map callouts).
- JS = `state.js` + `app.js` (+ `map.js` / `blocks.js` under the same two flags). `tests/test_blocks.py` asserts that unused feature CSS/JS is *not* inlined, so selectors for boss/routes/etc. belong in `blocks.css`, not `style.css`.
- A strict CSP is generated with sha256 hashes of every inline `<script>`; `main()` fails the build if a hash doesn't match. `guard()` then rejects external resources, `<iframe>`, inline event handlers (`on*=`) and any `<img>` other than the builder's own. Never add inline handlers or external URLs to the template.
- Inline HTML inside content strings goes through `sanitize_inline()` (small allowed tag set; see `schema.md`).
- Built `*_Guide_TH.html` files are committed and served directly. Always rebuild and commit them together with template/builder changes.

**Profiles.** `"profile": "guide"` (default) has checklists, progress, Mark as cleared and Gist sync. `"profile": "reference"` (controller manuals) has none of those. `"chapter_mode": "stage"` swaps the default UI labels (`STAGE_UI`). All UI strings come from the `UI` dict in `build.py` and can be overridden per guide via `data["ui"]`; only a few are passed to JS through the `GG` config object.

**Client state (localStorage).**
- Checklist: key `<storage_key><item key>` = `'1'`/`'0'`. `storage_key` and item `key`s must never change after publishing, because readers' saved progress depends on them.
- `gg-cleared`: per-slug cleared dates, set only by the Mark as cleared button (never inferred from a full checklist). `gg-theme`, `gg-sync` (Gist id + token), `gg-recent` (catalog "recent" row).
- `template/state.js` (`GGState`) is shared by guides and catalogs: theme, cleared map normalisation/merge, and optional sync to the reader's own secret GitHub Gist (`checklist.json`, cleared dates under the reserved `_cleared` key). `tests/theme_cleared_logic.mjs` tests this logic under Node.

**Catalog pages.** `index.html` (games) and `controllers/index.html` are hand-written, not built. They link `template/style.css`, `state.js` and `home.js` (search, platform chips, per-card progress, recent row; reads localStorage only). Each game card carries `data-slug`, `data-key` (= `storage_key`), `data-total` (checkbox count of the built page), `data-pf` (`ns ps xb pc gba`) and `style="--acl;--acd;--acf"` (the accent variables). `tests/test_home_catalog.py` checks all of these against the guides, so update the card whenever a guide's checklist size or accent changes.

**Per-game accent.** `data["accent"]` is one seed hex taken from the game's key art. `accent_vars()` in `build.py` keeps hue/chroma and solves lightness per theme for contrast. Don't hand-pick per-theme colours; tests enforce contrast floors. Pages without an accent use Controller Blue.

**Titles.** A section title `"01 – Name"` or `"Chapter 2 – Name"` renders a HUD overline (`hud_title()`, label from `ui.ch_over`). The hero `<h1>` shows only the part of `heading` before ` – ` (`hero_heading()`); the tail stays as visually hidden text.

## Adding content

- New game: create `guides/<game>/` with `data.json` (per `schema.md`), `hero.webp` and `cover.webp`, build it, then add a card to `index.html` with the attributes above.
- New controller: create `controllers/<id>/data.json` with `"profile": "reference"` and `"section": "controllers"`, then add a card to `controllers/index.html`.
- `"images": "files"` keeps map images as same-folder files (`img/`) instead of base64. Use it for large guides: the build warns above 500 KB, and three guides already exceed that.
- Content rule from `PRODUCT.md`: every fact must come from a citable source (per-section `sources`). Never fill gaps with invented content.

## Design rules that bite

Read `DESIGN.md` before UI work. In particular:
- Thai text gets no letter-spacing and body line-height ≥ 1.6. Uppercase-tracked overlines are for Latin labels only.
- Touch targets ≥ 44px. Hover effects go inside `@media (hover:hover)`, and every animation needs a `prefers-reduced-motion` fallback. Feedback animations play only in response to a reader action, never on load.
- One accent per page. Shadows only on floating or interactive feedback elements.
- New visual directions (hero, catalog, menus) were chosen by the maintainer from mockups. Propose options before changing a surface's style.
