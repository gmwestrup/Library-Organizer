# Contributing

Thanks for looking at this. Library Organizer's parser and matching rules
have been shaped almost entirely by real, messy libraries, and that is the
most valuable kind of contribution it can get.

## The single most useful thing you can do

Open a **Wrong match** issue with a real (anonymized) example the app gets
wrong. Concretely:

1. What the folder and file names actually looked like. Rename private
   details, but keep the *shape* exactly: number placement, separators,
   capitalization, brackets, extra words.
2. What the app produced (author / series / # / title, the confidence
   score, a duplicate group it made or missed, an author merge it suggested).
3. What it should have produced.

A plain-text listing of the folder (for example `dir /s /b` on Windows or
`find . -type f` on a NAS) is the best format, because it can go straight
into a test.

## Code contributions

- `docker/core.py` is the scanner and parser, plus copy/move. `enrich.py`
  measures audio, matches online and ranks covers. `dedupe.py` finds
  duplicates, `authors.py` groups author spellings, `ai.py` is the optional
  AI step, `library_db.py` stores remembered decisions. `app.py` is the
  Flask API and `templates/index.html` is the whole browser UI.
- **The Windows and Docker editions must stay byte-identical** for every
  shared file (`*.py`, `requirements.txt`, `templates/index.html`). Make
  the fix once and copy it to both folders. The smoke test fails if they
  differ.
- Add a test for any parser or matching change. The tests use plain
  asserts, so no extra tooling is needed:

  ```
  pip install -r requirements.txt
  python tests/test_smoke.py
  python tests/test_realworld_names.py
  python tests/test_pipeline.py
  python tests/test_move.py
  ```

  Include the case that was wrong **and** a case that must *not* change
  (two books that must not be grouped, two authors who must not merge).
  Parser fixes that "obviously work" have a habit of breaking an earlier case.
- CI runs all of these on Python 3.10 and 3.12 for every push and pull
  request.
- Add a line under `## [Unreleased]` in `CHANGELOG.md`. Don't change the
  version in a pull request; releases are made by the maintainer (see
  [RELEASING.md](RELEASING.md)).

## Hard invariants (a contribution must never break these)

- **Copy never modifies, moves or deletes a source file.** Only *Move*
  touches the source, and only for books the user approved.
- **Move is all-or-nothing per book:** if anything fails partway, every
  file already moved for that book is put back. Nothing outside the book's
  own folder is deleted except OS junk (`Thumbs.db`, `desktop.ini`,
  `.DS_Store`).
- **Nothing in the destination is overwritten silently.** An existing
  different copy is skipped, kept, set aside in `.replaced/`, or kept
  alongside, as the user chose. Identical files are never a conflict.
- **Your decisions win.** A field you edited is locked; no online match,
  AI answer or rescan may overwrite it.
- **Source priority:** a sidecar `metadata.opf` / `metadata.json` beats
  embedded tags, which beat folder and file names, which beat online
  guesses. That order was deliberate and hard-won.
- **Duplicate guards:** "Book 1" never pairs with "Book 2", different
  series positions never pair, and audiobooks never pair with ebooks.
- **Author guards:** "Jr." / "Sr." / "II" variants are never merged
  automatically; only names identical after normalization are pre-approved.
- **AI is optional and limited:** only books below the confidence threshold
  are sent, and generic titles ("Home", "The Game") need near-certain
  answers before they are applied.

## What NOT to send

- Anything that weakens an invariant above.
- Real library data, personal paths, NAS names, IP addresses, usernames,
  API keys or the contents of your data folder (`organizer.db`,
  `settings.json`) in the diff or in issue attachments.
- Large binary fixtures. A folder listing or a script that builds a small
  fake library (see `tests/test_pipeline.py`) is better.

## Questions / ideas

Open an issue. For a feature idea, a short description of the real
library problem it would solve helps more than a spec. This project grows
from actual library-organizing pain, not speculative features.
