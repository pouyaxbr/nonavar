"""Settings for Khat's optional interactive shell."""
import os
import sys
import tempfile
from pathlib import Path

OPTIONS = {
    "editor": "Use Khat Negar as editor for this shell and Git",
    "git-diff": "Open git diff in Khat Khan",
    "git-show": "Open git show in Khat Khan",
    "pr-diff": "Open gh pr diff in Khat Khan",
    "pr-view": "Open gh pr view in Khat Khan",
    "git-log": "Open git log in Khat Khan",
    "git-status": "Open git status in Khat Khan",
    "rg": "Open ripgrep search results in Khat Khan",
    "find": "Open file-search results in Khat Khan",
    "printf": "Open interactive printf output in Khat Khan",
    "typescript": "Open TypeScript diagnostics in Khat Khan",
}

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

    keys = list(OPTIONS)
    chosen = offset = painted = 0
    status = ""
    box_utf8 = (sys.stdout.encoding or "").lower().replace("-","") == "utf8" and not os.environ["TERM"].startswith("vt")
    def paint(states):
        nonlocal offset, painted
        size = shutil.get_terminal_size((80,24))
        boxed = size.lines >= 9
        height = max(1,min(len(keys),size.lines-(8 if boxed else 6)))
        width = max(1,size.columns-1)
        rule = "-"*min(40,width)
        offset = min(max(0,len(keys)-height),max(0,min(offset,chosen),chosen-height+1))
        lines = [("Khat Settings | Khat shell preferences",False),(rule,False)]
        for idx,key in enumerate(keys[offset:offset+height],offset):
            selected = idx == chosen
            lines.append((f"{'>' if selected else ' '} [{states[key]:3}] {OPTIONS[key]}", selected))
        lines.extend(((rule,False),("Up/Down Move | Space/Enter Toggle | Esc/q Done",False)))
        if status and boxed:
            lines.extend((line,False) for line in status_box(status,width,box_utf8))
        else:
            glance = status or (f"{offset+1}-{min(len(keys),offset+height)} of {len(keys)}" if height < len(keys) else "")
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
        for sig in (signal.SIGTERM,signal.SIGHUP):
            handlers[sig]=signal.signal(sig,stop)
        states = load()
        while True:
            paint(states)
            k = read_key()
            if k in (b"",b"\x1b",b"\x04",b"q",b"Q"):
                return True
            if k in mapping:
                chosen=max(0,min(len(keys)-1,chosen+mapping[k]))
            elif k in (b" ",b"\r",b"\n"):
                try:
                    states=load()
                    key=keys[chosen]
                    states[key]="off" if states[key]=="on" else "on"
                    save(states)
                    status=f"Saved {key}={states[key]}"
                except (OSError,ValueError) as err:
                    status=f"Not saved: {err}".encode("ascii","replace").decode()
                    try:states=load()
                    except (OSError,ValueError):return True
            else:
                continue
    finally:
        termios.tcsetattr(fd,termios.TCSAFLUSH,saved)
        for sig,handler in handlers.items():
            signal.signal(sig,handler)


def numbered_settings():
    keys = list(OPTIONS)
    while True:
        states = load()
        print("\nKhat Settings | Khat shell preferences\n"+"-"*40)
        for i, key in enumerate(keys, 1):
            print(f"{i:>2}. [{states[key]:3}] {OPTIONS[key]}")
        print("-"*40)
        action = input("Toggle a number, or Enter to exit: ").strip()
        if not action or action.lower() == "q":
            return
        if len(action) <= 2 and action.isdecimal() and 1 <= int(action) <= len(keys):
            key = keys[int(action)-1]
            states[key] = "off" if states[key] == "on" else "on"
            save(states)
            print("\n".join(status_box(f"Saved {key}={states[key]}",60)))
        else:
            print(f"Choose a number from 1 to {len(keys)}.")


def main(args):
    if args == ["--file"]:
        if not config().exists():
            save(dict.fromkeys(OPTIONS, "off"))
        print(config())
        return
    states = load()
    if args == ["--list"]:
        for key, label in OPTIONS.items():
            print(key, states[key], label, sep="\t")
    elif len(args) == 2 and args[0] == "--get" and args[1] in OPTIONS:
        print(states[args[1]])
    elif len(args) == 3 and args[0] == "--set" and args[1] in OPTIONS and args[2] in ("on", "off"):
        states[args[1]] = args[2]
        save(states)
    elif len(args) == 1 and "=" in args[0]:
        key, value = args[0].split("=", 1)
        if key not in OPTIONS or value not in ("on", "off"):
            raise SettingsError("Use KEY=on or KEY=off. Run khat settings --list for the keys.")
        states[key] = value
        save(states)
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
