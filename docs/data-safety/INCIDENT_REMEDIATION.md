# Personal profile and sync safety (PR 34)

Status: complete on the branch, waiting for ChatGPT's review and the owner's approval. Not merged, not published. No SQL, no database change.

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
- `ownId` in the synced settings, only after "Show this one".
- `dl` in the parked data of a second account on the device.

Workouts, calculations, backup format and cloud records are unchanged.

## Behaviour to know

- Deletions made offline with the old version and not yet synced when the new version starts come back once.
- If a template or weigh-in was deleted on one device while the same list was edited on another, it can come back. Kept on purpose: extra data instead of lost data.
- Two existing profiles stay two until the person decides. The apps offer no joining of two existing profiles.
- Two open tabs: the older tab still asks for a reload; the other tab's version is kept as a recovery copy before it is written over.

## Integration with PR 33 (Axis)

Trial merge done locally, not pushed. Conflicts: `index.html` in the Settings data row and `hubV0`, `run_all.py`, `expected_counts.json`; `client/app.html` is rebuilt. Take the Axis side and then:
1. Settings data row: keep the `window.SNAPERR` text of this PR.
2. Replace the three `db.clients.find(x=>x.own)` (`hubV0`, `axResumeBar`, `axTools`) with `ownPick()`. The last two do not conflict, so Git gives no warning.
3. Keep both sides' suites and recount the total, then run `build_client_app.py`.

## Integration with PR 35 (merge backup error)

Not tried out, only compared. Both change the lines around `snap` and `snapAuto`, and both keep working side by side by design: take `snap`, `snapPut`, `snapDrop` and `bkSafe` from PR 35 and `snapAuto` from this PR. The one merged second resolves this and runs `data_safety_test` and `backup_quota_test` on the result.

## Tests

`testkit/tests/data_safety_test.py`: 70 checks, both real apps in Chromium, a mocked cloud with revision checks and account separation. Results: `raw/`.
