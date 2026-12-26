#!/usr/bin/env python3
"""
Build the standalone Windows program: Library-Organizer-v<VERSION>.exe

One file, no Python needed on the PC that runs it. Double-click it and
Library Organizer starts and opens in the browser, exactly like
windows/LibraryOrganizer.pyw does.

    py tools\\build_exe.py            (or double-click windows\\build_exe.bat)

The Release workflow runs the same script on GitHub's Windows machine, so
the exe attached to a release is built exactly like your local one.
It also runs on Linux/macOS (producing a native binary), which is how the
bundling is tested without Windows.
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN = os.path.join(ROOT, "windows")


def version():
    with open(os.path.join(WIN, "app.py"), encoding="utf-8") as fh:
        m = re.search(r'^VERSION\s*=\s*"([^"]+)"', fh.read(), re.M)
    if not m:
        sys.exit("No VERSION line in windows/app.py")
    return m.group(1)


def main():
    v = version()
    sep = ";" if os.name == "nt" else ":"
    build = os.path.join(ROOT, "build", "exe")
    out = os.path.join(ROOT, "dist")
    os.makedirs(out, exist_ok=True)
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pyinstaller"])
    cmd = [
        sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile",
        "--name", "LibraryOrganizer",
        "--distpath", build, "--workpath", os.path.join(build, "work"), "--specpath", build,
        # the shared web app and everything it reads from disk
        "--paths", WIN,
        "--add-data", f"{os.path.join(WIN, 'templates')}{sep}templates",
        "--add-data", f"{os.path.join(WIN, 'static')}{sep}static",
        "--hidden-import", "app", "--hidden-import", "waitress",
        "--collect-submodules", "mutagen",
        # big optional extras that are never needed in the exe
        "--exclude-module", "faster_whisper", "--exclude-module", "av",
        "--exclude-module", "torch", "--exclude-module", "matplotlib",
    ]
    if os.name == "nt":
        cmd += ["--windowed", "--icon", os.path.join(WIN, "static", "icon.ico")]
    cmd.append(os.path.join(WIN, "LibraryOrganizer.pyw"))
    print("Building Library Organizer", v, "...")
    subprocess.check_call(cmd, cwd=ROOT)
    ext = ".exe" if os.name == "nt" else ""
    src = os.path.join(build, "LibraryOrganizer" + ext)
    dst = os.path.join(out, f"Library-Organizer-v{v}{ext}")
    shutil.copy2(src, dst)
    print(f"\nDone: {os.path.relpath(dst, ROOT)}  ({os.path.getsize(dst) / 1e6:.0f} MB)")
    return dst


if __name__ == "__main__":
    main()
