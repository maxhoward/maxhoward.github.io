# boop lab, overnight (for 2.15): calibrate the more human Gray, and top-play data from Alpha Max

Two jobs, plus a third that reuses job 1's games. They can share the machine: job 1 is CPU-bound (classic Gray, many short games), job 2 wants the strongest engine (Alpha Max) for as long as the night allows. If they compete, give job 1 the CPU cores first: 2.15 can't ship without it, while job 2 only adds a new source. Write results to `logs/research-215.md` (same style as research-29.md) and the data to `research/`. Don't change the app; proposals and tables go in the report, and the numbers go in by hand after review.

The app to use as a module: `boop-215.html` (the 2.15 candidate: the `boop.html` from this session, saved under that name), built with `boop-tests/mkmod.js` so research uses exactly what ships. New in it: `HUMAN`, `phaseOf`, `cfgFor(x, s)`, `chooseHuman`, `plausibleMove`, `lonelyMove`. The build ships with `HUMAN.on=false`, which is 2.14's Gray and the baseline for every comparison; set `HUMAN.on=true` (and your candidate `dx` and `lv` values) for the new Gray. Pass the position to `cfgFor(x, s)` on every move, or the phase shift doesn't apply. Also copy `boop-tests/level_ext.js` (Tactics level stats for finishes, defenses and wins in 3).

Background is in `plan-human-gray.md`.

## Job 1: calibrate the human Gray

What changed in 2.15 (all in `HUMAN`, defaults are first guesses):
- **Phase shift** `dx = [kittens only, middle, 10+ cats owned]` in ladder steps, applied below step 8 (fading out from 7 to 8). Goal: Gray a bit stronger early and a bit weaker late, at the same overall rating. Players report crushing Gray in the kitten phase and losing to its late comebacks, while Gray finds wins they'd never find.
- **Human choice** for steps −2 to 7 (`HUMAN.lv`): Gray only considers moves a person would (touching a piece, or within two squares of the last move); `temp` picks mistakes by score (softmax in eval points) instead of uniformly from the top K; `miss1` = chance to overlook a win in 1 (Iron and Bronze only); `flaw` = chance, at steps 5–7, to play the move that looks best one ply deep, a good-looking move with a punishable flaw.

Do this:
1. **Baseline phase profile.** For 2.14's Gray (`HUMAN.on=false`) at every rated step x ∈ {−2, −1, 0, 0.5, 1, …, 7, 7.5, 8}: self-play against the same step and the step above (400 games per pairing, like `LEVEL_STATS`). Score every move with the review's `evalPly` and `moveLoss`, and split by `gamePhase` (kittens only / under 10 cats / 10+). Report average loss per phase per step. This shows how lopsided each step is now.
2. **Fit.** Per tier (Iron, Bronze, Silver, Gold, Platinum, Diamond and Master below step 8), search `dx` (a shared shape is fine if it works: try [+0.3..+1.0, −0.2..+0.2, −1.0..−0.3]), `temp`, `miss1` and `flaw` so that:
   - the new Gray at step x scores **50% ± 2** against 2.14's Gray at the same x (at least 2,000 games per tier, sides alternated, the first 2 plies randomized);
   - its phase profile tilts: kitten-phase loss about one tier better than 2.14's, late-game loss about one tier worse, middle about the same. Measure tiers with the same loss-to-rating scale the Strength by phase card uses (120 rating points per point of average loss);
   - no lone edge moves (`lonelyMove`), and mistake types look human: compare the share of missed defenses, gifts and missed wins with the 2.13 rank research (`CLIMB_BASE`). Iron and Bronze should miss threats and push the opponent's kittens into lines, not wander to the edge.
3. **Re-anchor if needed.** If any step's rating moves by more than 25 points against 2.14 after the fit, report new `STEP_ELO` and `WEAK_ELO` from matches against the Beginner anchor (calibrate.js method).
4. **Gray's own phase strength.** For the fitted Gray, report each step's average loss per phase as a table `GRAY_PHASE` (step → [kitten, middle, late]). The Strength by phase card currently assumes Gray plays every phase at its overall rating; with this table it can compare you with Gray's real strength in each phase.

Output: `research/human-gray.json` with the fitted `HUMAN` table, `GRAY_PHASE`, any new `STEP_ELO`/`WEAK_ELO`, and the match results with intervals.

## Job 2: top play from Alpha Max

Follow `claude-code-214-alphamax.md` (Alpha Max against itself, at least 2,000 decided games if the night allows, labeled with the 2.14 checks), using `boop-215.html` as the module. Output `research/top-play.json` in the shape of `ENGINE_STATS` with `ext` and `games`.

## Job 3: level stats from the new Gray

Tactics' "By level" numbers come from Gray's games at each step, so they should come from the Gray that ships. From job 1's final matches (the fitted Gray against itself and the step above), rebuild per step:
- `LEVEL_STATS` (cell, row, col, blk, fam, found, single, foundAll), with the same method as the 2.8 levels27 job;
- `ext` for every step with `boop-tests/level_ext.js` (run it with `BOOP=boop-215.html`, or it reads the old `boop.html`; LIM 400 or all games), saving the games as `{L, w, P}` so it can read them;
- `CLIMB_BASE` (missed wins, gifts and slips per 10 games by tier), as in the 2.13 rank research.

Output `research/level-stats-215.json`.

## Report

Lead with the decisions: the fitted `HUMAN` table, whether ratings moved, and the phase profiles before and after (a small chart per tier). Then the Alpha Max numbers next to the current engine numbers, flagging cards that change by more than 5 points or half their size.
