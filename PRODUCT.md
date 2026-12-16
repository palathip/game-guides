# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

พี่บูม (the maintainer) and people close to him. They read on a phone held beside the screen while playing on a console, handheld or PC, and check what to do next, where a collectible is, or how to beat a boss without leaving the game for long. A public audience is not the target; the site is public on GitHub Pages only because that is where it is hosted.

## Product Purpose

Thai-language game walkthroughs and controller manuals that follow the order a game is actually played, with a checklist the reader ticks as they go. Success is a reader finding the next step or the missing item in a few taps mid-session, and knowing how much of a game is left.

## Positioning

What existing wikis and English guides do not combine, confirmed by the maintainer:

- written in Thai;
- organized by chapter, stage or area in real play order, with collectibles placed along the route instead of in separate lists;
- per-game checklists remembered in the browser, with optional cross-device sync through the reader's own secret GitHub Gist;
- light and fast: each guide is one self-contained HTML file, with no ads.

## Operating Context

- Hosted on GitHub Pages (palathip.github.io/game-guides/) and also served at boombibu.dev/game-guides/ through a Vercel rewrite in palathip/boombibu-web. Each origin keeps its own localStorage, so progress moves between them only through Gist sync. Home catalog at `index.html`, Controller Guide catalog at `controllers/index.html`.
- Content authors write `guides/<game>/data.json` (and `controllers/<id>/data.json`) per `schema.md`; `build.py` merges it with `template/` into one HTML file per guide. Current named authors in page footers: โซอี้ and ออย.
- Readers return to the same guide across many sessions; checklist state lives in localStorage under each guide's `storage_key`, and "cleared" dates under `gg-cleared`.

## Capabilities and Constraints

- Two profiles: `guide` (walkthrough, checklist, progress, Mark as cleared, sync) and `reference` (controller manuals; no checklist or sync).
- Built pages are self-contained: CSS and JS inlined, a strict CSP, no external libraries or requests except the optional Gist sync to api.github.com. `build.py` warns above 500 KB; three existing guides exceed it. Map images may live as same-folder files (`"images": "files"`).
- Checklist `key` values must never change after publishing; readers' saved progress depends on them.
- Inline HTML in content is limited to a small sanitized tag set (see `schema.md`).
- Current practice, not confirmed as binding: endings and late-story content are hidden behind a reveal control; author and source credit appear in each page footer.

## Evidence on Hand

- 7 game guides (Bayonetta 3, Final Fantasy X International, Mega Man Zero, Pokémon Legends: Arceus, Terminator 2D: NO FATE, The Last Faith, Zelda: Tears of the Kingdom) and 3 controller guides (Fantech ZENITH PRO WGP18, NYXI Hyperion 2 NJ12, AceGamer T50).
- Source links per chapter/section inside each `data.json`; third-party icon and art notices in `THIRD_PARTY_NOTICES.md`.
- No reader testimonials, usage numbers or reviews exist. Do not invent them.

## Product Principles

1. **Sources only.** Every fact in a guide comes from a source that can be cited. Nothing is made up to fill a gap; where sources disagree or are missing, the guide says so. (Confirmed by the maintainer as binding.)
2. **Play order first.** Structure follows how the game is played, so a reader mid-session lands on the right place without cross-referencing.
3. **Glanceable on a phone.** The reader is in the middle of playing; the next step, the item and the progress count must be reachable in a few taps.
4. **Progress belongs to the reader.** Checklist state stays in their browser, or in a Gist they own; it is never lost to a content edit.
5. **Light by default.** One file per guide, no ads, nothing that slows the page or tracks the reader.
