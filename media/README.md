# media/ — exercise animation and media (Library 1.2.8, Phase 23)

- `manifest.json` maps permanent exercise ids to assets. Empty until ChatGPT delivers assets. The app reads it at start
  (client app: `../media/manifest.json`); missing or empty = the 1.2.7 pictures.
- `exercise-ids.json` permanent ids (`fedb:<slug>`, `tl:<slug>`) for every definition and known logged name. Ids are never
  renamed or reused. Regenerate with `python tools/media_ids.py .`; check with `--check`.
- Asset files go in subfolders here, referenced by relative paths in the manifest. Validate with
  `testkit/tests/media_manifest_test.py`. Specs: `docs/PHASE_23_REQUIREMENTS.md`.
