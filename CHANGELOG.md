# Changelog

All notable changes to Library Organizer are documented here. Both editions
(Windows and Docker/NAS) ship the same application files, so every entry
applies to both unless it says otherwise.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/). History
before 2.0 is in [`docs/CHANGELOG-v1.md`](docs/CHANGELOG-v1.md).

## [Unreleased]

### Added

- `SECURITY.md`: what the app changes on disk, what it sends over the
  network, and how to run it safely.
- Issue templates (bug report, feature request, and *Wrong match* for books
  the app identified or grouped wrongly) and a pull request template.
- `assets/workflow.svg` and `assets/example-output.svg`, shown in the README.
- `tools/bump_version.py`: sets the version in both editions and turns the
  Unreleased notes into a dated release section in one step.
- `tools/changelog_section.py`: prints one version's notes; used for the
  release notes.
- `.github/workflows/docker-publish.yml`: builds the Docker image for Intel
  and ARM and publishes it to `ghcr.io/gmwestrup/library-organizer`
  (`latest` from `main`, plus `X.Y.Z` and `X.Y` for each release).
- Smoke test checks that both editions carry the same version and that this
  changelog has a section for it, and includes cases that must never be
  grouped as duplicates or merged as one author.

### Changed

- Releases are now automatic: bump the version and push to `main`, and the
  Release workflow tests, builds the downloads and publishes the release
  itself. No manual tags. Each release has the whole project, the Docker
  edition and the Windows edition as zips that open into a folder named
  `Library-Organizer`, plus the Windows program (`.exe`).
- The changelog moved to `CHANGELOG.md` in Keep a Changelog format, and the
  release guide to `RELEASING.md`, both at the top of the repository.
- CI tests on Python 3.10 and 3.12.
- Example addresses in the app and docs use `192.168.x.x` and placeholder
  paths.

### Fixed

- Authors tab: a different author whose surname merely starts the same way
  ("Stephen Kingsley" next to "Stephen King") was grouped as a likely typo,
  and that also pulled the safe "King, Stephen" = "Stephen King" merge down
  to low confidence. Surnames must now be close themselves; real typos
  ("Sandersen", "Browne") are still grouped.

### Removed

- `tools/build_release.py`, `docs/RELEASING.md` and `docs/GITHUB_SETUP.md`
  (replaced by the Release workflow and `RELEASING.md`).

## [2.1.2] - 2026-12-25

### Added

- **Standalone Windows program.** Every release now includes
  `Library-Organizer-v<version>.exe`: one file, no Python needed, double-click
  to run. Build it yourself with `windows\build_exe.bat`.
- **Proper GitHub releases.** Pushing a `v*` tag runs the new Release
  workflow: all tests, a version / changelog check, then a GitHub Release
  with the .exe, `Library-Organizer-v<version>-windows.zip` (Python
  edition), `Library-Organizer-v<version>-docker.zip` and `SHA256SUMS.txt`,
  notes taken from this changelog, and the Docker image
  `ghcr.io/gmwestrup/library-organizer` (`:<version>` and `:latest`) for
  both Intel and ARM NAS boxes. `tools/build_release.py` and
  `tools/build_exe.py` build the same files locally; step-by-step guide in
  `docs/RELEASING.md`.

### Fixed

- The audio measuring tool (ffprobe) no longer flashes a console window
  when it runs from the Windows program.
- Edition-parity checks compare the code byte for byte, and only require the
  icon images to exist in both editions (copies of one image can differ in
  embedded metadata). This made CI fail after the icon was added.
- Changelog: merged a duplicated 2.0.1 entry.

## [2.1.1] - 2026-12-24

### Added

