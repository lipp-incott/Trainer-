# Phase 23A–C — exercise animation and media: technical requirements (draft)

Status: **draft for the coordinator, the owner and ChatGPT.** Nothing in Phase 23 is built until these are confirmed.
Written 2026-12-18 by the exercise-library thread (Claude 3) against Library 1.2.7 as released (main 8a3acf9).
Ships inside the combined Library 1.2.8 release (DECISIONS D-013).

## Ownership

| Area | Owner |
| --- | --- |
| Animation research, asset creation, visual standards, movement-quality review | ChatGPT |
| Which exercises get which clip, shared vs unique clips, camera views, technique notes | ChatGPT, using the exercise audit (section 7) as input |
| Infrastructure: stable exercise IDs, asset manifest, exercise → asset mapping, loading, playback, caching, fallback, tests | Claude 3 |
| Exercise screen layout and gestures around the player | Claude 2 (Phase 22); the player area carries `data-gesture="own"` so swipes never start on it |
| Integration, regression, release | Claude 1 / coordinator |

Everything below is **format-agnostic**. The player accepts any format the manifest declares; the format is fixed only
after ChatGPT answers the questions at the end.

## What exists today (checked in the 1.2.7 code)

- 876 built-in definitions have two photos each (`<index>a`, `<index>b`) in 9 photo packs `ex/p0.json … p8.json`
  (base64 JPEG, 16 MB in total), fetched 100 at a time. **Keys are array positions**, so they break if the list order changes.
- 111 owner icons in `gv/*.jpg`, looked up by logged name (`GM`, per-device overrides in `pref.gmap`).
- 48 catalog additions and all custom exercises have no media.
- 7 confirmed wrong pictures are hidden by `media_hide`; the definition stays.
- `exId(name)` gives `fedb:<slug>` or `tl:<slug>` at runtime, never stored. `EXMEDIA` and `exMedia()` exist but are empty
  and unused.
- Pictures are drawn in 6 places with separate code: exercise hero (`exHero`), How-To panel (`exHowP`), picker thumbnails
  (`pkTh`), workout rows, library card (`lxCard`/`lxImg`) and the library list.
- No service worker, no offline cache; media relies on the browser's normal HTTP cache. The client app loads the same
  files one folder up (`../ex`, `../gv`).
- `prefers-reduced-motion` already disables CSS animation app-wide.

## Phase 23A — media foundation (identity, manifest, one resolver, fallback)

Goal: every place that shows an exercise picture asks one resolver, which knows about new assets, legacy photos and
icons. With an empty manifest the app looks and behaves exactly like 1.2.7.

Requirements
1. **Frozen exercise IDs.** Generate `media/exercise-ids.json`: every definition (924 + custom) → permanent ID, plus every
   known logged name → ID (XM, GM, aliases, the 1.2 merges). IDs are never reused or renamed. Built-in IDs stay
   `fedb:<slug>`; a test fails if any existing ID would change (protects against base-name edits).
