# boop lab, overnight (for 2.14 or 3.0): top-play stats from Alpha Max games

One job, CPU and GPU. Write results to `logs/research-214.md` (same style as research-29.md) and the data to `research/top-play.json`. Don't change the app; the numbers go in by hand after review.

The app to use as a module: `boop-214.html` (the 2.14 candidate), built with `boop-tests/mkmod.js` so research uses exactly what ships (`patternsOf`, `threatsOf`, `cellOf`, `finInfo`, `defInfo`, `win3Of`, `W3_KIND`, `allForcedG`, `sideForces`).

## Why

Tactics shows each card's numbers from three sources: engine games, games at your level, and your own games. "Engine games" today is the 2.7 research set: 19,751 decided games of Gray (nn7) against itself (lab r7). It is classic Gray, not Alpha. The new 2.14 cards (finishing moves, defenses, wins in 3) use Gray's level-5 games, the ladder step whose pattern mix is closest to r7. We want a "top play" source: Alpha Max against itself.

## Games

- Alpha Max (`LADDER` last step: 60,000 simulations, tree kept between moves) against itself. Temperature or a random legal move for the first 2 plies only, so games differ; record the opening plies and drop exact duplicates.
- As many as the night allows. 2,000 decided games is the minimum worth reporting; rare items (Backed gap, about 1% of finishes) need it. If Alpha Max is too slow for that, run Alpha boop (20,000 simulations) as well and report the two separately.
- Save every game as it finishes: `[{w, plies:[board csv, pool csv, turn], moves:[mkey]}]`, so a crash loses nothing.

## Labels (the same method as the app)

For each decided game, the deciding win in 2 and every other position, exactly as `LEVEL_STATS` was built (see the comment above `LEVEL_STATS` in the app):
- `cell`, `row`, `col`, `blk`, `single`, `fam`, `found`, `foundAll`: the pattern shares, labeled with `patternsOf` and the removal test.
- `ext.share` and `ext.found`, as `scratchpad/edge/agg.js` computes them for 2.14: finish types of game-ending moves (`fin-end`, `fin-push`, `fin-gap`, `fin-bed`); defenses of two-threat positions (`both-push`, `both-cross`, `both-plug`) and of forced wins in 2 (`both-counter`), from `defInfo`; the first move and bridge of the winner's win in 3, from `win3Of` (`w3-one`, `w3-several`, `w3-quiet`, and the four `w3-` bridges).

## Report

- Games, decided games, average length, first-player win rate.
- Every share with a 95% interval (game-level bootstrap), next to the r7 engine numbers and Gray's level-10 numbers. Flag every card whose share moves by more than 5 points or more than half its own size.
- A short read: what top play changes. Fewer wins in 2 and more wins in 3? Which defenses still matter?
- `research/top-play.json` in the shape of `ENGINE_STATS` (with `ext`), plus `games`, so it can be pasted in as a new source.
