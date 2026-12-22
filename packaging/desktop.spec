"""Run PyInstaller from the repository root."""
from pathlib import Path
import sys

root = Path(SPECPATH).parent
mac = sys.platform == "darwin"
windows = sys.platform == "win32"
analysis = Analysis(
    [str(root / "run.py")],
    pathex=[str(root)],
    datas=[(str(root / "commands/odus/odus.py"), "commands/odus"),
           (str(root / "commands/odus/LICENSE"), "commands/odus"),
           (str(root / "LICENSE"), ".")],
    excludes=["PIL"],
)
pyz = PYZ(analysis.pure)


def executable(name, console):
    return EXE(
        pyz, analysis.scripts, [], exclude_binaries=True, name=name, console=console,
        icon=str(root / "commands-logo.png") if windows else None,
        target_arch="universal2" if mac else None, upx=False,
    )


binaries = [executable("Commands", False)]
if windows:
    # Redirect the console worker through private pipes and CREATE_NO_WINDOW.
    binaries.append(executable("CommandsEngine", True))
dist = COLLECT(*binaries, analysis.binaries, analysis.datas, name="Commands", upx=False)
if mac:
    app = BUNDLE(dist, name="Commands.app", icon=str(root / "commands-logo.png"),
                 bundle_identifier="com.arthwarrior3201.commands",
                 info_plist={"CFBundleShortVersionString": "1.2.0", "CFBundleVersion": "1.2.0",
                             "NSHighResolutionCapable": True})

