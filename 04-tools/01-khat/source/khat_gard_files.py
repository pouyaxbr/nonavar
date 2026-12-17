"""File actions for Khat Gard. No shell, staging, overwrite, or permanent expiry."""
import ctypes
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import unicodedata as ud

ACTIONS = ("New file", "New folder", "Rename", "Move to Trash")

def key(raw, normalized):
    # Map physical A/D when enhanced keyboard reporting supplies a base key.
    event=re.fullmatch(rb"\x1b\[\d+(?::\d*)?:(\d+)(?:;1(?::([123]))?)?(?:;[\d:]+)?u",raw)
    if event and event[2]!=b"3":
        physical={b"97":"menu",b"100":"diff"}.get(event[1])
        if physical:return physical
    char=text_key(raw)
    if char in ("a","ش","ا"):return "menu"
    if char in ("d","ی","ي","د"):return "diff"
    return None

def digit(raw):
    try:
        index = ud.decimal(raw.decode())
        return index - 1 if 1 <= index <= 4 else None
    except (TypeError, ValueError, UnicodeError):
        return None

def text_key(raw):
    event = re.fullmatch(rb"\x1b\[(\d+)(?::[\d:]*)?(?:;(\d+)(?::([123]))?)?(?:;[\d:]+)?u",raw)
    if event:
        mods=(int(event[2] or 1)-1)&~(64|128)
        if mods not in (0,1) or event[3]==b"3":
            return ""
        try: return chr(int(event[1]))
        except ValueError: return ""
    try: return raw.decode()
    except UnicodeError: return ""

def safe_char(c):
    return not ud.category(c).startswith("C") or c in "\u200c\u200d"

def name_part(name):
    if (not name.strip() or name in (".", "..") or name.casefold()==".git" or
        "/" in name or not all(safe_char(c) for c in name) or len(os.fsencode(name)) > 255):
        raise ValueError("Enter one valid name, not a path.")
    return name

def action_dir(path):
    direct = path.resolve(strict=True)
    if any(part.casefold()==".git" for part in direct.parts):
        raise ValueError("File actions are disabled inside .git.")
    return direct

def identity(path):
    info=path.lstat()
    return info.st_dev, info.st_ino, stat.S_IFMT(info.st_mode)

def create(directory, name, folder):
    item=directory/name_part(name)
    if folder:
        item.mkdir()
    else:
        fd=os.open(item,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o666)
        os.close(fd)
    return item

def rename_item(src, name):
    dst=src.parent/name_part(name)
    if src.name == dst.name:
        return dst
    # Exclusive filesystem rename is atomic. Never implement this as a check
    # followed by os.rename(), which can replace another process's file.
    lib=ctypes.CDLL(None,use_errno=True)
    a,b=os.fsencode(src),os.fsencode(dst)
    if sys.platform=="darwin":
        fn=lib.renamex_np
        fn.argtypes=(ctypes.c_char_p,ctypes.c_char_p,ctypes.c_uint)
        result=fn(a,b,4)  # RENAME_EXCL
    elif sys.platform.startswith("linux") and hasattr(lib,"renameat2"):
        fn=lib.renameat2
        fn.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint)
        result=fn(-100,a,-100,b,1)  # AT_FDCWD, RENAME_NOREPLACE
    else:
        raise ValueError("Safe rename is not available on this filesystem.")
    if result:
        error=ctypes.get_errno()
        raise OSError(error,os.strerror(error),dst)
    return dst

def trash_item(src):
    if sys.platform=="darwin":
        helper=Path(__file__).with_name("khat-gard-trash")
        command=[str(helper),str(src)] if helper.is_file() and os.access(helper,os.X_OK) else None
    else:
        gio=shutil.which("gio")
        command=[gio,"trash","--",str(src)] if gio else None
    if not command:
        raise ValueError("Trash is unavailable; nothing was deleted.")
    try:
        subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL,check=True)
    except (OSError,subprocess.CalledProcessError) as err:
        raise ValueError("Could not move this item to Trash.") from err
