"""Smoke test the actual desktop executable in an isolated profile."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

with tempfile.TemporaryDirectory() as profile:
    executable = Path(sys.argv[1]).resolve()
    env = dict(os.environ, XDG_CONFIG_HOME=profile)
    settings = Path(profile) / "commands/appearance.json"
    app = subprocess.Popen([executable], env=env, cwd=profile, start_new_session=True)
    try:
        for _ in range(100):
            if settings.exists() or app.poll() is not None:
                break
            time.sleep(.1)
        time.sleep(2)
        assert app.poll() is None and settings.exists(), "Desktop did not initialize"
        print("Active theme", json.loads(settings.read_text())["theme"])
    finally:
        if app.poll() is None:
            os.killpg(app.pid, signal.SIGTERM)
            try:
                app.wait(timeout=5)
            except subprocess.TimeoutExpired:
                app.kill()
                app.wait()
