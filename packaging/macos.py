"""Build the Commands macOS app, ZIP and DMG from the macOS release launcher."""
from pathlib import Path
import os
import plistlib
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
VERSION = "1.1.0"
NAME = "Commands"


def main():
    launcher = DIST / "commands-macos.command"
    if not launcher.is_file():
        raise SystemExit("Build the macOS launcher first.")
    with tempfile.TemporaryDirectory() as temp:
        build_app(launcher, Path(temp))


def build_app(launcher, work):
    app = work / f"{NAME}.app"
    contents = app / "Contents"
    resources = contents / "Resources"
    executables = contents / "MacOS"
    resources.mkdir(parents=True, exist_ok=True)
    executables.mkdir(parents=True, exist_ok=True)
    shutil.copy2(launcher, resources / launcher.name)
    (resources / launcher.name).chmod(0o755)
    entry = executables / NAME
    entry.write_text('#!/bin/sh\nexec /usr/bin/open -a Terminal "$(dirname "$0")/../Resources/commands-macos.command"\n')
    entry.chmod(0o755)
    with tempfile.TemporaryDirectory() as temp:
        iconset = Path(temp) / "AppIcon.iconset"
        iconset.mkdir()
        for base in (16, 32, 128, 256, 512):
            for scale in (1, 2):
                size = base * scale
                filename = f"icon_{base}x{base}" + ("@2x" if scale == 2 else "") + ".png"
                subprocess.run(["sips", "-z", str(size), str(size), str(ROOT / "commands-logo.png"), "--out", str(iconset / filename)], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(resources / "AppIcon.icns")], check=True)
    with (contents / "Info.plist").open("wb") as out:
        plistlib.dump({"CFBundleName": NAME, "CFBundleDisplayName": NAME, "CFBundleExecutable": NAME,
                       "CFBundleIdentifier": "com.arthwarrior3201.commands", "CFBundlePackageType": "APPL",
                       "CFBundleShortVersionString": VERSION, "CFBundleVersion": VERSION,
                       "CFBundleIconFile": "AppIcon", "LSMinimumSystemVersion": "11.0"}, out)
    subprocess.run(["xattr", "-cr", str(app)], check=True)
    subprocess.run(["codesign", "--force", "--sign", "-", str(app)], check=True)
    subprocess.run(["codesign", "--verify", "--strict", str(app)], check=True)
    local_app = DIST / app.name
    if local_app.exists():
        shutil.rmtree(local_app)
    subprocess.run(["ditto", str(app), str(local_app)], check=True)
    archive = DIST / f"{NAME}-macOS.app.zip"
    if archive.exists():
        archive.unlink()
    subprocess.run(["ditto", "-c", "-k", "--keepParent", str(app), str(archive)], check=True)
    with tempfile.TemporaryDirectory() as temp:
        staging = Path(temp)
        subprocess.run(["ditto", str(app), str(staging / app.name)], check=True)
        (staging / "Applications").symlink_to("/Applications")
        dmg = DIST / f"{NAME}.dmg"
        subprocess.run(["hdiutil", "create", "-ov", "-format", "UDZO", "-volname", NAME, "-srcfolder", str(staging), str(dmg)], check=True)
        subprocess.run(["hdiutil", "verify", str(dmg)], check=True)


if __name__ == "__main__":
    main()
