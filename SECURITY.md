# Security

## What this app can change

Library Organizer reads a source folder of audiobooks and ebooks and writes
a clean copy of it into a destination folder.

- **Copy (the default) never changes the source.** Files are copied, and
  only the *copies* get new folder names, `metadata.opf`, `metadata.json`,
  `cover.jpg`, and rewritten embedded tags and covers.
- **Move changes the source.** It moves only books you approved (confidence
  at or above your threshold, or ticked with ✓ Approve) out of the source,
  removes source folders it emptied, and then rewrites the tags of the
  moved files in their new place. Same drive: a rename. Other drive: copy,
  verify, then delete the original. If anything fails partway through a
  book, its files are put back.
- **The destination is never overwritten silently.** If a different copy of
  a book is already there, it is skipped by default; *replace* moves the old
  files to `.replaced/<date>/` instead of deleting them.
- **The app's own data** (remembered decisions, review plan, cover cache,
  settings including an AI key) lives in its data folder: `/config` in
  Docker, `%LOCALAPPDATA%\LibraryOrganizer` on Windows.

### Reduce the risk

- Start with **Copy**, and look at the result before you ever use Move.
- **Back up** the source before the first Move, or try Move on a small
  subfolder first (**Only the checked rows**).
- In Docker, mount the source **read-only** (`:ro`) unless you use Move.
  The app refuses to Move from a read-only source.
- **Stop other programs** that are writing to the same folders (an
  Audiobookshelf or Calibre scan, a sync tool, a downloader) while a copy
  or move runs.
- Every copy, move, skip and replace is in the journal (**Journal CSV**),
  so you can see exactly what happened.

## Network use

The app runs a small web server for its own browser interface:

- **Windows edition:** listens on `127.0.0.1:8765` only (this PC).
- **Docker edition:** listens on port `8765` on the host's network.

**There is no login.** Anyone who can reach the page can scan, copy and
move files in the mounted folders and see your settings. Keep it on your
home network and **never expose it to the internet** (no port forwarding,
no public reverse proxy). Use a VPN if you need it from outside.

Outgoing connections, made only during **Enrich** and **AI identify**:

- Book lookups: Audible's catalog API, Audnexus, Google Books and Open
  Library. They receive titles, author names, ISBNs and ASINs.
- Cover images from those services, or from an image URL you paste.
- **AI (optional, off until you set it up):** Anthropic, OpenAI, or your own
  OpenAI-compatible server (for example Ollama on your network). The AI is
  sent folder and file names, metadata and, if enabled, a transcript of the
  first seconds of an audiobook. Use a local model if you don't want that
  to leave your network.

Speech-to-text of audiobook intros (optional) runs locally; no audio leaves
your machine.

## Secrets

- An AI API key is stored in `settings.json` in the data folder, or read
  from the `ANTHROPIC_API_KEY` / `AI_API_KEY` environment variable. The web
  page only ever shows the last four characters.
- Don't commit or share your data folder, `settings.json` or `organizer.db`
  (they are in `.gitignore`), and anonymize folder listings before
  attaching them to an issue.

## Reporting a vulnerability

Please use GitHub's private reporting: **Security → Report a vulnerability**
on this repository. Include what you found and how to reproduce it. Please
don't open a public issue for security problems.
