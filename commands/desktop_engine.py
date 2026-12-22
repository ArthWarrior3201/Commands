"""Persistent shell behind the desktop window. All command output travels over pipes."""
import json
import os
import threading
import queue
import sys

from . import api, backends, ui
from .shell import Shell, ExitShell


def main():
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout.reconfigure(line_buffering=True)
    marker = sys.stdin.readline().strip()
    if not marker:
        return 1

    def event(kind, **fields):
        print("\n" + marker + json.dumps(dict(kind=kind, **fields)), file=sys.__stdout__, flush=True)

    requests = queue.Queue()
    answers = queue.Queue()
    prompt_lock = threading.Lock()

    def receive():
        for line in sys.stdin:
            if line.strip() in ("approve", "decline"):
                answers.put(line.strip())
            else:
                requests.put(json.loads(line))
        answers.put("decline")
        requests.put(None)

    def consent(question):
        with prompt_lock:
            event("consent", question=question)
            return answers.get() == "approve"

    reader = threading.Thread(target=receive, daemon=True)
    reader.start()

    os.environ["NO_COLOR"] = "1"
    backends.desktop_prompt = consent
    shell = Shell(interactive=True)
    shell.api = api.start_server(shell)
    event("ready", cwd=os.getcwd(), history=shell.history[-500:])
    while (request := requests.get()) is not None:
        line = request["line"]
        if request.get("complete"):
            start, options = shell.complete(line, len(line))
            event("complete", line=line, start=start, options=options[:50])
            continue
        try:
            if line.lower() in ("cls", "clear"):
                event("clear")
                code = 0
            else:
                code = shell.run_line(line, record=True)
        except ExitShell as exc:
            event("exit")
            return exc.code
        except Exception as exc:
            ui.say(str(exc))
            code = 1
        event("done", code=code, cwd=os.getcwd(), duration=shell.last_duration)
    return 0