2. **Manifest** `media/manifest.json`, versioned:
   `{version, generated, assets:{<assetId>:{type, files:[{src, format, width, height, bytes, sha256}], poster, durationMs,
   loop, views:[...], alt, cues:[...], licence, author, reviewed}}, map:{<exerciseId>:{default:<assetId>,
   variants:{<variationId>:<assetId>}, views:{side:<assetId>, front45:<assetId>}}}}`.
   Several exercises may point at one asset (shared clips from the audit's "share" groups). Variation keys use the
   existing variation IDs, so a variation can get its own clip without touching history.
3. **Resolver** `exMedia(name, variation)` returns `{kind:'asset'|'legacy-photo'|'icon'|'none', ...}` in this order:
   trainer's device choice → manifest asset (variation, then exercise) → legacy photos (unless hidden) → owner icon →
   lettered tile. All 6 picture places use it. No stored workout data changes.
4. **Legacy photo keys** move from array position to exercise ID through a generated index (the files are not rewritten).
5. **Hidden pictures** keep working: a `media_hide` entry suppresses the legacy photo but never a manifest asset that
   replaced it.
6. **Coverage report** (`tools/media_coverage.py`): for every logged name and definition, which asset it gets and from
   which source. This is the shared worklist with ChatGPT.
7. **Manifest validator** (`testkit/tests/media_manifest_test.py`): schema, every file exists, bytes and sha256 match, every
   mapped exercise ID exists, no orphan assets, size budgets met, alt text present.

Acceptance tests (automated, mocked Supabase)
- Empty manifest: screenshots and DOM of the 6 picture places identical to 1.2.7 for a fixed set of 60 exercises.
- Test manifest with placeholder assets: each source in the order wins where expected; variation asset beats exercise asset.
- `media_hide` cases: hidden legacy photo not shown; replacement asset shown.
- ID freeze: all 924 definition IDs and all logged-name IDs equal the frozen table; a renamed base entry fails the test.
- Client app: same results from `client/app.html` with `../` paths.
- No change to workout data, backups, localStorage keys or sync payloads (byte-compare before/after).

## Phase 23B — playback

Goal: a small, accessible player that never costs the trainer a tap while logging.

Requirements
1. One player component used by the hero and the How-To panel; thumbnails stay static (poster only).
2. Plays only when on screen (IntersectionObserver) and when the page is visible; at most **one** clip decoding at a time.
3. Loops by default; tap toggles play/pause; visible pause control with an accessible name.
4. `prefers-reduced-motion` or the app's own setting "Play exercise animations" (default to be decided) shows the
   poster frame and a play button instead of autoplay.
5. Data saver (`navigator.connection.saveData`) → poster only until tapped.
6. View switch (side / 45° front) when the manifest has both.
7. Reserved size from the manifest's width and height: no layout shift when the clip loads.
8. `alt` text on the poster; optional 1–2 cue lines shown under the player (from the manifest, ChatGPT-authored).
9. The player area is `data-gesture="own"` for Phase 22 swipe handling; long-press and scroll keep working around it.
10. Any decode or network error → falls back down the 23A chain silently, with no console error.

Acceptance tests
- Playwright on Chromium and WebKit with test clips in each candidate format: autoplay on screen, paused off screen,
  one decoder at a time, reduced-motion shows poster, data-saver shows poster, error → fallback, no layout shift (CLS 0),
  keyboard and screen-reader names present (axe check on the exercise screen).
- Logging sets, rest timer and reorder are not slowed: time to open an exercise screen within 10% of 1.2.7.

## Phase 23C — delivery, caching and offline

Goal: clips load fast on a phone, survive app updates correctly, and the app works fully when media is missing.

Requirements
1. **Lazy loading:** nothing downloads until an exercise screen or How-To panel needs it; posters first, clip second.
   Prefetch only the next exercise in the current workout.
2. **Cache-busting by content:** file names carry a short content hash (`<assetId>.<hash>.<ext>`), so the browser's HTTP
   cache is always safe and a replaced clip is never stale.
3. **Offline (needs a decision, see below):** option A, no service worker, rely on the HTTP cache (simplest, no change to
   how app updates arrive). Option B, a media-only service worker that caches clips and posters on first view, with a
   "Download exercise animations" control and a size shown. Option B never caches `index.html` or app code.
4. **Budgets** (to confirm with ChatGPT): per clip and total, with the validator enforcing them. GitHub Pages limits:
   100 MB per file, about 1 GB per site; the owner uploads files by hand, so files are delivered as a small number of
   folders.
5. **Both apps** read the same `media/` folder (client app via `../media/`).
6. **Release safety:** an app version that finds an older or newer manifest version still works (unknown fields ignored,
   missing assets fall back). Manifest and files can be uploaded before the app; the 1.2.7 app ignores them.

Acceptance tests
- Network-throttled run (slow 4G profile): exercise screen usable before the clip arrives; poster within the budget.
- Offline run: app opens, logs a workout, shows posters or fallbacks; no errors (and, with option B, cached clips play).
- Replace one asset with a new hash: the new clip shows after reload; the old one is never served.
- Corrupt or missing file in the manifest: fallback shown, validator fails the build.

## Data and media constraints (all phases)

- No stored workout data, names, history, PRs, variations or sync payloads change. Media is looked up, never written into workouts.
- IDs are permanent; assets are keyed by exercise ID (and variation ID), never by array position or display name.
- Only original assets (no third-party video or illustrations), each with licence and author in the manifest.
- Legacy photo packs stay as the fallback; removing them later is a separate decision.
- Trainer-only data is unaffected; media is public by nature and contains no client data.

## Asset requirements questions for ChatGPT

1. **Format:** animated WebP, AVIF sequence, MP4 (H.264) / WebM (VP9/AV1) video, Lottie/JSON vector, SVG + CSS, or sprite sheet? Transparent background needed?
2. **Size:** pixel dimensions and aspect ratio (square 1:1 or 4:5?), and @2x for phones?
3. **Frame rate and length:** fps (earlier plan said 24), loop length in seconds, one rep or two?
4. **File size target** per clip (proposed ceiling: 400 KB clip, 40 KB poster) and expected total for the first batch.
5. **Views:** side only, or side + 45° front for the families in the audit's camera table?
6. **Poster frame:** which frame (start, mid-rep), delivered separately or extracted by us?
7. **Naming and IDs:** deliver files named by exercise ID from `media/exercise-ids.json` (we provide it), or by your own asset IDs plus a mapping CSV?
8. **Delivery:** batch size, folder structure, and a manifest CSV with alt text, cue lines, licence and author per clip?
9. **Shared clips:** confirm which exercises share one clip (audit section 7 "share" groups) and how variations are shown (overlay label vs separate clip).
10. **Dark and light theme:** one asset for both, or two?
11. **Priority order** of the first batch (proposed: the ~60 most-logged exercises from the coverage report).

## Decisions that need the owner

1. Offline: option A (no service worker) or option B (media-only service worker with a download button).
2. Default of "Play exercise animations": on, or off until tapped.
3. Download budget for all animations together (for example 50 MB or 150 MB).

Everything else is decided by ChatGPT (visual and movement) or by the threads (technical), and recorded in DECISIONS.md.

## Can start now (format-independent)

Update 2026-12-18: confirmed by the coordinator and built: ID freeze, manifest + validator, resolver with fallback,
coverage report. See `docs/PHASE_23A_FOUNDATION.md`.


- 23A items 1, 3–7: ID freeze file and test, manifest schema and validator, resolver with legacy adapters (empty manifest = identical behaviour), coverage report.
- Test harness with generated placeholder clips in each candidate format (test files only, never shipped).
- 23B player shell with poster/fallback logic, tested against placeholders.
