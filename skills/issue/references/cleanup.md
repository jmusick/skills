# Cleanup

Read this when `scripts/candidates.py` prints **Clean up first** and the user didn't name issues, or asked only for the cleanup. Step numbers refer to SKILL.md.

Bot PRs and dead branches come first because they rot: each new commit on the default branch makes a waiting dependency bump likelier to conflict, and a pile of stale branches hides the ones that matter. Touch only what the script lists: bot PRs (Dependabot, Renovate) and branches whose PR is merged or closed. Other people's PRs and branches with commits no PR has are their work, so leave them alone.

1. **Plan.** For each bot PR, `gh pr view N --json title,body,mergeable,mergeStateStatus,statusCheckRollup`, since the script's merge state is often `unknown` until GitHub computes it. Pick an action:
   - **Merge:** CI passes and it's mergeable. Flag a major-version bump, from the PR body's release notes, with any breaking change that touches this repo's code.
   - **Wait:** CI is pending. Run `gh pr checks N --watch` in the background and decide again when it finishes.
   - **Rebase:** it conflicts. Comment `@dependabot rebase` (for Renovate, tick the rebase box in its PR body), wait for the new CI run, and decide again. If it still conflicts, treat it as failing.
   - **Close:** a newer bot PR bumps the same dependency, or the default branch already has that version or newer. Close it with `gh pr close N --delete-branch --comment "<one-line reason>"`.
   - **Fix:** CI fails. This becomes the run's work in place of an issue (step 7 below).
2. **Ask once.** Post the list: each PR with its CI state and action, then each branch to delete. The user can strike items. Unattended: don't ask, and go on.
3. **Merge** the approved PRs one at a time with `gh pr merge N --squash --delete-branch`, rechecking the next one's merge state first: two bumps to the same lockfile conflict once the first lands. Release reads the squash subject, so when the PR title isn't a Conventional Commit, pass `--subject "chore(deps): <title, lowercased first word>"`.
4. **Delete branches:** remote with `git push origin --delete <branch>`, local with `git branch -D <branch>`; `-D` because a squash-merged branch never looks merged to git. GitHub can restore a remote branch from its PR page if one was wrong.
5. **Sync:** on the default branch, `git pull --ff-only`, then `git fetch --prune`. With `--branch`, just `git fetch --prune origin`. If the pull fails because it would touch the user's uncommitted files, stop and say so.
6. **Go on.** With nothing left to fix, carry on to pick an issue (step 2), since merging and deleting took little of the run. Stop here instead if the user asked only for the cleanup.
7. **Fix a failing PR** instead of working an issue, and fix one per run. In a batch, each failing PR takes a slot ahead of the issues, briefed like one but in its PR's worktree. Size it as step 3 does. Check the PR's branch out in a worktree (`git fetch origin <branch>`, then `git worktree add ../<repo>-pr-N <branch>`), and use the worktree's absolute path for every command, as `references/branch-mode.md` does. Read the failure with `gh run view <id> --log-failed`. Fix the code the new version broke, not the version: pinning back only defers the bump. If the new version is broken upstream, close the PR with the link instead and tell the user. Then run steps 4 to 6 (criteria: CI passes on the bump), commit with the commit skill on that branch, push, wait on `gh pr checks N --watch`, and merge as above. A push to a Dependabot branch stops Dependabot rebasing it, so merge soon. If it can't be finished, take the failure path's "A PR exists" bullet.

The report leads with the cleanup: what merged, what was closed and why, what was fixed, and which branches went.
