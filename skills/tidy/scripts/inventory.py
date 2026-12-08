#!/usr/bin/env python3
"""List the files in a git repo that look like clutter, with the evidence tidy needs to judge them.

Usage (from anywhere inside the repo):
  inventory.py [--root DIR] [--path SUBDIR]

Prints JSON:
  repo, head, scope
  candidates       files (or whole generated folders) that look like clutter: kinds, tracked
                   (true, false, or "partly" for a folder), modified, last_touched (last commit date
                   if tracked, else file date), size in bytes, and refs (files that name it, as path:line)
  for_update_docs  agent notes (TODO.md, PLAN.md, NOTES.md, memory-bank/) that update-docs owns
  secrets          files that look like credentials, by path and kind only; never read
  ignored_scratch  ignored folders and files that look like scratch, with their size in bytes
  layout           root files, top-level folders with file counts, and sibling folders doing one job

Looks at tracked files and untracked files git isn't ignoring. A candidate is a lead, not a
verdict: the name patterns miss some clutter and catch some files that aren't.
Standard library only; Python 3.8+.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

KEEP_NAMES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock", "poetry.lock",
    "pipfile.lock", "uv.lock", "cargo.lock", "gemfile.lock", "composer.lock", "go.sum",
    "packages.lock.json", ".gitkeep", ".keep", "__init__.py", "py.typed", ".nojekyll",
}
KEEP_STEMS = {"license", "licence", "notice", "copying", "changelog", "history", "authors",
              "contributors", "codeowners", "unlicense"}
# Entry docs and living docs belong to update-docs, never to tidy.
LIVING_DOCS = {"readme", "agents", "claude", "gemini", "contributing", "security", "code_of_conduct",
               "support", "governance", "funding", "maintainers", "copilot-instructions", "index"}
AGENT_NOTES = {"todo", "todos", "plan", "notes", "tasks", "memory", "progress", "backlog"}
DOC_EXTS = {".md", ".mdx", ".markdown", ".txt", ".rst", ".html", ".htm", ".pdf", ".docx"}
CODE_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".vue", ".svelte", ".astro",
             ".go", ".rs", ".rb", ".php", ".java", ".kt", ".cs", ".lua", ".sh", ".ps1", ".psm1",
             ".css", ".scss", ".sql"}
OS_JUNK = {".ds_store", "thumbs.db", "ehthumbs.db", "desktop.ini", "icon\r"}
BACKUP_EXTS = {".bak", ".orig", ".rej", ".swp", ".swo", ".tmp", ".temp", ".old"}
LOG_EXTS = {".log", ".har", ".dmp", ".dump", ".prof", ".heapsnapshot", ".cpuprofile", ".trace"}
GENERATED_DIRS = {"dist", "build", "out", "coverage", ".nyc_output", "htmlcov", "__pycache__",
                  ".pytest_cache", ".mypy_cache", ".ruff_cache", "node_modules", ".next", ".nuxt",
                  ".astro", ".svelte-kit", ".turbo", ".cache", ".parcel-cache", ".wrangler",
                  ".vercel", ".netlify", ".tox", ".venv", "venv"}
GENERATED_EXTS = {".pyc", ".pyo", ".class", ".tsbuildinfo"}
RECORD_DIRS = {"audit", "audits", "plan", "plans", "spec", "specs", "report", "reports", "review",
               "reviews", "retro", "retros", "postmortem", "postmortems", "handoff", "handoffs",
               "session", "sessions", "proposal", "proposals"}
KEPT_RECORD_DIRS = {"adr", "adrs", "decisions", "decision-records"}
SCRATCH_IGNORED = {".tmp", "tmp", "temp", ".temp", "scratch", ".scratch", "logs", "coverage",
                   ".nyc_output", "htmlcov", "__pycache__", ".pytest_cache", ".mypy_cache",
                   ".ruff_cache", ".cache", "test-results", "playwright-report"}
SAME_JOB = [{"doc", "docs", "documentation"}, {"script", "scripts"}, {"test", "tests", "__tests__"},
            {"asset", "assets"}, {"img", "imgs", "image", "images"}, {"util", "utils", "helper", "helpers"},
            {"example", "examples", "sample", "samples"}, {"lib", "libs"}]

SCRATCH_RE = re.compile(r"(^|[-_. ])(scratch|scratchpad|tmp|temp|untitled|wip|junk|playground|sandbox|"
                        r"test[-_]?output|debug[-_]?output|asdf|foo|testing\d*)([-_. \d]|$)", re.I)
COPY_RE = re.compile(r"([-_. ](old|bak|backup|copy|orig|new|final|draft|v\d+)|\s\(\d+\)|\scopy(\s\d+)?)$"
                     r"|^(old|copy|backup)[-_ ]|^copy of |^(old|copy|backup|bak|orig)$", re.I)
REPORT_WORDS = re.compile(r"(summary|report|analysis|findings|audit|review|retro|postmortem|handoff|"
                          r"session|status|fixes|changes|implementation|investigation|walkthrough|"
                          r"migration[-_]notes|results)", re.I)
ALL_CAPS = re.compile(r"^[A-Z0-9]+([_-][A-Z0-9]+)+$")
DATE_RE = re.compile(r"(19|20)\d\d[-_.]?(0[1-9]|1[0-2])([-_.]?(0[1-9]|[12]\d|3[01]))?")
SECRET_RE = [
    (re.compile(r"^\.env(\..+)?$", re.I), "env file"),
    (re.compile(r"^\.dev\.vars$", re.I), "env file"),
    (re.compile(r"\.(pem|key|p12|pfx|keystore|jks|ppk)$", re.I), "private key or certificate"),
    (re.compile(r"^id_(rsa|dsa|ecdsa|ed25519)$", re.I), "SSH private key"),
    (re.compile(r"^(credentials|service[-_]?account.*|client[-_]secret.*)\.json$", re.I), "credentials file"),
    (re.compile(r"^secrets?\.(json|ya?ml|toml|txt)$", re.I), "secrets file"),
]
SECRET_OK = re.compile(r"\.(example|sample|template|dist|defaults?)$", re.I)
MAX_TEXT = 1_000_000


def git(root, *args):
    try:
        out = subprocess.run(["git", "-C", root, *args], capture_output=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return out.stdout.decode("utf-8", "surrogateescape")


def zlist(text):
    return [p for p in (text or "").split("\0") if p]


def split_name(path):
    name = path.rstrip("/").rsplit("/", 1)[-1]
    stem, ext = os.path.splitext(name)
    if not stem:  # dotfile like .env
        stem, ext = name, ""
    return name, stem, ext.lower()


def is_kept(path):
    name, stem, _ = split_name(path)
    low = stem.lower()
    return name.lower() in KEEP_NAMES or low in KEEP_STEMS or low.startswith(("license", "licence"))


def secret_kind(path):
    name = split_name(path)[0]
    if SECRET_OK.search(name):
        return None
    for rx, kind in SECRET_RE:
        if rx.search(name):
            return kind
    return None


def kinds_for(path):
    name, stem, ext = split_name(path)
    low, parts = name.lower(), [p.lower() for p in path.split("/")[:-1]]
    kinds = []
    if low in OS_JUNK:
        kinds.append("os-junk")
    if ext in BACKUP_EXTS or name.endswith("~") or name.startswith(".#") or (name.startswith("#") and name.endswith("#")):
        kinds.append("editor-backup")
    if ext in LOG_EXTS or "npm-debug.log" in low or "yarn-error.log" in low or low.startswith("hs_err_pid"):
        kinds.append("log")
    if SCRATCH_RE.search(stem) or any(p in {"scratch", "tmp", "temp", "sandbox", "playground"} for p in parts):
        kinds.append("scratch")
    if COPY_RE.search(stem):
        kinds.append("copy")
    if ext in DOC_EXTS and stem.lower() not in LIVING_DOCS:
        if "template" not in stem.lower() and (
                (ALL_CAPS.match(stem) and stem.lower() not in AGENT_NOTES) or REPORT_WORDS.search(stem)):
            kinds.append("report")
        if not any(p in KEPT_RECORD_DIRS for p in parts) and (
                DATE_RE.search(path) or any(p in RECORD_DIRS for p in parts)):
            kinds.append("dated-record")
    return kinds


def generated_root(path):
    """The generated folder a path sits in (like 'web/dist/'), or the file itself for .pyc and the like."""
    parts = path.split("/")
    for i, p in enumerate(parts[:-1]):
        if p.lower() in GENERATED_DIRS:
            return "/".join(parts[: i + 1]) + "/"
    if split_name(path)[2] in GENERATED_EXTS:
        return path
    return None


def is_agent_note(path):
    _, stem, ext = split_name(path)
    parts = [p.lower() for p in path.split("/")[:-1]]
    return (ext in {".md", ".txt", ""} and stem.lower() in AGENT_NOTES) or "memory-bank" in parts


def size_of(full):
    if os.path.isfile(full):
        return os.path.getsize(full)
    total = 0
    for dirpath, _, names in os.walk(full):
        for n in names:
            try:
                total += os.path.getsize(os.path.join(dirpath, n))
            except OSError:
                pass
    return total


def last_touched(root, path, tracked):
    if tracked:
        out = git(root, "log", "-1", "--format=%cs", "--", path)
        if out and out.strip():
            return out.strip()
    try:
        return datetime.date.fromtimestamp(os.path.getmtime(os.path.join(root, path))).isoformat()
    except OSError:
        return None


def read_text(full):
    try:
        if os.path.getsize(full) > MAX_TEXT:
            return None
        with open(full, "rb") as fh:
            data = fh.read()
    except OSError:
        return None
    if b"\0" in data[:4096]:
        return None
    return data.decode("utf-8", "ignore")


def find_refs(root, files, candidates):
    """For each candidate, list the other files that name it (path, file name, or a code file's stem)."""
    needles = {}
    for c in candidates:
        path = c["path"].rstrip("/")
        name, stem, ext = split_name(path)
        pats = [re.escape(path), r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])"]
        if ext in CODE_EXTS and len(stem) >= 4:
            pats.append(r"\b" + re.escape(stem) + r"\b")
        needles[c["path"]] = re.compile("|".join(pats))
        c["refs"] = []
    for f in files:
        text = read_text(os.path.join(root, f))
        if not text:
            continue
        for c in candidates:
            if f == c["path"]:
                continue
            m = needles[c["path"]].search(text)
            if m and len(c["refs"]) < 8:
                c["refs"].append(f"{f}:{text.count(chr(10), 0, m.start()) + 1}")


