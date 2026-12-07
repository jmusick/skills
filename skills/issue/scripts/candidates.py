#!/usr/bin/env python3
"""Apply the issue skill's skip rules to the open issues and rank what's left.

Usage (from the repo):
  candidates.py                 rank the open issues
  candidates.py 12 15           report on the named issues (closed, claimed, waiting, ...)
  candidates.py --limit 200     read more issues (default 100)

Skips, with the reason: issues assigned to someone else, linked to someone else's open PR,
labelled blocked / wontfix / duplicate / invalid / on hold / stale / not planned, waiting on a
reply (the last comment has <!-- agent-waiting-for-reply -->), or naming an open issue in a
"Depends on #N" or "Blocked by #N" line. Lists your own open PRs' issues as resumable.

Before the issues, lists what to clean up first: open PRs by bots (Dependabot, Renovate) with
their CI and merge state, and local or remote branches whose PR is merged or closed and whose tip
is still that PR's last commit, so deleting them loses nothing. A branch with commits its PR
never had, or with no PR, isn't listed for deletion.
Ranks the rest by priority label (critical, urgent and p0 first, then priority: high and p1,
then p2; unlabeled issues come before p3 and low), then age.

It can't judge whether an issue is clear enough to finish, needs a decision, or is easy:
read the top candidates in full for that. Standard library only; needs gh, authenticated.
Exit code: 0 on success, 2 if gh fails.
"""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys

MARKER = "<!-- agent-waiting-for-reply -->"
SKIP_LABELS = {"blocked", "wontfix", "duplicate", "invalid", "onhold", "stale", "notplanned"}
PRIORITY = {"critical": 0, "prioritycritical": 0, "urgent": 0, "priorityurgent": 0, "priorityhigh": 1, "highpriority": 1,
            "prioritymedium": 2, "prioritylow": 4, "lowpriority": 4}
UNLABELED = 2.5  # after p0-p2 and high, before p3 and low
DEPENDS = re.compile(r"(?im)^[\s>*-]*(?:depends on|blocked by)\s*:?\s*((?:#\d+[\s,and]*)+)")
CLOSES = re.compile(r"(?i)\b(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)")
FIELDS = "number,title,state,labels,assignees,createdAt,body,comments,url"
FAILED = {"FAILURE", "ERROR", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE", "STALE"}


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or "gh " + " ".join(args) + " failed")
    return out.stdout


def git(*args):
    out = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return out.stdout if out.returncode == 0 else ""


def ci(rollup):
    """Summarize a PR's statusCheckRollup as passing, failing, pending, or no checks."""
    if not rollup:
        return "no checks"
    states = [(c.get("conclusion") or c.get("state") or "", c.get("status") or "COMPLETED") for c in rollup]
    if any(s in FAILED for s, _ in states):
        return "failing"
    if any(st != "COMPLETED" or s in ("PENDING", "EXPECTED", "") for s, st in states):
        return "pending"
    return "passing"


def cleanup(prs):
    """Return the lines of the cleanup section: bot PRs, then branches safe to delete."""
    lines = []
    bots = [p for p in prs if (p.get("author") or {}).get("is_bot") or (p.get("author") or {}).get("login", "").endswith("[bot]")
            or (p.get("author") or {}).get("login", "").startswith("app/")]
    if bots:
        lines.append(f"Bot PRs ({len(bots)}):")
        for p in sorted(bots, key=lambda p: p["number"]):
            state = [ci(p.get("statusCheckRollup")), (p.get("mergeable") or "UNKNOWN").lower()]
            if p.get("isDraft"):
                state.append("draft")
            lines.append(f"  #{p['number']}  {p['title']}  ({(p['author'] or {}).get('login')}; CI {', '.join(state)}; {p.get('headRefName')})")
    try:
        default = gh("repo", "view", "--json", "defaultBranchRef", "--jq", ".defaultBranchRef.name").strip()
        closed = json.loads(gh("pr", "list", "--state", "all", "--limit", "1000", "--json", "number,state,headRefName,headRefOid,isCrossRepository"))
    except (RuntimeError, ValueError):
        return lines + ["(couldn't read the closed PRs, so no branches are listed)"]
    open_heads = {p.get("headRefName") for p in prs}
    by_head = {}
    for p in closed:
        if p.get("state") != "OPEN" and not p.get("isCrossRepository"):
            by_head.setdefault(p["headRefName"], []).append(p)
    in_worktree = {l[len("branch refs/heads/"):] for l in git("worktree", "list", "--porcelain").splitlines() if l.startswith("branch refs/heads/")}
    tips = []  # (where, branch, sha)
    for l in git("ls-remote", "--heads", "origin").splitlines():
        sha, _, ref = l.partition("\t")
        tips.append(("remote", ref.removeprefix("refs/heads/"), sha))
    for l in git("for-each-ref", "--format=%(refname:short) %(objectname)", "refs/heads").splitlines():
        name, _, sha = l.rpartition(" ")
        tips.append(("local", name, sha))
    delete, kept = [], []
    for where, name, sha in tips:
        if name == default or name in open_heads or name not in by_head:
            continue
        if where == "local" and name in in_worktree:
            kept.append(f"  {where} {name}  (checked out in a worktree)")
            continue
        match = [p for p in by_head[name] if p.get("headRefOid") == sha]
        if match:
            p = match[0]
            delete.append(f"  {where} {name}  (PR #{p['number']} {p['state'].lower()})")
        else:
            nums = ", ".join(f"#{p['number']}" for p in by_head[name])
            kept.append(f"  {where} {name}  (has commits its PR {nums} never had)")
    if delete:
        lines.append(f"Branches to delete ({len(delete)}):")
        lines += delete
    if kept:
        lines.append(f"Branches left alone ({len(kept)}):")
        lines += kept
    return lines


