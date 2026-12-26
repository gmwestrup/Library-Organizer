#!/usr/bin/env python3
"""
Build the files for a GitHub release of Library Organizer.

    python tools/build_release.py                # version from docker/app.py
    python tools/build_release.py --tag v2.1.1   # what the release workflow runs

Checks first, and stops with a clear message if anything is off:
  * docker/app.py and windows/app.py carry the same VERSION
  * the tag (if given) is "v" + that VERSION
  * docs/CHANGELOG.md has a "## v<VERSION>" section (the release notes)
  * the files both editions share are identical

Then writes, into dist/:
  Library-Organizer-v<VERSION>-windows.zip   the Windows edition as Python files
  (the standalone .exe is built by tools/build_exe.py on Windows)
  Library-Organizer-v<VERSION>-docker.zip    the Docker/NAS edition (compose files + app)
  SHA256SUMS.txt                             checksums of both zips
  release-notes.md                           the CHANGELOG section + download/install notes

Uses only the Python standard library, so it runs the same on your PC and
on GitHub's release runner.
"""
import argparse
import hashlib
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("GITHUB_REPOSITORY", "gmwestrup/Library-Organizer")
IMAGE = "ghcr.io/" + REPO.split("/")[0].lower() + "/library-organizer"

SHARED = ["core.py", "app.py", "enrich.py", "ai.py", "dedupe.py", "authors.py", "library_db.py",
          "requirements.txt", "templates/index.html"]
# images only need to exist in both editions: two copies of the same picture
# can differ in embedded metadata without looking any different
SHARED_IMAGES = ["static/icon.svg", "static/icon-small.svg", "static/icon-16.png",
                 "static/icon-32.png", "static/icon-192.png"]
SKIP_DIRS = {"__pycache__", ".pytest_cache"}
SKIP_FILES = {".DS_Store", "Thumbs.db", "desktop.ini"}
# extra files every package carries
EXTRAS = [("LICENSE", "LICENSE"), ("NOTICE.md", "NOTICE.md"),
          ("docs/licenses/library-manager-LICENSE.txt", "licenses/library-manager-LICENSE.txt")]


def fail(msg):
    print(f"\nRELEASE CHECK FAILED: {msg}\n", file=sys.stderr)
    sys.exit(1)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def version_of(rel):
    m = re.search(r'^VERSION\s*=\s*"([^"]+)"', read(rel), re.M)
    if not m:
        fail(f"no VERSION = \"...\" line in {rel}")
    return m.group(1)


def changelog_section(version):
    text = read("docs/CHANGELOG.md")
    heads = list(re.finditer(r"^## v(\S+)[^\n]*$", text, re.M))
    for i, h in enumerate(heads):
        if h.group(1) == version:
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            title = h.group(0)[3:].strip()
            return title, text[h.end():end].strip()
    fail(f"docs/CHANGELOG.md has no '## v{version}' section. Add one (it becomes the "
         "release notes), commit it, then tag again.")


def files_under(folder):
    base = os.path.join(ROOT, folder)
    for d, dirs, files in os.walk(base):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        for f in sorted(files):
            if f in SKIP_FILES or f.endswith((".pyc", ".pyo")):
                continue
            full = os.path.join(d, f)
            yield full, os.path.relpath(full, base).replace(os.sep, "/")


