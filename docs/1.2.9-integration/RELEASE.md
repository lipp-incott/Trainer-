# Library 1.2.9 release (Claude 1, integration)

Scope: PR 18 + PR 20 (gestures, one-thumb navigation, anatomical heatmap UI, recovery/volume views; Thread 2), PR 17 (recovery engine + training volume; Thread 3), PR 19 (planned weight 0 kept; cross-tab video-cache lock; Claude 1). Animations still held (no clip enabled). **No database change.**

Tests on the release candidate: full regression **1,791 passed, 0 failed** (0 unmocked requests); end-to-end with real PostgreSQL + PostgREST and the 1.2.4-1.2.9 apps **44/44**; client app regenerated from the coach app is byte-identical. Raw: `raw/`.
Not tested: real phones (gestures, heatmap rotation/pinch, wake lock), VoiceOver/TalkBack, real Supabase.

Rollback: revert the release merge on `main` (or restore main at 95f4bd4, Library 1.2.8: index.html 727cded1…b818, client/app.html 2c7bbd13…2414). No SQL. After publish/rollback: sign in as the test coach and client, log a set, coach sees it once.
Publish authorized by the owner (2026-12-18 08:48 UTC, "publish it live"); ChatGPT review not requested.
