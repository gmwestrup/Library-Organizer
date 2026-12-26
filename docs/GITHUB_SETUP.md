# GitHub setup

The repository lives at <https://github.com/gmwestrup/Library-Organizer> and
is managed with GitHub Desktop.

- **Making a release** (version, changelog, tag, what GitHub builds for
  you): see [`RELEASING.md`](RELEASING.md).
- **CI** (`.github/workflows/ci.yml`) runs every test suite on each push to
  `main` and on pull requests, on Python 3.10 and 3.13.
- **Release** (`.github/workflows/release.yml`) runs when a `v*` tag is
  pushed.

## Repo page settings (once)

- **About** (⚙ on the repo front page): description *"Sort messy audiobook &
  ebook folders into clean Author/Series/Title libraries for Audiobookshelf
  and Calibre"*, topics `audiobookshelf`, `calibre`, `audiobooks`, `ebooks`,
  `self-hosted`, `docker`, `nas`.
- **Settings → General → Social preview**: upload `docs/branding/logo.png`.
- **Settings → Actions → General → Workflow permissions**: *Read and write*
  (needed by the Release workflow).

## Licensing note

Before charging for a bundled build, read `NOTICE.md`: audio tagging uses
mutagen (GPL-2.0), installed as a separate dependency, and that matters for
how a paid distribution may be packaged.

## Local git identity, on a new machine

```
git config --global user.name  "George Westrup"
git config --global user.email "you@example.com"
```
