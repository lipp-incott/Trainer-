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
