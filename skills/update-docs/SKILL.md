---
name: update-docs
description: Checks a repo's docs (README, AGENTS.md, CLAUDE.md, CONTRIBUTING, docs/ guides, privacy policy, agent notes like TODO.md) against the code, fixes what's no longer true, and proposes deleting, merging, or moving docs that are stale, duplicated, or misplaced. Use when the user types /update-docs or asks to update, sync, audit, check, clean up, tidy, or organize the docs, asks whether the README is still accurate, or says the docs are a mess or have piled up. Not for writing new docs, de-AI'ing prose (humanize does that), or changelog entries and version bumps, which release does.
---
Make the repo's docs true about the code as it is now, and keep them organized so people and agents can find what they need. Edit docs only, not code.

- **Apply directly:** fixes inside a file: wrong facts, broken links, terms, finished items in agent notes.
- **Propose, then wait:** anything changing which files exist or where content lives (delete, move, merge, split, add an index). The user approves by number: a deleted or merged file is hard to review in a diff, and a move breaks links the diff doesn't show.

If the user or a calling skill limits the run (named files, or docs a diff could have made wrong), check only those and skip the organization review; don't stop for approval, and list structural ideas under "Noticed, not done".

## 1. Read the rules and sort the docs

Read AGENTS.md and CLAUDE.md first; their doc rules ("keep the README table in sync") are claims to check too. If CLAUDE.md only imports AGENTS.md, edit AGENTS.md. Sort each doc:

- **Living docs** must be true now: README, AGENTS.md, CLAUDE.md, CONTRIBUTING, SECURITY, `docs/` guides, nested READMEs, `.github/` templates, the privacy policy wherever it lives.
- **Dated records** were true when written: ADRs, plans, specs, audits, postmortems, past changelog entries (a date in the name, a `Status:` line, `adr/` or `plans/`). Leave them alone: rewriting one falsifies the record. A spec `git log` shows edited alongside its code is living. Whether a finished record should exist is tidy's call.
- **Agent notes** pile up: `TODO.md`, `PLAN.md`, `NOTES.md`, scratch files, `memory-bank/`, notes under `.claude/` (its settings, commands, agents, and skills are config).
- **Out of scope:** files that are the product (SKILL.md bodies, prompts, templates, fixtures), LICENSE and notices, generated docs (fix the source), and the CHANGELOG and versions, which release maintains.

## 2. Check living docs against the repo

Treat each statement as a claim and verify it by reading code or running a read-only command, not from memory of how a tool usually works:

- **Paths and names** exist where stated. **Commands** exist (package scripts, Makefile, CI) with the right flags and package manager. **Versions** match manifests and CI.
- **Catalogs and counts** (skills, commands, endpoints, env vars) match what's on disk both ways, with descriptions matching the source. **Config** keys and defaults match the code that reads them.
- **Links:** every relative link's target exists with the exact case (a wrong-case path works on Windows and macOS but breaks on GitHub), and every `#anchor` matches a heading's GitHub slug (lowercase, punctuation except hyphens dropped, spaces to hyphens, `-1` for duplicates) or an `id`. Ignore links inside code. Don't fetch external links unless asked.
- **Examples** use functions and options that still exist. **Stated rules** hold ("no build step"). **Gaps:** a user-facing feature, command, or top-level folder no doc mentions where a reader would look.

## 3. Find contradictions

Compare docs covering the same ground: setup in README vs CONTRIBUTING, rules in AGENTS.md vs CONTRIBUTING, versions, defaults, names. When the code settles it, fix the wrong doc. When it can't (a policy, a process, an intent), list both claims with `file:line` under "Needs your call".

## 4. Check agent notes

Check each item against the code and history. Remove done items; propose deleting a notes file that's all done or stale.

## 5. Check the privacy policy

