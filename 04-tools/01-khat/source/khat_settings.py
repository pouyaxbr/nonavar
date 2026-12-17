"""Khat interactive preferences and Zsh startup integration."""
import os
import sys
import tempfile
import textwrap
from pathlib import Path

GROUPS = (
    ("Default editor", (("editor", "Use Khat Negar by default"),)),
    ("Git", (("git-diff", "git diff"), ("git-show", "git show"),
             ("git-log", "git log"), ("git-status", "git status"))),
    ("GitHub CLI", (("pr-diff", "gh pr diff"), ("pr-view", "gh pr view"))),
    ("Other commands", (("rg", "rg"), ("find", "find"), ("printf", "printf"),
                        ("typescript", "tsc --noEmit"))),
)
OPTIONS = {key: label for _, items in GROUPS for key, label in items}
GROUP_FOR = {key: group for group, items in GROUPS for key, _ in items}

HOME_LANG_KEY="home-language"

def home_language_path():
 override=os.environ.get("KHAT_HOME_LANG_FILE")
 if override:return Path(override).expanduser()
 return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")/"khat/home-language"

def home_language():
 try:
  with home_language_path().open("rb") as value:return "en" if value.read(8).strip()==b"en" else "fa"
 except OSError:return "fa"

def save_home_language(value):
 if value not in ("fa","en"):raise ValueError("Invalid Home language")
 path=home_language_path()
 path.parent.mkdir(parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(prefix=".home-language-",dir=path.parent)
 try:
  with os.fdopen(fd,"w",encoding="ascii") as output:output.write(value+"\n")
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)

PREFERENCE_LABELS = {HOME_LANG_KEY: "Home language", **OPTIONS}

def preference_keys():
    return list(PREFERENCE_LABELS)

def preference_entries():
    entries = [("head", "Appearance"), ("note", "Set the language of Khat Home."),
               ("item", HOME_LANG_KEY), ("tail", "")]
    title, members = GROUPS[0]
    entries.extend((("head", title), ("note", "Applies to new Zsh tabs (.zshrc).")))
    entries.extend(("item", key) for key, _ in members)
    entries.extend((("tail", ""), ("head", "Default command output in Khat Khan"),
                    ("note", "Type command normally. No pipe needed.")))
    for title, members in GROUPS[1:]:
        entries.append(("sub", title))
        entries.extend(("item", key) for key, _ in members)
    entries.append(("tail", ""))
    return entries

def inline_entries(width):
    items = iter(preference_entries())
    for kind, value in items:
        if kind == "head":
            note_kind, note = next(items)
            assert note_kind == "note"
            title = f"{value}: {note}"
            for line in textwrap.wrap(title, max(1, width), subsequent_indent="  " if width > 4 else ""):
                yield "heading", line
            yield "rule", "-" * min(40, width)
        else:
            yield kind, value

def inline_option(key, value):
    switch = f"[{preference_display(value)}]"
    if key != HOME_LANG_KEY:
        switch = switch.ljust(5)
    return f"{switch} {PREFERENCE_LABELS[key]}"

def preference_state():
    return {HOME_LANG_KEY: home_language(), **active()}

def preference_display(value):
    return {"fa":"Persian", "en":"English"}.get(value, value.upper())

def preference_toggle(value):
    return {"fa":"en", "en":"fa", "on":"off", "off":"on"}[value]

def apply_inline_preferences(pending):
    detail = " ".join(f"{key}={value}" for key,value in pending.items())
    shell = {key:value for key,value in pending.items() if key != HOME_LANG_KEY}
    if shell:
        apply_preferences(shell)
        for key in shell:
            pending.pop(key)
    if HOME_LANG_KEY in pending:
        save_home_language(pending[HOME_LANG_KEY])
        pending.pop(HOME_LANG_KEY)
    tail = " "+saved_notice().removeprefix("Saved. ") if shell else ""
    return f"Saved {detail}."+tail

class SettingsError(ValueError):
    pass

def config():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home()/".config")
    return Path(os.environ.get("KHAT_SETTINGS_FILE") or base/"khat"/"settings.conf")

def load():
    states = dict.fromkeys(OPTIONS, "off")
    try:
        lines = config().read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return states
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        key, value = key.strip(), value.strip()
        if sep and key == "cat":  # Ignore settings saved by older previews.
            continue
        if not sep or key not in OPTIONS or value not in ("on", "off"):
            raise SettingsError(f"Invalid setting at line {i}; use KEY=on or KEY=off.")
        states[key] = value
    return states

