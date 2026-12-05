# Noodletaire

Solitaire where the suits are secret word groups. It's dealt like Klondike, but the cards are words, and you can only stack words that belong to the same hidden group (Connections-style). Find every group of four to clear the table.

## Files
- `index.html`: the whole app (game, menus, shop, workshop, styles).
- `bank.js`: the category bank, generated from `tools/bank.txt`. Do not edit by hand.
- `sw.js`, `manifest.webmanifest`, `icons/`: offline support and "Install app".
- `tools/bank.txt`: every category, one per line. This is where new content goes.
- `tools/build_bank.py`: turns `bank.txt` into `bank.js`.

## Adding categories
1. Add lines to `tools/bank.txt` (the format is explained at the top of the file). List 6 or more words per category so decks vary.
2. `pip install wordfreq`, then from this folder run `python3 tools/build_bank.py`.
3. Read the warnings it prints, and bump `VERSION` in `sw.js`.

The build script works out every category each word could plausibly fit: categories that list it, plus rule categories (`___BALL`, hidden numbers, palindromes and so on) whose rule it passes, checked against a word-frequency list. The deck builder uses that to deal decks with exactly the red herrings asked for (none by default) and checks that each deck splits into its groups one way only.

## Tuning
Every number that controls rating, rewards, difficulty multipliers and shop prices is a "dial". Defaults are in `DIAL_DEFAULTS` in `index.html`. Testers can change dials live in Settings → Tuning dials; changes are saved on that device only.

## Updating
When you change `index.html` or `bank.js`, bump `APP_VERSION` in index.html (e.g. `1.0` → `1.1`) and set `VERSION` in sw.js to match (`noodletaire-1.1`), so installed copies drop the old cache. Installed copies pick up the new version the next time they're opened online.

## Sharing decks
Decks made in the workshop are shared as links (`…/noodletaire/?d=CODE`). The whole deck is packed into the link, so there's no server. Progress is saved in the browser on each device; Settings has a backup code for moving it.
