"""Launch the desktop app, the background shell, or the existing CLI."""
import sys
from pathlib import Path


def launch():
    if sys.argv[1:2] == ["--engine"]:
        from commands.desktop_engine import main
        return main()
    if len(sys.argv) == 1 or sys.argv[1] in ("--desktop", "ssh"):
        from commands.desktop import main
        return main()
    if Path(sys.executable).stem.lower() == "odus":
        from commands.odus.odus import main
        return main(sys.argv[1:])
    from commands.__main__ import main
    return main(sys.argv[2:] if sys.argv[1] == "--cli" else sys.argv[1:])


if __name__ == "__main__":
    sys.exit(launch())
