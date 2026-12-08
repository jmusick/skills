#!/usr/bin/env python3
"""Send untracked files or folders to the system trash, so they can be restored later.

Usage (from anywhere inside the repo):
  trash.py [--root DIR] PATH ...

Windows: the Recycle Bin. macOS: ~/.Trash. Linux and other Unix: the freedesktop trash
(~/.local/share/Trash, or $XDG_DATA_HOME/Trash).

Refuses, and leaves in place: a path git tracks (remove it with git rm, so history keeps it),
a path outside the repo or inside .git, the repo root, and anything over 500 MB (Windows deletes
an item too big for the Recycle Bin for good, so the user removes those themselves).
Never deletes permanently: if trashing fails, the file stays where it was.

Prints JSON, one entry per path: {"path", "result": "trashed" | "refused" | "failed", "detail"}.
Exits 1 if any path wasn't trashed. Standard library only; Python 3.8+.
"""

import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys
from urllib.parse import quote

MAX_BYTES = 500 * 1024 * 1024


def git(root, *args):
    try:
        return subprocess.run(["git", "-C", root, *args], capture_output=True)
    except OSError:
        return None


def size_of(path):
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for dirpath, _, names in os.walk(path):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(dirpath, n))
            except OSError:
                pass
    return total


def refusal(root, full):
    if not os.path.lexists(full):
        return "doesn't exist"
    real, real_root = os.path.realpath(full), os.path.realpath(root)
    if os.path.normcase(real) == os.path.normcase(real_root):
        return "is the repo root"
    try:
        inside = os.path.commonpath([os.path.normcase(real), os.path.normcase(real_root)]) == os.path.normcase(real_root)
    except ValueError:  # different drives on Windows
        inside = False
    if not inside:
        return "is outside the repo"
    rel = os.path.relpath(real, real_root).replace(os.sep, "/")
    if rel == ".git" or rel.startswith(".git/"):
        return "is inside .git"
    tracked = git(root, "ls-files", "--error-unmatch", "--", rel)
    if tracked is None:
        return "git isn't available to check whether it's tracked"
    if tracked.returncode == 0:
        return "git tracks it; remove it with git rm instead"
    if size_of(full) > MAX_BYTES:
        return "is over 500 MB; too big to trash safely, so remove it yourself"
    return None


def trash_windows(full):
    import ctypes
    from ctypes import wintypes

    class SHFILEOPSTRUCTW(ctypes.Structure):
        _fields_ = [("hwnd", wintypes.HWND), ("wFunc", wintypes.UINT), ("pFrom", wintypes.LPCWSTR),
                    ("pTo", wintypes.LPCWSTR), ("fFlags", ctypes.c_uint16),
                    ("fAnyOperationsAborted", wintypes.BOOL), ("hNameMappings", ctypes.c_void_p),
                    ("lpszProgressTitle", wintypes.LPCWSTR)]

    fo_delete = 3
    flags = 0x0004 | 0x0010 | 0x0040 | 0x0400  # silent, no confirmation, allow undo (Recycle Bin), no error UI
    op = SHFILEOPSTRUCTW(None, fo_delete, os.path.abspath(full) + "\0", None, flags, False, None, None)
    rc = ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op))
    if rc != 0 or op.fAnyOperationsAborted:
        raise OSError(f"SHFileOperation returned {rc:#x}")


def unique(folder, name):
    base, ext = os.path.splitext(name)
    candidate, n = name, 1
    while os.path.lexists(os.path.join(folder, candidate)):
        n += 1
        candidate = f"{base} {n}{ext}"
    return candidate


def trash_macos(full):
    folder = os.path.expanduser("~/.Trash")
    os.makedirs(folder, exist_ok=True)
    shutil.move(full, os.path.join(folder, unique(folder, os.path.basename(full))))


def trash_freedesktop(full):
    home = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    files, info = os.path.join(home, "Trash", "files"), os.path.join(home, "Trash", "info")
    os.makedirs(files, exist_ok=True)
    os.makedirs(info, exist_ok=True)
    name = unique(files, os.path.basename(full))
    while os.path.lexists(os.path.join(info, name + ".trashinfo")):
        name = unique(files, name + "_")
    stamp = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    info_path = os.path.join(info, name + ".trashinfo")
    with open(info_path, "w", encoding="utf-8") as fh:
        fh.write(f"[Trash Info]\nPath={quote(os.path.abspath(full))}\nDeletionDate={stamp}\n")
    try:
        shutil.move(full, os.path.join(files, name))
    except OSError:
        os.remove(info_path)
        raise


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".", help="any folder inside the repo")
    ap.add_argument("paths", nargs="+", help="repo-relative or absolute paths")
    args = ap.parse_args()

    top = git(args.root, "rev-parse", "--show-toplevel")
    if top is None or top.returncode != 0:
        print(json.dumps([{"path": p, "result": "refused", "detail": "not inside a git repo"} for p in args.paths]))
        return 1
    root = os.path.normpath(top.stdout.decode().strip())
    if sys.platform == "win32":
        do_trash = trash_windows
    elif sys.platform == "darwin":
        do_trash = trash_macos
    else:
        do_trash = trash_freedesktop

    results = []
    for p in args.paths:
        full = p if os.path.isabs(p) else os.path.join(root, p)
        why = refusal(root, full)
        if why:
            results.append({"path": p, "result": "refused", "detail": why})
            continue
        try:
            do_trash(full)
        except (OSError, AttributeError) as e:
            results.append({"path": p, "result": "failed", "detail": str(e)})
            continue
        if os.path.lexists(full):
            results.append({"path": p, "result": "failed", "detail": "still there after trashing"})
        else:
            results.append({"path": p, "result": "trashed", "detail": ""})
    print(json.dumps(results, indent=1))
    return 0 if all(r["result"] == "trashed" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
