# Commands 1.2

Commands opens in its own desktop window. The installers include the runtime and
Odus 1.2. You can launch Commands from the Start menu, Applications or a Linux
desktop launcher without opening a terminal or installing Python.

## Download

Choose a package from [GitHub Releases](https://github.com/ArthWarrior3201/Commands/releases/latest).

- Windows x64 — run `Commands-Setup.exe`.
- macOS Apple Silicon or Intel — open `Commands.dmg` and drag Commands to Applications,
  or unzip the app archive. This build uses an ad hoc signature.
- Linux x86-64 — install the Debian or RPM package for your distribution.

## SSH and local sessions

Choose **SSH connection** or enter `ssh user@host -p 22` in the desktop. Each
connection has an independent window. Keep the remote shell open and run local
commands in the main window, or open another connection. Use an SSH key or
password. Verify a new host fingerprint before accepting it. This is a line-based
shell for commands, with an Interrupt button. Full-screen terminal applications
require a terminal emulator.

## Desktop

Use the quick actions to start a command, select the folder to change directories,
and run with Enter. Tab completes names. Up and Down browse command history.
Stop ends the active shell session and starts a fresh one. Tools that require
an interactive terminal may still need the CLI.

Choose Rainbow, Hacker with cascading letters and numbers, or Christmas with snow
and a pixel Santa. Christmas starts as the seasonal default. On December 31, 2026
at 6:57 PM by the device clock, Christmas disappears from the selector and active
Christmas windows return to Rainbow. The app checks at startup and while running.
An explicitly chosen Hacker theme stays selected.

```
odus fast install BitFire
odus fastplus download-file "https://example.org/file"
odus ufa download-file "https://youtu.be/VIDEO_ID"
odus managers
```

On Linux, use `odus install otk` to install local network diagnostics and
`odus otk help` to see reports. Approve the ethical-use notice in the window.
Installing a missing yt-dlp also requires confirmation, including in UFA mode.

## CLI and source

Use Python 3.10+ with Tk and Paramiko 4 for source development. Run `python run.py` for the desktop,
`python run.py --cli` for the interactive shell, or `python run.py -c "help"`
for a single command.

## Interactive shell features

- **Live colors while you type**: built-ins, programs, Odus words, PowerShell
  cmdlets and unknown commands each get their own color, so a typo is red
  before you press Enter. Strings, flags, `&&`/`|` and `%VARS%` are colored too.
- **Suggestions from history** in grey: `→` or `End` takes it, `Ctrl+→` takes one word.
- **Tab** completes commands, folders, files and sub-commands; Tab twice opens a menu.
- **F7** (like CMD) or **Ctrl+R**: history menu with type-to-filter. **F3** brings back the last command.
- The prompt shows the folder, git branch, the last error code, slow-command time and `admin`.
- Themes: `theme` (menu) - `commands`, `classic`, `phosphor`, `amber`, `ice`.
  `prompt $P$G` gives the old CMD prompt, `color 0A` still works.

## Who runs your command

You just type. Commands picks:

1. **Commands built-ins** - `cd`, `set`, `path`, `env`, `ls`, `ports`, ... (`help` lists them)
2. **Commands apps** - your own commands that get the Commands API
3. **Odus** for app/media/download words: `install`, `uninstall`, `update`, `search`,
   `compress`, `compress-app`, `download`, `clone`, presets `fast` / `fastplus` / `ufa`
4. **Scripts** by type - `.bat`/`.cmd` (their variables and folder changes stay, like
   in CMD), `.ps1`, `.py`, `.sh`
5. **PowerShell** for cmdlets and PowerShell syntax: `Get-Process`, `$x = 5`,
   `... | Where-Object`. `$env:X = 1` and `Set-Location` stick in the window.
6. **CMD** for everything else: `dir`, `copy`, `winget`, `git`, any program

Force one with a prefix: `ps: …`, `cmd: …`, `sh: …`, `odus: …`. A word Commands
doesn't know but Odus understands (`fast update all my apps`) goes to Odus.
Pipes work between all of them: `dir /b | grep -i log | count`.

Odus 1.2 is included. `odus get` downloads the latest compatible edition from GitHub. `install BitFire`, `fast install BrowseNOW`, and `ufa install ProWhiteboard` discover compatible release assets from public ArthWarrior3201 repositories.

**First CLI start:** if Odus isn't on your PATH yet, Commands asks once whether to
add it. Yes: its folder goes straight into the registry (never `setx`), with a
backup first, so `odus` works in Commands, CMD and everywhere. No: the answer
is remembered, Commands won't run Odus, and you use Odus by running its file
(`odus.cmd` / `odus.sh`). Change your mind with `odus-path add` / `odus-path remove`.

## PATH and variables, done right

```
path                              this window's PATH, numbered, problems marked
path add C:\Tools                 saved for you + this window, at the end
path add C:\Tools --front         ... at the start
path add C:\Tools --machine       for everyone (sudo path add ... from a normal window)
path remove C:\Tools | path remove 12
path clean                        drop missing and duplicate folders (asks first)
path doctor                       missing, duplicates, programs hiding other programs
path find python                  every python on PATH, which one wins
path backups / path restore       every change is backed up first
env set JAVA_HOME "C:\Java\jdk"   setx without the 1024 limit
env diff / env refresh            what differs from a new window / load installer changes
```

- No 1024-character limit (setx's). The registry value keeps its type
  (`%USERPROFILE%` keeps working), and other programs are told about the change.
- **Never wiped**: Commands edits single entries, refuses to write an empty
  PATH or drop entries you didn't ask it to, and saves a backup before every write.
- `setx PATH "..."` inside Commands adds the missing folders instead of replacing.
- **Live refresh**: when an installer adds to PATH, this window picks it up right after.
- macOS/Linux: a managed block in `~/.profile`, `~/.bashrc`, `~/.zshrc` and fish's
  `conf.d`; `--machine` uses `/etc/paths.d` (macOS) or `/etc/profile.d` (Linux).

## Built-ins

| | |
|---|---|
| **Folders** | `cd -` (back), `j proj` (jump to a folder you've been to), `mark name`, `up 2`, `mkcd`, `pushd`/`popd` |
| **Files** | `ls` (colors, `-l`, `--tree`), `cat -n`, `du` (sizes with bars), `bigfiles`, `dupes`, `hash`, `trash` (Recycle Bin), `zip`, `extract`, `rename-all` (with preview), `open`, `touch` |
| **Text & data** | `grep`, `head`, `tail -f`, `count`, `json` (colors + paths like `users.0.name`), `calc`, `base64`, `uuid`, `password`, `clip`/`paste`, `choose`, `confirm` |
| **System** | `sysinfo`, `procs`, `kill chrome`, `sudo` (admin window), `notify`, `remind 10m tea`, `bg`/`jobs` |
| **Network** | `ports`, `killport 3000`, `serve` (share a folder), `http POST api.test name=Ann`, `ip --public` |
| **Shell** | `alias`, `history`, `!`, `timeit`, `watch -n 2`, `repeat`, `which`, `source`, `call`, `config`, `theme` |

`help <command>` or `<command> /?` explains any of them. On macOS/Linux the
system's own `ls`, `grep`, `kill`, ... win over Commands' versions.

## Commands API

Programs started from Commands can change the window's folder and variables,
show menus, progress bars and password prompts, change PATH for good, register
new commands, and more - things a `.cmd` or `.ps1` can't do by itself.

```bat
commands api session.cd path=C:\Projects
commands api ui.choose items="[\"Debug\",\"Release\"]" --raw
```

Python and Node clients are in `sdk/`. `app new hello` makes a working app.
Full reference: [docs/API.md](docs/API.md).

## Command line

```
commands                       open the prompt
commands path add C:\Tools     run one command and exit (works from plain CMD/PowerShell)
commands -c "line" | -k "line" run a line (and stay open with -k)
commands script.cmds           run a file of Commands lines
commands api <method> k=v      call the API
--cd <folder>  --plain  --pause  --version
```

Settings, history, backups and apps live in `%APPDATA%\Commands`
(`~/.config/commands` on macOS/Linux).

## Packaging

Build the desktop with Python 3.13, PyInstaller 6.22.3 and Pillow.
Use `python packaging/macos.py` with universal2 Python on macOS. The staging
workflow builds the Windows and Linux packages and source ZIP. Upload the local
DMG and app ZIP to the same draft. The Christmas workflow checks all six assets
and gates automatic publication on December 24, 2026 at 19:15 IST. Manual runs
only validate the draft.

## Tests

```bat
python -m unittest discover tests
```

PATH tests use a fake registry; your real PATH is never touched.