def norm(label):
    return re.sub(r"[^a-z0-9]", "", label.lower())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("numbers", nargs="*", type=int, help="issues the user named")
    ap.add_argument("--limit", type=int, default=100)
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    try:
        me = gh("api", "user", "--jq", ".login").strip()
        issues = {i["number"]: i for i in json.loads(gh("issue", "list", "--state", "open", "--limit", str(args.limit), "--json", FIELDS))}
        prs = json.loads(gh("pr", "list", "--state", "open", "--limit", "200", "--json", "number,title,author,headRefName,isDraft,body,closingIssuesReferences,statusCheckRollup,mergeable"))
    except (RuntimeError, OSError, ValueError) as e:
        print(f"gh failed: {e}")
        return 2

    linked = {}  # issue number -> [(pr number, author, draft)]
    for pr in prs:
        nums = {ref["number"] for ref in pr.get("closingIssuesReferences") or []}
        nums |= {int(n) for n in CLOSES.findall(pr.get("body") or "")}
        if m := re.match(r"issue-(\d+)\b", pr.get("headRefName") or ""):
            nums.add(int(m.group(1)))
        for n in nums:
            linked.setdefault(n, []).append((pr["number"], (pr.get("author") or {}).get("login"), pr.get("isDraft")))

    state_cache = {}

    def is_open(n):
        if n in issues:
            return True
        if n not in state_cache:
            try:
                state_cache[n] = json.loads(gh("issue", "view", str(n), "--json", "state"))["state"] == "OPEN"
            except (RuntimeError, ValueError):
                state_cache[n] = False
        return state_cache[n]

    def status(i):
        """Return (kind, reason): kind is work, resume, or skip."""
        if i.get("state", "OPEN") != "OPEN":
            return "skip", "closed"
        others = [a["login"] for a in i.get("assignees") or [] if a["login"] != me]
        if others:
            return "skip", "assigned to " + ", ".join(others)
        mine = [p for p in linked.get(i["number"], []) if p[1] == me]
        theirs = [p for p in linked.get(i["number"], []) if p[1] != me]
        if theirs:
            return "skip", "open PR " + ", ".join(f"#{p[0]} by {p[1]}" for p in theirs)
        if mine:
            return "resume", "your open PR " + ", ".join(f"#{p[0]}" + (" (draft)" if p[2] else "") for p in mine)
        bad = [l["name"] for l in i.get("labels") or [] if norm(l["name"]) in SKIP_LABELS]
        if bad:
            return "skip", "labelled " + ", ".join(bad)
        comments = i.get("comments") or []
        if comments and MARKER in (comments[-1].get("body") or ""):
            return "skip", "waiting on a reply to the last comment"
        texts = [i.get("body") or ""] + [c.get("body") or "" for c in comments]
        deps = sorted({int(n) for t in texts for group in DEPENDS.findall(t) for n in re.findall(r"#(\d+)", group)} - {i["number"]})
        open_deps = [n for n in deps if is_open(n)]
        if open_deps:
            return "skip", "depends on open " + ", ".join(f"#{n}" for n in open_deps)
        return "work", "assigned to you" if i.get("assignees") else ""

    def rank(label):
        n = norm(label)
        m = re.fullmatch(r"(?:priority)?p(\d)", n)
        return int(m.group(1)) if m else PRIORITY.get(n)

    def tier(i):
        ranks = [r for l in i.get("labels") or [] if (r := rank(l["name"])) is not None]
        return min(ranks, default=UNLABELED)

    def line(i, reason=""):
        age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(i["createdAt"].replace("Z", "+00:00"))).days
        labels = ", ".join(l["name"] for l in i.get("labels") or [])
        return f"  #{i['number']}  {age}d  {i['title']}" + (f"  [{labels}]" if labels else "") + (f"  ({reason})" if reason else "")

    if clean := cleanup(prs):
        print("Clean up first:")
        print("\n".join(clean))
        print()

    if args.numbers:
        print("Named issues:")
        for n in args.numbers:
            i = issues.get(n)
            if i is None:
                try:
                    i = json.loads(gh("issue", "view", str(n), "--json", FIELDS))
                except (RuntimeError, ValueError):
                    print(f"  #{n}  not found")
                    continue
            kind, reason = status(i)
            print(line(i, {"work": "workable", "resume": "resume", "skip": "skip"}[kind] + (f": {reason}" if reason else "")))
        return 0

    groups = {"work": [], "resume": [], "skip": []}
    for i in issues.values():
        kind, reason = status(i)
        groups[kind].append((i, reason))
    groups["work"].sort(key=lambda x: (tier(x[0]), x[0]["createdAt"]))
    print(f"Open issues read: {len(issues)}" + (f" (the limit; pass --limit to read more)" if len(issues) >= args.limit else ""))
    print(f"\nCandidates, best first ({len(groups['work'])}). Read the top ones in full before choosing:")
    for i, reason in groups["work"]:
        print(line(i, reason))
    if groups["resume"]:
        print(f"\nResumable ({len(groups['resume'])}):")
        for i, reason in groups["resume"]:
            print(line(i, reason))
    if groups["skip"]:
        print(f"\nSkipped ({len(groups['skip'])}):")
        for i, reason in sorted(groups["skip"], key=lambda x: x[0]["number"]):
            print(line(i, reason))
    return 0


if __name__ == "__main__":
    sys.exit(main())
