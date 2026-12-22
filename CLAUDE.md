# maxhoward.github.io

Max's GitHub Pages site. Each folder is its own project; change only the one you're working on.

## boop.tool (`boop/`)

Before any boop.tool work, read `boop/_dev/HANDBOOK.md`: the game theory and its vocabulary, how the app and its engines work, the checks to run, and how releases and lab research are done. Start work for the next release from the branch named there under "Open threads".

- The app is one file: `boop/index.html`. No build step.
- Checks: `node boop/_dev/tests/fast_checks.js` and `python3 boop/_dev/tests/ui_checks.py`. Both must pass.
- Releases go through the boop-release skill, and only when Max asks. Never bump the version otherwise.
- `boop/_dev/` is not published (GitHub Pages skips folders starting with `_`).
