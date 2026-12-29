# 1.6.0 3D demonstrations: permission and licences

**Owner's statement (2026-12-29):** the product owner reports permission from the owner of TalktoFit for full usage. Recorded as reported; no document was seen.

| Part | Source | Licence | Checked |
|---|---|---|---|
| Player, motions, body model, skin | [talktofit-3d-exercises](https://github.com/cihataykas/talktofit-3d-exercises), commit 61230a8 (v2) | MIT, © 2026 Mustafa Cihat Aykaş; README allows commercial use | licence file read in that commit |
| Corrected deadlift motion (barbell-deadlift-tl1) | Trainer Log, made with the TalktoFit motion tools and body | derived from the MIT files above; the change is named in LICENSES.txt | yes |
| Gym machines and benches | [gym3d](https://github.com/devteamdrew/gym3d) | MIT, © devteamdrew | licence file read in the TalktoFit repository |
| three.js 0.188.0 | npm | MIT | licence file in the package |

The full texts ship in media/demo3d/v1-61230a8/LICENSES.txt and are linked in the player ("Licences"). MIT requires that they stay with the files. The TalktoFit name and logo are not covered, and no logo is used.

## Evidence still needed from the owner
1. **The permission itself**, kept privately (not in this public repository): who gave it, date, wording, and that it covers a commercial coaching app. MIT already allows this use; the written permission is the backup if the licence is ever questioned.
2. **The body model.** Upstream says it was made with Tripo on a paid plan. Ask for confirmation that the plan's terms allow passing the model on under MIT.
3. **Version 1.** Upstream took its first version down and rebuilt the motions; its PROVENANCE.md says the skins and players carry over from version 1. Ask why it was taken down, and whether anyone has claimed rights to the parts that carried over.

Items 2 and 3 should be answered before a public release. This is a record of what was found, not legal advice.
