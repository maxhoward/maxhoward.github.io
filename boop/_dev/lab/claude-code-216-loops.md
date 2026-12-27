# boop lab (for 2.17): Gray stops looping, and a smooth 1-ply to 2-ply boundary

Run this after the 2.15 overnight batch finishes; it uses its own build. Write results to `logs/research-216-loops.md` and data to `research/loops-216.json`. Don't change the app; numbers and proposals go in the report.

The app to use as a module: `boop-216.html`, built with `boop-tests/mkmod.js`. New in it:
- **Threefold draw:** `Play.drawReason(s)` ends a game as a draw when the same position (same side to move, same hands) comes up a third time, as well as at 240 moves. Use the same rule in your game loops.
- **Loop penalty:** `LOOPS = {on, pen}`. When on, `cfgFor` adds `loopPen` to Gray's settings, and every classic level (the JavaScript chooser, the styled chooser, and the WebAssembly shallow search through a fallback) scores a position already seen this game `pen` points worse when Gray is level or ahead (raw > -50). Gray needs the game's history in `self.HISTORY` (the earlier positions, as the app sends them).
- **Depth blend:** `BLEND = {on, cap, alpha}`, off by default. When on, `cfgFor` gives the styled chooser `alpha2` = `blendAlpha(x)` (linear between the steps in `BLEND.alpha`, using x after the phase shift) and searches 2 plies whenever alpha2 > 0. Each candidate's score is `(1−alpha2)·(1-ply score) + alpha2·(2-ply score)`; before blending, a win at either depth scores `cap` above that depth's best ordinary move (a loss, `cap` below its worst), so a found win can't swamp the average. Quick check on Tactics puzzles (temp 5, no flaw, cap 150): kitten wins in 2 found 0% at alpha 0, 17% at 0.25, 88% at 0.5, 100% at 0.75; every family rises steadily.
- **Not covered:** the deep levels (Hard to Expert, `choose_deep` in `boop.c`) count a repeated position as a draw inside their search. When both sides are level they still repeat.

## Why

In 2.15's engine games, games that reached the 200-move cap: levels 0–6, 3 of about 4,600; level 7, 8 of 367 (2%); levels 8–10, 11 of 82 (13%).

## Do this

1. **Baseline:** loop rate by level for 2.15's Gray (`LOOPS.on=false`, `STYLE.on=false`), self-play at every step −2 to 10, 400 games per step (fewer for 8–10 if slow). Report the share of games drawn by threefold and by the 240-move limit, and the average game length.
2. **Classic levels (−2 to 7):** turn `LOOPS.on` on and try `pen` in {20, 40, 80}. Pick the smallest that brings threefold draws under 0.5% of games. Check strength: the new Gray scores 50% ± 2 against the old at the same step (2,000 games per tier, as in the 2.15 job).
3. **Deep levels (8 to 10):** add a contempt term to `choose_deep` in `boop.c`: a repeated position scores −C for the side to move at the root when its root score is ≥ 0 (a draw is slightly bad when level or ahead), +C when behind. Try C in {10, 25, 50}. Same loop-rate and strength checks (600 games per comparison, SPRT if you like). Rebuild the wasm as before (`boop_29b.wasm` and the no-SIMD build) and report the new files.
4. **With Gray's 2.16 style:** rerun step 2 with `STYLE.on=true` (`boop-216.html` ships the fitted table: `dxTier`, `tmTier`, `lv`; this table was called `HUMAN` in 2.15 and is now `STYLE`, with `chooseStyled`), since phase shifts change how often Gray is ahead late.
5. **Smooth the 1-ply/2-ply boundary (replaces the planned Platinum kitten-phase fix).** Today steps 0–4 search 1 ply and steps 5–7 search 2, and step 5 was fitted noisier than step 4 (temp 8 + flaw 0.1 vs temp 5) to sit at its rating, so Gray's phase shift across that boundary changes the kind of play, not just its strength (Platinum's kitten phase barely tilted: 4.2 → 3.8 loss). With `BLEND.on=true`:
   a. **Monotonic check:** at step 4's settings, sweep alpha in {0, 0.25, 0.5, 0.75, 1} (cap 150, and 75 and 300) against 2.14's Gray at step 4 and step 5 (600 games each). Strength must rise with alpha; report any dip (1- and 2-ply scores lean opposite ways, so a 50/50 mix might judge quiet positions better than 2-ply alone). Pick the cap.
   b. **Re-fit steps 3–6** with `BLEND.alpha` as a new knob and temperatures that only fall as steps rise (no step noisier than the one below it), flaw at steps 5–7 kept or re-fitted. Same targets as the 2.15 job: each tier 50% ± 2 against 2.14's Gray (2,000 games per tier), phase profile tilted early-up and late-down by about a tier, and every family's win-in-2 found rate rising with the step (report the table by family and step, like `LEVEL_STATS.found`).
   c. Report Platinum's and Gold's phase profiles before and after. Run this with `LOOPS` at the pen from step 2.
6. **Idle edge moves (Gold and below especially).** `STYLE.idleEdge` (off in the build) makes the styled chooser skip *idle edge moves*: an edge placement that knocks nothing off, makes no win or graduation threat and blocks none (`idleEdgeMove`), unless it scores best at Gray's own depth (or within `STYLE.idleKeep` points of best). In 2.16, Gold plays one on 3–6% of its moves, Diamond 0–4%, Master about 0. A 2-ply check over 405 Gold positions found an idle edge move best 3 times; one was a block, which no longer counts as idle.
   a. With the human style and `LOOPS` as fitted above, report the idle-edge rate by tier and phase with `idleEdge` on and off.
   b. Check strength with it on, at Iron through Diamond: each tier 50% ± 2 against the current Gray (2,000 games). If a tier moves out of range, raise its `tmTier` (more randomness among the moves that remain) and recheck; report any change.
   c. Try `idleKeep` 0 and 10; pick the smaller one that stays in range.
7. **Alpha levels:** in the 2.15 run, about 44% of Alpha Max self-play games were two-position shuffles from about ply 38 (its search has no repetition awareness). Measure the threefold rate for Alpha boop and Alpha Max (200 games each, plies 3–6 sampled at temperature 0.5 as in `alpha215.js`), then try the same contempt at the root of the Alpha search: a child whose position has already occurred this game gets its value moved by −C (side to move level or ahead) or +C (behind), C in {0.02, 0.05, 0.1} on the value scale. Report the loop rate and strength (Alpha with contempt vs without, 200 games, SPRT if you like). Also try to steer it: from 20 drawn-loop positions, can a weaker side (Gray step 7) hold the loop for a draw?

## Also: re-split the win-in-3 bridges

2.18 adds a fifth bridge, Disarmed pivot (`w3-pivot` in `win3Of`). Rerun the Tactics win-in-3 stats with the 2.18 build: `level_ext.js` for every step (as in the 2.15 job) and the engine-games `ext` (Gray level 5, as for 2.14), and report the new `w3-*` shares next to the old ones. In the 450 mined wins in 3 it takes about 8%, mostly from Threat elsewhere and Boop the blocker.

## Report

Lead with the decisions: `LOOPS.pen`, the deep contempt C, the Alpha contempt, the depth blend (cap, the `BLEND.alpha` table, re-fitted `STYLE` values for steps 3–6) with its monotonic check, `STYLE.idleEdge` and `idleKeep` (and any `tmTier` change), the loop rate before and after per level, and the strength checks with intervals. Then any position types where loops still happen (a short description and one example board each).
