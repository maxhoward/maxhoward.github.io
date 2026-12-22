# Build boop.tool 3.0

Build **boop.tool**, a training app for the board game *boop.* that teaches players *why* moves win, not just which moves win. Ship it as one self-contained `index.html` (inline CSS, JS, base64 WebAssembly and data) plus `sw.js`, `manifest.json`, icons, and a small Cloudflare Worker for online play. It must run offline as an installable PWA on GitHub Pages, phone-first (390 px wide), with light and dark themes.

**Attached:** `boop.c` (the engine source), Gray's evaluation weights (Texel features plus a 38-input network), Alpha's policy and value network (f16, 148→256→256, 72 policy outputs plus a value), the calibrated level ladder (node budgets and Elo), the puzzle sets, the pattern-card examples (`card-examples.json`), per-level pattern statistics and the strategy statistics. Use them as given. Don't invent numbers; anything you can't derive or verify, leave visibly marked as TODO.

## 1. Rules (implement exactly)

- **Board:** a 6×6 bed. Each player starts with 8 kittens in hand. A move places one piece from hand on an empty square.
- **Booping:** a placement pushes every adjacent piece (8 directions) one square directly away. A push fails if the destination is occupied. A piece pushed off the bed returns to its owner's hand. Kittens can't push cats; cats push anything.
- **Graduation:** after the move, three of the mover's pieces in a row (any direction) graduate: they leave the bed, and kittens come back to hand as cats.
  - With several such lines, the mover chooses which one.
  - If all 8 of the mover's pieces are on the bed, the mover may instead take one back (a kitten comes back as a cat).
- **Win:** three cats in a row, or all 8 of your pieces on the bed as cats.
- **Move generation:** list every legal move, including each graduation choice, in a fixed canonical order: square, then kitten or cat, then the choice.

## 2. Engines

- **Gray:** alpha-beta search with iterative deepening, a transposition table, threat extensions and a node budget (not a time limit), so a level plays the same on every device.
  - The search reports its root value at every completed depth.
  - Hard-limit depth to the engine's per-ply arrays. Never write past them.
- **Alpha:** PUCT MCTS (c 3.5, first-play urgency 0, leaf value = 0.75·Gray eval + 0.25·value head) with a fixed simulation budget.
  - Store a move's resulting board only when that move is explored.
  - Reserve the tree's space up front from the budget.
  - Reuse the tree between moves in play (reset on undo or a new game). Never reuse it in analysis, so the same position always gets the same answer.
- **Builds:** a SIMD build plus a non-SIMD fallback, chosen at load. Searches run in Web Workers so the UI never blocks.
- **Ladder:** 12 steps from about 550 to about 3250 Elo. The top step is Alpha.

## 3. The theory the app teaches

Present this as a chain that players rediscover for themselves, and keep it visible in the Tactics page:

1. A threat is an empty square where your next cat makes three in a row. A single threat gets blocked.
2. So make two threats. If they share no cat and sit far apart, nothing answers both: **Two fronts**.
3. If they share a cat, Gray's answer is to push that cat. There are three ways to beat the push:
   - **Disarmed:** Gray has no cat in hand, and kittens can't push cats.
   - **Patch:** the push lands your cat next to another of yours, making a new line.
   - **Wall:** a piece, Gray's own included, blocks the push or keeps your finishing boop from breaking your line.
4. Two threats share a cat in one of four shapes: **Open pair, Corner** (a pair and a gap at a right angle), **V** (two diagonal pairs) or **Wedge** (a straight arm and a diagonal arm, 45° apart). Each name is a distinct picture. That gives the grid: 4 shapes × 3 reasons.
   - The **Y** is a V · Patch whose patch is a stem one square past the tip.
   - There is no "snap back" category: every such win is a patch or a wall.