def layout(files, scope):
    base = scope.rstrip("/") + "/" if scope else ""
    rel = [f[len(base):] for f in files if f.startswith(base)]
    root_files = sorted(f for f in rel if "/" not in f)
    top = {}
    for f in rel:
        if "/" in f:
            d = f.split("/", 1)[0]
            top[d] = top.get(d, 0) + 1
    dirs = {}
    for f in rel:
        parts = f.split("/")[:-1]
        for i in range(len(parts)):
            parent, name = "/".join(parts[:i]), parts[i]
            dirs.setdefault(parent, set()).add(name)
    same_job = []
    for parent, names in sorted(dirs.items()):
        lowered = {n.lower(): n for n in names}
        for group in SAME_JOB:
            hit = sorted(lowered[n] for n in group if n in lowered)
            if len(hit) > 1:
                prefix = base + (parent + "/" if parent else "")
                same_job.append([prefix + h + "/" for h in hit])
    return {"root_files": root_files, "top_level_folders": dict(sorted(top.items())), "same_job_folders": same_job}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=".", help="any folder inside the repo")
    ap.add_argument("--path", default="", help="limit the inventory to this folder (repo-relative)")
    args = ap.parse_args()

    top = git(args.root, "rev-parse", "--show-toplevel")
    if not top:
        print(json.dumps({"error": "not a git repo, or git isn't installed"}))
        return 1
    root = os.path.normpath(top.strip())
    head = (git(root, "rev-parse", "--short", "HEAD") or "").strip() or None
    scope = args.path.replace("\\", "/").strip("/")

    tracked = set(zlist(git(root, "ls-files", "-z")))
    untracked = set(zlist(git(root, "ls-files", "-z", "--others", "--exclude-standard")))
    modified = set(zlist(git(root, "diff", "--name-only", "-z", "HEAD", "--"))) if head else set()
    ignored = zlist(git(root, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"))
    in_scope = (lambda p: p == scope or p.startswith(scope + "/")) if scope else (lambda p: True)
    files = sorted(p for p in tracked | untracked if in_scope(p) and os.path.lexists(os.path.join(root, p)))

    candidates, groups, notes, secrets = [], {}, [], []
    for p in files:
        is_tracked = p in tracked
        kind = secret_kind(p)
        if kind:
            secrets.append({"path": p, "kind": kind, "tracked": is_tracked})
            continue
        if is_kept(p):
            continue
        gen = generated_root(p)
        if gen:
            g = groups.setdefault(gen, {"path": gen, "kinds": ["generated"], "files": 0,
                                        "tracked": False, "untracked": False, "modified": False})
            g["files"] += 1
            g["tracked" if is_tracked else "untracked"] = True
            g["modified"] = g["modified"] or p in modified
            continue
        if is_agent_note(p):
            notes.append({"path": p, "tracked": is_tracked})
            continue
        kinds = kinds_for(p)
        full = os.path.join(root, p)
        if not kinds and os.path.isfile(full) and os.path.getsize(full) == 0:
            kinds = ["empty"]
        if kinds:
            candidates.append({"path": p, "kinds": kinds, "tracked": is_tracked, "modified": p in modified})

    find_refs(root, files, [c for c in candidates if set(c["kinds"]) - {"os-junk", "editor-backup", "log"}])
    for c in candidates:
        c.setdefault("refs", [])
    for g in groups.values():
        if g.pop("untracked") and g["tracked"]:
            g["tracked"] = "partly"
        candidates.append(g)
    for c in candidates:
        c["last_touched"] = last_touched(root, c["path"].rstrip("/"), bool(c["tracked"]))
        c["size"] = size_of(os.path.join(root, c["path"].rstrip("/")))

    scratch = []
    for p in ignored:
        if not in_scope(p.rstrip("/")):
            continue
        name = p.rstrip("/").rsplit("/", 1)[-1].lower()
        if name in SCRATCH_IGNORED or kinds_for(p.rstrip("/")):
            scratch.append({"path": p, "size": size_of(os.path.join(root, p.rstrip("/")))})
    scratch.sort(key=lambda s: -s["size"])

    print(json.dumps({
        "repo": root.replace(os.sep, "/"), "head": head, "scope": scope or ".",
        "files_scanned": len(files),
        "candidates": candidates,
        "for_update_docs": notes,
        "secrets": secrets,
        "ignored_scratch": scratch[:25],
        "layout": layout(files, scope),
    }, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
