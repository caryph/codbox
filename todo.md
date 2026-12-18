# todo

## Feature: block comments (track view) — done
- [x] Song.comments storage, serialization (tag Y, conditional v5/v6), JSON path
- [x] ChangeComment, CommentPrompt (T key / Edit menu), track-view marker
- [x] Excel-style amber corner triangle + hover tooltip (geometry-based visibility, container-relative positioning)
- [x] Comment marker now theme-driven: `--comment-marker` (was hardcoded `#ffaa00` in style.ts); ColorConfig.setTheme injects `--comment-marker: var(--link-accent)` fallback for every theme lacking it; cod overrides to `var(--mute-button-normal)` (ochre)
- [ ] Bar insert/delete does NOT shift comments yet (stale comments possible) — hook ChangeInsertBars/ChangeDeleteBars/ChangeBarCount later
- [ ] No touch/mobile entry point besides Edit menu item (T is keyboard-only)
- [ ] Triangle overlaps up/down pattern arrows on the selected+hovered cell (cosmetic)

## Feature: persistent song storage — done
- [x] IndexedDB library, debounced autosave, flush on pagehide/beforeunload/visibilitychange
- [x] Content-match adoption at load, Song Library modal (⇧O / File menu)
- [x] Migration from SongRecovery localStorage snapshots
- [x] Library v2 UI: card grid with track-view thumbnails (canvas, theme-aware colors, loop marker, 4-bar gridlines), name+date+size, hover actions (✎ ↗ 🔗 ⧉ 🗑), pagination (12/page), filter, current-song chip, inline rename
- Known limits: last-write-wins across tabs; diverged history URLs become new entries; thumbnails re-parse song per card (fine for dozens of songs)
- [x] Library v2.1: `♫` glyph on the File menu entry; song cards squared off (`border-radius: 0`) — rest of the v2 look kept

## Bugs found & fixed along the way
- SongStorage.withStore returned IDBRequest instead of request.result → all reads failed silently
- imperative-html renders literal "null" for null children — spread-filter instead
- Global `.beepboxEditor canvas { position: absolute }` broke thumbnail layout — override with position: relative
- TrackEditor _mouseOver flickers (mouseover/out bubble from children) — tooltip uses geometry instead