5. **Single threats** win only when every answer undoes itself: Poisoned graduation (the block graduates Gray's own line), Patched threat, Discovery, Zugzwang.
6. **Hand tricks:** Kitten, not cat; Reload; Full bed.
7. **Defense** mirrors all of this: Push both, Block the crossing, Plug the other hole, Counterattack.
8. **Wins in 3:** a first move that leaves Gray exactly one answer (one threat, two threats with one answer, or a quiet move), then a win in 2.

Every example, puzzle and claim must be checked by the solver: the win is forced, the "without the key piece" version really saves, and the "natural" answer really fails.

## 4. Screens

- **Tactics:** the grid with priority-free shares (engine games, by level, your games), building blocks, and a card per pattern.
  - Each card has an animated three-board story: your threats; Gray's natural answer *without* the key piece, which saves; the same answer *with* it, which fails.
  - Other cards play through your move, Gray's best try and the win.
  - Animation: pieces slide; arrows draw behind them and the arrowhead appears on landing; knocked-off pieces slide half over the edge and stay there faded; graduating pieces glow, then fade.
  - Any tactic name anywhere in the app opens its card in a pop-up.
- **Lessons:** discovery style.
  - Chapters open with a question.
  - Puzzle intros state only the goal ("Gray holds cats. Win in 2."). The pattern's name, and the "See it in Tactics" button, appear only after solving.
  - Use "try" lessons, where you make the threats and watch Gray's answer (optionally predicting it first), and contrast pairs (the same position without and then with the key piece).
  - Chapter order: basics → kitten phase → two threats → other shapes → when one threat wins → real positions → defense → tempo → wins in 3 → choices → strategy notes.
  - Progress is stored by lesson id.
- **Puzzles:** sets by pattern and difficulty, real-game puzzles, My mistakes, My puzzles, and Today's puzzle.
  - Today's puzzle is the same for everyone on a date and gets harder through the week. There are no streaks, timers or notifications.
  - Hints go in steps: name the pattern, then the structure, then the key square, then candidate moves.
- **Play:** ranked games (a hidden rating with rank tiers and placement games), practice by level, pass-and-play, an analysis board, and **online play with a friend by link** (live, with a rematch).
  - The coach warns before a move that hands Gray a forced win.
- **Review:**
  - An instant pass for the win-chance graph.
  - Then a deep review that searches each position **once**: it compares the best move's value with the next position's value at the deepest common depth, splits the game across 2–3 workers, and fills in progressively without reordering anything.
  - A Quick/Deep setting, defaulting by device, plus "Go deeper".
  - Key moments with pattern chips, Explain (what a move wins, stops, threatens and boops), Alpha's second opinion and Share.
  - Results are saved with the game and tagged with the engine version.
- **Your games:** history, a report, blind spots compared with players at your level, and a rating chart.

## 5. Data and sharing

- **Game notation:** two characters per move: lowercase square for a kitten (`c3`), capital for a cat (`C3`). Add `=b4c4d4` (which line) or `^a1` (which piece comes back) only when there's a choice.
  - Header: `o` or `g` for who moved first, or a 36-character position code plus `~` for a set-up start.
  - Links use `#g=` for games and `#p=` for positions.
- **Storage:** localStorage with versioned keys, migrations that verify by replay, and backup and restore.
- **Online:** one Cloudflare Durable Object per game room. It runs the same rules code, validates every move and relays it, and works within the free tier.

## 6. Quality bar

- **Design:** plain, warm design (Fredoka headings, Atkinson Hyperlegible body, a navy board with blue squares, orange for you, gray for Gray, gold highlights). Touch targets at least 44 px; text contrast at least 4.5:1; respect reduced motion; real buttons with labels.
- **Writing:** short and concrete, with real squares. Never jargon before it's been earned.
- **Tests:** a Node check that solves every lesson, puzzle and example; Playwright UI checks for every feature, including the WebAssembly workers; screenshots at phone width in both themes.
- **Process:** deliver in stages: rules and engine with tests, then Play, Review, Tactics, Lessons, Puzzles and Online. Run the checks after each stage.
