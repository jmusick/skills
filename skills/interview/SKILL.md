---
name: interview
description: Interviews the user about a project or feature in rounds of questions, each with a recommended answer, until every decision is settled, then writes a spec a builder could work from without them, has a fresh reader check it, and offers to split it into GitHub issues for the issue skill. Never builds anything. Use when the user types /interview, or asks to be interviewed, grilled, or questioned about an idea, plan, project, or feature; asks to spec out, scope, flesh out, or think through something before building it; or asks for a spec, PRD, design doc, or requirements from a rough idea, a file, or a GitHub issue. Not for writing up a design the conversation has already settled, or for building from an existing spec.
---

# Interview

Turn an idea into a spec by asking the questions only the user can answer, then write down what they decided so someone who wasn't there could build it. The user owns every decision: find the facts, show the choices, recommend one, and keep going until nothing that matters is assumed. A long interview the user nods through has decided nothing, so ask questions that make them think.

## Rules

1. **Facts are yours, decisions are theirs.** Never ask what the request, repo, files, or a quick search can answer: look it up and say what you found. Hand slow lookups to a background subagent; only questions depending on it wait. Never settle a decision they haven't handed you, even an obvious one: recommend it and let them accept.
2. **Nothing gets built.** Reading and exploring are fine; product code, scaffolding, installs, and implementation skills are not, until the spec is approved and the user asks. Models tend to collapse the interview into an outline and start building; the spec is the deliverable.
3. **Only what they said is theirs.** Anything you fill in goes in the spec labeled as your call, with the reason. A default they never heard is one they couldn't reject.
4. **Ask only what changes what gets built.** If every answer leads to the same build, don't ask.

## Input

`/interview <idea>` starts from the text. `/interview <path>` reads the draft or notes and interviews about its gaps. `/interview #12` (or an issue URL) reads `gh issue view 12 --json title,body,comments`; where comments disagree, that's a question. `one at a time`, anywhere or mid-interview, asks one question per message. No argument: ask what to interview about, in one open line.

## 1. Look before you ask

In a repo, read the README, AGENTS.md or CLAUDE.md, existing specs, and the code the request touches, until you can explain how it works today and what the change would touch. With no code, the how (platform, tools, materials, hosting, budget) becomes part of the interview. Then check: if the request already settles everything, say so, list your assumptions, and offer the short spec now. If it's really several independent projects, agree on an order and do them one at a time.

## 2. Open

Restate the request in your own words (what, for whom, why, as far as they've said) in a few lines, plus anything you found that bears on it: a constraint, a conflict with existing code, a cheaper path. Invite corrections in one line. If they haven't said why they want it, ask that first as one open question with no options, saying what the answer would change: options steer people toward your guesses, and their own words carry the intent you need later.

## 3. Rounds

Picture a tree of decisions. The **frontier** is every open decision whose prerequisites are settled. Each round asks the whole frontier and nothing else; recompute it after each round. Each question gets a short title, the question specific to their project, two to four concrete options with their trade-offs when choices can be named, and your recommendation with one line of why, worded so "yes" accepts it.

With a question tool (Claude Code's AskUserQuestion), ask up to four per call, your pick first with "(Recommended)"; a bigger round takes several calls without re-planning between them. Open questions go in plain text. Without the tool, number them so the user can answer "1 yes, 2 B, 3 no because...":

```
**Q1. <title>**: <question, with options A/B/C>
Recommended: <answer>, because <reason>.
```

After each round, play back what's settled in a line per decision, and say plainly when an answer contradicts an earlier one or the code, asking which wins.

**Coverage** (check yourself against it; never read it out): why now and what success looks like; who uses it and the scenarios that matter, first-time and failure included; goals, non-goals, anti-goals (failure even if it works); what exists and what they've tried; the things it tracks and their states; edges (errors, empty states, limits, concurrent use, bad input); security and privacy when data, money, or access is involved; dependencies and what happens when they fail; constraints; how they'll know it works.

**The how.** Someone who asks about trade-offs wants the options with your pick; someone who talks only about outcomes is handing you the how, so make those calls and state each in a line. When the how has real choices, offer two or three approaches grounded in what the project already uses. How something should look or feel can't be settled by description: offer a text sketch or throwaway mockup to react to.

**Answers:** "I don't know" is an answer; record it as open unless a lookup or prototype would settle it. "You decide" means make a concrete call. "Wrap up" means stop asking; everything unsettled goes in Open questions. If the tree keeps growing (about eight major areas, or rounds opening areas instead of closing them), propose splitting the scope.

## 4. Confirm

Done when the frontier is empty. Before writing, send a short summary of their decisions, your calls (with reasons), and what's open, and write only after they say it matches.

## 5. Write the spec

Put it in the project's spec folder if it has one (`docs/specs/`, `specs/`, `docs/design/`), else `docs/specs/YYYY-MM-DD-<topic>.md`, or where the user prefers; say where and leave it uncommitted. Use the project's own nouns, not PM boilerplate. Leave out file paths and code, which go stale, except a snippet that records a decision more exactly than prose (a schema, a state machine). Drop sections that don't apply rather than writing "N/A":

- `# <Title>`, then `<YYYY-MM-DD> · Draft · Written from an interview with the user`.
- **Problem and why:** from the point of view of the people who have it; why it matters now.
- **Goals**, each checkable ("a member can vote from their phone in under a minute", not "easy voting"); **Non-goals** (what they turned down is often the most useful line); **Anti-goals**.
- **Users and scenarios**, most important first, each a slice that could be built and shown alone: a sentence on what happens, then **Given** / **when** / **then** lines.
- **Decisions:** a table of `# | Decision | Why | Decided by`, numbered D1, D2, with `user` or `agent` (your calls, which they should check first).
- **Approaches considered** (only when the how had real choices), **Constraints**, **Edge cases and failures**, **Open questions** (what, who can settle it, what it blocks; "None" only if nothing is), **Left to the builder**.

## 6. Builder check

Tell the user a reviewer is reading it first. Give a fresh subagent only this, with nothing from the interview: "You are an experienced <the person who'd build this>. You've been handed the spec at <path> and asked to plan how to build it. You can read the project's files but can't talk to its authors. Report only the questions you'd need answered first, where a wrong guess would change what gets built, each with why it changes the plan, most important first. Skip what the spec leaves to the builder, what you could reasonably decide, and wording. Report contradictions between sections as questions. If nothing important is left, say so." Without a subagent, read it as that builder yourself.

Sort its questions: answered already (put the answer in the spec), minor (settle it and mark it your call), or theirs (only the user can answer and it changes the build). Ask the last kind as one final round, then update the spec.

## 7. Hand over

Give the spec's path, your calls for them to check, and any open questions. If it's a GitHub repo and `gh` works, offer to split it into issues for `/issue`. Only on a yes: ask them to commit and push the spec first (issue links must resolve on GitHub, and `/issue --branch` starts from the remote), then file one issue per slice that can be built, tested, and shipped alone, in build order, with the repo's existing labels. Title each with an imperative saying what it delivers ("Let members vote from the meeting page"). Body, written for an agent that has the spec but not the interview:

- **What:** one to three sentences, then `Part of [<spec title>](<repo-relative path>), scenario "<title>".`
- **Done when:** a checkbox per Given/When/Then this slice must satisfy, copied as written, and per decision it puts into effect, with its D number.
- **Not in this issue:** what neighboring slices cover. Then `Depends on #N` when it depends on one.

Write each body to a temp file and run `gh issue create --title "..." --body-file <file>`. End with each URL and the next step (`/issue N`, or `/issue N M ...`), then stop.
