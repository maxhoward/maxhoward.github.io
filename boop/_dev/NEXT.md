# Next release: 2.19

2.18 shipped on 2026-12-27; see boop/CHANGELOG.md.

- **Misses count only when they cost something:** a missed win in 2 or 3 no longer counts when your move still won by force (just more slowly), and a missed defense no longer counts when the game was already lost. The review's worker asks the WebAssembly search (about a second) and falls back to the solver. On Max's 60-game backup this drops 56 flagged misses to 29, and none of the moves the deep history review found really costly were dropped. Games reviewed before 2.19 keep their old counts until they age out of the last 60. The engine benchmarks on the card (e.g. Platinum 2.3 missed wins in 2) were counted the old way and wait for the lab job's re-count.
- **New swing type, "Cat handed back":** in the middlegame and endgame, a costly move whose boop sends Gray's cat back to Gray's hand, when the better move left it on the bed. Listed in the report as "Cats handed back". On Max's backup it names 6 of 152 swings, 4 of them formerly "Other big swings".
- **Board card in the report:** board presence (each side's pieces on the bed, weighted edge 1, next ring in 1.7, center four 2.1, averaged over every position) and board control (share of positions where your weighted pieces outweigh Gray's), plus your average lead on the bed by phase. Weights come from a logistic fit on 7,640 engine self-play games (scripts and data in the formations research). Computed from each game's moves, so it covers past games too. On Max's backup: presence 5.5 vs 5.0, ahead in 51% of positions vs 31%.
- **Hand card in the report:** you against Gray on needless knock-offs (a piece knocked off the bed when the review's best move doesn't), kittens kept back (a kitten where a cat on the same square was best) and cats spent early (the reverse), per 10 games. Recorded in each game's summary (`ax.hd`) from 2.19 on; shows after 5 such games. On Max's backup: knock-offs 14% vs Gray 12%, kittens kept back 12.0 vs 1.7 per 10 games.
- **Skill tips you can tap:** each of the six skills on the chart has an ⓘ; tapping it (or Enter) shows what it measures under the chart. Tips now say how each is measured.
- **Skill "Hand" is now "Cats":** it never measured your hand; it measures your cat lead (cats on the bed and in hand, yours minus Gray's) at your 10th, 15th and 20th moves. The tooltip says so. The stored id stays `hand`.
- **A slower win isn't a worse move:** when the move you played also wins by force, the review says "Wins by force" instead of a loss, lists your move first and the engine's as "wins sooner", and shows no key moment. A move in a position lost either way says "Lost either way".

## Waiting on the lab

The loop job (`lab/claude-code-216-loops.md`) fits these; they stay off until its report is in:

- `LOOPS` (loop penalty), deep-level and Alpha contempt
- `BLEND` (depth blend for levels 3–6)
- `STYLE.idleEdge` (idle edge moves)
- Win-in-3 bridge shares (engine and by-level stats): rerun `level_ext.js` and the engine-games ext with this build so Disarmed pivot gets its own share and the other bridges shrink. Until then its card shows "–".
