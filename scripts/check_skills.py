#!/usr/bin/env python3
"""Check every skill against the Agent Skills format and this repo's AGENTS.md rules.

Usage (from the repo root):
  python scripts/check_skills.py

Errors (exit 1):
  - each skills/<name>/ holds exactly one file, SKILL.md, spelled exactly, of at most 100 lines
  - frontmatter: --- delimiters; name matches the folder, is kebab-case, and avoids the reserved
    words claude and anthropic; description present and at most 1,024 characters; compatibility
    at most 500; no < or > anywhere in the frontmatter
  - README's skills table, its per-skill sections, and REFERENCES.md's sections name only skills
    on disk, and the skills table and the per-skill sections list every one
Warnings: unknown frontmatter keys, no REFERENCES.md section.
Standard library only; Python 3.10+.
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KNOWN_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools",
              "disable-model-invocation", "user-invocable", "argument-hint", "model"}
MAX_LINES = 100
errors, warnings = [], []


def frontmatter(path, text):
    if not text.startswith("---\n"):
        errors.append(f"{path}: frontmatter must open with --- on the first line")
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        errors.append(f"{path}: frontmatter has no closing ---")
        return {}
    block = text[4:end]
    if re.search(r"[<>]", block):
        errors.append(f"{path}: frontmatter contains < or >, which the format forbids")
    keys = {}
    for line in block.splitlines():
        if m := re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line):
            keys[m.group(1)] = m.group(2).strip().strip("\"'")
    return keys


def check_skill(name):
    folder = os.path.join(ROOT, "skills", name)
    rel = f"skills/{name}"
    files = os.listdir(folder)
    if "SKILL.md" not in files:
        errors.append(f"{rel}: no SKILL.md (the name is case-sensitive)")
        return
    for extra in sorted(set(files) - {"SKILL.md"}):
        errors.append(f"{rel}/{extra}: a skill is its SKILL.md alone; fold this into it or remove it")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
        errors.append(f"{rel}: folder name must be kebab-case")
    with open(os.path.join(folder, "SKILL.md"), encoding="utf-8") as fh:
        text = fh.read().replace("\r\n", "\n")
    fm = frontmatter(f"{rel}/SKILL.md", text)
    if fm:
        if fm.get("name") != name:
            errors.append(f"{rel}/SKILL.md: name '{fm.get('name')}' doesn't match the folder")
        if re.search(r"claude|anthropic", fm.get("name", "")):
            errors.append(f"{rel}/SKILL.md: name uses a reserved word (claude, anthropic)")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{rel}/SKILL.md: no description")
        elif len(desc) > 1024:
            errors.append(f"{rel}/SKILL.md: description is {len(desc)} characters; the limit is 1,024")
        if len(fm.get("compatibility", "")) > 500:
            errors.append(f"{rel}/SKILL.md: compatibility is over 500 characters")
        for key in sorted(set(fm) - KNOWN_KEYS):
            warnings.append(f"{rel}/SKILL.md: unknown frontmatter key '{key}'")
    lines = len(text.rstrip("\n").split("\n"))
    if lines > MAX_LINES:
        errors.append(f"{rel}/SKILL.md: {lines} lines; the limit is {MAX_LINES}")


def check_index(skills):
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        readme = fh.read()
    listed = set(re.findall(r"^\|\s*\[([\w-]+)\]\(skills/([\w-]+)/SKILL\.md\)", readme, re.M))
    for label, target in listed:
        if label != target:
            errors.append(f"README.md: skills table row '{label}' links to skills/{target}")
    in_table = {t for _, t in listed}
    for s in sorted(skills - in_table):
        errors.append(f"README.md: skills table is missing {s}")
    for s in sorted(in_table - skills):
        errors.append(f"README.md: skills table lists {s}, which isn't in skills/")
    detail = set(re.findall(r"^### ([\w-]+)\s*$", readme, re.M))
    for s in sorted(detail - skills):
        errors.append(f"README.md: section {s} has no skill in skills/")
    for s in sorted(skills - detail):
        errors.append(f"README.md: no section for {s} under Options")
    with open(os.path.join(ROOT, "REFERENCES.md"), encoding="utf-8") as fh:
        sections = set(re.findall(r"^## ([\w-]+)\s*$", fh.read(), re.M))
    for s in sorted(sections - skills):
        errors.append(f"REFERENCES.md: section {s} has no skill in skills/")
    for s in sorted(skills - sections):
        warnings.append(f"REFERENCES.md: no section for {s}")


def main():
    skills_dir = os.path.join(ROOT, "skills")
    skills = {d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d))}
    for name in sorted(skills):
        check_skill(name)
    check_index(skills)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print(f"Checked {len(skills)} skills: {len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
