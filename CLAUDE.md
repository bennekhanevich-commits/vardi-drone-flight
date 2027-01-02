# Standing instructions from the owner

- Push all code and finished work for this project to GitHub, every session, without being asked.
- Act as the repository manager: create a branch, commit, push, open a pull request, review the diff, fix what the review finds, then merge. No need to ask first for this repository.
- Fix problems you know about instead of listing them.
- The app must feel excellent on both a phone and a computer. Check both before merging.

# Rules for this repository

- The repository is public. Everything committed can be seen by anyone, so look at new images before committing them.
- Never commit photos that contain people, raw scan downloads (`mp/`), or originals from before people were removed (`det/`, `orig/`, `web/pn/`).
- Never commit secrets. No file over 100 MB: `dist/` is built, not committed.
- Merge only after these pass: `tests/layout.js`, `tests/gestures.js`, `tests/route.js 0 2`, `tests/route.js 1 2`, `tests/floors.js`, `tests/offline.js`. If the single file changed, also `tests/single.js` and `tests/single.js mob`. Run them in parallel, at most three at a time.
- When a photo or scan file in `web/` changes, raise `V` in `web/install.js`, or installed phones keep the old one.
- Coordinates are z-up metres. `web/index.html` loads three.js r128 from cdnjs; tests use `tests/three.min.js`.
- Both floors share one world frame. `L2` and `L3` in `web/sim.js` hold each floor's collision grid and map. Photo points 0–34 are floor 2, 35–56 floor 3. Only חדר 6 was scanned from inside on floor 3; robotics and the lab are seen through their doors, and חדר 5 was shut.
- The app's web page is https://bennekhanevich-commits.github.io/vardi-drone-flight/. After merging a change in `web/`, run `tools/publish_site.sh` from `main` to update it.
