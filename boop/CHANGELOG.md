# Changelog

## 2.1 — 2026-11-29

boop.tool 2.1: a much faster Gray and game review, and a clearer rank shield.

- **About 20 times faster engine:** Gray and the game review now run on a WebAssembly engine with a bit-pattern board. It makes exactly the same moves and judgments as before, so Gray's strength and your rank are unchanged, but Expert moves are near-instant and a whole game's review is ready in under a second, even on phones. If a browser can't run it, the previous engine takes over.
- **Rank shield, shown:** a blue shield beside your stars when it's ready, a gray cracked one once it's used in that division, and a little shake when it saves you. Recent games now say "shield" or "held" instead of "0 ★".
- **Fairer demotions:** dropping a division lands you on 0 stars with your shield ready again, and dropping a tier lands you in Division II of the tier below, which keeps ranks honest while keeping the shield.
- **Fixes:** a new game always starts with Kitten selected, and Undo now also rolls back the move count and analysis.
- **Behind the scenes:** finished games against Gray now keep a short summary, groundwork for an upcoming report on your games.

Testers: check that Gray and reviews feel faster, and watch the shield icon at 0 stars.

## 2.0 — 2026-11-29

boop.tool 2.0: a stronger Gray, ranked play from Iron to Top Cat, and new shapes.

- **Stronger Gray:** a new neural-network scoring makes Gray stronger at every level, about 225 rating points at Expert. All levels are recalibrated, so your rating keeps its meaning.
- **Ranks:** ranked games now climb tiers from Iron to Top Cat, each with three divisions and stars to fill. Win streaks and exceptionally clean wins earn bonus stars, a shield protects your first loss at 0 stars, and you only drop a tier if your play really falls below it. New players start with 5 placement games; anyone with 10+ rated games gets a rank straight away.
- **Promotions:** each tier has its own cat badge, more ornate as you climb, and a promotion animation when you reach it.
- **Play:** new Ranked · Practice · Friend buttons above the board, a level picker for Practice, and a slim rank strip during games that opens when the game ends.
- **New shapes:** the Corner patch, and the Anchored three split into three named shapes under "Gray's pieces as walls": Anchored triangle, Walled pair and Anchored step.
- **Puzzles:** newly unlocked shapes get a short introduction with links to their card and lesson, and in "Chosen for you" you can switch any shape on early or off while unlocking carries on.
- **Renames:** Bent is now S-bend, Five-cat repairs are Five-cat mates, Save is Defend, plus a new Breaking shapes chapter and "Choices that matter".
- **Fixes and layout:** on phones the puzzle task sits above the board, New game and Review sit above the rank card, and the kitten/cat buttons never switch by themselves.

Testers: play your first ranked games (placement or the rank reveal), and check promotions and the shape unlock introduction.

## 1.6 — 2026-11-29

A new shape, a new lessons chapter, twice as many puzzles, and fairer puzzle progress.

- **Semi-open pair:** new shape for when Gray holds only kittens: a pair shut at one end still wins with a second cat (84 of 84 spots on an empty bed, except along an edge). The card includes the one-cat variant against the edge.
- **Shapes in action:** new Lessons chapter with seven worked examples: Bent, Hook, Zigzag, Patched pair, Far pairs, Semi-open pair (from a real game) and one cat against the edge.
- **More puzzles:** Win in 2 grows to 300, Win in 3 to 250, Save to 18, chosen across themes with an easier first stretch. New Semi-open pairs set with 140 real-game puzzles, linked from the Shapes card.
- **Puzzle progress counts clean solves only:** a wrong move, a hint or Show solution sends the puzzle back into the pool, and it returns a few puzzles later. Next puzzle skips puzzles you've already solved cleanly.
- **Game review:** shows your hand alongside Gray's.
- **Fixes:** Open pair only counted when both ends are open; the Open pair is listed before the Semi-open pair; clearer and corrected text across the site; Orange's hand icons are orange in pass-and-play.

Testers: try a few puzzles with a hint or a wrong move first, and check they come back.