## Feature: "cod" theme (default) — done
- [x] ColorConfig: new `"cod"` theme (dark beige surfaces #221f1a/#322d25, cream text, blue-purple accents #6f63b8/#9d8ff0), 8 pitch + 5 noise + 4 mod channel colors
- [x] defaultTheme switched "ultrabox dark" → "cod"; ThemePrompt "Cod" option at top of Default Themes
- [ ] Existing users keep their saved localStorage theme — default only affects fresh profiles (maybe want forced switch?)
- [x] v2 palette revision — v1 surfaces (#221f1a, tan noise channels) read as mud/brown
- [x] v3: "cod" is now a LIGHT genuine-beige theme with dark ink accents, light-theme convention: secondary = pale, primary = ink
- [x] v4: tone split — page frame pale beige #f4eede, editor canvas saturated sand #e6d3a8 (darker + noticeably more saturated); widgets lifted pale #f3ecd8 so controls sit above the sand; accents pushed electric (#4a2fd8 link, #5f43e0 loop, violet tonic #b08ff0 + cyan fifth #8ed8e0, hot-sand mutes #c9902f)
- [x] Contrast check on saturated canvas: passed (min 2.37) but the palette was the problem, not the numbers — see v5
- [x] v5: full rework, back to DARK. Light sand canvas + violet/cyan accents read as generic and the name had no salmon in it. New: deep cold-water surfaces (#0f1215 page / #181d20 editor / #2b3236 pitch rows), salmon chrome everywhere the name implies (#f7826e loop accent, links, indicator, comment marker, #f26f54 mute, #d0684e scrollbar, salmon text selection), cod-flesh text #f1ede4, cold sea cyan #59b3c5 as the secondary accent
- [x] v5 channel separation: pitch hues re-spread across the whole wheel (32/58/96/152/192/224/272/322) with staggered lightness — min pairwise ΔE 8.5 -> 24.9 (best of any theme here: viridescent 3.9, gruvbox dark 11.1, roe/moonlight have literal duplicates at ΔE 0). Noise got real chroma (was grey mush that read as "disabled"), mod flattened to cool low-chroma plumbing
- [x] tools/gen_cod_salmon.py — generates the whole block (vars + CSS flourishes), `--report` prints contrast and neighbour separation, `--splice` rewrites the block in ColorConfig.ts in place; tools/render_theme_preview.py — PIL mock of the track view for any theme in ColorConfig.ts. Both write scratch output to /tmp, nothing into the repo
- [x] v6: moved to the `Codbox Themes` optgroup (ThemePrompt) — still `defaultTheme`, just no longer filed under Default
- [x] v6 bold pass: accents pushed from dusty coral to the photo's seared flesh orange (`#ff6333` loop/indicator/comment marker, `#f44d1f` mute, `#be4a2d` tonic, `#e2542c` scrollbar, `#ff9466` links) with cold brine (`#59adc0`, `#2f5e6a`) as the counterweight. Contrast still fine (mute 4.11, loop 5.73, links 6.71)
- [x] v6 character CSS (vars can't express this, theme CSS can): fat-stripe marbling on the page frame (`html` repeating-linear-gradient — salmon fillet fat, 5%/3.5% alpha), salmon hover ring on buttons/selects, seared hairline above the loop bracket, scrollbar thumb gradient flesh->sear, and the codbox mark in front of every page `<h1>` via `theme_resources/codbox_logo.png`. All DOM/CSS only — the canvas-drawn row colours stay plain hex (`ChannelRow` reads them through `getComputedStyle`, so gradients in `--track-editor-bg-*` would break them)
- [ ] Not eyeball-tested in browser yet (run `make serve`) — the mock only proves the palette, not widget/keyboard layout, and the marbling/hover ring/logo need a real page
- [ ] 16px favicon reads as a ring, not a "C" — the source mark is a closed ring anyway (no gap in the artwork); 32/48/64 frames carry the detail

## Feature: "codbox" theme group (4 new themes) — done
- [x] Palettes pulled from monkeytype `frontend/src/ts/constants/themes.ts` (raw GitHub): viridescent, solarized_osaka, gruvbox_dark, watermelon
- [x] ColorConfig: `viridescent`, `solarized osaka`, `gruvbox dark`, `watermelon` (full var set: surfaces, scrollbars, track bgs, oscilloscope, note-flash, disabled notes, comment-marker, 8 pitch / 5 noise / 4 mod channels)
- [x] ThemePrompt: new `Codbox Themes` optgroup (Viridescent / Solarized Osaka / Gruvbox Dark / Watermelon), after Default Themes
- [x] Renamed theme key `cod` → `cod salmon` (option label "Cod Salmon"); `ColorConfig.themeAliases` + `resolveThemeName` keeps old `localStorage.colorTheme == "cod"` working (ThemePrompt select + setTheme both resolve)
- [x] tools/gen_codbox_themes.py — generates the 4 blocks (HSL lightness ladder 30/66/46/80 for channel/note colors); `--splice` rewrites the region in ColorConfig.ts in place
- [x] tools/check_theme_contrast.py — WCAG contrast report per theme; all new themes ≥ 3.3:1 on channel colors (watermelon needed lighter ladder 32/70/50/84 + darker row bgs, was 2.55:1)
- [ ] Not eyeballed in browser yet — `make dev`, cycle the Codbox group; gruvbox `--tonic`/`--fifth-note` and watermelon mute-button coral are the guesses most likely to want tuning
- [x] solarized osaka v2 — faithful pass: surfaces are real osaka/solarized colors only (bg #00141a, sub-alt #00222b widgets, base02 #073642 focus/piano, base03 #002b36 page frame, base02 selection), and the 8 pitch channels ARE the solarized accent wheel (green/cyan/blue/violet/magenta/red/orange/yellow hexes verbatim as primary-channel + secondary-note); generator got an "accents" mode (palette hex per channel, secondary channel mixed 42% toward bg, primary note 50% toward base3); noise = solarized greys base00→base1 + two grey tints (base01 too dim for a channel tab)

## Tooling: Makefile for local testing — done
- [x] `make check` (tsc --noEmit on all 3 configs), `make editor`, `make dev` (build+serve), `make watch` (poll loop, no entr/fswatch), `make debug` (debugify), `make player/synth/all/offline/clean/distclean`
- [x] `tools/serve.py` — static server for website/ with Cache-Control: no-store (avoids stale bundle confusion); editor at /, unminified page at /index_debug.html, player at /player/
- [x] `.build-stamp` gitignored
- [ ] `make check` green; bundle targets not run yet by me (run `make dev` to eyeball the cod theme)

## Tooling: Makefile trimmed — done
- [x] Only `make serve` now (builds editor bundle, then serves website/ on :8090). Dropped: dev, watch, debug, player, synth, all, offline, offline-html, distclean. Those all still exist as npm scripts (`build-player`, `build-synth`, `build-offline*`). `debugify.sh` still runnable directly.
- [x] 78 -> 30 lines

## Feature: GitHub Pages hosting (route A: native Pages + Actions) — not started
- [ ] Enable Pages: Settings -> Pages -> Source: GitHub Actions (fork has `has_pages: false`; `gh api -X POST repos/caryph/codbox/pages -f build_type=workflow`)
- [ ] `.github/workflows/deploy_pages.yml`: checkout -> setup-node@v4 (node 20, npm cache) -> `npm ci` -> `npm run build` -> `bash ./deploy_files.sh` -> `actions/upload-pages-artifact@v3` path `to_deploy` -> `actions/deploy-pages@v4`
- [ ] `deploy_files.sh` gaps: does not copy `manifest.webmanifest`, `browserconfig.xml`, `apple-touch-icon.png`, `icon_*_192.png` -> PWA/install bits fall out. Add, plus `touch to_deploy/.nojekyll`
- [ ] Custom subdomain: add `to_deploy/CNAME` (must also set in repo Settings -> Pages) -> site served at root, so absolute `/foo` paths below stop mattering
- [ ] Delete dead App Engine path: `deploy.sh`, `website/app.yaml` (runtime python27)
- [ ] Size ok: publish set ~68MB (sample packs 66MB, min bundles 2.7MB); maps 18MB excluded by deploy_files.sh. Soft caps 1GB site / 100GB-month bandwidth

## Rebrand: UltraBox -> codbox — must land BEFORE Pages goes public/visible
Decision needed first: exact name/casing, one-line tagline for the remake, own version scheme. Then reuse that tagline verbatim in every description below.

### Highest leverage (tab title, PWA name, every screenshot)
- [ ] `editor/EditorConfig.ts:27` `versionDisplayName = "UltraBox " + version` -> feeds `document.title` (`SongDocument.ts:88`, `changes.ts:4611`, `player/main.ts:331`), player title, about/menu text
- [ ] `editor/EditorConfig.ts:26` `version = "2.2.18"` -> our own scheme (upstream numbering implies we're UltraBox 2.2.x)
- [ ] `editor/EditorConfig.ts:308` preset pack name `"UltraBox Presets"`

### Deployed web pages
- [ ] `website/index.html` (17 hits): `<title>`, `application-name`, `description`, `keywords`, `og:image`, `<h1><font>UltraBox</font></h1>`, `#introduction`, instructions copy, mobile intro string, `plants[]` easter-egg array (upstream mod lore - keep or prune?), `bsky-embed` feed (`at://did:plc:mbrx5fk...` = UltraBox's feed, replace or drop)
- [ ] `website/404.html` (2): title, description, `og:image`
- [ ] `website/player/index.html` (2): "UltraBox Song Player" title + description (this is the embed endpoint, externally visible)
- [ ] `website/faq.html` (18): entire Q&A written as UltraBox (authorship, licensing, "is it free", mod lineage) - rewrite
- [ ] `website/patch_notes.html` (14): upstream UltraBox changelog - replace with codbox log starting at our fork point (bar comments, IndexedDB library + Song Library, cod/codbox theme group)
- [ ] `website/credits.html` (4 + ~10 `ultraabox.github.io/archives/...` links): keep upstream/JummBox/BeepBox attribution, add own section
- [ ] `website/sample_extractor.html` (5): "UltraBox built-in sample script", links to ultraabox archives (pandoras-jummbox-40.html, sample_docs.html)
- [ ] `website/synth_example.html` (1): standalone synth demo
- [ ] `website/manifest.webmanifest` (3): `name`, `short_name`, `description`, `theme_color`/`background_color` (currently #444/#000 - our beige palette?), `scope: "/"` + absolute icon srcs (relativize if project path)
- [ ] `website/browserconfig.xml`: Windows tile `#dba600` + `icon_windows_150.png`
- [ ] `website/robots.txt`: add `Sitemap:`/host only if we want discovery; keep `Disallow: /player/`
- [ ] Not in the deploy set, decide later: `website/index_debug.html` (2), `website/offline/index.html` (11), `website/ultrabox_offline_template.html` (7 + filename itself)

### In-app UI text (TypeScript)
- [ ] `editor/TipPrompt.ts` (9 tips: "UltraBox comes with...", "UltraBox's Edit menu")
- [ ] `editor/RecordingSetupPrompt.ts` (3)
- [ ] `editor/AddSamplesPrompt.ts` (2: "old UltraBox samples", plus "A certain BeepBox mod" archive links)
- [ ] `editor/ExportPrompt.ts:537` MIDI-ascii watermark `"Composed with ultraabox.github.io"`
- [ ] `editor/CustomThemePrompt.ts:142` link to upstream custom-theme Google sheet
- [ ] Theme key `"ultrabox dark"` (`ThemePrompt.ts:15`, `ColorConfig.ts:3482`) - rename via `themeAliases`/`resolveThemeName` shim already built for `cod` -> `cod salmon`
- [ ] `editor/ImportPrompt.ts:29` import-format option `"UltraBox"` - visible, but leave the value alone (compat), maybe label "UltraBox (legacy)"

### Icons / art
- [x] `website/favicon.ico`, `apple-touch-icon.png`, `icon_shadow_192.png`, `icon_maskable_192.png`, `icon_windows_150.png` — regenerated from `codbox.png` (tracked at repo root, it is the icon source) by `tools/make_icons.py`; maskable padded to the 76% safe zone on the theme's dark, apple-touch full-bleed/opaque, ico carries 16/24/32/48/64 with contrast+sharpen boosts below 40px. `website/theme_resources/codbox_logo.png` (96) is the inline/mark copy used by the cod salmon theme
- [ ] `manifest.webmanifest`: `theme_color` #181d20 / `background_color` #0f1215 now match the cod theme; `name`/`short_name`/`description` still UltraBox. `browserconfig.xml` TileColor now salmon `#f44d1f`, logo art already replaced
- [ ] `og:image` / link-preview card (currently reuses icon_maskable_192.png; a real 1200x630 card is the thing people actually see when sharing)
- [ ] `website/theme_resources/` - leave third-party theme art alone (AzurLane*, abyssbox*, wackybox*)

### Repo / packaging
- [ ] `README.md` (10): title, description, homepage link, lineage paragraph, compile steps, install/package steps
- [ ] `package.json` (4): `name: "UltraBox"`, `homepage`, `description`, `repository.url` (still `ultrabox_typescript`), `contributors`
- [ ] `LICENSE.md`: MIT - upstream notice `Copyright (c) 2012-2022 John Nesky and contributing authors` must stay; add our own copyright line beneath
- [ ] `Makefile` header comment
- [ ] `.github/workflows/build_offline_version.yml` (22): `UltraBox-*` artifact/dir names, electron-packager product name
- [ ] Optional churn: `compile_beepbox_*.sh` / `beepbox_editor.min.js` / `beepbox_synth.min.js` filenames (index.html loads the bundle by name - rename = script + html edits together)

### DO NOT RENAME (wire format / save compat)
- `synth/synth.ts`: `format == "ultrabox"`, `fromUltraBox`, `_oldestUltraBoxVersion`/`_latestUltraBoxVersion`, `_variant = 0x75` (`"u"` marker in the URL hash) - renaming breaks every existing shared song URL. Comments/identifiers referring to the variant byte especially stay.
- `synth/SynthConfig.ts:832` `jsonFormat = "UltraBox"` - written into exported song JSON; only change if import path tolerates unknown format strings (verify `ImportPrompt` fallback first)
- Sample/wave names containing "ultrabox" (`SynthConfig.ts:1035` etc.) - embedded in saved songs by name

### Visibility hygiene (do before enabling Pages)
- [ ] Repo is a fork: the "fork of ultraabox/..." banner can't be removed without GitHub support. Detach by pushing a mirror to a fresh repo if the banner matters - MIT attribution still required either way
- [ ] `.llm/*.json` session logs and `todo.md` are committed -> become public with the site. `git rm --cached .llm` + gitignore if that's unwanted
- [ ] Repo About: description, website, topics, and visibility (private until the copy pass is done)

## Later ideas
- Comment list panel (click → jump to bar)
- Library: work-time column, sort options, "copy URL without comments" (v5 compat)
