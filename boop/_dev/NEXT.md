# Next release: 2.18

Running notes for players, added as changes land. The release text is written from these.

- **Rank card folded after a game:** New game and Review game share a row under your rank instead of running off the card.
- **Fairer defense puzzles:** each defense set now starts with positions where you're still in the game after the right answer (785 of 1,745). The rest come later, tagged *survive*: the defense works, but Gray stays well ahead. After solving, the puzzle says which it was ("You held, and you're still in the game, about 62% to win").
- **Appearance setting:** System (follows your device), Light or Dark, in Settings.

## Waiting on the lab

The loop job (`lab/claude-code-216-loops.md`) fits these; they stay off until its report is in:

- `LOOPS` (loop penalty), deep-level and Alpha contempt
- `BLEND` (depth blend for levels 3–6)
- `STYLE.idleEdge` (idle edge moves)
