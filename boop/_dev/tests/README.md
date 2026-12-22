# boop.tool checks

Run from anywhere; with no path they test `boop/index.html` in this repo. Needs Node 18+, Python 3 and Playwright with Chromium (`pip install playwright && playwright install chromium`).

1. `node fast_checks.js [file.html]`: every lesson has its answer; every pattern, rare and win-in-3 bridge example is a verified forced win classified as itself (~90 s, no browser).
2. `python3 ui_checks.py [file.html] [--bundle boop-webapp.zip]`: the key UI flows in one browser run: tabs, Tactics, puzzle menu, hints (win in 2, defend, win in 3), My puzzles, placement, review naming, pattern stats, data resets, and, with `--bundle`, the zipped release offline with its service worker (~4 min).

Both must pass before a release. The bundle run is the one that counts: zip the `boop/` files (without `_dev`) and pass it with `--bundle`.

Lab and research helpers (not release checks):

- `node mkmod.js [file.html]` builds `appmod.js`, the app's engine and classifiers as a Node module, so research uses exactly what ships.
- `level_ext.js`: Tactics level stats for finishes, defenses and wins in 3 from saved games (`BOOP=file.html LIM=400 node level_ext.js out.json games.json...`).
- `teach_checks.js`: Rules-tab teaching game checks.
- `win3.js`: the win-in-3 threat, bridge and pattern classifier used by the 2.7 research.
- `verify27.js`, `import27.py`: verify mined puzzles against the app's own code, then merge lab results into the app (2.7 era; kept as the template for importing lab data).
