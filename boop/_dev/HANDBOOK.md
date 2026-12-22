# boop.tool handbook

This is the starting point for anyone, person or AI agent, picking up work on boop.tool without the history behind it. It covers what the app is for, the game theory it teaches and the words we use for it, how the code and the engines work, how research and releases happen, and what is open right now. Read it top to bottom once; after that, use the headings.

Written December 2026, at version 2.17. When something here disagrees with the code, the code wins: fix this file in the same change.

**Contents:** [1. What boop.tool is](#1-what-booptool-is) · [2. The rules](#2-the-rules) · [3. The theory and its vocabulary](#3-the-theory-and-its-vocabulary) · [4. The app, tab by tab](#4-the-app-tab-by-tab) · [5. Gray: the engines](#5-gray-the-engines) · [6. Review and analysis](#6-review-and-analysis) · [7. Ranks and ratings](#7-ranks-and-ratings) · [8. Data and where the numbers come from](#8-data-and-where-the-numbers-come-from) · [9. The code](#9-the-code) · [10. How work gets done](#10-how-work-gets-done) · [11. Working with Max](#11-working-with-max) · [12. Open threads](#12-open-threads) · [13. Glossary](#13-glossary)

---

## 1. What boop.tool is

boop.tool is a free, unofficial training app for the board game *boop.* (Smirk & Dagger Games). It lives at maxhoward.github.io/boop as an installable, offline-first web app (PWA), built and maintained by Max (GitHub `maxhoward`). It is a fan project: not monetized, with a disclaimer and a "get the real game" note in the footer. Friends test it; Tommy is the most active tester and the source of several features.

**The goal is to teach why moves win, not just which moves win.** Players should feel they are discovering the patterns themselves, from first principles, and come away with shorthand they can recognize over the board without calculating. Design principles that follow from that:

- **Show, don't tell.** Prefer an animation, a board, an icon or a chip to a paragraph. No stock filler text.
- **Discovery before naming.** Lessons state only the goal ("Win in 2"); the pattern's name appears after you solve it.
- **Every claim is checked by the solver.** Every example, puzzle and statistic is verified with the engine; numbers are never invented.
- **Nothing tied to real time.** No streaks, timers, notifications or spaced repetition. The daily puzzle is the one exception.
- **Phone first.** Most use is on a ~390 px wide phone screen; everything must work there, in light and dark themes, with 44 px touch targets and reduced-motion support.
- **American spelling, plain words.** Short concrete sentences with real squares ("a kitten on d3"). No jargon before it has been earned.

## 2. The rules

- **Board:** a 6×6 bed. Each player starts with 8 kittens in hand. A move places one piece from hand on an empty square. Orange (the player) and Gray (the AI) alternate.
- **Booping:** a placed piece pushes every adjacent piece (all 8 directions) one square directly away. A push fails if the destination is occupied. A piece pushed off the bed returns to its owner's hand. Kittens can't push cats; cats push anything.
- **Graduation:** after the move, three of the mover's pieces in a row (any direction, kittens or cats) graduate: they leave the bed and come back to hand as cats. With several such lines, the mover chooses one. If all 8 of the mover's pieces are on the bed, the mover may instead take one piece back (a kitten comes back as a cat).
- **Win:** three cats in a row, or all 8 of your pieces on the bed as cats.
- **Draws (app rule):** the 240-ply move limit, and since 2.16 the same position (same side to move, same hands) occurring a third time.

Squares are named like chess: files a–f left to right, ranks 1–6 bottom to top. In code a square is an index 0–35; row = `i/6|0`, column = `i%6`. Board values: kitten ±1, cat ±2, positive for Orange.

## 3. The theory and its vocabulary

This is the chain of ideas the app teaches, in order. The names are deliberate; use them exactly.

### 3.1 Threats, and why one threat isn't enough

- **Threat:** an empty square where your next cat makes three cats in a row. One threat gets blocked.
- **Forced:** every reply was checked by the solver. "Forced win in 2" means a move after which every Gray reply loses to your next move.
- **Win in N:** N of your own moves, counting the winning one. Win in 1 is the winning move itself.

### 3.2 Finishing moves (how the winning cat lands)

| Name | id | What it is |
|---|---|---|
| End extension | `fin-end` | Place at the end of a pair. The near cat is pushed toward the far one, the push is blocked, all three hold. This is why a pair is a threat and two cats with a gap usually aren't. |
| Push-in | `fin-push` | The placed cat boops one of your cats into the line. |
| Backed gap | `fin-gap` | Fill a gap whose outer cats are backed by pieces, so the boops fail. Rare (~1%). |

Winning on the bed (all 8 as cats) is **Full bed**.

### 3.3 Two threats: the win-in-2 grid

Make two threats and Gray can stop only one, unless one answer stops both. If the two threats **share no cat and sit far apart**, nothing answers both: **Two fronts**.

If they **share a cat**, Gray's natural answer is to push that shared cat. Three reasons that answer fails (the grid's **columns**, called *reasons*):

