---
name: Game Guides
description: Thai game walkthroughs and controller manuals, read on a phone beside the screen.
colors:
  controller-blue: "#0066cc"
  controller-blue-fill-dark: "#0a84ff"
  controller-blue-link-dark: "#9ecbff"
  focus-blue: "#0071e3"
  on-controller-blue: "#ffffff"
  ink: "#1d1d1f"
  ink-80: "#333333"
  ink-48: "#6e6e73"
  hairline: "#e0e0e0"
  soft-fill: "#f0f0f0"
  canvas: "#ffffff"
  parchment: "#f5f5f7"
  pearl: "#fafafc"
  chip-gray: "#d2d2d7"
  ink-dark: "#f5f5f7"
  ink-48-dark: "#aeaeb2"
  hairline-dark: "#3a3a3c"
  canvas-dark: "#000000"
  parchment-dark: "#1c1c1e"
  soft-fill-dark: "#2c2c2e"
  danger: "#b3261e"
  success: "#1e8e3e"
  backtrack-amber: "#b25000"
  boss-pink: "#f472b6"
  pin-amber: "#f59e0b"
typography:
  display:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "56px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0em"
  headline:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "40px"
    fontWeight: 600
    lineHeight: 1.25
  title:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "21px"
    fontWeight: 600
    lineHeight: 1.3
  body:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.6
  body-small:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.29
  caption:
    fontFamily: "Noto Sans Thai, Sarabun, Sukhumvit Set, Tahoma, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  pill: "9999px"
  panel: "18px"
  tile: "14px"
  field: "12px"
  thumb: "8px"
  key: "6px"
  tag: "5px"
spacing:
  hair: "4px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  section: "56px"
components:
  button-primary:
    backgroundColor: "{colors.controller-blue}"
    textColor: "{colors.on-controller-blue}"
    typography: "{typography.body}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "44px"
  button-secondary:
    backgroundColor: "{colors.soft-fill}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0 22px"
    height: "44px"
  nav-pill-active:
    backgroundColor: "{colors.controller-blue}"
    textColor: "{colors.on-controller-blue}"
    rounded: "{rounded.pill}"
    padding: "0 12px"
    height: "44px"
  chip-filter:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink-80}"
    rounded: "{rounded.pill}"
    padding: "0 16px"
    height: "40px"
  chip-filter-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.canvas}"
    rounded: "{rounded.pill}"
    padding: "0 16px"
    height: "40px"
  input-search:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pill}"
    padding: "0 20px"
    height: "44px"
  card-guide:
    backgroundColor: "{colors.parchment}"
    textColor: "{colors.ink}"
    rounded: "{rounded.panel}"
    padding: "16px 20px 18px"
  note-panel:
    backgroundColor: "{colors.parchment}"
    textColor: "{colors.ink-80}"
    rounded: "{rounded.panel}"
    padding: "20px 24px"
  picker-tile:
    backgroundColor: "{colors.canvas}"
    textColor: "{colors.controller-blue}"
    rounded: "{rounded.panel}"
    padding: "8px 10px"
    height: "56px"
  type-badge:
    textColor: "{colors.ink}"
    typography: "{typography.caption}"
    rounded: "{rounded.tag}"
    padding: "0 6px"
---

# Design System: Game Guides

## Overview

**Creative North Star: "The Save Point"**

A save point is where a player stops for a few seconds, checks how far they have come, and goes back in. Every page in this system is built for that moment: a phone held beside the TV or handheld, one glance to find the next step or the missing item, one tap to tick it off, and back to the game. Progress is the heart of it: the checklist, the per-section counts, the progress bar and the Cleared badge are the product's own reward loop, and they get the clearest treatment on the page.

The incumbent surface is quiet and Apple-like: white and parchment bands, one blue for actions, a single Thai sans at generous line height, pill controls large enough for a thumb, flat panels with hairline edges. Key art carries the colour and the excitement; the interface stays calm around it so text over a busy game screen remains readable. Light and dark themes are first-class and switch from the system or a manual toggle.

