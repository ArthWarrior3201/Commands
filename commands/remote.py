"""Independent SSH session, with credentials held only during login."""
import base64
import codecs
import hashlib
from pathlib import Path
import queue
import shlex
import threading
import tkinter as tk
from tkinter import messagebox, filedialog

import paramiko
from . import ui


class RemoteWindow:
    def __init__(self, workspace, line="ssh"):
        self.app = workspace
        self.window = tk.Toplevel(workspace.root, bg=workspace.bg)
        self.window.title("SSH  •  Remote workspace")
        self.window.geometry("740x510")
        self.window.protocol("WM_DELETE_WINDOW", self.close)
        self.events = queue.Queue()
        self.client = paramiko.SSHClient()
        self.channel = None
        self.closed = threading.Event()
        self.key = ""
        self.fields = {}
        form = tk.Frame(self.window, bg=workspace.bg)
        form.pack(fill="x", padx=18, pady=16)
        for col, (label, size) in enumerate([("Host", 23), ("Port", 6), ("User", 14), ("Password / key passphrase", 22)]):
            tk.Label(form, text=label, bg=workspace.bg, fg=workspace.muted).grid(row=0,column=col,sticky="w")
            field = tk.Entry(form, width=size, bg=workspace.panel, fg="white", insertbackground="white",
                             relief="flat", show="•" if col == 3 else "")
            field.grid(row=1,column=col,padx=(0,8),ipady=6,sticky="ew")
            self.fields[label] = field
        self.host, self.port, self.user, self.secret = self.fields.values()
        self.port.insert(0,"22")
        try:
            args = shlex.split(line)[1:]
            if "-p" in args:
                index = args.index("-p")
                value = int(args[index+1])
                self.port.delete(0,"end")
                self.port.insert(0,str(value))
                del args[index:index+2]
            if args:
                user, _, host = args[0].rpartition("@")
                self.host.insert(0,host)
                self.user.insert(0,user)
        except (IndexError, ValueError):
            pass
        self.key_button = tk.Button(form, text="Select key…", command=self.pick)
        self.key_button.grid(row=2,column=0,sticky="w",pady=(10,0))
        self.connect = tk.Button(form,text="Connect",command=self.login)
        self.connect.grid(row=2,column=3,sticky="e",pady=(10,0))
        self.secret.bind("<Return>",lambda _: self.login())
        self.output = tk.Text(self.window, font=(workspace.mono,13), bg=workspace.panel, fg=workspace.accent,
                              relief="flat", padx=12,pady=12, state="disabled")
        bar = tk.Frame(self.window,bg=workspace.bg)
        bar.pack(side="bottom",fill="x",padx=18,pady=16)
        self.input = tk.Entry(bar,bg=workspace.panel,fg="white",insertbackground="white",font=(workspace.mono,14),
                              relief="flat", state="disabled")
        self.input.pack(side="left",fill="x",expand=True,ipady=8)
        self.input.bind("<Return>",self.send)
        tk.Button(bar,text="Send",command=self.send).pack(side="left",padx=6)
        tk.Button(bar,text="Interrupt",command=lambda:self.send(interrupt=True)).pack(side="left")
        self.output.pack(fill="both",expand=True,padx=18)
        self.poll()

    def pick(self):
        self.key = filedialog.askopenfilename(parent=self.window) or ""
        self.key_button.config(text=Path(self.key).name[:22] or "Select key…")

    def login(self):
        if not self.host.get() or not self.user.get() or not self.port.get().isdigit():
            messagebox.showerror("SSH","Enter the host, port and username.",parent=self.window)
            return
        self.connect.config(state="disabled",text="Connecting…")
        args = [field.get() for field in self.fields.values()]
        self.secret.delete(0,"end")
        threading.Thread(target=self.session,args=(*args,self.key),daemon=True).start()

    def missing_host_key(self, client, hostname, key):
        fingerprint = base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip("=")
        answer = queue.Queue()
        self.events.put(("verify",(f"Trust {hostname}?\nVerify this host fingerprint first.\nSHA256:{fingerprint}",answer)))
        while not self.closed.is_set():
            try:
                if not answer.get(timeout=.3):
                    raise paramiko.SSHException("Host key declined")
                client.get_host_keys().add(hostname,key.get_name(),key)
                client.save_host_keys(str(self.known))
                return
            except queue.Empty:
                continue
        raise paramiko.SSHException("Disconnected")

    def session(self,host,port,user,secret,key):
        try:
            self.known = Path(ui.CONFIG_DIR)/"known_hosts"
            self.known.parent.mkdir(parents=True,exist_ok=True)
            self.client.load_system_host_keys()
            if self.known.exists():
                self.client.load_host_keys(str(self.known))
            self.client.set_missing_host_key_policy(self)
            self.client.connect(host,port=int(port),username=user,password=secret or None,
                                key_filename=key or None,timeout=12,auth_timeout=20,banner_timeout=12)
            del secret
            if self.closed.is_set():
                return
            self.channel = self.client.invoke_shell(term="dumb",width=90,height=30)
            self.events.put(("ready",host))
            decode = codecs.getincrementaldecoder("utf-8")("replace")
            while data := self.channel.recv(8192):
                self.events.put(("text",decode.decode(data)))
        except Exception as error:
            self.events.put(("text",str(error)))
        finally:
            self.client.close()
            self.events.put(("end","\nDisconnected.\n"))

    def poll(self):
        for _ in range(100):
            try:
                kind,value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "verify":
                prompt,answer = value
                answer.put(messagebox.askyesno("SSH host key",prompt,parent=self.window,default="no"))
                continue
            if kind == "ready":
                self.window.title("SSH  •  " + value)
                self.connect.config(text="Connected")
                self.input.config(state="normal")
                self.input.focus_set()
                continue
            if kind == "end":
                self.input.config(state="disabled")
                self.connect.config(text="Connect",state="normal")
                self.channel = None
                self.client = paramiko.SSHClient()
            self.output.config(state="normal")
            self.output.insert("end",ui.strip_ansi(value).replace("\r",""))
            self.output.see("end")
            self.output.config(state="disabled")
        self.window.after(45,self.poll)

    def send(self,event=None,interrupt=False):
        if self.channel and not self.channel.closed:
            self.channel.sendall("\x03" if interrupt else self.input.get()+"\n")
            if not interrupt:
                self.input.delete(0,"end")

    def close(self):
        self.closed.set()
        self.client.close()
        self.window.destroy()

