<p align="center"><img src="docs/branding/logo.png" alt="Library Organizer" width="560"></p>

[![CI](https://github.com/gmwestrup/Library-Organizer/actions/workflows/ci.yml/badge.svg)](https://github.com/gmwestrup/Library-Organizer/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/gmwestrup/Library-Organizer?color=C2913A&label=release)](https://github.com/gmwestrup/Library-Organizer/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-1B2733)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Status: active](https://img.shields.io/badge/status-active-2E7D32)](CHANGELOG.md)

[![Docker](https://img.shields.io/badge/Docker-NAS%20ready-2496ED?logo=docker&logoColor=white)](docs/INSTALL.md)
[![Windows](https://img.shields.io/badge/Windows-desktop%20edition-0078D4?logo=windows&logoColor=white)](windows/README.md)
[![Audiobookshelf](https://img.shields.io/badge/Audiobookshelf-ready-C2913A)](https://www.audiobookshelf.org/)
[![Calibre](https://img.shields.io/badge/Calibre-ready-8DA3B5)](https://calibre-ebook.com/)
[![AI optional](https://img.shields.io/badge/AI-Claude%20%7C%20Ollama%20(optional)-D97757)](#optional-extras)
[![Originals untouched](https://img.shields.io/badge/originals-never%20modified-2E7D32)](#how-it-works)

Point it at a messy folder of audiobooks and ebooks. It works out what every
book really is, finds the duplicates, fixes the author names, finds the best
covers, and **copies** everything into a clean library:

```
Author/
  Series/
    Title/
      the book files, cover.jpg, metadata.opf, metadata.json
```

That layout, with those files, is exactly what
[Audiobookshelf](https://www.audiobookshelf.org/) and
[Calibre](https://calibre-ebook.com/) want, so everything imports correctly
the first time. With **Copy** your originals are never changed, moved, or deleted; **Move** takes only the books you've approved.

![How it works: a messy folder goes through Scan, Enrich, optional AI identify and Clean up; you review, then Copy or Move into a clean Author/Series/Title library.](assets/workflow.svg)

## How it works

Press **Autopilot**, or run the steps yourself. Nothing is copied until you
press Copy.

| Step | What happens |
|---|---|
| **1 Scan** | Finds every book and names it from every clue it carries: sidecar `metadata.opf` / `metadata.json`, embedded tags, folder structure, file names. Strips torrent and encoder junk (`[MAM]`, `128k {465mb}`, `(Unabridged)`), joins disc and part folders into one book, and fixes Title/Author swaps using the authors the rest of your library already knows. |
| **2 Enrich** | Measures the audio (real length, bitrate, chapters; flags empty or unreadable files), reads narrator/year/ASIN/ISBN from the files, reads an ebook's title and copyright page for its ISBN, then matches online. For audiobooks the match is **length-aware**: the Audible edition whose runtime matches *your* file wins. Gathers every cover it can find and picks the best one. |
| **3 AI identify** | Optional. Only books still uncertain after step 2 are sent to Claude (or a local model like Ollama), with all the evidence. Can also *listen* to the first 90 seconds of an audiobook, where the narrator usually reads out the title and author. |
| **4 Clean up** | **Duplicates:** identical files (even renamed), same ASIN/ISBN, same or similar title, same author and running time. A recommended keeper is picked for you; epub + mobi + pdf of one book are merged into one folder. **Authors:** "King, Stephen" and "Stephen  King" are merged automatically; likely typos like "Stephen Kng" are grouped for a one-click merge. |
| **5 Copy / Move** | Copies into the clean structure and writes the reviewed metadata everywhere: `metadata.opf`, `metadata.json`, `cover.jpg`, and the tags and cover *inside* the copied audio files and epubs. Or **moves** only the books you've approved, so the source is left holding just the books that still need work. |

Every book gets a **confidence score** (0-100) from how well its sources
agree. Filter the table by *low confidence* to see exactly what needs your
eyes; everything else can go straight through.

![Example: the review table with confidence scores, a narrator fixed, a duplicate skipped, a generic title left for you, a damaged file held back, and the folder written for one book with its cover, metadata.opf and metadata.json.](assets/example-output.svg)

![The Books tab after Autopilot: covers, narrators, real running times, confidence scores, and where each book will be filed. Purple rows are possible duplicates.](docs/images/screenshot-books.png)

## A quick tour

**Every book has a detail panel.** Pick a different cover from every
candidate found (embedded, folder image, Audible, Google, Open Library) or
paste an image URL; see the best online match and its runtime; edit any
field. Whatever you change is remembered.

![Detail panel for one book: ranked cover candidates with their sizes and sources, the best online match, and editable metadata.](docs/images/screenshot-details.png)

**Duplicates are caught before they reach your server**, with the reason
for each match and a recommended keeper already selected: here a renamed
identical copy of *The Martian*, and a low-bitrate MP3 of *Project Hail
Mary* next to the better M4B.

![Duplicates tab: two groups, each showing why it matched, format, size, length, bitrate, cover, a quality score, and the recommended copy to keep.](docs/images/screenshot-dupes.png)

**Author variants are grouped for one-click merging.** When the book counts
tie, the spelling most of your files' tags and folders use is suggested.

![Authors tab: "Pierce Browne" grouped with "Pierce Brown" as a likely typo, with "Pierce Brown" suggested as the name to keep.](docs/images/screenshot-authors.png)

**AI & Settings**: choose Claude or a local model, how confident a book must
be before it's trusted, and whether to listen to audiobook intros.

![AI and Settings tab: AI provider and model, confidence thresholds, the speech-to-text option, and counts of remembered decisions.](docs/images/screenshot-settings.png)

*Screenshots use a small demo library with invented cover art.*

## Copy or move

**Copy** (the default) never touches your originals.

**Move approved books** takes only the books you're happy with out of the
source: those at or above your confidence threshold, or ones you've ticked
with **✓ Approve**. What's left in the source is exactly what still needs
work. Moves on the same drive are instant renames; across drives each file
is copied, verified, and only then deleted. If anything fails partway
through a book, its files are put back. In Docker, Move needs the source
mounted read-write (no `:ro`).

If a book is **already in the destination**, you choose: skip it, keep the
better copy, replace it (the old files are set aside in `.replaced`, not
deleted), or keep both.

## How matching works

- **Naming a book.** Each source is read separately: sidecar
  `metadata.opf` / `metadata.json`, embedded tags, the folder path, the
  folder name, the file name. They are used in that order of trust, and the
  confidence score rises when independent sources agree. Release and
  encoder junk is stripped first; only leading tags and trailing junk runs
  are removed, so titles such as `11.22.63` and `1984` survive.
- **Online match.** Candidates from Audible, Audnexus, Google Books and Open
  Library are scored on title and author similarity. An ISBN or ASIN match
  is exact; for audiobooks, a runtime within 3% of your file adds weight and
  a big runtime difference takes it away. Generic titles (`Home`, `The
  Game`, `Book One`) need corroboration before they count.
- **Duplicates.** Books are grouped when their files are identical (content
  fingerprint, so renamed copies are caught), share an ASIN or ISBN, have the
  same or a very similar title by the same author, or are audiobooks by the
  same author with the same running time (within about 0.05%). Guards:
  numbers in titles must match, series positions must match, and an
  audiobook never pairs with an ebook. The suggested keeper is scored on
  format, bitrate, chapters, cover and number of parts.
- **Authors.** Names are compared after removing accents and punctuation,
  collapsing initials (`J. R. R.` = `JRR`) and turning `Last, First` around.
  Identical results merge automatically; close spellings are offered for one
  click; `Jr.` / `Sr.` variants are never merged on their own; and when two
  spellings have the same number of books, the one your files' own tags and
  folders use is suggested.

## It remembers

Every edit you make, every author merge, every duplicate decision is stored
against the **content** of the files, in a small database in the data folder.
Rescan next month, rename the folders, add more messy downloads: your
decisions are re-applied automatically and only new questions are shown.

## What it catches

A few real examples it handles (the test suite has many more):

| Messy | Clean |
|---|---|
| `THE MARTIAN by andy weir.m4b` in `New folder (3)/` | Andy Weir / The Martian |
| `[MAM] Dean Koontz - Watchers (2021) 64k/` | Dean Koontz / Watchers |
| `Kate Reading - The Way of Kings/` (the *narrator* filed as author) | Brandon Sanderson / The Stormlight Archive / The Way of Kings, narrated by Kate Reading |
| `Dune - Frank Herbert.mobi` | Frank Herbert / Dune (merged with the epub) |
| `unsorted/book_00417.epub`, metadata says "Unknown" by "calibre" | ISBN found on its copyright page: Isaac Asimov / Foundation |
| `Weir, Andy/Project Hail Mary/` and `Audiobooks/Andy Weir - Project Hail Mary (Unabridged).mp3` | one book; the better copy is kept |
| `Neil Gaiman & Terry Pratchett` | author folder Neil Gaiman |
| a 0-byte `The Stand.mp3` | flagged *damaged* and held back |

And it knows when *not* to guess: a book called just `Home` with no other
evidence is never matched to a random book called *Home*.

## Two editions, one app

| | Windows | Docker / NAS |
|---|---|---|
| Runs | on your PC, opens in your browser (`127.0.0.1:8765`) | on your NAS, next to the files (`NAS-IP:8765`) |
| Setup | Python + `install-requirements.bat` | `docker compose up -d` |
| Best for | libraries on your PC or an attached drive | big libraries already on a NAS: copying runs at disk speed |

Both editions run the byte-identical application files. See
[`windows/README.md`](windows/README.md) and [`docs/INSTALL.md`](docs/INSTALL.md).

## Install

Download the latest version from **[Releases](https://github.com/gmwestrup/Library-Organizer/releases/latest)**:
`Library-Organizer-vX.Y.Z.exe` for a PC (just double-click it, nothing to
install), `...-docker.zip` for a NAS, or use the ready-made
Docker image `ghcr.io/gmwestrup/library-organizer` with
[`docker/docker-compose.ghcr.yml`](docker/docker-compose.ghcr.yml).

From the files in this repository:

**Windows** (Python 3.10 or newer from python.org)
```
cd windows
py -m pip install -r requirements.txt
py LibraryOrganizer.pyw
```
Or double-click `windows\install-requirements.bat` once, then
`windows\LibraryOrganizer.pyw`. The page opens at `http://127.0.0.1:8765`.

**Docker / NAS** (edit the volume paths in the compose file first)
```
cd docker
sudo docker-compose -f docker-compose.ghcr.yml up -d        # ready-made image
sudo docker-compose -f docker-compose.build.yml up -d --build   # or build it yourself
```
Then open `http://<nas-ip>:8765`. Full guide, including Portainer:
[`docs/INSTALL.md`](docs/INSTALL.md).

## Usage

1. **Source** (Browse...): the messy folder. **Destination**: an empty
   folder for the clean library, not inside the source.
2. Press **Autopilot**. It scans, enriches, merges identical author
   spellings, asks the AI about uncertain books (if you set it up) and
   resolves duplicates with the suggested keeper. It never copies.
3. Review: click the *low confidence* count at the top, fix or **✓ Approve**
   each book, and check the **Duplicates** and **Authors** tabs.
4. Press **5 Copy**, or choose *move approved books* first and press
   **5 Move**.
5. Point Audiobookshelf or Calibre (*Add books → from folders, one book per
   folder*) at the destination.

To try it safely, point Source at one subfolder first, or use **Only the
checked rows**.

## Safety

- **Copy never changes your originals.** Only the copies get new names,
  metadata files and rewritten tags.
- **Move** only takes approved books, puts a book's files back if anything
  fails, and refuses a read-only source. Back up before your first Move.
- **Nothing in the destination is overwritten silently.** A different copy
  already there is skipped by default; *replace* sets the old files aside
  in `.replaced/`.
- **The web page has no login.** Keep it on your home network and never
  expose it to the internet.
- Book lookups go to Audible, Audnexus, Google Books and Open Library; AI is
  off until you set it up, and can be a local model.

Details: [SECURITY.md](SECURITY.md).

## Optional extras

- **AI** (AI & Settings tab): an Anthropic API key (Claude Haiku is the
  default and costs very little per book), or any OpenAI-compatible endpoint:
  a local **Ollama** or LM Studio keeps everything on your network for free.
  Only uncertain books are sent, answers are cached, and a per-run cap
  guards the cost.
- **Listen to intros:** `pip install faster-whisper` (Windows) or build the
  Docker image with `WITH_WHISPER=1`. Runs locally on the CPU; no audio
  leaves your machine.
- **ffmpeg** gives the most accurate audio measurements. The Docker image
  includes it; on Windows it's optional.

## Where things are kept

| | Windows | Docker |
|---|---|---|
| Data folder | `%LOCALAPPDATA%\LibraryOrganizer` | `/config` volume |
| `organizer.db` | your remembered decisions, lookup cache, copy journal | |
| `organizer-plan.json` | the current review table (survives restarts) | |
| `settings.json` | AI settings, including your API key | |
| `covers/` | downloaded / extracted cover candidates | |

Back up the data folder along with your other configs. **Journal CSV**
(Books tab) exports every copy, skip and merge, source to destination.

## Tests

```
pip install -r requirements.txt
python tests/test_smoke.py            # versions, changelog, edition parity, parser, must-not-match cases
python tests/test_realworld_names.py  # real-world naming cases through the full scanner
python tests/test_pipeline.py         # the whole pipeline end to end (online + AI mocked)
python tests/test_move.py             # Move mode, rollback, "already in destination" options
```

## Contributing and security

Real examples the app gets wrong are the most useful contribution: open a
**Wrong match** issue. See [CONTRIBUTING.md](CONTRIBUTING.md) for the rules
every change must keep, and [SECURITY.md](SECURITY.md) to report a security
problem privately.

## Changelog and releases

What changed in each version: [CHANGELOG.md](CHANGELOG.md). How a release
is made (bump the version, push, GitHub builds the rest):
[RELEASING.md](RELEASING.md).

## Credits

Library Organizer v2 folds in the author's earlier tools
[calibre-author-cleanup](https://github.com/gmwestrup/calibre-author-cleanup) and
[abs-duplicate-finder](https://github.com/gmwestrup/abs-duplicate-finder), adopts a
few ideas from [calibre-library-cleaner](https://github.com/gmwestrup/calibre-library-cleaner)
(which remains its own separate tool), and borrows ideas, word lists and real-world test cases from
[deucebucket/library-manager](https://github.com/deucebucket/library-manager)
(MIT). Metadata from Audible, [Audnexus](https://audnex.us), Google Books and
Open Library. See [`NOTICE.md`](NOTICE.md).

## License

MIT, see [LICENSE](LICENSE). Audio tagging uses
[mutagen](https://github.com/quodlibet/mutagen) (GPL-2.0), installed as a
separate dependency; see `NOTICE.md` for what that means for redistribution.