**Game-like direction (confirmed by the maintainer).** The interface should feel more like a game in three ways: (1) each game guide takes an accent colour from its own key art instead of the site-wide blue (built: `data.json` `accent`); (2) headings and frames borrow from game UI (built, the maintainer chose "HUD" over Quest Log and RPG Window: a letter-spaced accent overline such as CHAPTER 01 / STAGE 01 / AREA 01 / MISSION 01 above each numbered section title, and square panels with corner brackets; the chapter picker became a HUD level select; the guide hero became a HUD save slot and catalog cards gained a HUD overline and full-width progress bar; ask before taking the HUD language anywhere else); (3) presses and ticks answer with short feedback motion (built: press sink, tick pop, level-clear bump).

**Key Characteristics:**
- Calm chrome, loud key art: colour comes from cover and hero images and per-game type badges.
- One action colour (Controller Blue) at a time; neutrals do the rest.
- Pill controls at 44px or taller; panels at 18px radius.
- Flat by default; depth from alternating parchment and canvas bands.
- Thai-first typography: no negative tracking, body line height 1.6.

## Colors

A neutral Apple-style gray scale with a single blue for action, plus a small set of functional colours that carry game meaning (boss, backtrack, map pins) and per-game type badges defined in each guide's data.

### Primary
- **Controller Blue** (`controller-blue`): links, the active site-nav pill, the chapter picker button, picker tiles' labels, progress fill. In dark mode the fill becomes `controller-blue-fill-dark` and link text `controller-blue-link-dark` so both keep contrast on black.
- **Focus Blue** (`focus-blue`): focus rings and the active picker tile outline only; never a fill.

### Neutral
- **Ink** (`ink`) and **Ink 80** (`ink-80`): headings and body copy; Ink 80 for secondary prose such as card subtitles and notes.
- **Ink 48** (`ink-48`): metadata, counts, captions, placeholder text, section chevrons.
- **Canvas** (`canvas`) and **Parchment** (`parchment`): the two alternating page bands; Parchment also fills cards, notes and table headers. **Pearl** (`pearl`) is the third step for panels sitting inside a Parchment band.
- **Hairline** (`hairline`), **Soft Fill** (`soft-fill`), **Chip Gray** (`chip-gray`): borders and dividers, secondary button fill, progress track and inactive marks.
- Dark theme swaps each neutral for its `-dark` counterpart: black canvas, `#1c1c1e` parchment, light ink.

### Functional
- **Danger** (`danger`) and **Success** (`success`): sync status and error text.
- **Backtrack Amber** (`backtrack-amber`): dashed "come back later" edges in walkthrough flow diagrams.
- **Boss Pink** (`boss-pink`): the border of boss panels.
- **Pin Amber** (`pin-amber`): numbered map pins.
- **Type badges:** each guide defines its own collectible-type colours in `data.json` (`types.*.color`); badges always print dark ink on that colour.
- **Cover fields:** each game has a two-stop gradient behind its key art (`.cv-<game>`), visible only while the image loads or if it fails.

**The One Accent Rule.** Each page has exactly one accent: the game's own colour on a guide page, Controller Blue on catalogs and controller manuals. It marks what can be pressed, is selected, or shows progress; it is never decoration and never a background band. On the catalog, each card may carry its own game's accent in its progress bar and hover title.

**The Solved Lightness Rule.** A game accent is a seed hue, not a final colour. `build.py` keeps its hue and chroma and solves lightness per theme (light text and fill at least 4.6:1 on Parchment; dark link text at least 7:1 on Parchment Dark; dark fill carries dark text at least 4.5:1). Never hand-pick the per-theme values.

**The Art Carries Colour Rule.** Saturated colour on a page comes from key art, map imagery and type badges. Chrome stays neutral so content colour reads as meaning.

## Typography

