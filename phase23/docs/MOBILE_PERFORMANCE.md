# Mobile performance — measured assets, not physical devices

Source: phase23/verify.py; Linux CPU, ffmpeg software decode of complete local clips, no network. 26 videos, 2,424 frames; silent H.264 constrained baseline with yuv420p, 480×400 @ 24 fps, moov atom before mdat; 3–4 seconds. JPEG posters separate. All 26 passed 150,000-byte video and 25,000-byte poster budgets.

| Measure | Result |
|---|---:|
| All videos | 747,864 B |
| All posters | 192,338 B |
| QC-pass candidate videos | 584,186 B |
| QC-pass posters | 151,310 B |
| Median video | 32,441 B |
| Max video | 39,146 B |
| Median local whole-clip software decode | 135.9 ms |
| Worst local whole-clip software decode | 458.1 ms |
| Max decoded first/last pixel mean absolute difference | 0.3167 / 255 |

A maximum-size 39,146 B file would take ~0.31 s of payload transmission at 1 Mbit/s, excluding latency, connection setup, HTTP overhead and decoding. The stated local decoding time is not time to first frame or mobile battery/GPU performance. The 480×400 RGBA frame is ~0.73 MiB; decoder buffers are implementation-dependent. Keep only one active player rather than predecoding all frames. No audio track. No network access to production, real-device Safari/Android FPS, dropped-frame, cache, thermal or memory benchmarks. Playwright local Chromium test attempted but /usr/bin/chromium wrapper points to missing /usr/lib/chromium/chromium and default Playwright browser is not installed; not passed. See browser_check.py for rerun on Claude environment with Chromium.

## Batch 2 measured update
Current 51 latest videos: 1,575,290 bytes; posters: 417,357 bytes. 45 candidate videos: 1,319,981 bytes; candidate posters: 365,399 bytes (combined 1,685,380 bytes). Median current video 31,159 bytes; largest 76,814 bytes (review-only power snatch). New batch median whole-file local software decode 135.8 ms; max 381.1 ms. Max current seam pixel MAD 0.8341/255. All 31 new videos passed format, size and decoding; 2,976 new frames decoded. At 1 Mbit/s the largest file is ~0.615 s payload only, excluding latency/overhead. Current candidates largest file is specified in manifest. Still no actual iPhone/Android or browser benchmark; do not infer battery, startup or FPS from ffmpeg evidence.

## Batch 3 measured update (current)
81 latest videos: 2,607,809 B; posters: 667,899 B. 64 candidate videos: 1,879,378 B; candidate posters: 532,475 B (combined 2,411,853 B). Median latest video 30,362 B; largest 76,814 B. New batch median local whole-file decode 183.7 ms; max 395.4 ms. All 32 clips decoded (3,144 new frames); max latest seam MAD 0.9975/255. All sizes under per-file caps; no verified device playback, first-frame, FPS, memory, energy or network benchmark. Fetch only requested assets; do not pre-cache the full library.

## Batch 4 measured update (current)
97 latest videos: 3,080,575 B; posters: 796,632 B. 84 candidate videos: 2,484,461 B; candidate posters: 694,095 B (combined 3,178,556 B). Median latest video 29,930 B; largest 79,081 B. New batch median whole-file local decode 166.2 ms; max 525.2 ms. All 24 clips decoded (2,400 frames), max latest seam pixel MAD 0.8543/255. All files under per-asset caps; durations now 3–6 seconds (stepping/landing sequence needs more time). No verified mobile browser/device, memory, energy or startup benchmark. Load only on user request.

## Batch 5 measured update (current)
97 latest videos: 3,181,237 B; posters: 796,482 B. 95 candidate videos: 3,013,353 B; candidate posters: 780,803 B (combined 3,794,156 B). Median latest video 30,362 B; largest 87,349 B. New batch median local decode 187.0 ms; max 522.5 ms. All 13 clips decoded (1,488 frames), max latest seam MAD 0.786/255. All per-asset caps passed; synchronized overhead camera already rasterized into halo videos, no second player. No verified actual mobile browser/device benchmark.

## Batch 6 measured update (current)
121 latest videos: 3,989,130 B; posters: 1,009,892 B. 117 candidate videos: 3,712,589 B; candidate posters: 977,660 B (combined 4,690,249 B). Median latest video 30,554 B; largest 87,349 B. New batch median local decode 170.1 ms; max 447.2 ms. All 24 clips decoded (2,400 frames); max latest seam MAD 0.786/255. All files under per-asset caps. No verified physical-device or mobile-browser benchmark.

## Batch 7 measured update (current)
149 latest videos: 4,925,611 B; posters: 1,253,114 B. 143 candidate videos: 4,594,022 B; candidate posters: 1,201,818 B (combined 5,795,840 B). Median latest video 29,937 B; largest 87,349 B. New batch median local decode 168.35 ms; max 398.8 ms. All 28 clips decoded (2,784 frames); max latest seam MAD 0.786/255. All under per-file caps. Plank video intentionally does not loop. No verified device/browser benchmark or network/first-frame measurements.

## Batch 8 measured update (current)
172 latest videos: 5,673,174 B; posters: 1,430,223 B. 167 candidate videos: 5,366,922 B; candidate posters: 1,391,501 B (combined 6,758,423 B). Median latest video 29,695.0 B; largest 87,349 B. New batch median local decode 189.1 ms, max 416.9 ms. All 25 clips decoded (2,520 frames); max latest looping seam MAD 0.786/255. All per-file caps passed. Nonloop clips intentionally differ at start/end. No real-device/browser benchmark. Network, memory, startup and battery remain unmeasured.

## Batch 9 measured update (current)
195 latest videos: 6,577,777 B; posters: 1,629,930 B. 193 candidate videos: 6,482,876 B; candidate posters: 1,616,881 B (combined 8,099,757 B). Median latest video 30,362 B; largest 92,076 B. New batch median local decode 174.45 ms, max 425.7 ms. All 28 clips decoded (3,144 frames); max latest looping seam MAD 0.9427/255. All clips under per-file caps. Dual/inset illustrations rasterized into one video; no additional player. No verified real-device/browser test or energy/startup metrics.