- New logo and app icon (a shelf of books under a headphone band, in the
  app's ink / brass / paper colours). Shown in the app header and the
  browser tab, and as the Windows status window / taskbar icon.
- `docs/branding/`: logo (light and dark, SVG + PNG), icon in every size
  from 16 to 1024 px, and `icon.ico`, with notes on where each is used.
- README opens with the logo.

### Changed

- Docker image now includes the `static/` folder.
- CI: tests run on Python 3.10 and 3.13 (GitHub's Ubuntu 26.04 runners
  no longer offer 3.9, which reached end of life in October 2025), using
  actions/checkout@v5 and actions/setup-python@v6. Python 3.10 or newer is
  now the stated minimum.

## [2.1.0] - 2026-09-26

### Added

- **Move mode.** Next to **5 Copy**, choose *move approved books*. Only
  approved books leave the source: confidence at or above your threshold,
  or ticked with the new **✓ Approve** button (per row, or *Approve* for
  all checked rows). Everything else stays behind, so the source becomes a
  to-do list of what still needs work.
  - Same drive: an instant rename (no copying, no extra space).
    Different drive: copy, verify, and only then delete the original.
  - All-or-nothing per book: if anything fails partway, every file already
    moved for that book is put back.
  - Leftover images / `.nfo` / `.txt` / old metadata in a folder no other
    book uses follow the book (as `original-…` on a clash); emptied source
    folders are removed. Only OS junk (`Thumbs.db`, `desktop.ini`,
    `.DS_Store`, NAS thumbnail folders) is ever deleted.
  - A read-only source (Docker `:ro`) is refused with a clear message.
  - Every move is in the journal (**Journal CSV**).
- **If a book is already in the destination** (Copy and Move):
  *skip it* (default; left where it is, filter *already in destination*),
  *keep the better copy*, *replace it* (old files set aside in
  `.replaced/<date>/`, never deleted), or *keep both* (numbered folder).
  Identical files are never a conflict: a move just removes the source copy.
- **Only the checked rows** option for Copy/Move.
- New filters: *approved (will be moved)*, *already in destination*.
- New test suite `tests/test_move.py` (rollback, cross-drive, read-only
  source, every conflict option), run in CI.

## [2.0.2] - 2026-09-26

### Fixed

- **Two different books loose in one folder could be merged into one.**
  In `Audiobooks/Andy Weir - Project Hail Mary (Unabridged) 32k.mp3` the
  bitrate `32k` was read as a part number, and every un-numbered file in the
  folder (here `Dennis E Taylor - For We Are Many.m4b`) was then attached to
  it, so one book's audio would have been copied into another's folder.
  Bitrate/size/codec tags are no longer part numbers, and a loose file that
  is a whole-book format or names its own author and title stays its own
  book. Bonus tracks, intros and real parts still group as before.
  Regression cases added to `tests/test_realworld_names.py`.
- The progress bar now clears when a task finishes (it stayed full).
- The book panel shows the online match as a percentage (it could read "1.05").
- Authors tab: when two spellings have the same number of books, the one
  most of the files' own tags and folders use is suggested (a single
  "Pierce Browne" folder no longer out-votes "Pierce Brown").
- README: screenshots of every tab.

## [2.0.1] - 2026-09-25

### Fixed

- **Browse... listed no drives on some PCs.** The picker checked every drive
  letter A–Z by touching it, and a disconnected mapped network drive can
  stall Windows for 20–30 s per letter. Drives now come from the Windows
  drive list, which never touches the drives.
- Opening a folder that doesn't answer (a dead network drive) now gives up
  after 10 s with a clear message instead of hanging.
- The picker has a path box: type or paste any path, including
  `\\server\share\folder` UNC paths, and press Go. Quoted paths pasted from
  Explorer's "Copy as path" work too.
- Errors show inside the picker instead of a pop-up; a "Loading..." line shows
  while a folder is being read.
- Windows: when running under Microsoft Store Python, the startup log now
  explains where the data folder really is (Store Python redirects AppData).

## [2.0.0] - 2026-09-25

### Added

Library Organizer now does everything its sibling tools did, and more, in
one app. Originals are still never touched; both editions still run
byte-identical files.

**New pipeline:** Scan → Enrich → AI identify → Clean up → Copy, with an
**Autopilot** button that runs every step except the copy.

- **Enrich:** audio probe (real duration, bitrate, codec, chapters; empty or
  unreadable files flagged *damaged* and held back from the copy); narrator,
  year, publisher, description, genres, ASIN and ISBN read from tags,
  sidecars and the epub OPF; the ebook's title/copyright page is read for an
  ISBN; online match against Audible (**length-aware**: the edition whose
  runtime matches your file wins), **Audnexus**, Google Books and Open
  Library, including exact lookups by ISBN/ASIN.
