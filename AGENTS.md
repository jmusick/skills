# AGENTS.md

This repo holds agent skills in the [Agent Skills](https://agentskills.io) format. There is no build or package manager, and no evals. The files are the product.

Run `python scripts/check_skills.py` before committing. It checks every skill against the format's rules and the ones below: frontmatter, file names, one `SKILL.md` of at most 100 lines and nothing else, and the README index.

CI (`.github/workflows/ci.yml`) runs that check and calls the shared [jmusick/ci](https://github.com/jmusick/ci) baseline (a secret scan, plus dependency review on pull requests), pinned by commit SHA; Dependabot (`.github/dependabot.yml`) keeps the GitHub Actions pins current. The **CI gate** job is the one check to require.

## Layout

- `skills/<name>/SKILL.md`: one folder per skill, holding only its `SKILL.md`, at most 100 lines. The folder name must match the `name` in the frontmatter. No skill has scripts, references, assets, evals, or Codex settings.
- `scripts/check_skills.py`: the repo's own check, run by CI. It isn't part of any skill.
- `README.md`: the public index. Keep its skills table and its section for each skill under Options in sync when you add, rename, or remove a skill. Each section's options table lists every argument, flag, or mode the skill accepts.
- `NOTICE.md`: the MIT notices for skills that adapt text from other projects, which that license requires. Add one when a skill adapts licensed text; plain inspiration needs no credit.

## Writing a skill

- Frontmatter needs `name` (lowercase, hyphens) and `description` (at most 1,024 characters, no `<` or `>`). Add `compatibility` when a skill needs more than the agent: a CLI, a specific repo, a signed-in browser.
- The description is the only text the agent sees when deciding whether to use a skill. Say what the skill does, then the phrases and situations that should trigger it, in the words users type.
- A skill is its `SKILL.md` alone, at most 100 lines. Every line costs context on every run, so keep only what the model wouldn't do unaided. Write a check the model does unreliably by reading as an exact command or a step-by-step check, not a bundled script, and put templates inline.
- Give the goal, why it matters, and what done looks like, then let the model choose how: current models plan, reason, and check their own work unprompted, and a fixed method is wrong whenever the case differs. Prescribe steps only where order or completeness matters (an approval before an outward action, an irreversible operation, a sequence a tool requires). Check the finished result once against the done criteria, with a retry limit, rather than adding review after each step. Leave out boosters (MUST, CRITICAL, "be extra careful") and scaffolds for how to think, and point at the repo's own conventions rather than deciding them in advance.
- Write instructions in the imperative, and say when a rule applies and why when the reason isn't obvious.
- A skill gets copied or symlinked on its own, so it can't depend on any file beside it. If it calls another skill by name, say so in the README so people install both.
- No skill sets `disable-model-invocation: true`, so all of them are model-invocable. Keep it that way: making one manual-only for Codex takes an `agents/openai.yaml`, which the one-file rule rules out, and the setting also stops one skill from calling another.

## Commits

Use [Conventional Commits](https://www.conventionalcommits.org), with the skill name as the scope: `feat(title): add trigger phrases`, `fix(release): stop on uncommitted changes`, `docs: update the skills table`. The type sets the next version, so pick it by what changes for people using the skill: `feat` for something new (minor), `fix` for a correction (patch), `!` after the type for a breaking change such as a rename or removal (major), and `docs`, `chore`, or `ci` for anything that doesn't change a skill's behavior (no release).

Commit as you go, and cut releases with the `release` skill, which tags `vX.Y.Z` and pushes. There are no version files, so the tags are the version.
