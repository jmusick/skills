# skills

Agent skills I write and use with Claude Code, Codex, and other agents that support the [Agent Skills](https://agentskills.io) format.

## Skills

| Skill | What it does |
| --- | --- |
| [commit](skills/commit/SKILL.md) | Commits the current work with [Conventional Commits](https://www.conventionalcommits.org) messages. |
| [daily-news](skills/daily-news/SKILL.md) | Runs [Firelands Current](https://firelandscurrent.com)'s daily news budget: sweeps the paper's sources, verifies and drafts the best stories, and writes a review packet for the editor. Built for that paper's repo and its `packet.mjs` publishing tool. Needs `newsroom`. |
| [design-taste](skills/design-taste/SKILL.md) | Audits, polishes, or builds web UI so it stops reading as AI-generated: a catalog of generated-design tells, an accessibility and typography floor, motion timing, and a two-round screenshot critique. Uses Anthropic's `frontend-design` to set direction for new pages when it's installed. |
| [humanize](skills/humanize/SKILL.md) | Rewrites or audits text so it stops reading as AI-generated, keeping its meaning, facts, and voice. Built on Wikipedia's [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing). |
| [improve-codebase](skills/improve-codebase/SKILL.md) | Audits a codebase for the improvements most worth making, weighted toward the files git history says change and break most while still checking old, rarely changed code for risk, checks every finding against the code, reports a short ranked list with a "looks bad but is fine" section, and files the findings you pick as GitHub issues ready for `issue`. Each run can leave a record of what it covered, so later runs start where it stopped. Never edits code. |
| [improve-skills](skills/improve-skills/SKILL.md) | Audits agent skills for what makes them misfire, get ignored, or waste context, including steps and review rituals where a goal and done criteria would do, and the mechanical rules (frontmatter, links, invocation settings). Checks each finding against the files and the skill's git history, gives each skill a keep, improve, merge, or retire verdict, then makes the fixes you pick. |
| [interview](skills/interview/SKILL.md) | Interviews you about a project or feature in rounds of questions, each with its recommended answer, until every decision is settled, then writes a spec someone who wasn't there could build from. A fresh reader checks the spec before you get it, and it offers to split the spec into GitHub issues for `issue`. Never builds anything. |
| [issue](skills/issue/SKILL.md) | Clears out open Dependabot and other bot PRs and branches whose PR is done, then picks an open GitHub issue, works it, reviews it, pauses for you to test it, and commits the change so the issue closes when it's released. It can also work on its own branch with a PR, on several issues in parallel, or unattended. Needs `commit`; uses `update-docs` and Claude Code's `/code-review` when present. |
| [job-search](skills/job-search/SKILL.md) | Helps Justin apply to one job from a link he pastes (Indeed, LinkedIn, or an employer's posting). It reads the posting, flags knock-outs, prepares a resume, cover letter, and screening answers when they're needed, fills the application in the agent's built-in browser (or his Chrome) once he approves them, and stops at Submit for him. It logs every job and tracks where each application stands. Needs `humanize`, Claude in Chrome when the built-in browser can't be used, and python-docx and LibreOffice to build a tailored resume or cover letter. |
| [music-creation](skills/music-creation/SKILL.md) | Writes, revises, and critiques songs, lyrics, melodies, and arrangements, prepares ready-to-paste Suno packages, and can plan an EP or album. |
| [newsroom](skills/newsroom/SKILL.md) | Writes, edits, and checks news stories and headlines in AP style, following your publication's house style when the project has one, with story-type playbooks and editor flags. |
| [prospect](skills/prospect/SKILL.md) | Finds one local business in Stone Dragon Media's coverage area, checks its website, Google profile, and Facebook for a problem SDM can fix, writes a link-free first message from Justin, and once he approves it, fills it in by email, contact form, or Facebook for him to send, keeping a record so no one is contacted twice. Needs `humanize` and a browser signed in to Gmail and Facebook (the built-in one, or Claude in Chrome). |
| [release](skills/release/SKILL.md) | Cuts a release: works out the version bump from the Conventional Commits since the last tag, then tags and pushes. When nothing calls for a version, it still pushes the pending commits. |
| [seo-audit](skills/seo-audit/SKILL.md) | Audits a site or web project for search problems (crawling, indexing, canonicals, titles, structured data, link previews, JavaScript rendering, AI-crawler access), checking each page's raw HTML, traces each finding to the template that causes it, and fixes it on request. |
| [sprite](skills/sprite/SKILL.md) | Makes pixel-art sprites for Chomp Chomp Panic!: generates each animation with Codex CLI's image tool from a structured prompt and a reference image, then snaps it onto the game's frame grid, palette, and outline with the game repo's cleanup script and writes the strips the Unity importer expects. Needs [Codex CLI](https://github.com/openai/codex) installed and logged in. |
| [tidy](skills/tidy/SKILL.md) | Clears a repo of files nobody needs (scratch and temp files, logs, leftover AI-written reports, stray copies, finished audits, specs, and plans, committed build output) and proposes a clearer folder layout. Shows each proposal with its evidence, then removes or moves only what you approve: `git rm` or the Recycle Bin for removals, `git mv` with every reference fixed for moves. Leaves doc content to `update-docs` and code to `improve-codebase`. |
| [title](skills/title/SKILL.md) | Renames the session to match what was actually done in it. |
| [update-docs](skills/update-docs/SKILL.md) | Checks docs like README.md and AGENTS.md against the code, fixes what's no longer true, and proposes cleanups for stale or duplicated docs. |

## Options

Each skill runs with no options. These change what it does. Type them after the command (`/` in Claude Code, `$` in Codex), or say them in plain English.

### commit

| Option | What it does |
| --- | --- |
| `/commit <files>` | Commits only the named files and leaves the rest uncommitted. |

### daily-news

| Option | What it does |
| --- | --- |
| `--unattended` | Runs without stopping to ask, then imports the packet into local dev, syncs it to production and queues the Facebook posts. Anything that would need a decision is held for the editor instead. |
| `--date YYYY-MM-DD` | Builds the packet for that day instead of today. |

### design-taste

| Option | What it does |
| --- | --- |
| "audit", "review", "flag only", or "does this look AI?" | Reports findings with file and line, and changes nothing. The default when pointed at existing UI. |
| "polish" or "fix" | Fixes in place with the smallest changes that clear the findings, keeping the project's components, tokens, and identity. |
| "build" or "redesign" | Sets a direction for a new page or screen first, then builds to the floor and runs the critique. |

### humanize

| Option | What it does |
| --- | --- |
| "audit", "scan", "flag only", or "is this AI?" | Lists each AI-writing pattern it finds, with a fix, without rewriting. It never guesses who wrote the text. |
| a file path | Edits the prose in that file in place, leaving code, commands, and frontmatter alone. |

### improve-codebase

| Option | What it does |
| --- | --- |
| `/improve-codebase <path>` | Audits one directory or package instead of the whole repo. |
| `/improve-codebase <focus>` | Audits one area: `baseline`, `architecture` (or `structure`), `duplication`, `dead-code`, `types`, `correctness` (or `errors`), `tests`, `deps`, `performance`, or `security`. Combines with a path. |
| `quick` | Checks only the top 10 hotspots, reports only High-confidence findings, and skips the cold-file pass and the second-opinion check. |

### improve-skills

| Option | What it does |
| --- | --- |
| `/improve-skills <name or path> ...` | Reviews only the named skills or folders. |
| `quick` | Runs only the mechanical checks and the routing, structure, and across-skills reviews. |
| `eval` | Also runs the changed skills' evals, where a repo has them. They're billed model runs, so they're off by default. |

### interview

| Option | What it does |
| --- | --- |
| `/interview <idea>` | Interviews you about that idea. |
| `/interview <path>` | Reads a draft spec, notes, or doc, and interviews you about what it leaves unsettled. |
| `/interview #12` | Interviews you about GitHub issue 12, reading its comments too. |
| "one at a time" | Asks one question per message instead of a round at a time. |

### issue

| Option | What it does |
| --- | --- |
| `/issue 42` | Works issue 42, or resumes it if an earlier run left your PR open. With no number, it first merges, fixes, or closes open bot PRs and deletes branches whose PR is done (after one OK), then picks the most important open issue it can finish. |
| `/issue 12 15 18` | Works those issues in parallel, one subagent per issue in its own worktree. |
| `--batch [N]` | Picks a batch of up to N issues (default 4) and works them in parallel. |
| `--branch` | Works in its own worktree on a new branch and opens a PR, leaving your checkout alone. You review and merge it. |
| `--no-test` | Runs unattended: skips the local-dev test pause and every other stop to ask, the cleanup's OK included. Pairs with `/loop /issue --no-test` for a backlog. |

### job-search

| Option | What it does |
| --- | --- |
| `/job-search <url>` | Applies to one job: reads the posting, checks knock-outs, prepares the drafts for your OK, fills the form in the agent's built-in browser (Chrome when that can't be used), and stops at Submit. A LinkedIn link is applied to on the employer's own site when the job is there; Easy Apply gets filled only when you say so. |
| `/job-search <company>` | Picks up a job already on record, such as one drafted and not yet sent. |
| `/job-search status` | Lists drafted, applied, and interviewing jobs and the ones gone quiet, and offers to mark those quiet for 30 days as ghosted. |
| "I applied to Acme", "Acme rejected me" | Updates that job's record and stops. |
| "no insurance companies", "raise the floor to $90k" | Saves the preference to `preferences.md`. |

### music-creation

No options.

### newsroom

| Option | What it does |
| --- | --- |
| "edit" | Revises your draft instead of writing a new one, and says what changed. |
| "check", "AP check", "review", or "flag only" | Lists problems as editor flags, each with a fix, without rewriting. |

### prospect

| Option | What it does |
| --- | --- |
| `/prospect <town, industry, or business>` | Narrows the search to that town or industry, or researches the named business. |
| `/prospect follow-up` | Prepares the follow-ups that are due, for Justin to send, instead of a new first message. |
| "Maple Street said no thanks" | Updates that business's record and stops. |

### release

No options.

### seo-audit

| Option | What it does |
| --- | --- |
| "fix" | Fixes each finding at the template or config that causes it, rebuilds, and reruns the checker. Without it, it reports and changes nothing. |

### sprite

No options.

### tidy

| Option | What it does |
| --- | --- |
| `/tidy <path>` | Tidies one folder instead of the whole repo, and reviews only that folder's layout. |

### title

| Option | What it does |
| --- | --- |
| `/title <title>` | Uses that exact title as written. |
| `/title <guidance>` | Picks the title itself, following the guidance (`shorter`, `focus on the deploy fix`). |

### update-docs

| Option | What it does |
| --- | --- |
| `/update-docs <files>` | Checks only the named docs and skips the organization review. |

## Install

With the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add jmusick/skills
```

Or install one by hand by copying (or symlinking) its folder into your agent's skills directory:

```bash
cp -r skills/release ~/.claude/skills/
```

Claude Code reads `~/.claude/skills/`, Codex reads `~/.codex/skills/`.

## Layout

```
skills/
  <skill-name>/
    SKILL.md        # frontmatter (name, description) + instructions, 100 lines at most
```

Every skill is a single `SKILL.md` of 100 lines or fewer: no scripts, reference files, or templates.

Each skill is one self-contained folder, so it can be copied anywhere on its own. License notices for the few skills that adapt text from other projects are in [NOTICE.md](NOTICE.md). Some skills depend on another: `issue` commits through `commit`, `daily-news` writes its stories with `newsroom`, and `prospect` and `job-search` run their drafts through `humanize`, so install each pair together. `improve-codebase` and `interview` file issues for `issue` to work, and `improve-codebase` leaves docs drift to `update-docs`. `tidy` decides which files exist and where they live, and leaves what docs say to `update-docs` and code to `improve-codebase`. `issue` also runs `update-docs` and Claude Code's built-in `/code-review` when they're installed, and checks by hand when they're not, and `design-taste` lets Anthropic's `frontend-design` set the direction for new pages when it's installed. None turns off model invocation, so your agent can pick any of them up from plain English as well as from `/<name>` (Claude Code) or `$<name>` (Codex).

`commit` and `release` are meant as a pair: commit each piece of work as you go, then run `release` when you want to ship what's built up. Each works on its own too, since `release` reads any Conventional Commits history.