**Display Font:** Noto Sans Thai (self-hosted variable woff2, weights 400 to 700), falling back to Sarabun, Sukhumvit Set, Tahoma.
**Body Font:** the same family.

**Character:** one humanist Thai sans for everything, with hierarchy carried by size and weight steps rather than a second face; Latin game names sit naturally inside Thai sentences.

### Hierarchy
- **Display** (600, 56px; 40px under 1068px, 34px on phones, 28px under 420px; line height 1.3): the guide title over its hero art.
- **Headline** (600, 40px; 26px on phones; 1.25): chapter, stage and area headings inside collapsible sections. The catalog page title uses 48px (32px on phones).
- **Title** (600, 21px; 1.2 to 1.35): sub-section headings, card titles, picker sheet title.
- **Body** (400, 17px, 1.6): walkthrough prose and lists, measured at 68 to 72ch.
- **Body Small** (400, 15px, 1.6): card subtitles, checklist item detail, tables.
- **Label** (600, 14px): picker group labels, table headers, control text; site nav uses 600 15px.
- **Caption** (400, 13px): counts, progress text, figure captions, credits.

**The Thai Tracking Rule.** Letter-spacing never goes below 0 and body line height never below 1.6; Thai vowel and tone marks need the room.

**The Tabular Count Rule.** Every count, fraction and progress number uses tabular numerals so 9/61 and 10/61 do not jitter.

## Layout

Content sits in a centred column: 980px for guide pages, 1120px for catalogs, with side padding of 24px (20px on phones). Guide pages are a stack of full-bleed bands that alternate Canvas and Parchment, each padded 56px vertically on desktop, 32px on phones and 20px when collapsed. The sticky header holds navigation and tools: one row on desktop, and one 57px row on phones where search opens beneath on demand and the progress bar becomes a 2px line on the header's bottom edge.

Catalogs use a responsive card grid: one column, two from 720px, three from 1080px, 20px gaps. The chapter picker is a popover on desktop and a bottom sheet on phones (radius on the top corners only, grab handle, scrim). Wide or wordy tables restack into labelled rows under 640px. A single breakpoint at 640px does most of the work; 720, 1068 and 1080px adjust grids and display type.

Spacing steps are 4, 8, 12, 16, 24, 40 and 56px. Groups are tight (4 to 12px inside a card or control row), separations generous (24px and above between blocks), and headings get more space above (40px) than below (12px).

## Elevation & Depth

Flat by default, confirmed by the maintainer. Depth comes from tonal bands (Canvas against Parchment, Pearl inside Parchment) and 1px hairlines, not shadow. Shadows appear only on things that float above the page or answer the pointer.

### Shadow Vocabulary
- **Card lift** (`0 12px 32px -12px rgba(0,0,0,.28)`): catalog cards on hover, on hover-capable pointers only.
- **Floating control** (`0 6px 20px -6px rgba(0,0,0,.35)`): the back-to-top button.
- **Badge lift** (`0 2px 8px rgba(0,0,0,.18)`): the Cleared badge over cover art.
- **Field focus halo** (`0 0 0 4px` Focus Blue at 22%): the catalog search field on focus.

**The Flat-At-Rest Rule.** A surface at rest has no shadow. A shadow means "this floats" or "this is answering you", never "this is important".

The sticky header and catalog bar use a translucent bar with 20px backdrop blur on desktop; phones get an opaque Parchment bar instead, for performance and legibility.

## Shapes

Three shapes. The pill (9999px) for every pressable control, chip and search field. The 18px panel for cards, flow diagrams, maps, dialogs and the picker. The **HUD frame** for content that must be read before acting, note panels and boss panels: square corners (0 radius), a 1px hairline edge, and 16px by 2px corner brackets in the frame colour (`--fc`: the page accent for notes, Boss Pink for bosses), drawn on `::after` and hidden in forced-colours mode. Smaller radii stay for small objects: 14px recent-row tiles, 12px dialog fields, 8px thumbnails and stage chips, 6px keycaps and inline tags, 5px type badges. Circles (50%) are icon-only buttons. Hero art is full-bleed with no radius.