def save(states):
    path = config()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".settings-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write("# Khat interactive defaults (on or off).\n")
            for key, value in states.items():
                file.write(f"{key}={value}\n")
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

BEGIN = "# >>> Khat local preferences >>>"
END = "# <<< Khat local preferences <<<"
LEGACY_EDITOR = 'export EDITOR="$HOME/.local/bin/nonavar-khat-editor"\nexport VISUAL="$EDITOR"\n'
EDITOR = Path.home()/".local/bin/nonavar-khat-editor"


def rc_path():
    return Path(os.environ.get("ZDOTDIR") or Path.home())/".zshrc"


def rc_text():
    try:
        # Keep line endings and non-UTF-8 bytes intact outside our block.
        return rc_path().read_bytes().decode("utf-8", "surrogateescape")
    except FileNotFoundError:
        return ""


def isolated():
    return bool(os.environ.get("KHAT_SETTINGS_FILE") or os.environ.get("KHAT_SETTINGS_ENTRY"))


def editor_is_khat():
    value = os.environ.get("VISUAL") or os.environ.get("EDITOR") or ""
    if not value:
        return False
    return Path(os.path.expanduser(value)).name in ("nonavar-khat-editor", "khat-editor")


def active():
    flags = load()
    if isolated():
        return flags
    startup = rc_text()
    managed = BEGIN in startup and END in startup
    if not managed:
        flags = dict.fromkeys(OPTIONS, "off")
        flags["editor"] = "on" if LEGACY_EDITOR in startup or editor_is_khat() else "off"
    return flags