def make_zip(path, top, edition_folder, extras):
    # fixed timestamps: the same source always gives the same zip
    stamp = (2026, 1, 1, 0, 0, 0)
    n = 0
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def add(src, arc):
            nonlocal n
            info = zipfile.ZipInfo(f"{top}/{arc}", date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o644 & 0xFFFF) << 16
            with open(src, "rb") as fh:
                z.writestr(info, fh.read())
            n += 1
        for full, rel in files_under(edition_folder):
            add(full, rel)
        for src, arc in extras:
            add(os.path.join(ROOT, src), arc)
    return n


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", help="the git tag being released, e.g. v2.1.1")
    ap.add_argument("--out", default="dist", help="output folder (default: dist)")
    args = ap.parse_args()

    # ---- checks ---------------------------------------------------------
    v_docker, v_windows = version_of("docker/app.py"), version_of("windows/app.py")
    if v_docker != v_windows:
        fail(f"docker/app.py says {v_docker} but windows/app.py says {v_windows}")
    version = v_docker
    if args.tag and args.tag != f"v{version}":
        fail(f"the tag is {args.tag} but the app says VERSION = \"{version}\". "
             f"Either tag v{version}, or change VERSION in both app.py files to match "
             f"{args.tag.lstrip('v')}, commit, and tag again.")
    for rel in SHARED:
        a, b = os.path.join(ROOT, "docker", rel), os.path.join(ROOT, "windows", rel)
        if not (os.path.isfile(a) and os.path.isfile(b)):
            fail(f"{rel} is missing from docker/ or windows/")
        with open(a, "rb") as fa, open(b, "rb") as fb:
            if fa.read() != fb.read():
                fail(f"docker/{rel} and windows/{rel} differ - both editions must ship the same file")
    for rel in SHARED_IMAGES:
        for ed in ("docker", "windows"):
            if not os.path.isfile(os.path.join(ROOT, ed, rel)):
                fail(f"{ed}/{rel} is missing")
    title, notes = changelog_section(version)
    prerelease = "-" in version

    # ---- packages -------------------------------------------------------
    out = os.path.join(ROOT, args.out) if not os.path.isabs(args.out) else args.out
    os.makedirs(out, exist_ok=True)
    name = f"Library-Organizer-v{version}"
    built = []
    for edition, extra in (("windows", []), ("docker", [("docs/INSTALL.md", "INSTALL.md")])):
        path = os.path.join(out, f"{name}-{edition}.zip")
        n = make_zip(path, f"{name}-{edition}", edition, EXTRAS + extra)
        built.append(path)
        print(f"  {os.path.basename(path)}: {n} files, {os.path.getsize(path) / 1024:.0f} KB")
    with open(os.path.join(out, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as fh:
        for p in built:
            fh.write(f"{sha256(p)}  {os.path.basename(p)}\n")

    # ---- release notes --------------------------------------------------
    dl = f"https://github.com/{REPO}/releases/download/v{version}"
    body = f"""{notes}

---

## Download

| Edition | File | How to run it |
|---|---|---|
| **Windows program** | [`{name}.exe`]({dl}/{name}.exe) | **Easiest.** Download and double-click. Nothing to install. (Windows may warn about an unknown publisher the first time: *More info → Run anyway*.) |
| **Windows (Python)** | [`{name}-windows.zip`]({dl}/{name}-windows.zip) | Unzip, double-click `install-requirements.bat` once, then `LibraryOrganizer.pyw`. Needs Python 3.10+. |
| **Docker / NAS** | [`{name}-docker.zip`]({dl}/{name}-docker.zip) | Unzip on the NAS, edit the volume paths in `docker-compose.yml`, then `docker compose up -d`. Full guide: `INSTALL.md` in the zip. |
| **Docker image** | `{IMAGE}:{version}` | Or use the ready-made image: `docker pull {IMAGE}:{version}` (see `docker-compose.ghcr.yml`). |

**Upgrading:** your remembered decisions, settings and covers live in the data
folder (`/config` in Docker, `%LOCALAPPDATA%\\LibraryOrganizer` on Windows), not
in the app folder, so replacing the app files keeps them.

Checksums are in `SHA256SUMS.txt`. Full history: [CHANGELOG](https://github.com/{REPO}/blob/v{version}/docs/CHANGELOG.md).
"""
    with open(os.path.join(out, "release-notes.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    with open(os.path.join(out, "release-title.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(f"Library Organizer {title}\n")
    print(f"\nRelease v{version} ready in {os.path.relpath(out, ROOT)}/"
          + ("  (pre-release: the version has a '-' in it)" if prerelease else ""))
    print(f"  title: Library Organizer {title}")


if __name__ == "__main__":
    main()
