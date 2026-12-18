# Library 1.2.8 — owner phone checklist (iPhone and Android)

Do this on **real phones** with the **test coach and test client accounts only** (never a real client). Tick each line on each phone, or write what you saw. Results from this sheet are the only *real-device* evidence; everything else so far is browser-emulated (Chromium on Linux).

Before you start: there is no separate preview site (GitHub Pages serves only `main`). Run this right after publishing, with the test accounts only, and roll back (ROLLBACK_AND_SMOKE.md) if steps 1-3, 12-14 fail. Coach phone = trainer app (`index.html`); client phone = client app (`client/`).

| # | Check | iPhone | Android |
|---|---|---|---|
| 1 | Sign in as the test coach; sign in as the test client on the second phone. Both load without an error toast. | | |
| 2 | Client: start the prescribed workout, log 2 sets with typed reps/weight. The keyboard does not hide the set field you are typing in. | | |
| 3 | Rest timer starts after Log Set and sits inside the logging sheet; the next set, Skip and Log Set stay visible and tappable. | | |
| 4 | RIR question shows after a set; RIR off/on is in More and in Settings (not in the question). | | |
| 5 | Screen stays on during the live workout (leave the phone ~2 min without touching). Leaving the Workout tab lets it sleep again. | | |
| 6 | Finish with one exercise still empty: you are asked first (Keep logging / Remove empty / Finish anyway). | | |
| 7 | Phone Back (Android back gesture/button; iPhone edge swipe) closes the top sheet first, then goes back one screen, and never leaves the app. | | |
| 8 | Settings > Workout: swipes are OFF by default. Turn them ON: swiping on the page changes tab, swiping on the exercise header changes exercise, swiping on a set field or the rest timer does nothing. Turn OFF again. | | |
| 9 | Pinch zoom works; text is readable at the smallest size. | | |
| 10 | VoiceOver (iPhone) / TalkBack (Android): bottom tabs announce their names and which is selected; dialogs announce as dialogs; Log Set is reachable. | | |
| 11 | How-to video (if approved clips are included): open an exercise's detail screen, tap "Play demonstration"; it plays muted inline; swiping on the video does not change screens; phone Back stops it. Exercises without an approved clip still show their usual picture. | | |
| 12 | Close the app fully and reopen: the logged sets are still there. | | |
| 13 | Turn on airplane mode, log a set, turn it off: the coach sees the finished workout after the client syncs (pull to refresh / reopen), exactly once. | | |
| 14 | Coach: the workout shows the right exercises, sets, reps, weights and RIR; no duplicate. | | |

If anything fails: note the step, phone, and a screenshot. Do not publish until it is resolved or accepted.