- **Disarmed:** Gray has no cat in hand, and kittens can't push cats.
- **Patch:** the push lands your cat next to another of yours, making a new line.
- **Wall:** a piece (Gray's own included) blocks the push, or keeps your finishing boop from breaking your line.

Two threats that share a cat come in four **shapes** (the grid's **rows**):

- **Open pair:** a pair with both ends free.
- **Corner** (code: `door`): a pair and a gap at a right angle through one corner piece.
- **V:** two diagonal pairs through one tip piece.
- **Wedge:** a straight arm and a diagonal arm, 45° apart.

So a card is "shape · reason": *Open pair · Disarmed*, *Corner · Patch*, *Wedge · Wall*, and so on (ids like `pair-disarmed`, `door-patch`). **The Y** is a V · Patch whose patch is a stem one square past the tip: three lines from one shape.

**Snap back** was a fourth reason; it was retired because its wins are really patches or walls. Some stats tables still carry a `snap` key.

### 3.4 When one threat wins

A single threat wins only when every answer undoes itself: **Poisoned graduation** (the block graduates Gray's own line, removing the blocker), **Patched threat**, **Discovery**, **Zugzwang**. **Graduate and attack** (`grad-attack`): out of cats with a line ready, graduate it on the move that makes your threats, so the cats you need come home as you attack.

### 3.5 Hand tricks

**Kitten, not cat** (when Gray blocks your pair and holds no cats, clear the blocker with a kitten and keep your cat for the finish), **Reload** (down to your last cat, boop one of your own cats off while making your threat, so a cat comes back for the finish), **Full bed** (win with all 8 pieces on the bed as cats).

### 3.6 Defense

Defense mirrors attack. Against two threats already on the board:

| Name | id | What it does |
|---|---|---|
| Push both | `both-push` | Gray's two threats share a cat: push that cat and both lines break. |
| Block the crossing | `both-cross` | One threat's finishing square sits on the other's line: take it. |
| Plug the other hole | `both-plug` | Block one threat and let the same move boop a piece onto the other's finishing square. |
| Counterattack | `both-counter` | Make a threat of your own; Gray must answer it before carrying on. |

Preventing a setup before the threats exist is a different skill; the review names the setup Gray was about to use instead.

### 3.7 Setups (entry shapes)

The moves that *create* a win-in-2 position, as over-the-board shorthand (2.15 research):

| Name | id | Share | Idea |
|---|---|---|---|
| One boop from a pair | `set-pair` | 44% | Your cat boops one of yours next to another: an open pair appears. |
| The Y entry | `set-y` | | The approach that becomes a Y. |
| Backstop corner | `set-backstop` | | A corner whose push is stopped by a backstop piece. |

### 3.8 Wins in 3

A first move that leaves Gray exactly one answer, then a win in 2. The first move is **one threat**, **several threats with one answer**, or a **quiet** move (`w3-one`, `w3-several`, `w3-quiet`). The link from Gray's forced answer to your win in 2 is a **bridge** (e.g. *Boop the blocker*: Gray must block, and your next cat boops the blocker into two threats).

### 3.9 Graduation in 2

The same logic for graduating rather than winning: a move that leaves two graduation lines Gray can't both stop. The shapes carry over (open pair, corner, V, wedge, Y, two fronts); the reasons don't (Disarmed, Patch, Wall and Full bed depend on cats and the bed). Lessons and drills teach it as "Force a graduation in 2"; the review names it since 2.17.

### 3.10 Building blocks

The pieces every card is made of, each with an animated card in Tactics: Pair, Gap, Corner, V, Wedge, Disarmed, Patch, Wall (and the retired Snap back).

### 3.11 Phases

`gamePhase` / `phaseOf`: **kitten phase** (no cats owned yet), **middle** (under 10 cats owned in total), **late** (10+). Used for the Strength by phase card, Gray's phase-tilted play and the Skills chart.

### 3.12 Mistake words

- **Missed win:** you had a forced win and didn't take it.
- **Gift:** your move handed Gray a win.
- **Slip:** a large drop in win chance without a forced result.
- **Key moment:** a move the review highlights, with a tag (*Missed win*, *Forced loss*, *Turning point*, *Knock-off*, *Setup*, *Graduation in 2*, …).
- **Swing:** a key moment with no forced result, just a big change in win chance (12+ points).
- **Inaccuracy / mistake:** smaller and larger losses on the move list.

## 4. The app, tab by tab

Five tabs: **Rules**, **Lessons**, **Tactics**, **Puzzles**, **Play** (code names `rules`, `patterns` (Lessons), `shapes` (Tactics), `drills` (Puzzles), `play`). First visit lands on Rules; later visits land on Play (ranked); Lessons opens on your least-advanced unsolved lesson.

- **Rules:** a teaching game against Gray with 11 missions (`TeachGame`, `TEACH`), a folded mission list, and a rules reference (each rule in one move).
- **Lessons:** 68 lessons in chapters: Boop basics, Kitten phase, Two threats, Other shapes, Patch, When one threat wins, Real positions, Breaking patterns (defense), Tempo, Wins in 3, Choices that matter, Strategy. Kinds: intro pages, discovery lessons, *try* lessons (make the threat, optionally predict Gray's answer, watch it), contrast pairs (without and with the key piece). Data: `LESSONS`.
- **Tactics:** the reference. Subtabs **Basics** (finishes, building blocks), **Win in 2** (the grid and its cards), **Setups**, **Defense**, **Win in 3**. Each card has an animated three-board story (your threats; Gray's natural answer *without* the key piece, which saves; the same answer *with* it, which fails), origin rings and arrows on every push, a "Practice" link, and stats from a switchable source: **Engine games**, **Games at your level**, or **Your games**. Any tactic name anywhere in the app opens its card.
- **Puzzles:** sets by pattern and difficulty (Attack / Both / Defend / Best move), real-game puzzles, My mistakes, My puzzles, Today's puzzle, and random drills (`DRILLS`: cats vs kittens, Gray holds a cat, kitten graduation). Hints come in steps: pattern, structure, key square, candidate moves.
- **Play:** modes **Ranked** (code `adaptive`), **Practice** (pick Gray's level), **Friend** (pass and play), **Analyze** (board editor with engine). Coach marks and an eval bar in Practice (switches in Settings). After a game: the review (§6). Below: **Your games**, with a report (Strength by phase, Skills chart, what holds you at your rank, blind spots), filters and a folded Recent games strip.
- **Settings:** rules overlay, animations, auto-continue, confirm moves, Gray thinking on your time, coach marks and eval bar in Practice, review depth (Quick/Standard, defaulting by device), data backup/restore and partial resets.

## 5. Gray: the engines

"Gray" is the AI opponent at every level. Strength is a continuous number **x** (the ladder step), mapped to rating by `STEP_ELO` and back by `eloToX`.

### 5.1 The ladder

`LADDER` (steps 0–12), plus two weaker steps `WEAK` (x = −2, −1):

| x | Name | Engine | Rating (`STEP_ELO`) |
|---|---|---|---|
| −2, −1 | (weak) | 1-ply, very noisy | 282, 403 (`WEAK_ELO`) |
| 0 | Beginner | 1-ply search | 593 |
| 1 | Novice | 1-ply | 1146 |
| 2 | Casual | 1-ply | 1387 |
| 3 | Easy | 1-ply | 1527 |
| 4 | Medium | 1-ply | 1712 |
| 5 | Tricky | 2-ply | 1923 |
| 6 | Strong | 2-ply | 2187 |
| 7 | (between) | 2-ply | 2265 |
| 8 | Hard | deep search, 100,000 positions | 2902 |
| 9 | (between) | deep, 200,000 | 3001 |
| 10 | Expert | deep, 400,000 | 3083 |
| 11 | Alpha boop | MCTS, 20,000 simulations | 3229 |
| 12 | Alpha Max | MCTS, 60,000 sims, tree reused | 3350 (Practice only; needs SIMD) |

Ranked games use x up to 11 (`RANK_TOP`). A fractional x mixes the two neighboring steps per move. Levels use **node budgets, not time limits**, so a level plays the same on every device.

### 5.2 The classic engine (JavaScript and WebAssembly)

- **Evaluation:** `evaluate(s)` = a linear Texel-tuned score over 19 features per side (`sideFeat`: cats owned, pieces by ring (edge/middle/center), lone pieces, pairs and gaps by type) plus a small network correction (`nnTerm`, 38→32→16→1). Center rings are worth much more than the edge (an edge kitten ≈ 27 points less than a middle one). `winProb(v)` maps a score to win chance.
- **Search:** `negamax` / `negamaxN` alpha-beta; levels 0–7 use 1- or 2-ply plus noise; levels 8–10 use the **deep search** in WebAssembly (`choose_deep` in `boop.c`): iterative deepening, transposition table, threat extensions, node budget. The C source and its builds (`boop_29b.wasm` and a non-SIMD fallback) live in the lab; the app embeds the compiled WebAssembly as base64 in `<script id="wasm-src">` and falls back to the JavaScript engine if it can't load.
- **Solver:** `sideForces(s, goal)` decides forced wins (`goal 'win'`) or forced graduations (`'line'`) in 2; used everywhere claims are checked.

### 5.3 Alpha

PUCT Monte Carlo tree search with a policy+value network (`pv_a2`, 148→256→256, 72 policy outputs plus a value head, float16, base64 in `ALPHA_PV_B64`). Leaf value blends Gray's eval and the value head. Alpha Max reuses its tree between moves. Alpha also gives the review's "second opinion".

### 5.4 Gray's play style (`STYLE`, since 2.16)

Goal: at each rank Gray plays like a person at that rank, with human-looking mistakes, at the same overall rating as before. Applies below Hard (x < 8, fading out from 7 to 8). Pieces, all in `cfgFor(x, s)` and `chooseStyled`:

- **Phase shift:** Gray's effective x is shifted by phase, stronger in the kitten phase and weaker late (`STYLE.dxTier[tier] = [kitten, middle, late]`, in ladder steps; late is capped at −1.5). Tier comes from the base x (`tierOfX`).
- **Plausible moves only** (`plausibleMove`): moves touching a piece or within two squares of the last move; never a lone edge move (`lonelyMove`).
- **Mistakes by score, not dice:** `temp` picks moves by softmax over scores (in evaluation points), `miss1` overlooks a win in 1 (Iron, Bronze), `flaw` plays the move that looks best one ply deep, a good-looking move with a punishable flaw (steps 5–7). Per step in `STYLE.lv`, scaled per tier by `STYLE.tmTier` (Gold 1.28, Platinum 1.37).
- **Calibrated in the 2.15 lab:** every tier scores 50.1–52.5% against 2.14's Gray over 2,000 games; ratings unchanged. `STYLE.on=false` gives 2.14's Gray for lab comparisons.
- **Why "style," not "human":** an earlier name, "human Gray," was confusing next to data about human players. Say *Gray's play style*, or *2.16 Gray* vs *2.14 Gray*.

### 5.5 Lab switches (built, off, waiting on the loop job)

- **`LOOPS = {on, pen}`:** a position Gray has already seen this game scores `pen` worse when Gray is level or ahead, so it varies its play instead of shuffling. Classic levels only; deep levels need a contempt term in `choose_deep`.
- **`BLEND = {on, cap, alpha}`:** smooths the 1-ply → 2-ply jump between levels 4 and 5. Score = (1−α)·1-ply + α·2-ply, with a found win scored `cap` points above the best ordinary move at that depth so it can't swamp the average. Motivation: level 5 had to be fitted *noisier* than level 4 to sit at its rating, so shifting Platinum's kitten phase "up" landed it in noise.
- **`STYLE.idleEdge`, `idleKeep`:** skip *idle edge moves* (`idleEdgeMove`: an edge placement that knocks nothing off, makes no win or graduation threat, and blocks none) unless one scores best at Gray's own depth. Gold plays one on 3–6% of moves today, Master almost never.

### 5.6 Where Gray thinks

All searches run in Web Workers built from the page's own source (`engine-src`, `wasm-src`); the page falls back to thinking on the main thread if workers are blocked.

- **`Think`:** Gray's move.
- **`Ponder`:** Hard and up think on your time, guessing your likeliest moves (never changes strength).
- **`Analyst`:** the per-move analysis during and after a game.
- **`BgDeep`:** starts the deep review during the game, one position at a time.
- **`DeepRev`:** the post-game deep review across 1–3 workers.

## 6. Review and analysis

- **Per move** (`analyzeStep`, in a worker): evaluates the played and best moves (`evalPly`, `moveLoss`), finds forced wins missed or allowed (moments of kind `missed-win`, `missed-force`, `missed-force3`, and Gray wins next / Gray's forced win), classifies patterns (`patternsOf`, `famsOf`, `threatsOf`), finishes (`finInfo`), defenses (`defInfo`), wins in 3 (`win3Of`), setups (`setupOf`), and the per-move skill data (`ax`).
- **Concepts** (`describeSwing` → `conceptFor`): the one-line "why" for a swing: knock-offs, center, contact, own piece, setups, graduation in 1 and 2, piece choice.
- **End of game** (`endTactic`, `endTacticText`): names the tactic actually used to win. It checks the winner's final move against the threats the tactic made; otherwise it names the finishing move.
- **Review page:** opens on the final position ("You won in 25 moves" + the winning tactic), then the win-chance graph and key moments. Each move shows the comparison, the concept, two buttons (Best line, Why) and a **More** menu (Explain, Alpha, Play on, Analyze, Share). Missed defenses get a chip naming the defense.
- **Depth:** an instant pass, then a deep review that searches each position once (Quick or Standard by device, plus "Go deeper"). Results are saved with the game (`boop-reviews-v1`).
- **Game summaries** (`gameSummary`, stored in `boop-games-v1`, schema `sv`): per-move losses by phase, events, finishes, defenses, wins in 3, setups and `ax` skill data. These feed **Your games**: the report, **Strength by phase** (120 rating points per point of average loss, corrected for Gray's phase tilt via `GRAY_TILT`), the **Skills chart** (Opening, Pressure, Attack, Endgame, Hand, Defense, ordered so correlated skills sit next to each other; needs 4 games reviewed on 2.16+), and **What holds you at your rank** (against `CLIMB_BASE`).

## 7. Ranks and ratings

- **Hidden rating** (`boop-skill-v1`), Elo-like, on the same scale as `STEP_ELO`.
- **Visible rank** (`boop-rank-v1`): tiers `TIERS` **Iron, Bronze, Silver, Gold, Platinum, Diamond, Master, Top Cat**, each with divisions III, II, I and stars (3–5 per division). A win is +1 star, with a bonus star for a streak (from the 4th win in a row, below Master) and one for catching up when your rating is well above your rank. A loss is −1 star. At 0 stars a loss uses the **shield** instead; with the shield gone, you drop a division and start it with 0 stars and a fresh shield. You drop a tier only once your rating is clearly below it, and a short grace period follows a promotion (forgiving demotion). `rankResult` and `RANK_RULES` hold the rules.
- **Placement:** 5 placement games (`PLACE_GAMES`) before the first rank; players with 10+ rated games are seeded from their rating.
- **Opponents** are set mostly by rank, not raw rating, to avoid inflation.

## 8. Data and where the numbers come from

Every number in the app comes from the lab or from the solver; none are hand-made. Tables are pasted in by hand after review.

| Table | What | Source |
|---|---|---|
| `STEP_ELO`, `WEAK_ELO` | Level ratings | Lab calibration matches (Beginner anchor; Alpha from research-28/29b) |
| `ENGINE_STATS` | Tactics "Engine games" shares | r7: 19,751 decided games of classic Gray (nn7) vs itself |
| `LEVEL_STATS` (+ `ext`) | Tactics "Games at your level" | 2.15 lab, the 2.16 Gray's own games per step |
| `CLIMB_BASE` | Missed wins, gifts, slips per 10 games by tier | 2.16 lab, Gray games at each rank's level (not human data) |
| `GRAY_TILT` | Gray's phase strength offsets by tier | 2.15 lab phase profiles |
| `STYLE` table | Play-style fit | 2.15 lab (`research/r215/fit.json`) |
| `PUZZLE_DATA`, card examples | Puzzles and Tactics examples | Mined from engine games, verified by the solver |
| Top play | Alpha Max self-play stats | 2.15 lab (`research/top-play.json`); **not in the app** (see §12) |

## 9. The code

### 9.1 Shape

- **One file:** `boop/index.html` holds everything: CSS, the JavaScript app, the engine source, the base64 WebAssembly and network weights, and all data (~1.9 MB). No build step, no framework, no dependencies beyond Google Fonts (Fredoka headings, Atkinson Hyperlegible body).
- **Around it:** `sw.js` (service worker; its `VERSION` must change on every release), `manifest.webmanifest`, `icons/`, `about.html`, `README.md`, `CHANGELOG.md`.
- **Single-file copy:** `boop.html` is the same app without the PWA lines (index.html's head lines 7–15 and the service-worker registration at the end). It's used for in-chat previews and the claude.ai artifact; the source of truth is `boop/index.html`.
- **Main classes and modules:** `BoardView` (board drawing and animation), `Puzzle` (lessons and puzzles), `Play` (all play modes, review, rank card, Your games), `TeachGame` (Rules), plus the worker managers in §5.6.
- **Conventions:**
  - Comments tag changes with the version that made them (`// 2.17: …`), which is the easiest way to find recent work.
  - Moves come from `genMoves(s)` in a fixed canonical order (square, then kitten or cat, then graduation choice); `mkey(m)` is a move's key.
  - The engine code must stay identical between the page and the workers (the workers are built from the page's own source).

### 9.2 Storage

localStorage only, keys prefixed `boop-` and versioned (`-v1`): games, reviews, rank, skill, settings, lessons, puzzles, my puzzles, families, daily, links, plus small UI conveniences (filters, subtabs). Every read is wrapped in try/catch and the app works without storage. Never rename a key without a migration. Backup and restore in Settings covers all of it.

### 9.3 Moving house (3.0)

`MOVE = {to: null}` is the hook that will move players' data to the new domain (booptool.com) when 3.0 ships: the old page forwards data in the URL hash. Leave it null until then.

## 10. How work gets done

### 10.1 Making a change

1. Work on a branch from `main`. Edit `boop/index.html`. Tag new code comments with the version you're building.
2. Test at phone width (390 px), in light and dark themes, and with reduced motion. Take screenshots (Playwright, device "iPhone 13") and look at them. Max judges changes from screenshots, so send before/after images.
3. Run the checks in `boop/_dev/tests` (both must pass):
   - `node boop/_dev/tests/fast_checks.js`
   - `python3 boop/_dev/tests/ui_checks.py`
4. Add a line for players to `boop/_dev/NEXT.md`, the running notes for the next release (it lives on the next-release branch). The release text is written from it.

### 10.2 Releasing

Max decides when to release; fixes are batched until he asks. Releases follow the **boop-release** skill (a Claude skill that holds a repo-scoped GitHub token; never print, copy or store the token anywhere else):

1. **Version:** `major.minor` (2.17 → 2.18). `APP_VERSION` in `index.html` and `VERSION='boop-X.Y'` in `sw.js` must match; the skill's `bump_version.py` updates both and adds the CHANGELOG entry.
2. **Bundle:** the files in `boop/` (not `_dev/`), checked with `ui_checks.py --bundle` on the zip.
3. **Release text:** a short description (<50 characters), PR title `vX.Y: …`, PR description (one-sentence summary, bullets for players, a line for testers), commit message (title, blank line, wrapped bullets).
4. **Pull request** from `release/vX.Y` to `main`, authored as `boop.tool release <maxhoward@users.noreply.github.com>`. Nothing goes live until Max merges. GitHub Pages serves `main`.

The repo also hosts Max's other projects (Noodletaire, hexadurdle, protocol). Don't touch them, and keep the service worker's cache cleanup limited to `boop-` caches.

### 10.3 The lab

Heavy research (calibration matches, self-play, network training, mining puzzles) runs on Max's PC (RTX 4080 Super, 24-core i9) in Claude Code, in the folder `boop-lab` on his desktop, not in chat sessions (2 cores, no GPU). The pattern:

1. Write a **lab job prompt** (`boop/_dev/lab/claude-code-*.md`): why, the exact steps, sample sizes and confidence targets (strength checks are 50% ± 2 over 2,000 games per tier), where to write results (`logs/research-*.md`, `research/*.json`), and "don't change the app".
2. Give the lab the exact build as `boop-NNN.html`; research loads it as a module with `mkmod.js`, so it uses exactly the code that ships.
3. Max runs it (often overnight) and the lab writes a report. Read the report critically before integrating: check its assumptions against the code. (In 2.16 the report misread `CLIMB_BASE` as human data, because the brief described it badly.)
4. Paste the numbers in by hand, switch features on, run the checks, and say in the release which numbers changed.

Past jobs are in `boop/_dev/lab/`; the background plan for Gray's play style is `boop/_dev/plans/plan-human-gray.md`.

## 11. Working with Max

- **Options menus only for real choices.** When asking, give the context first (in a message), then a short menu with a recommended option. Don't end replies with a bare "go on?"
- **Show, don't tell:** screenshots and short summaries over long explanations.
- **He mostly works from his phone** in chat and values instant previews. Keep replies scannable.
- **He batches fixes** and asks for a release when ready. Don't bump versions outside a release.
- **He pushes back on wording and design.** Treat his notes as design direction, and explain trade-offs plainly when you disagree.
- **Testers:** Tommy (feature ideas, bug reports with screenshots). Jeff (OrneryOstrich) discusses research.

## 12. Open threads

As of 2.17 (December 2026):

- **2.18 so far:** work continues on branch `next/2.18`; its `boop/_dev/NEXT.md` lists what's in it (so far, a fix for the folded rank card after a game).
- **Loop job** (`boop/_dev/lab/claude-code-216-loops.md`), waiting for Max's PC:
  - Fit `LOOPS.pen` and the deep levels' contempt (13% of games at Hard and above hit the move cap).
  - Fit the depth blend for levels 3–6 (replaces the planned Platinum kitten-phase fix).
  - Check the idle-edge filter's strength impact.
  - Add contempt to Alpha (44% of Alpha Max self-play games were two-position shuffles).
  - Then switch the passing features on.
- **Top-play source:** Alpha Max stats disagree with the engine stats on 24 cards (e.g. fewer disarmed wins, more gap and bed wins). Kept out of Tactics until Alpha stops looping; then add as a fourth stats source.
- **Plateaus:** Platinum and Master barely tilt by phase (the late shift is capped at −1.5); Iron's late game didn't weaken. The depth blend should help Platinum.
- **Contender setups:** extra setup shapes beyond the three in Tactics were previewed and dropped in 2.16; Max may revisit with a better framing.
- **3.0:** online play with friends by link (turn-based, a small Cloudflare Worker as the move mailbox, no strangers), moving to booptool.com, and a ground-up rebuild spec in `boop/_dev/plans/boop-3.0-prompt.md`.
- **Research backlog:** reading Gray's evaluation network for move explanations; benchmarking Alpha Max against other public boop engines.

## 13. Glossary

| Term | Meaning |
|---|---|
| Gray | The AI opponent, at any level |
| Orange | The player |
| x / step | Gray's strength on the ladder (−2 … 12) |
| Tier / division / stars | Visible rank: Iron … Top Cat, III–I, stars per division |
| Phase | Kitten phase / middle / late (§3.11) |
| Threat | An empty square where your next cat makes three cats in a row |
| Forced | Every reply checked by the solver |
| Win in N | N of your moves including the winning one |
| Finish | How the winning cat lands: End extension, Push-in, Backed gap |
| Shape | Open pair, Corner, V, Wedge (grid rows) |
| Reason | Disarmed, Patch, Wall (grid columns) |
| Two fronts | Two threats far apart, sharing no cat |
| The Y | A V · Patch with a stem past the tip |
| Setup | A move that creates a win-in-2 position |
| Bridge | In a win in 3, the link from Gray's forced answer to your win in 2 |
| Defense names | Push both, Block the crossing, Plug the other hole, Counterattack |
| Graduation in 2 | Forcing a graduation the way a win in 2 forces a win |
| Idle edge move | Edge placement with no knock-off, threat or block |
| Gift / slip / missed win | Mistake types (§3.12) |
| Key moment / swing | Highlighted moves in review |
| Play style (`STYLE`) | Gray's human-like settings since 2.16 |
| Lab | Research runs on Max's PC |
| r7 | The 2.7 engine-games dataset behind `ENGINE_STATS` |
