# Making a release

A release is one **tag** pushed from GitHub Desktop. GitHub does the rest:
the **Release** workflow (`.github/workflows/release.yml`) tests the code,
builds the download files, writes the release page from the CHANGELOG, and
publishes the Docker image. Nothing is uploaded by hand.

What a finished release contains:

| | |
|---|---|
| `Library-Organizer-vX.Y.Z.exe` | the standalone Windows program: no Python needed |
| `Library-Organizer-vX.Y.Z-windows.zip` | the Windows edition as Python files |
| `Library-Organizer-vX.Y.Z-docker.zip` | the Docker/NAS edition: app, compose files, `INSTALL.md` |
| `SHA256SUMS.txt` | checksums of both zips |
| release notes | the `## vX.Y.Z` section of `docs/CHANGELOG.md`, plus download and upgrade notes |
| `ghcr.io/gmwestrup/library-organizer:X.Y.Z` | the Docker image (and `:latest`), for Intel and ARM NAS boxes |

---

## One-time setup

1. **After the first release** has run, make the Docker image public, or the
   NAS can't pull it without logging in: your GitHub profile → **Packages** →
   **library-organizer** → **Package settings** → **Change visibility** →
   **Public**. Under **Manage Actions access**, make sure
   **Library-Organizer** is listed with **Write**. You only do this once.
2. Optional, for a tidy repo page: repo **Settings → General → Social
   preview** → upload `docs/branding/logo.png`; and on the repo front page,
   the ⚙ next to **About** → add a description and the topics
   `audiobookshelf`, `calibre`, `audiobooks`, `ebooks`, `self-hosted`,
   `docker`, `nas`.

---

## Every release

### 1. Set the version (two files)

In **both** `docker/app.py` and `windows/app.py`:

```python
VERSION = "2.1.2"
```

Use the usual pattern: `2.1.2` for fixes, `2.2.0` for new features,
`3.0.0` for big changes. A dash makes a test release: `2.2.0-beta1`
becomes a **pre-release** and doesn't replace what NAS users get from
`:latest`.

### 2. Write the changelog entry

At the top of `docs/CHANGELOG.md`, under the intro paragraph:

```markdown
## v2.1.2 — short summary of the release

- What changed, in plain words.
- Another change.
```

The heading must be `## v` + the exact version. Everything under it, down
to the next `## v`, becomes the release notes, and the text after the dash
becomes the release title.

### 3. Check it locally (optional, but catches mistakes before GitHub does)

In a Command Prompt in the repo folder:

```
py tools\build_release.py
```

It checks the two versions match and the changelog section exists, then
builds the zips into `dist\` exactly as the release will (that folder is
ignored by git). Unzip one and look if you like.

To build and try the .exe too, double-click `windows\build_exe.bat`. It
puts `Library-Organizer-vX.Y.Z.exe` in the same `dist\` folder.

### 4. Commit and push (GitHub Desktop)

1. Summary: `v2.1.2` (or something descriptive) → **Commit to main**.
2. **Push origin**.
3. Wait for the CI tick on github.com (**Actions** tab) to go green.

### 5. Tag it (GitHub Desktop)

Tag the commit that has *all* your changes in it, after pushing. A tag runs
the workflows inside the commit it marks, so a tag made on an older commit
doesn't build anything new.

1. **History** tab → right-click the commit you just pushed →
   **Create Tag…**
2. Name: `v2.1.2` (the letter `v` + the version, exactly) → **Create Tag**.
3. **Push origin** again. GitHub Desktop sends the tag with it (the button
   shows it as an extra item to push).

### 6. Watch it publish

On github.com → **Actions** → **Release**. In about five minutes:

- **build** ✓ — tests passed, zips made.
- **release** ✓ — the release page exists, with both zips.
- **exe** ✓ — the Windows program was built, test-started, and attached.
- **docker** ✓ — the image is on ghcr.io.

Open **Releases** on the repo page to see it. The **Release** badge at the
top of the README updates by itself.

---

## When something goes wrong

**The Release workflow fails at "Check version and build".** Its log says
exactly why: the tag doesn't match `VERSION`, the two `app.py` files
disagree, or there's no changelog section. Fix the files, commit, push,
then move the tag (below).

**The tests fail.** Same as CI: fix, commit, push, move the tag.

**Moving a tag to a newer commit.** GitHub Desktop can't move a tag, so
delete and re-create it:

1. github.com → the repo → **Releases** → **Tags** → the tag → ⋯ →
   **Delete** (and delete the draft release if one was made).
2. In a Command Prompt in the repo folder: `git tag -d v2.1.2`
3. Create the tag again on the right commit (step 5).

**The release is fine but the exe or docker job failed.** The zips are
already published; only the program or the image is missing. Fix the cause
(usually step 1 of the one-time setup), then **Actions → Release → Run
workflow**, enter the tag (e.g. `v2.1.2`), and run. An existing release is
updated, not duplicated.

**I want to change the release notes.** Click ✏ (Edit) on the release
page and change them there. (Re-running the workflow rebuilds the notes from
the changelog *as it was in the tagged commit*, so a later changelog edit
only shows up in the next release.)
