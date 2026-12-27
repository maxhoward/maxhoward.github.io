# Next release: 2.18

Running notes for players, added as changes land. The release text is written from these.

- **Rank card folded after a game:** New game and Review game share a row under your rank instead of running off the card.
- **Fairer defense puzzles:** each defense set now starts with positions where you're still in the game after the right answer (785 of 1,745). The rest come later, tagged *survive*: the defense works, but Gray stays well ahead. After solving, the puzzle says which it was ("You held, and you're still in the game, about 62% to win").
- **Appearance setting:** System (follows your device), Light or Dark, in Settings.
- **New win in 3: Disarmed pivot.** Gray has no cats, so it must block your pair with a kitten; then you turn the pair into an open pair facing a new way. A Tactics card, a lesson (Turn the pair) and a puzzle set of 37 positions from engine games. About 8% of mined wins in 3; the review and hints now name it instead of Boop the blocker or Threat elsewhere.
- **Review numbering matches:** the move counter in the review says "Move 14", the same numbering Key moments use (your 14th move and Gray's 14th are both move 14), instead of a placement count like 29 / 56.
- **Forced-win link:** "The win was forced from move 28" uses the same move numbers (it used to count placements) and is a link that jumps to that move, so you can step through the forced line.
- **Key moments keep up:** while the deeper review runs, each Key moment's loss chip updates to match the move panel instead of keeping the quick pass's number.
- **No more "Wedge, other":** the rare cards for Open pair, V and Wedge are now "· Rare" and explain their two causes. Review labels name the one that happened: "Wedge · Out of reach" (no single move touches both threats) or "Wedge · Snap back" (Gray's boop moves the cats into a new line).
- **Stats from:** the "Your games opens after 10 analyzed games" note sat inside the switch and crushed it on phones (live in 2.17); it now sits under it.
- **Your games tabs:** the card has Report and History tabs instead of two folded sections. The report opens first once there is one (History before that), the last tab picked is kept, and the Ranked / All switch moves up beside the title. After a game the card still shows just the headline.
- **About page ranks:** the rating bar chart is now a vertical timeline: each rank's badge, starting rating and the one thing that decides games there (from the rank card), with a gap marker before Alpha.
- **Bronze rank card:** now "no free graduations". In 150 engine games at Bronze strength (~760), about 1.2 graduations a game were free (one block would have stopped them, and the side that allowed it got no graduation or win threat back that move or the next), against about 0.45 made possible by booping the opponent's pieces into place. The card opens Stop the graduation; the kitten-phase intro says the same.
- **Results strip order:** the ten squares on the History tab run newest first, like the game list under them (they ran oldest first, so the first square didn't match the first game).

## Waiting on the lab

The loop job (`lab/claude-code-216-loops.md`) fits these; they stay off until its report is in:

- `LOOPS` (loop penalty), deep-level and Alpha contempt
- `BLEND` (depth blend for levels 3–6)
- `STYLE.idleEdge` (idle edge moves)
- Win-in-3 bridge shares (engine and by-level stats): rerun `level_ext.js` and the engine-games ext with this build so Disarmed pivot gets its own share and the other bridges shrink. Until then its card shows "–".