- **Covers:** every candidate (embedded, folder images, Audible, Audnexus,
  Google, Open Library) is measured and ranked by resolution and shape; the
  best is written as `cover.jpg` and embedded in the copied audio. Pick a
  different one, or paste an image URL, in the book's detail panel.
- **Confidence score** (0-100) per book from how well independent sources
  agree; filter *low confidence* to review only what needs it.
- **AI identify** (optional): Claude, or any OpenAI-compatible endpoint
  (Ollama, LM Studio). Only uncertain books are sent, with all the evidence;
  answers are cached against the files' content; confident answers apply,
  the rest wait as suggestions you can accept with one click. Optional local
  speech-to-text of audiobook intros (`faster-whisper`).
- **Duplicates tab:** identical files (content fingerprint, even renamed),
  same ASIN/ISBN, same or similar title, same author + running time (from
  ABS Duplicate Finder). "Book 1" never pairs with "Book 2"; audiobooks
  never pair with ebooks. Recommended keeper scored on format, bitrate,
  chapters, cover and part count; epub + mobi + pdf of one book are
  **merged** into one folder for Calibre.
- **Authors tab:** variant clustering from calibre-author-cleanup (accents,
  initials, "Last, First", typos), with "Jr." kept apart on purpose.
- **Decisions database** (from calibre-library-cleaner): your edits, author
  merges, skips, duplicate and format-merge decisions are stored against the
  files' content and re-applied on every rescan. Copy journal exportable as CSV.
- **Richer output:** `metadata.opf` and `metadata.json` now carry narrator,
  ASIN/ISBN, year, publisher, genres, description and the cover; embedded
  tags gain year, genre, description, ASIN/ISBN and cover art.
- Copy holds back damaged books and books still missing an author or title
  (both switchable), plus an optional minimum confidence.
- Data folder: `/config` (Docker) or `%LOCALAPPDATA%\LibraryOrganizer`
  (Windows). A v1 plan file is picked up automatically.

- New `tests/test_realworld_names.py` and `tests/test_pipeline.py`
(the whole pipeline end to end with online services and AI mocked, real
audio via ffmpeg). CI runs all three suites on Python 3.9 and 3.12.

### Fixed

- `clean_author("Neil Gaiman & Terry Pratchett")` returned "Terry Pratchett
  Neil Gaiman" — co-authors now give the primary author. `Smith, John, Jr.`
  → John Smith Jr. (was "Smith").
- `THE MARTIAN by andy weir` and `LAST RITES by Ozzy Osbourne
  (Audiobook)(Nonfiction)` now parse; `Stand by Me` is not "by" author "Me".
- Release and encoder junk stripped: `[MAM]`, `[bitsearch.to]`, `128k`,
  `{465mb}`, `mono vbr`, `stereo lame`, `Full Audiobook`, `audiobook_…_full`.
  Only leading tags and trailing junk runs are removed, so `11.22.63`,
  `1984` and `[Dune] …` survive.
- `The Three-Body Problem` no longer becomes author "The Three".
- `Stephen King Collection`, `Isaac Asimov Complete Works` → the author.
- `Unknown`, `Various`, `Various Authors` folders are never authors.
- `George Orwell/1984/` is a title, not a year folder.
- Library-wide pass: junk values ("calibre", "Unknown") cleared; `Title -
  Author` swaps fixed using the authors the rest of the library knows;
  narrators filed as authors flagged (and fixed when an online match
  confirms who narrated).

[Unreleased]: https://github.com/gmwestrup/Library-Organizer/compare/v2.1.2...HEAD
[2.1.2]: https://github.com/gmwestrup/Library-Organizer/compare/v2.1.1...v2.1.2
[2.1.1]: https://github.com/gmwestrup/Library-Organizer/compare/v2.1.0...v2.1.1
[2.1.0]: https://github.com/gmwestrup/Library-Organizer/releases/tag/v2.1.0
[2.0.2]: https://github.com/gmwestrup/Library-Organizer/blob/v2.1.0/docs/CHANGELOG.md
[2.0.1]: https://github.com/gmwestrup/Library-Organizer/blob/v2.1.0/docs/CHANGELOG.md
[2.0.0]: https://github.com/gmwestrup/Library-Organizer/blob/v2.1.0/docs/CHANGELOG.md