If there is one, list its claims (what's collected, which services get it, what's stored on the device, retention, contact), then check them against what the code does. Start with the manifests, then search source, templates, config, `.env.example`, and env var names (`*_DSN`, `*_WRITE_KEY`, `NEXT_PUBLIC_*_ID`) for: analytics (`gtag(`, `plausible`, `posthog`, `mixpanel`, `@segment/`, `umami`, `cloudflareinsights`, `clarity.ms`); session replay (`hotjar`, `fullstory`, `logrocket`); ad pixels (`fbq(`, `snap.licdn.com`, `ttq.`, `adsbygoogle`); error and log services (`@sentry/`, `bugsnag`, `@datadog/`, request loggers, `x-forwarded-for`, `req.ip`); auth (`next-auth`, `@clerk/`, `auth0`, `supabase`); payments (`stripe`, `paddle`); email and SMS (`resend`, `@sendgrid/`, `postmark`, `mailchimp`, `twilio`); AI APIs sent user content (`openai`, `@anthropic-ai/sdk`, `@google/genai`); embeds (`youtube.com/embed`, `fonts.googleapis.com`, `recaptcha`, `turnstile`, `intercom`, `calendly`); mobile SDKs; device storage (`document.cookie`, `Set-Cookie`, `localStorage`, `indexedDB`); collected fields (form inputs, schemas, migrations, geolocation, uploads); retention (TTLs, purge jobs, log settings); and the host (`vercel.json`, `wrangler.toml`), which sees IPs. An installed but never-imported dependency sends nothing: confirm the call site.

Compare services both ways, cookies and storage keys (third-party ones included), collected data against fields and columns, each retention period against something that enforces it, and the contact address against README and `SECURITY.md`. Fix the factual lists the code settles, changing "last updated" only when content changes. Flag, don't edit, anything that changes a commitment (collected, shared, sold, kept) or that the code can't confirm, with evidence, the contradicted line, and suggested wording; the user may want a lawyer.

## 6. Review organization

Look for docs no longer needed (a removed feature, superseded, an empty stub, a finished notes file), with evidence; duplication that will drift (keep it where readers look first or more docs link, and link from the other; AGENTS.md may restate a few rules agents must see); misplaced content (long reference in the README that belongs in `docs/`, run steps buried in a design doc, human-only background in AGENTS.md, which loads into every agent session); one doc on unrelated topics, or many tiny docs on one; and findability: docs nothing links to (check that code doesn't load one before calling it unused), a large `docs/` with no index, a README that never points to `docs/`. If the docs are scattered, propose a target layout as a short tree, but a small repo with a good README is already organized.

## 7. Apply the fixes

Make the smallest edit that makes each doc true, keeping its voice and structure; this is a correctness pass, not a rewrite. Flag what you can't verify rather than guessing, since readers trust what's written. Remove docs for things that no longer exist instead of hedging them. Use one term per thing, the one the code uses.

## 8. Report and propose

Don't commit. Report, then stop and wait, listing every doc checked and leaving out empty sections:

```
Updated docs
- README.md: added update-docs to the skills table; fixed the install path
- TODO.md: removed 3 items that shipped

Needs your call
- CONTRIBUTING.md:14 says PRs need two reviews; AGENTS.md:31 says one
- PRIVACY.md says no third parties get data, but src/analytics.ts:12 sends page views to Plausible

Proposed changes (reply with the numbers to apply, "all", or "none")
1. Delete docs/setup-old.md: superseded by the README's Install section, nothing links to it
2. Merge docs/env.md into docs/config.md: same env var table in both, already drifting
3. Delete NOTES.md (untracked, so it can't be recovered): every item is done

Noticed, not done (limited runs only)

Checked, no changes: SECURITY.md, docs/api.md
```

Mark untracked files in proposals, since deleting one loses it for good. With no proposals, offer to commit the edits as `docs:` (no release) and stop.

## 9. Apply what's approved

Only the approved numbers. Move tracked files with `git mv` so history follows. When merging, keep everything from the source not already in the target, then delete the source. After any move, merge, or delete, `git grep -n` the old path and file name across the repo (AGENTS.md and code comments included), fix each hit, and recheck the links. Report in the same format and offer to commit as `docs:`.
