# 1.5.0 first steps: new users, first-set question, guided tour

Requested by the owner 2026-12-29 as an addition to PR 47. Code: one block in index.html, `/* ===== 1.5.0 first steps` to `/* ===== end of the first steps ===== */`. The client app is generated from it. No SQL, no new network calls, no new tab.

Screens: [coach tour](tour-coach.jpg), [client tour](tour-client.jpg), [first-set question and Settings](first-set.jpg). Test evidence: [gate.txt](../1.5.0-search/gate.txt).

## Who is a new user

| Situation | Decided | Result |
|---|---|---|
| Signed in, cloud answered, holds nothing, nothing recorded and no setting changed on the device | after that answer | new |
| Signed in, cloud holds any record | after that answer | established |
| Signed in, no connection or slow cloud | later, when the cloud answers | nothing is changed or shown until then |
| Coach app without an account, device empty, no other account ever used on it | at the start | new, but only provisionally |
| Provisional device signs in to an account with data | when its data arrives | every assumption is dropped, the account's settings apply |
| Anything recorded, or any setting changed | - | established |

New: `pref.rtNo` and `pref.rpeOff` are set to 1 (rest timer and effort question off). Established: no setting is written. Recorded ratings and rest times are never touched.

## State

In the app's settings (`pref`), which already sync with the account: `obK` new account, `obL` provisional, `obTC`/`obTP` tour of the coach / client app, `obSC`/`obSP` first-set question in the coach / client app. Tour and question are independent of each other and of clients and workouts. When two devices differ, the furthest state counts (`obJoin`). `obSC`/`obSP` only say that the question was shown, never what was answered. Merging a backup does not bring in this state or the starting defaults of another account.

## Timer and effort choices on several devices

`rtAt` and `rpeAt` hold when a person last switched the timer or the effort question (`rtSet`, `rpeSet`: Settings, More, or a switch turned on in the first-set question). Starting defaults have none, and neither has a question that was closed or a switch that was left alone. Per setting, `obJoin` applies:

1. Chosen on both devices: the later choice wins, on or off.
2. Chosen on one: that choice wins over a default or an older value nobody chose since this version.
3. Chosen on neither: the normal merge stands, so established accounts are not touched.

It does not matter which device syncs first. Restoring a backup that changes one of the two counts as a choice made then. "Later" goes by the clocks of the devices.

## First-set question

Shown once, straight after at least one set went from open to done (on the page, in the full logger, or "log all") **and** the save on the device succeeded. "Log all" on sets that are already done does not count. Not for imports, planned workouts or opening a workout. It counts as shown the moment it opens, so a reload does not repeat it. Both switches start off. Continue uses `rtSet` and `rpeSet`; they take effect with the next set. Closing it without Continue changes nothing. Someone who already switched one of the two on in Settings is not asked.

## Tour

Coach 16 steps, client 14. The client app has no client management and no program import, so it does not mention them. Navigation, dashboard, clients, programs and settings are the real screens. Search, multi-select, logging, supersets, progress, records and the heat map are drawn by the app's own screen code from an example that exists only in memory while it is drawn (`obDraw`); saving is blocked during that moment, and the picture is labeled "Example. Nothing here is saved."

Offered once to new accounts on the home screen, never while a workout of today is unfinished or another window is open. Skip, Escape and the phone's Back button close it. Settings, Help has Resume, Start over and Start again. A workout that starts meanwhile closes it.

## Changed on the way

- Switching the timer or the effort question on is now stored as 0 instead of removing the setting. Removing it did not reach a second device, which kept its "off" and sent it back.
- Signing in to a different account on a device without any data no longer keeps the settings of the previous account.

## Limits

- An established coach who opens the coach app on a new device before signing in sees the tour offer, because the app cannot know the account yet. It has the link "I already have an account".
- Two devices that are both offline can each ask once.
- If the device cannot store anything at all, the state is lost with the reload and the tour can be offered again.
- Not tested: a real iPhone, VoiceOver, live accounts.

## Tests

`onboarding150_test.py`, 90 checks; the two apps run side by side. The older suites describe established users, so `netguard.py` now starts their empty browsers as one (`obK` 0).