def write_rc(path, text):
    import stat
    path = path.resolve()
    if path.exists():
        mode = stat.S_IMODE(path.stat().st_mode)
        backup = path.with_name(path.name+".before-khat-settings")
        if not backup.exists():
            with backup.open("xb") as file:
                os.fchmod(file.fileno(), 0o600)
                file.write(path.read_bytes())
    else:
        mode = 0o600
    fd, temp = tempfile.mkstemp(prefix=".khat-zshrc-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as file:
            os.fchmod(file.fileno(), mode)
            file.write(text.encode("utf-8", "surrogateescape"))
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def legacy_editor_without_baseline(startup):
    if LEGACY_EDITOR in startup:
        return True
    if BEGIN in startup:
        try:
            previous = rc_path().with_name(rc_path().name+".before-khat-settings")
            return LEGACY_EDITOR in previous.read_bytes().decode("utf-8", "surrogateescape")
        except FileNotFoundError:
            pass
    return False


def saved_notice():
    if isolated():
        return "Saved in local shell preferences."
    if os.environ.get("KHAT_LIVE_SHELL") == "1":
        return "Saved. Takes effect in this tab when you return to the prompt."
    return "Saved. Open a new Zsh tab, or run source ~/.zshrc once."

def apply_preferences(changes):
    flags = active()
    if any(key not in OPTIONS or value not in ("on","off") for key,value in changes.items()):
        raise SettingsError("Use KEY=on or KEY=off for a supported preference.")
    flags.update(changes)
    if isolated():
        save(flags)
        return flags
    startup = rc_text()
    if flags["editor"] == "on" and not os.access(EDITOR, os.X_OK):
        raise SettingsError("Khat Negar's editor launcher was not found.")
    if changes.get("editor") == "off" and legacy_editor_without_baseline(startup):
        raise SettingsError("Previous editor is unverified. Khat Negar was kept as your default.")
    if changes.get("editor") == "off" and BEGIN not in startup and editor_is_khat():
        raise SettingsError("Khat Negar is set outside the managed .zshrc block. Its source was left unchanged.")
    if BEGIN not in startup and END not in startup:
        # Move only the known NoNavar exports into the managed settings.
        if LEGACY_EDITOR in startup:
            startup = startup.replace(LEGACY_EDITOR, "", 1)
        hook = Path(__file__).with_name("khat-live.zsh").resolve()
        if not hook.is_file():
            raise SettingsError("Zsh integration is not installed.")
        import shlex
        quoted = shlex.quote(str(hook))
        startup = startup.rstrip("\n") + ("\n\n" if startup else "") + (
            f"{BEGIN}\n[[ ! -r {quoted} ]] || source {quoted}\n{END}\n"
        )
        # Save effective preferences before linking the hook from .zshrc.
        previous = load()
        save(flags)
        try:
            write_rc(rc_path(), startup)
        except OSError:
            save(previous)
            raise
    elif startup.count(BEGIN) != 1 or startup.count(END) != 1 or startup.index(BEGIN) > startup.index(END):
        raise SettingsError("Khat's .zshrc block was edited; no changes were saved.")
    else:
        save(flags)
    return flags


def fingerprint():
    def stamp(path):
        try:
            st = path.stat()
            return st.st_ino, st.st_mtime_ns, st.st_size
        except OSError:
            return None
    return stamp(config()), stamp(rc_path())

def status_box(message, width, unicode=False):
    """Match the help box, with ASCII borders for legacy terminals."""
    clean = "".join(c if c.isprintable() else " " for c in message)
    tl,tr,bl,br,across,side = "┌┐└┘─│" if unicode else "++++-|"
    inner = max(1,min(width-4,len(clean)))
    if len(clean)>inner:clean=clean[:inner-1]+"~"
    return (tl+across*(inner+2)+tr, side+" "+clean.ljust(inner)+" "+side, bl+across*(inner+2)+br)


def arrow_settings():
    """Draw in the normal scrollback using only capabilities this terminal has."""
    if os.environ.get("TERM", "") in ("", "dumb", "unknown"):
        return False
    try:
        import curses
        import select
        import shutil
        import signal
        import termios
        import tty
    except ImportError:
        return False
    fd, out = sys.stdin.fileno(), sys.stdout.fileno()
    try:
        curses.setupterm(fd=out)
        up, erase = (curses.tigetstr(key) for key in ("cuu1","el"))
        if not up or not erase:
            return False
        style = (curses.tigetstr("rev") or b"") if curses.tigetstr("sgr0") else b""
        reset = (curses.tigetstr("sgr0") or b"") if style else b""
        # Delays in old terminfo entries were for physical serial terminals.
        import re
        up, erase, style, reset = (re.sub(rb"\$<\d+(?:\.\d+)?[*/]*>", b"", cap)
                                    for cap in (up,erase,style,reset))
        saved = termios.tcgetattr(fd)
    except (OSError, curses.error, termios.error):
        return False
    size = shutil.get_terminal_size((80,24))
    if size.columns < 32 or size.lines < 7:
        return False

    mapping = {b"\x1b[A":-1,b"\x1bOA":-1,b"\x1b[B":1,b"\x1bOB":1,
               b"\x1b[H":-1000,b"\x1bOH":-1000,b"\x1b[F":1000,b"\x1bOF":1000}
    for key, step in (("kcuu1",-1),("kcud1",1),("khome",-1000),("kend",1000)):
        capability = curses.tigetstr(key)
        if capability:
            mapping[capability] = step

    def read_key():
        key = os.read(fd,1)
        if key == b"\x1b":
            while len(key) < 12 and select.select([fd],[],[],.08)[0]:
                char = os.read(fd,1)
                if not char:
                    break
                key += char
                if len(key) >= 3 and 0x40 <= char[0] <= 0x7e:
                    break
        return key

    keys = preference_keys()
    chosen = offset = painted = 0
    status = ""
    pending = {}
    box_utf8 = (sys.stdout.encoding or "").lower().replace("-","") == "utf8" and not os.environ["TERM"].startswith("vt")
    def paint(states):
        nonlocal offset, painted
        size = shutil.get_terminal_size((80,24))
        boxed = size.lines >= 9
        width = max(1,size.columns-1)
        entries = list(inline_entries(width))
        height = max(1,min(len(entries),size.lines-(9 if boxed else 7)))
        rule = "-"*min(40,width)
        focus = [i for i,(kind,_) in enumerate(entries) if kind == "item"][chosen]
        offset = min(max(0,len(entries)-height),max(0,min(offset,focus),focus-height+1))
        lines = [("Khat Settings | Local preferences",False),(rule,False)]
        for kind, value in entries[offset:offset+height]:
            if kind == "item":
                selected = value == keys[chosen]
                current = pending.get(value, states[value])
                changed = "*" if value in pending else " "
                lines.append((f"{'>' if selected else ' '}{changed} {inline_option(value,current)}", selected))
            elif kind in ("heading", "rule", "sub"):
                lines.append((value,False))
            elif kind == "tail":
                lines.append(("",False))
        lines.extend(((rule,False),("Up/Down Move | Space Toggle | Ctrl+S Apply | Esc/q Back",False)))
        if status and boxed:
            lines.extend((line,False) for line in status_box(status,width,box_utf8))
        else:
            glance = status or (f"{chosen+1} of {len(keys)}" if height < len(entries) else "")
            lines.append((glance,False))
        # Cursor is one row below the existing menu. No alternate screen.
        stream = sys.stdout.buffer
        stream.write(b"\r"+up*painted)
        for text, selected in lines:
            value = text if len(text) <= width else text[:max(0,width-1)]+"~"
            stream.write(b"\r"+erase+(style if selected else b"")+value.encode("utf-8" if box_utf8 else "ascii")+
                         (reset if selected else b"")+b"\r\n")
        for _ in range(max(0,painted-len(lines))):
            stream.write(b"\r"+erase+b"\r\n")
        stream.write(up*max(0,painted-len(lines)))
        stream.flush()
        painted=len(lines)

    handlers={}
    def stop(signum,frame):
        raise KeyboardInterrupt
    try:
        tty.setcbreak(fd)
        current = termios.tcgetattr(fd)
        current[0] &= ~termios.IXON
        termios.tcsetattr(fd,termios.TCSANOW,current)
        for sig in (signal.SIGTERM,signal.SIGHUP):
            handlers[sig]=signal.signal(sig,stop)
        states = preference_state()
        while True:
            paint(states)
            k = read_key()
            if k in (b"",b"\x1b",b"\x04",b"q",b"Q"):
                return True
            if k in mapping:
                chosen=max(0,min(len(keys)-1,chosen+mapping[k]))
            elif k in (b" ",b"\r",b"\n"):
                key=keys[chosen]
                if key in pending:pending.pop(key)
                else:pending[key]=preference_toggle(states[key])
                status="Unsaved changes" if pending else ""
            elif k == b"\x13" and pending:
                try:
                    status=apply_inline_preferences(pending)
                    states=preference_state()
                except (OSError,ValueError) as err:
                    status=f"Not saved: {err}".encode("ascii","replace").decode()
            else:
                continue
    finally:
        termios.tcsetattr(fd,termios.TCSAFLUSH,saved)
        for sig,handler in handlers.items():
            signal.signal(sig,handler)


def numbered_settings():
    keys = preference_keys()
    pending = {}
    while True:
        states = preference_state()
        print("\nKhat Settings | Local preferences\n"+"-"*40)
        for kind, value in inline_entries(80):
            if kind == "item":
                current = pending.get(value, states[value])
                changed = "*" if value in pending else " "
                print(f"{keys.index(value)+1:>2}.{changed} {inline_option(value,current)}")
            else:
                print(value)
        print("-"*40)
        action = input("Number Toggle | s Apply | Enter/q Back: ").strip().lower()
        if not action or action == "q":
            return
        if action == "s" and pending:
            try: status=apply_inline_preferences(pending)
            except (OSError,ValueError) as err: status=f"Not saved: {err}"
            print("\n".join(status_box(status,74)))
        elif action.isdecimal() and len(action) <= 2 and 1 <= int(action) <= len(keys):
            key = keys[int(action)-1]
            if key in pending:pending.pop(key)
            else:pending[key] = preference_toggle(states[key])
        elif action != "s":
            print(f"Choose a number from 1 to {len(keys)}.")

def main(args):
    if args == ["--file"]:
        if not config().exists():
            save(dict.fromkeys(OPTIONS, "off"))
        print(config())
        return
    states = active()
    if args == ["--list"]:
        for key, label in OPTIONS.items():
            print(key, states[key], label, sep="\t")
    elif len(args) == 2 and args[0] == "--get" and args[1] in OPTIONS:
        print(states[args[1]])
    elif len(args) == 3 and args[0] == "--set" and args[1] in OPTIONS and args[2] in ("on", "off"):
        apply_preferences({args[1]:args[2]})
    elif len(args) == 1 and "=" in args[0]:
        key, value = args[0].split("=", 1)
        if key not in OPTIONS or value not in ("on", "off"):
            raise SettingsError("Use KEY=on or KEY=off. Run khat settings --list for the keys.")
        apply_preferences({key:value})
        print(f"{key}={value}")
    elif args in (["--inline"], ["--inline", "--plain"]):
        if not sys.stdin.isatty() or not sys.stdout.isatty():
            raise SettingsError("Open a terminal for --inline, or use khat settings KEY=on.")
        if "--plain" in args or not arrow_settings():
            numbered_settings()
    else:
        raise SettingsError("Usage: khat settings [--inline [--plain]|--list|KEY=on|KEY=off]")

if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (OSError, UnicodeError, SettingsError) as err:
        print(f"khat settings: {err}", file=sys.stderr)
        sys.exit(2)
    except (EOFError, KeyboardInterrupt):
        sys.exit(0)
