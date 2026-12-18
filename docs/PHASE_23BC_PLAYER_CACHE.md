# Library 1.2.8, Phase 23A (finish), 23B player, 23C caching (Claude 3, technical side)

Status: built on PR #5 (branch `claude/project-thread-6gqwwn` → `release/1.2.8`). Not published. Follows ChatGPT's
`phase23/docs/INTEGRATION.md` (PR #10) wherever it differs from the earlier draft in `PHASE_23_REQUIREMENTS.md`.
Decision record: DECISIONS.md D-019.

## What ships today
Nothing visible changes. `media/approvals.json` is empty, so `media/manifest.json` (built from it) allows no clip and
every picture is exactly the 1.2.7 picture (tested: B1-B4). The code is ready for the first approved clips.

## Quality gate (no unreviewed clip can show)
1. ChatGPT marks clips `qc_passed` in `phase23/media-manifest.json` (producer QC). Held clips (`review_required`) are excluded.
2. After the independent coach review and the owner's D-007 approval, add one line per clip to `media/approvals.json`:
   `{"asset":"fedb--bodyweight-squat-v1","video_sha256":"<reviewed bytes>","coach":"<who, date>","owner":"<D-007 date/ref>"}`
3. Run `python tools/media_allowlist.py`. It refuses (writes nothing) unless the clip is QC-passed, not held, approved by
   both coach and owner, pinned to the same SHA-256, an exact id + name + equipment match with the app catalog, and the
   files re-hash to the recorded bytes and stay within 150 KB video / 25 KB poster.
4. In the app, a clip is used only if its record carries `review.qc = passed`, a coach and an owner, and its id, name
   and equipment equal the definition the app resolves for that exercise. Anything else is ignored.

## Where pictures and clips appear
- Exercise screen hero and library detail hero: poster + "Play demonstration: <name>" button (player).
- How-To panel: poster + the clip's coaching cue as text; the steps are unchanged.
- Picker, library cards, workout row thumbnail: poster only, never a video.
- A trainer's own picture choice on the device always wins. Order: own choice > approved clip > legacy photos > icon > letter tile.

## Player (23B)
Video element created and given its source only after a tap. Muted, inline, loop, `preload="none"`, native controls,
accessible name, 6:5 clip with `object-fit: contain` inside the existing hero box. One clip at a time: stopped and
released on sheet close, exercise change, screen change and when the app is hidden; paused when scrolled off screen;
a re-render of the same exercise keeps playing. Load/decode error: poster + "Demonstration unavailable right now";
poster error: the 1.2.7 picture. Wrapper has `data-gesture="own"` (Claude 2's 22C swipes ignore it). Logging is never blocked.

## Caching and offline (23C), set in `media/manifest.json` → `config`
| key | default | options |
| --- | --- | --- |
| `autoplay` | `false` | `true` plays the on-screen clip without a tap (never with reduced motion or data saver) |
| `offline` | `"http"` | `"cache"`: keeps clips the user played in the Cache API (verified size + SHA-256), works offline |
| `cache_mb` | `20` | 0-200; least-recently-used clips are evicted beyond it |
No service worker; app start-up and offline launch are unchanged. Clip names are versioned (`-v1`), so a changed file is
a new name and never a stale copy. No next-exercise prefetch (ChatGPT: no preloading). Manifest versions 1 and 2 are
read; a newer one only if it declares `compat` <= 2.

## Tests (run on Linux, Chromium via Playwright, mocked Supabase)
- `testkit/tests/media_manifest_test.py` 16 checks: allowlist shape, gate, bytes, ids, builder refusals.
- `testkit/tests/lib128_media_test.py` 37 checks in the real coach and client apps with ChatGPT's real clips, e.g.
  no media request at start-up, one request after tap (local, video/mp4, size matches), 10 rapid switches leave one clip
  loaded, close/hidden release, error fallbacks, cache + offline + LRU + SHA refusal, autoplay vs reduced motion, all 20
  QC-pass candidates match both catalogs exactly.
- Not run (needs a person or hardware): iOS Safari / Android Chrome on real phones, VoiceOver/TalkBack, slow-network
  timing, memory profile. ChatGPT's acceptance items 3 and 5 stay open for the release.

## ChatGPT review refinements (2026-12-18)
ChatGPT accepted the architecture, gate, playback design, fallback and defaults (autoplay off, HTTP cache default,
optional 20 MB offline cache, only reviewed + owner-approved clips) and asked for five refinements:
1. Stale loads: each tap gets a token; a load that finishes after a newer tap, a close or an exercise switch is dropped
   before any object URL is created. Each object URL belongs to its video element and is revoked when it stops.
2. Cache bookkeeping runs through one serial queue; cache and bookkeeping keys are absolute URLs, so the coach app
   (`phase23/...`) and client app (`../phase23/...`) share one copy per clip.
3. The visibility observer forgets players that were removed or replaced (checked on every render and after sheet close).
4. Tests B38-B45 in `lib128_media_test.py`: delayed cached load overtaken by a second tap, close during a delayed load,
   12 rapid switches with delayed loads, three clips cached at once, client/coach cache keys, 20 player replacements,
   15 open/play/close rounds of the library detail. On the previous code B38-B41 fail (two object URLs left alive) and
   B42-B45 cannot run (the queue and observer list didn't exist).
5. Merged release/1.2.8 (PR #11 Phase 22A, e2e changes). `tools/lib128_media_patch.py` now upgrades the PR 5 block in
   place on top of release/1.2.8 (rebuild: release index.html → this patch → build_client_app.py).
