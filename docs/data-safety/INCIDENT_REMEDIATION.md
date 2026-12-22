# Personal profile and sync safety (PR 34)

Status: part of the 1.4.0 release candidate, waiting for ChatGPT's review and the owner's approval. Not merged, not published. No SQL, no database change.

## Incident

One account had two personal training documents in the cloud. The coach app showed whichever came first; the other one had more workouts. The owner's data was recovered separately. No real identifiers, records or backups are in this repository.

## What was found

"Live" = main c8d3669, "first draft" = PR 34 at 4adb27e. The first four rows were reproduced in a browser with synthetic data (`raw/before_after.txt`).

| Problem | Live | First draft | Now |
|---|---|---|---|
| Anything missing from the local copy was treated as deleted, so an out-of-date local copy (storage full during a load, or a second tab) deleted workouts in the cloud | loses | loses | kept |
| A workout saved less than about a second before the app was closed was replaced by the cloud copy at the next start | loses | kept | kept |
| Client app: two personal profiles were joined at every start and one document deleted; a differing version of the same workout was dropped | loses | kept, but the join was still in `client_overrides.js` and came back with the next client build | kept |
| Phone storage full: the workout was not sent to the cloud either | kept | loses | kept |
| A new profile with the account's fixed id could blank goal, name and weigh-ins of the existing cloud profile at first sign-in | - | possible (found by reading, then tested) | kept |
| A slow load or token answer for account A could still be applied after switching to account B | possible (found by reading, then tested) | possible | ignored |
| A backup restored offline was not marked as pending | possible (found by reading, then tested) | possible | kept |

## How it works now

- **Which personal profile.** The one the person chose, otherwise the one with the newest workout that is not in the future, then most workouts, then id. Same answer on every device. History shows a notice when there are several; the review lists both and has "Show this one". Nothing is joined or deleted there.
- **New profiles** use `own_<account id>`, so two new devices share one. A profile started before the first load joins the existing one only when it was never in the cloud, shares no workout date or id with it and has no differing detail. Otherwise both stay.
- **Deletions** count only when they were made in the open app (`tl_del`, cleared when the cloud has confirmed). A record that is just missing comes back. Edited on one device and deleted on the other: the edit stays.
- **Pending mark** is set before the local write and cleared only when the cloud has everything and this device durably holds the same state and its fingerprints. Without the mark, local data that differs from the fingerprints is still treated as pending.
- **Accounts.** Every load, upload and token refresh belongs to one account; late answers are ignored. If another tab switched accounts, the older tab saves nothing and asks for a reload. Requests stop after 60 seconds so a dead one cannot block later saves.
- **Conflicts.** The other version is stored before anything is replaced. No room: the sync stops with a message and nothing is overwritten. The old limit that silently dropped entries after 40 is gone (900 KB limit, with the message). Weigh-ins, appointments, templates and custom exercises added on both devices are combined.
- **Recovery copies.** Daily copy also after saves and loads; a failed one is reported in Settings.

## Stored data

Additions only; an older app version ignores them:
- `tl_del` / `tlc_del` on the device: ids of deletions not yet confirmed.
- `tl_tab` / `tlc_tab` on the device: id, ancestry (last 60 ids), content fingerprint and account of the stored state, so that tabs can tell who has seen what.
- `ownId` in the synced settings, only after "Show this one".
- `dl` in the parked data of a second account on the device.

Workouts, calculations, backup format and cloud records are unchanged.

## Behaviour to know

- Deletions made offline with the old version and not yet synced when the new version starts come back once.
- If a template or weigh-in was deleted on one device while the same list was edited on another, it can come back. Kept on purpose: extra data instead of lost data.
- Two existing profiles stay two until the person decides. The apps offer no joining of two existing profiles.
- Two open tabs: the older tab still asks for a reload, but nothing is lost if it goes on.

## Final review by ChatGPT, three findings

1. **Repeated saves from two tabs could replace newer workouts.** The recovery copy taken at most every 10 minutes is gone. Before every save, sync, restore and account switch the app combines what the other tab stored: changes made only there are taken over, a workout changed in both keeps both versions, a deletion made there is respected. A workout that is missing there without a deletion and was never confirmed by the cloud is kept. Browsers show one tab's write to another with a small delay; a save that was written over in that moment is taken in again as soon as it arrives (found in the first full run under load, now tested).
2. **Overwrite when recovery storage fails.** If the other version cannot be stored, or the combined data does not fit, the save is refused, the stored data stays as it is and the app says so. The change stays open in that tab and is tried again with the next save. "Replace everything" and restoring a recovery copy need a verified copy of the current data first.
3. **False "Synced".** Shown only when the data is stored here, its fingerprints are stored and the pending mark is cleared. Otherwise "Not saved" or "Not synced", Settings says "waiting to sync", and it is tried again every 20 seconds.

Review of PR 36, one finding: when `tl_tab` could not be written but the workout data could, the old record still seemed to fit newer data of the same length, and another tab ignored that data. Reproduced and fixed. The record now carries a 53-bit fingerprint of the whole content and is read back after writing. If it cannot be stored the old one is removed, and the other tab then treats the data as a version of unknown origin: everything is combined, a workout that differs is kept in both versions. If the old record cannot be removed either, the save is refused and the app says so.

Found while checking this: a switch to another account whose data could not be stored left the old data on the device under the new account. The switch now stores the data first and is called off if that fails.

Limits: if two tabs save within that delay and the one written over is closed before the other can react, the browser's delivery of the change decides; this was tested with the tab closed at once and nothing was lost. Settings (not workouts) changed in two open tabs still follow the last tab that saved. If the phone has no room and the tab is closed, a change that could be neither stored nor uploaded is lost; the app asks for a backup export before that.

## Tests

`testkit/tests/data_safety_test.py`: 142 checks, both real apps in Chromium, a mocked cloud with revision checks and account separation. Results: `raw/`.
