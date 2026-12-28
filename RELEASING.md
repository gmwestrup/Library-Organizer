# Releasing

Releases are automatic. Bump the version, push to `main`, and GitHub
Actions tests the code, builds the downloads, publishes the release and
creates the `vX.Y.Z` tag itself. **No manual tagging.**

Each release has these files attached:

| File | What it is |
|---|---|
| `Library-Organizer-vX.Y.Z.zip` | the whole project |
| `Library-Organizer-docker-vX.Y.Z.zip` | the Docker / NAS edition: app, compose files, `INSTALL.md` |
| `Library-Organizer-windows-vX.Y.Z.zip` | the Windows edition as Python files |
| `Library-Organizer-vX.Y.Z.exe` | the standalone Windows program (no Python needed), added a few minutes later |

Every zip opens into a folder named `Library-Organizer` (the version is in
the zip's file name, not the folder name). The release notes are the
matching section of `CHANGELOG.md`.

The Docker image is published at the same time:
`ghcr.io/gmwestrup/library-organizer:X.Y.Z`, `:X.Y` and `:latest`, for
Intel and ARM.

## Steps (GitHub Desktop)

1. As you work, write what changed under `## [Unreleased]` in
   `CHANGELOG.md` (`### Added` / `### Changed` / `### Fixed`).
2. When you're ready to release, run this in the repo folder (in GitHub
   Desktop: **Repository → Open in Command Prompt**):

   ```
   python tools/bump_version.py 2.1.3
   ```

   Patch (`2.1.3`) for fixes, minor (`2.2.0`) for new features, major
   (`3.0.0`) for big changes. It sets `VERSION` in `docker/app.py` and
   `windows/app.py`, moves the Unreleased notes into a new dated `[2.1.3]`
   section, and fixes the links at the bottom of the changelog.
3. Review the changes in GitHub Desktop, **Commit to main** (for example
   "Release 2.1.3"), then **Push origin**.
4. Open the **Actions** tab on GitHub. When the *Release* run is green,
   the release is under **Releases**. The Windows program and the Docker
   image follow a few minutes later (the *exe* job and the *Docker image*
   workflow).

## What the workflow checks

- `docker/app.py` and `windows/app.py` have the same `X.Y.Z` version
- all four test suites pass
- `CHANGELOG.md` has a non-empty section for that version (no notes, no
  release)

If release or tag `vX.Y.Z` already exists, the workflow does nothing, so
ordinary pushes are safe. You can also start it by hand from
**Actions → Release → Run workflow**.

The separate *CI* workflow runs the tests on Python 3.10 and 3.12 for every
push and pull request.

## If a release run fails

- **Red at "Read and check the version" or "Release notes":** the two
  versions differ, or the changelog section is missing or empty. Fix it,
  commit, push again.
- **Red at the tests:** fix the code, commit, push again.

A failed run publishes nothing, so there is nothing to undo; re-running is
safe (**Re-run all jobs**, or **Actions → Release → Run workflow**).

- **The release is there but the `.exe` or the Docker image is missing:**
  the release itself is fine. For the exe, open the run and **Re-run failed
  jobs**. For the image, **Actions → Docker image → Run workflow**, choose
  the tag `vX.Y.Z` under *Use workflow from*, and run it.

## One-time setup

- **Workflow permissions:** repo **Settings → Actions → General → Workflow
  permissions → Read and write permissions → Save**, so the Release
  workflow can create releases and start the Docker build.
- **After the first image is published:** your GitHub profile →
  **Packages → library-organizer → Package settings → Change visibility →
  Public**, so a NAS can pull the image without logging in.
