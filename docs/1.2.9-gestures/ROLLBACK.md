# Library 1.2.9 gestures — rollback

1.2.9 changes only `index.html` and `client/app.html` (gesture code; no data, storage, sync or database change). `client/index.html` is unchanged.

Fastest: in the app, Settings > Workout > swipe gestures **Off** (the default). That disables every 1.2.9 gesture.

Full rollback: put back the 1.2.8 files from commit `95f4bd4` (main before 1.2.9):

| File | 1.2.8 SHA-256 |
| --- | --- |
| index.html | 727cded17ab7babf1a67320dd3412d4e2b8f6ef37ed7d29dce9a04e7bc51b818 |
| client/app.html | 2c7bbd138657a0964836c5647745c6568b8fde23630038b0d9760d3f2aa72414 |
| client/index.html | f8ad3dcac4ce28b0abd3c49537e98cf4f86e9e56fdbf31d01917e537be5b2474 (unchanged) |

Git: `git revert -m 1 <1.2.9 merge commit>` on main, or download the two files from commit 95f4bd4 and upload them to GitHub Pages.
No database step is needed.

1.2.9 candidate (commit after bcd2a77): index.html 7e4733f9b026ba043e784520b0c41c9be66b690ba44931b9879698ea451d81cb, client/app.html 37c05be0a4f7d6bf910da6f401244f67914896b2b714f8212b9377258c8fd886
