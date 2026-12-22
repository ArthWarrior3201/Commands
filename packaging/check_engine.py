"""Check desktop communication and embedded Odus without system Python on PATH."""
from pathlib import Path
import json
import os
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as temp:
    env = dict(os.environ, APPDATA=temp, XDG_CONFIG_HOME=temp)
    env["PATH"] = os.path.join(os.environ["SystemRoot"], "System32") if os.name == "nt" else "/usr/bin:/bin"
    marker = "check-engine-"
    commands = ["echo session-ok", "odus version", "odus fast download-file https://example.org/test -n"]
    payload = marker + "\n" + "".join(json.dumps({"line": line}) + "\n" for line in commands)
    engine = Path(sys.argv[1]).resolve()
    result = subprocess.run([engine, "--engine"], cwd=temp, input=payload, text=True,
                            capture_output=True, encoding="utf-8", env=env, timeout=30)
    print(result.stdout, result.stderr)
    result.check_returncode()
    assert "Odus v1.2" in result.stdout and "session-ok" in result.stdout
    events = [json.loads(line[len(marker):]) for line in result.stdout.splitlines() if line.startswith(marker)]
    assert [data["code"] for data in events if data["kind"] == "done"] == [0, 0, 0]
