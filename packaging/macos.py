"""Create and verify the universal desktop app and disk image on a Mac."""
from pathlib import Path
import shutil
import os
product = os.environ.get("DESKTOP_PRODUCT", "Commands")
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def main():
    DIST.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        run(sys.executable, "-m", "PyInstaller", "--noconfirm", "--distpath", work / "dist",
            "--workpath", work / "build", "packaging/desktop.spec")
        app = work / "dist" / (product + ".app")
        run("codesign", "--verify", "--deep", "--strict", app)
        run("lipo", app / "Contents/MacOS" / product, "-verify_arch", "x86_64", "arm64")
        run(app / "Contents/MacOS" / product, "--version")
        archive = work / (product + "-macOS.app.zip")
        run("ditto", "-c", "-k", "--keepParent", app, archive)
        staging = work / "image"
        staging.mkdir()
        (staging / "Applications").symlink_to("/Applications")
        app = app.rename(staging / app.name)
        image = work / (product + ".dmg")
        run("hdiutil", "create", "-format", "UDZO", "-volname", product, "-srcfolder", staging, image)
        run("hdiutil", "verify", image)
        for asset in (archive, image):
            shutil.copy2(asset, DIST / asset.name)
        if (DIST / app.name).exists():
            shutil.rmtree(DIST / app.name)
        run("ditto", app, DIST / app.name)


if __name__ == "__main__":
    main()
