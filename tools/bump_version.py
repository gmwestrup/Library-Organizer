#!/usr/bin/env python3
"""Bump the version everywhere and roll the CHANGELOG, in one step.

    python tools/bump_version.py 2.1.3

Does this:
  * sets VERSION in docker/app.py and windows/app.py (both editions must
    always carry the same version)
  * turns the current "## [Unreleased]" notes in CHANGELOG.md into a new
    "## [2.1.3] - <today>" section, leaving an empty Unreleased above it
  * updates the compare/release links at the bottom of CHANGELOG.md

Then commit and push to main (GitHub Desktop). The Release workflow
(.github/workflows/release.yml) tests, builds and publishes release v2.1.3.
"""
import datetime
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION_FILES = ["docker/app.py", "windows/app.py"]

if len(sys.argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", sys.argv[1]):
    sys.exit("usage: python tools/bump_version.py X.Y.Z")
new = sys.argv[1]

cl = ROOT / "CHANGELOG.md"
text = cl.read_text(encoding="utf-8")

# check everything first, so a problem changes nothing
m = re.search(r"^## \[Unreleased\][^\n]*\n(.*?)(?=^## \[|^\[[^\]]+\]: |\Z)", text, flags=re.S | re.M)
if f"## [{new}]" not in text and (not m or not m.group(1).strip()):
    sys.exit("'## [Unreleased]' in CHANGELOG.md is empty. Write what changed under it "
             "first (### Added / ### Changed / ### Fixed), then run this again.\n"
             "Nothing was changed.")
for rel in VERSION_FILES:
    if not re.search(r'^VERSION = "[^"]+"', (ROOT / rel).read_text(encoding="utf-8"), flags=re.M):
        sys.exit(f"could not find the VERSION line in {rel}. Nothing was changed.")

for rel in VERSION_FILES:
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    s = re.sub(r'^VERSION = "[^"]+"', f'VERSION = "{new}"', s, count=1, flags=re.M)
    p.write_bytes(s.encode("utf-8"))
    print("updated", rel)

if f"## [{new}]" in text:
    print(f"CHANGELOG.md already has a [{new}] section - left alone")
else:
    today = datetime.date.today().isoformat()
    text = text.replace("## [Unreleased]", f"## [Unreleased]\n\n## [{new}] - {today}", 1)
    prev = re.search(r"^\[Unreleased\]: (\S+)/compare/v([\w.-]+)\.\.\.HEAD", text, flags=re.M)
    if prev:
        base, old = prev.group(1), prev.group(2)
        text = re.sub(r"^\[Unreleased\]: .*$",
                      f"[Unreleased]: {base}/compare/v{new}...HEAD\n"
                      f"[{new}]: {base}/compare/v{old}...v{new}",
                      text, count=1, flags=re.M)
    else:
        print("WARNING: no '[Unreleased]: .../compare/vX...HEAD' link at the bottom of "
              "CHANGELOG.md - links not updated")
    cl.write_bytes(text.encode("utf-8"))
    print(f"CHANGELOG.md: Unreleased notes moved to [{new}] - {today}")

print(f"\nNext: review the changes in GitHub Desktop, Commit to main, Push origin - "
      f"release v{new} is built automatically.")
