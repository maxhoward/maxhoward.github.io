# Plan: a more human Gray (the release after 2.14)

Goal: Gray at each rating plays like a person at that rating, with mistakes that look human, while its overall rating stays where it is.

## 1. Plausible moves (started in 2.14)
- 2.14 quick patch: weak levels skip lone edge moves; random picks come from the top 6/5 (Iron 10/8). Ratings not recalibrated.
- Next: candidates a person would consider (touching pieces, answering the last move, center first). Mistakes weighted toward close scores, not uniform picks from the top K.

## 2. Realistic mistakes (blind spots, not dice)
- Use the level research for the commonest mistakes at each rank: missing Gray's two-threat setup, pushing the opponent's kittens into a line, booping your own cats off, graduating too early.
- Tommy's idea for middle levels: build a good position and miss one flaw. Plan a strong move, but skip checking one reply class (for example the opponent's push of a shared cat, or a win in 3).

## 3. Strength by phase (Max, 2026-12-06)
- Problem: Gray at a level is even overall but lopsided. It plays the kitten phase loosely and the cat phase too precisely, so the player crushes it early and it comes back late, while the player misses wins in 3. Max's own profile: Opening Platinum III, Middlegame Gold III, Endgame Silver II.
- Target: a bit stronger early, a bit weaker late, same overall rating.
- Mechanism: the phase (`gamePhase`: kittens only / under 10 cats owned / 10+) shifts Gray's effective strength for that move: rating + Δ0 in the kitten phase, + Δ1 in the middle, + Δ2 late (Δ0 > 0 > Δ2), mixed through `cfgFor` as today.
- Measure first: Gray's own strength by phase at every level, with the same move-loss method as the "Strength by phase" card, from level self-play. That shows how lopsided each level is now.
- Fit: choose Δ per tier so that (a) Gray's phase profile tilts the way we want (early above, late below its rating, by about one tier), and (b) its overall score against the current Gray at the same level stays 50% ± 2 (enough games for that interval, about 2,000 per tier).
- Check: the new levels against the old across the ladder, then re-anchor `STEP_ELO`/`WEAK_ELO` only if needed.

## Calibration batch
- One job for all three changes: per tier, new Gray vs old Gray matches plus phase profiles. Too heavy for the cloud workspace (2 cores); write it as an overnight lab job like `claude-code-214-alphamax.md`.
