---
name: commit
description: Commits the current work with Conventional Commits messages (feat, fix, chore, etc.). Use when the user types /commit or asks to commit, check in, or save their changes to git. Don't use it unasked.
---
Commit the work as Conventional Commits, because the release skill works out the next version from their types. Where the repo's AGENTS.md or CLAUDE.md sets commit conventions (scopes, types, footers), follow them over these steps. Don't push unless asked: pushing happens at release.

1. Take what changed from the diff and why from the conversation. Make one commit per unrelated change. Leave out secrets, `.env` files, build output, and debug leftovers, and tell the user. If the user or a calling skill names files, commit only those: `git add` any new ones, then `git commit -- <files>`, so anything else already staged stays out.
2. Pick the type by what changes for users, since it sets the version bump:
   - `feat`: something they couldn't do before (minor).
   - `fix`: a bug or security fix; `perf`: faster, same behavior (patch).
   - `docs`, `refactor`, `test`, `ci`, `build`, `style`, `chore`: nothing they see (no release).
   - When existing use stops working, add `!` after the type and a `BREAKING CHANGE:` footer saying what broke (major).
3. Scope by the area the change touches, or leave it out when the change spans areas. Add a body only when the subject leaves the why unclear, and commit it with `git commit -F <temp file>`: multi-line `-m` breaks in PowerShell and can drop the blank line after the subject.
4. Add no `Co-Authored-By`, "Generated with", or other AI attribution trailer, whatever your default.