**The Bracket Means Read-This Rule.** Corner brackets mark only panels that hold a warning, objective or boss; never cards, controls or decoration.

**The HUD Overline Rule.** A section title of the form `01 – Name` or `Chapter 2 – Name` renders as an overline (700 12px, 0.18em tracking, uppercase, accent, with a fading rule) above the name. The label comes from `ui.ch_over` (Chapter by default, Stage in stage mode). The overline lives inside the `<h2>` so the heading's accessible name is unchanged. Titles without a numbered prefix stay a single heading.

## Components

### Buttons
Calm, thumb-sized and unmistakable.
- **Shape:** pill, 44px minimum height (48px for the floating back-to-top).
- **Primary:** accent fill (Controller Blue, or the game's accent) with white text, 0 22px padding; used for the chapter picker and confirm actions.
- **Secondary:** Soft Fill with ink text; cancel, reset, "clear filters".
- **Icon buttons:** 44px circles, transparent until hover (Soft Fill).
- **Press:** primary and picker tiles scale to 0.95 on press; catalog cards to 0.985; icon buttons, chips and dialog buttons sink to 0.94. Reduced motion removes the scale.
- **Tick:** checking an item pops the checkbox (1 → 1.32 → 1, 380ms) and flashes the row in the accent's soft tint (900ms). A section reaching its full count bumps its counter once ("level clear"). Animations play only in response to a change, never on load.

### Chips
- **Filter chips** (catalog platform filter): white pill, hairline border, label plus a 16px platform glyph; selected state inverts to Ink fill with Canvas text and is exposed as `aria-pressed`. On phones the set wraps rather than scrolling off-screen.
- **Route chips** (guides with branching routes): pill with a 1.5px border in the route's colour.
- **Type badges:** small 5px-radius tags in the type's colour with dark ink text, used inline in summaries and checklists.

### Cards / Containers
- **Guide card:** Parchment panel, 18px radius, hairline border, 16:9 key art clipped at the top, title (Title role, ink, turning Controller Blue on hover), subtitle, then a footer row of platform marks and checklist progress. Hover lifts with the card-lift shadow and zooms the art to 1.035 over 0.6s ease-out.
- **Note panel:** Parchment, 18px radius, inset hairline, 20px 24px padding; for warnings and "read first" content.
- **Boss panel:** Parchment with a 2px Boss Pink border; phases separated by hairlines.

### Inputs / Fields
- **Search:** pill, Canvas fill, hairline border, leading 18px magnifier, trailing "/" keycap hint on hover-capable devices and a themed clear button once there is text. Focus shifts the border to Focus Blue and adds the field focus halo.
- **Checklist checkbox:** native 20px checkbox tinted by `accent-color`, inside a 44px tall label; checked items strike through and fade to 50%.

### Hero (HUD save slot, chosen by the maintainer)
Key art stays full-bleed. The overline (Game Guide / Controller Guide), the title and the save stats sit in a dark translucent panel (rgba(8,10,12,.62), 8px blur) with corner brackets, up to 720px wide. The hero is always dark, so it uses `--ac-hi`, the accent's light tone, in both themes. Guide pages show three stats: collected `n/m`, sections complete `x/y`, and state. State is the cleared date when the reader pressed **Mark as cleared** (label "เคลียร์เมื่อ"), otherwise "กำลังเล่น". **The Cleared Is Declared Rule:** cleared is something the reader declares; it is never inferred from a full checklist, and a full checklist never shows a Cleared mark. Controller manuals show the panel without stats. The visible title is the game's name only: a `heading` of the form `Name – คู่มือ…` shows `Name`, and the guide-type tail stays in the `<h1>` as visually hidden text (the maintainer found it read as part of the game's name).

### Catalog cards (original card + HUD details, chosen by the maintainer)
The rounded card stays. An overline in the card's accent reads `เช็กลิสต์ N ชิ้น`, without letter-spacing. The footer keeps the platform icons on their own line; below them a full-width progress bar with `n/m`, so bars are the same length on every card. The Cleared mark on the cover is an arcade **CLEAR stamp**: tilted -6°, the game's light-theme accent fill with white text, a 2px white frame, letter-spaced caps (Latin only), top-right of the cover. It follows Mark as cleared only. The **Mark as cleared** button on the guide hero becomes the same stamp once pressed (`--ac-lo` fill, the accent's light-theme tone), landing with a one-off "thunk" (scale 1.6 → 0.92 → 1, 420ms) only when the reader presses it; its accessible name stays "Cleared".

### Chapter sources (folded, chosen by the maintainer)
Each chapter ends with a hairline and one quiet 44px row, "› แหล่งข้อมูล (n)", in Ink 48 at 600 14px. It is closed by default and opens to a plain list of links. The sources stay with the chapter they back (Sources Only rule); folding only stops them competing with the walkthrough. Search can open the fold when a query matches a source label.
The guide's bottom sources section carries the complete list (`sources_index` block): one group per chapter, the chapter title (600 15px, Ink) linking back to it with a muted count, then the links. It is generated from the same data, so it cannot fall out of step with the folds.

### Navigation
- **Site nav:** text pills (600 15px, Ink 80); the current page is a Controller Blue pill. Hidden from the guide header on phones, where the hero back button covers it.
- **Chapter picker (HUD level select, chosen by the maintainer over a stage list and a world path):** story and side groups are a grid of square tiles (5 per row on desktop, 4 on phones). Each tile shows the section number (700 17px, accent, tabular), the name under it on wide screens, and a 3px checklist progress bar. A section whose checklist is full is **complete** (not "cleared", which only Mark as cleared sets): the tile fills with the accent, its text uses the on-accent colour, and a check replaces the bar. The current section gets corner brackets and, unless cleared, the soft accent tint; the grid opens scrolled to it. Reference groups are compact square chips. Group labels are accent with a fading rule and no letter-spacing (Thai). Popover on desktop, bottom sheet on phones. The **Start** button in the picker header is a secondary pill in the soft accent tint with an up-to-top icon, 44px tall.
- **Back-to-top:** 48px floating circle, bottom right, appears after two screens of scrolling.

### Progress and Cleared (signature)
The Save Point's own components. A 4px pill progress bar (Chip Gray track, Controller Blue fill, 0.4s ease-out) beside an "เก็บแล้ว n/total" count; per-section counts that turn Controller Blue and bold when complete; a "Mark as cleared" pill on the hero that inverts to white when pressed; a tilted CLEAR stamp in the game's accent on the catalog card. On the catalog, each card shows its checklist size or a mini progress bar.

## Do's and Don'ts

### Do:
- **Do** keep every pressable target at 44px or taller and every count in tabular numerals.
- **Do** use Controller Blue only for actions, links, selection and progress fill.
- **Do** alternate Canvas and Parchment bands for long pages instead of adding borders or shadows.
- **Do** ease with `cubic-bezier(.16,1,.3,1)` and respect `prefers-reduced-motion` by removing scale and slide.
- **Do** design light and dark together; check text on both Parchment and Parchment Dark.
- **Do** ask the maintainer, with concrete options, before taking the HUD language to new surfaces.

### Don't:
- **Don't** add shadows to surfaces at rest.
- **Don't** put negative letter-spacing or line heights under 1.6 on Thai body text.
- **Don't** put two accents on one page, or set a guide's accent anywhere but `data.json` `accent`.
- **Don't** use emoji or Unicode glyphs as interface icons; draw them as 1.75-stroke SVG. (Guide titles may keep their emoji as content.)
- **Don't** rely on hover for anything essential; hover-only effects stay behind `@media (hover:hover)`.
