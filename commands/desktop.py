"""The standalone Commands window. Keep Tk on the main thread and the session in a child."""
from datetime import datetime
import json
import os
from pathlib import Path
import queue
import secrets
import signal
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, filedialog

from . import ui
from .remote import RemoteWindow
from .sites import Pairing

APP = "Odus" if Path(sys.executable).stem.lower() == "odus" else "Commands"
from .sky import PALETTES, Sky, selected_theme, themes


def engine_command():
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable)
        if os.name == "nt":
            exe = exe.with_name("CommandsEngine.exe")
        return [str(exe), "--engine"]
    return [sys.executable, "-u", str(Path(__file__).resolve().parents[1] / "run.py"), "--engine"]


class Workspace:
    def __init__(self, root):
        self.root = root
        root.title(APP)
        root.geometry("1010x680")
        root.minsize(780, 540)
        self.font = {"win32":"Segoe UI", "darwin":"Helvetica Neue"}.get(sys.platform, "DejaVu Sans")
        self.mono = {"win32":"Consolas", "darwin":"Menlo"}.get(sys.platform, "DejaVu Sans Mono")
        self.actions = []
        self.history = []
        self.index = 0
        self.cwd = Path.home()
        self.busy = True
        self.process = None
        self.events = queue.Queue()
        self.marker = secrets.token_hex(24)
        self.sidebar = tk.Frame(root, width=218)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.brand = tk.Canvas(self.sidebar, height=76, highlightthickness=0)
        self.brand.pack(fill="x")
        self.heading("SESSIONS")
        self.button(self.sidebar, "＋  SSH connection", lambda: RemoteWindow(self)).pack(fill="x", padx=12)
        self.pairing = Pairing(root)
        self.button(self.sidebar, "Website access", self.pairing.toggle).pack(fill="x", padx=12)
        self.heading("QUICK ACTIONS")
        for label, line in [("Install an app", "odus install "), ("Download file", 'odus download-file ""'),
                            ("View speed limits", "odus managers"), ("Command guide", "help")]:
            self.button(self.sidebar, label, lambda line=line: self.fill(line)).pack(fill="x", padx=12, pady=1)
        if sys.platform.startswith("linux"):
            self.button(self.sidebar, "Odus ToolKit", lambda: self.fill("odus install otk")).pack(fill="x", padx=12)
        self.heading("RECENT")
        self.recent = tk.Listbox(self.sidebar, height=3, activestyle="none", selectmode="browse",
                                 highlightthickness=0, bd=0, font=(self.mono, 12), exportselection=False)
        self.recent.pack(fill="both", expand=True, padx=21, pady=(0,14))
        self.recent.bind("<<ListboxSelect>>", self.recall)
        self.main = tk.Frame(root)
        self.main.pack(fill="both", expand=True)
        self.bar = tk.Frame(self.main)
        self.bar.pack(fill="x", padx=22, pady=(15, 12))
        self.title = tk.Label(self.bar, text="Workspace", font=(self.font, 17, "bold"))
        self.title.pack(side="left")
        self.selector = tk.Frame(self.bar)
        self.selector.pack(side="right")
        self.sky = Sky(self.main, self.font)
        self.sky.pack(fill="x", padx=22)
        self.row = tk.Frame(self.main)
        self.row.pack(fill="x", padx=22, pady=(12, 8))
        self.folder = self.button(self.row, "", self.choose_folder)
        self.folder.pack(side="left")
        self.button(self.row, "Clear", self.clear).pack(side="right")
        self.status = tk.Label(self.row, text="Starting…", font=(self.font, 12, "bold"))
        self.status.pack(side="right", padx=12)
        self.composer = tk.Frame(self.main, highlightthickness=1)
        self.composer.pack(side="bottom", fill="x", padx=22, pady=(12, 20))
        self.arrow = tk.Label(self.composer, text="❯", font=(self.mono, 18, "bold"))
        self.arrow.pack(side="left", padx=(15, 8))
        self.run = self.button(self.composer, "Run ↵", self.submit)
        self.run.pack(side="right", padx=8, pady=8)
        self.entry = tk.Entry(self.composer, bd=0, highlightthickness=0, font=(self.mono, 15))
        self.entry.pack(fill="x", expand=True, side="left", padx=(0,10))
        self.entry.bind("<Return>", self.submit)
        self.entry.bind("<Up>", lambda _: self.navigate(-1))
        self.entry.bind("<Down>", lambda _: self.navigate(1))
        self.entry.bind("<Tab>", self.complete)
        self.entry.bind("<Escape>", lambda _: self.fill(""))
        self.output = tk.Text(self.main, wrap="char", font=(self.mono, 13), bd=0,
                              highlightthickness=0, padx=16, pady=14, spacing3=4, state="disabled")
        self.output.pack(fill="both", expand=True, padx=22)
        root.bind("<Control-l>", lambda _: self.clear())
        root.bind("<Command-k>" if sys.platform == "darwin" else "<Control-k>", lambda _: self.clear())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.theme = None
        self.choices = []
        self.check_clock()
        self.write("Choose a quick action or enter a command below.\n", "muted")
        self.write("Tab completes a command. Use ↑ and ↓ to browse history.\n", "muted")
        self.start()
        self.poll()
        self.entry.focus_set()
        if len(sys.argv) > 1 and sys.argv[1] == "ssh":
            RemoteWindow(self, " ".join(sys.argv[1:]))

    def button(self, parent, label, action):
        item = tk.Label(parent, text=label, font=(self.font, 13), cursor="hand2", takefocus=1,
                        anchor="w", padx=10, pady=8, highlightthickness=1)
        item.bind("<Button-1>", lambda _: action())
        item.bind("<Return>", lambda _: action())
        item.bind("<space>", lambda _: action())
        item.bind("<Enter>", lambda _: item.configure(bg=self.line))
        item.bind("<Leave>", lambda _: self.style_buttons())
        self.actions.append(item)
        return item

    def heading(self, text):
        tk.Label(self.sidebar, text=text, font=(self.font, 10, "bold")).pack(
            anchor="w", padx=21, pady=(20, 9))

    def style_buttons(self):
        for item in self.actions:
            bg = self.panel
            fg = "#edf3fa"
            if item is self.run or (item.master is self.selector and item["text"] == self.theme):
                bg, fg = self.accent, "#09151b"
            item.configure(bg=bg, fg=fg, highlightbackground=bg, highlightcolor=self.accent)

    def check_clock(self):
        now = datetime.now()
        saved = ui.load_json("appearance.json", {}).get("theme") if self.theme is None else self.theme
        available = themes(now)
        current = selected_theme(saved, now)
        if self.theme != current or self.choices != available:
            self.apply_theme(current, available)
        self.root.after(500, self.check_clock)

    def apply_theme(self, name, choices):
        self.theme, self.choices = name, choices
        try:
            ui.save_json("appearance.json", {"theme": name})
        except OSError:
            pass
        self.bg, self.panel, self.line, self.accent, self.muted = PALETTES[name]
        for child in self.selector.winfo_children():
            self.actions.remove(child)
            child.destroy()
        for choice in choices:
            self.button(self.selector, choice, lambda choice=choice:
                        self.apply_theme(choice, choices)).pack(side="left", padx=2)
        for widget in (self.root, self.main, self.bar, self.row, self.selector, self.title, self.status):
            widget.configure(bg=self.bg)
        self.title.configure(fg="#f4f7ff")
        self.status.configure(fg=self.accent)
        for widget in (self.sidebar, self.brand, self.composer, self.arrow, self.entry, self.output, self.recent):
            widget.configure(bg=self.panel)
        for child in self.sidebar.winfo_children():
            if isinstance(child, tk.Label):
                child.configure(bg=self.panel, fg=self.muted)
        self.composer.configure(highlightbackground=self.accent)
        self.arrow.configure(fg=self.accent)
        for widget in (self.entry, self.output):
            widget.configure(fg="#f3f6ff", insertbackground=self.accent, selectbackground=self.line)
        self.recent.configure(fg=self.muted, selectbackground=self.line, selectforeground="#ffffff")
        self.output.tag_configure("muted", foreground=self.muted)
        self.output.tag_configure("command", foreground=self.accent, font=(self.mono, 13, "bold"), spacing1=10)
        self.output.tag_configure("error", foreground="#ff8b93")
        self.brand.delete("all")
        colors = {"Rainbow": ("#fd809c", "#ffdb87", "#93cdff"), "Hacker": ("#299a5d","#5bee98","#b8ffd1"),
                  "Christmas": ("#f05e64","#fff2db","#91ebc7")}[name]
        for i, color in enumerate(colors):
            y = 28 + i*8
            self.brand.create_line(24, y, 46-i*4, y, width=5, fill=color, capstyle="round")
        self.brand.create_text(62, 36, anchor="w", text=APP, font=(self.font, 20, "bold"), fill="#f4f7ff")
        self.sky.name = name
        self.sky.draw()
        self.style_buttons()

    def start(self):
        options = dict(cwd=self.cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding="utf-8", errors="replace", bufsize=1)
        if os.name == "nt":
            options["creationflags"] = subprocess.CREATE_NO_WINDOW
        else:
            options["start_new_session"] = True
        self.process = subprocess.Popen(engine_command(), **options)
        self.send(self.marker)
        threading.Thread(target=self.read_output, args=(self.process,), daemon=True).start()

    def read_output(self, process):
        for line in process.stdout:
            self.events.put((process, line))
        self.events.put((process, None))

    def send(self, line):
        self.process.stdin.write(line + "\n")
        self.process.stdin.flush()

    def poll(self):
        for _ in range(150):
            try:
                process, line = self.events.get_nowait()
            except queue.Empty:
                break
            if process is not self.process:
                continue
            if line is None:
                self.status.configure(text="Session ended")
                self.run.configure(text="Restart")
                self.busy = False
            elif line.startswith(self.marker):
                event = json.loads(line[len(self.marker):])
                if event["kind"] == "exit":
                    self.close()
                    return
                self.handle(event)
            else:
                self.write(ui.strip_ansi(line))
        self.root.after(35, self.poll)

    def handle(self, data):
        kind = data["kind"]
        if kind == "consent":
            approved = messagebox.askyesno("Odus • Permission", data["question"], parent=self.root,
                                            icon="warning", default="no")
            self.send("approve" if approved else "decline")
        elif kind == "clear":
            self.clear()
        elif kind == "complete":
            if self.entry.get() == data["line"]:
                self.show_matches(data)
        elif kind in ("ready", "done"):
            self.busy = False
            self.run.configure(text="Run ↵")
            self.cwd = Path(data["cwd"])
            label = str(self.cwd)
            self.folder.configure(text="▸  " + (label if len(label) <= 38 else "…" + label[-37:]))
            if kind == "ready":
                self.history = data["history"]
                self.refresh_history()
                status = "Ready"
            else:
                status = ("Done" if not data["code"] else f"Exit {data['code']}") + f" · {data['duration']:.2f}s"
            self.status.configure(text=status, fg="#ff8b93" if data.get("code") else self.accent)
            self.entry.focus_set()

    def show_matches(self, data):
        def select(value):
            self.fill(data["line"][:data["start"]] + value)
        options = data["options"]
        if len(options) == 1:
            select(options[0][1])
        elif options:
            menu = tk.Menu(self.root, tearoff=False)
            for label, value in options:
                menu.add_command(label=label, command=lambda value=value: select(value))
            menu.tk_popup(self.entry.winfo_rootx(), self.entry.winfo_rooty())

    def complete(self, _):
        if not self.busy and self.process.poll() is None:
            self.send(json.dumps({"complete": True, "line": self.entry.get()}))
        return "break"

    def fill(self, line):
        self.entry.delete(0, "end")
        self.entry.insert(0, line)
        self.entry.icursor(len(line)-1 if line.endswith('""') else "end")
        self.entry.focus_set()

    def navigate(self, step):
        self.index = min(len(self.history), max(0, self.index + step))
        self.fill(self.history[self.index] if self.index < len(self.history) else "")
        return "break"

    def refresh_history(self):
        self.index = len(self.history)
        self.recent.delete(0, "end")
        for line in reversed(self.history[-60:]):
            self.recent.insert("end", line)

    def recall(self, _):
        chosen = self.recent.curselection()
        if chosen:
            self.fill(self.recent.get(chosen[0]))

    def choose_folder(self):
        if self.busy:
            return
        folder = filedialog.askdirectory(initialdir=self.cwd, parent=self.root)
        if folder:
            self.fill('cd "' + folder + '"')
            self.submit()

    def write(self, text, tag=""):
        self.output.configure(state="normal")
        self.output.insert("end", text, tag)
        if int(self.output.index("end-1c").split(".")[0]) > 6000:
            self.output.delete("1.0", "1001.0")
        self.output.see("end")
        self.output.configure(state="disabled")

    def clear(self):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")

    def submit(self, event=None):
        if self.busy:
            if event is None and self.run["text"] == "Stop":
                self.terminate()
                self.write("Stopped. Starting a fresh session.\n", "muted")
                self.start()
            return
        if self.process.poll() is not None:
            self.busy = True
            self.start()
            return
        line = self.entry.get().strip()
        if not line:
            return
        if line.split()[0].lower() == "ssh" or [w.lower() for w in line.split()[:2]] == ["odus", "ssh"]:
            RemoteWindow(self, line.split(None, 1)[1] if line.lower().startswith("odus ") else line)
            self.entry.delete(0, "end")
            return
        self.busy = True
        self.status.configure(text="Running", fg=self.accent)
        self.run.configure(text="Stop")
        self.write("❯  " + line + "\n", "command")
        if not self.history or self.history[-1] != line:
            self.history.append(line)
        self.refresh_history()
        self.entry.delete(0, "end")
        self.send(json.dumps({"line": line}))

    def terminate(self):
        if self.process and self.process.poll() is None:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.process.pid)],
                               creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True)
            else:
                try:
                    os.killpg(self.process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass

    def close(self):
        self.pairing.stop()
        self.terminate()
        self.root.destroy()


def main():
    if sys.platform == "darwin":
        os.environ["PATH"] += ":/opt/homebrew/bin:/usr/local/bin:" + str(Path.home()/".local/bin")
    root = tk.Tk()
    workspace = Workspace(root)
    if os.name != "nt":
        signal.signal(signal.SIGTERM, lambda *_: root.after_idle(workspace.close))
    root.mainloop()
    return 0

