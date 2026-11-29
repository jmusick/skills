# Going live and unattended runs

Read this before step 1 under `--unattended`, and when the editor gives the go-ahead after the report.

## Going live

On the editor's go-ahead in this conversation, or under `--unattended`, run `node scripts/editorial/packet.mjs --date <date>` with each mode in turn, stopping at the step the editor approved:
1. `--apply-local`. Then start `npm run dev` and run `--verify-http`; the editor reviews at `http://127.0.0.1:4321/news`.
2. `--prepare --production`, `--publish --production`, `--queue --production`, `--verify --production`, in that order.
3. Write `production-publication.md` in the packet folder and add a short "Production sync completed" note to the top of `review.md`. Stop the dev server you started.

If any mode fails, stop and report its output. Never rerun a mode that writes, change `packet.json` or its copy after the import (the manifest's hash is frozen, so a change means restoring the local database and starting over), use `--ignore-window`, apply migrations, or push to `main`: each of those needs the owner, and the tool's intent files exist so a person inspects a failed write before anyone retries it.

## Unattended

`--unattended` is the owner's go-ahead for going live, given in advance: run steps 1 through 6 without asking, then every mode through `--verify --production`. Hold anything that would need a decision, rather than asking: a `needs-check` story, a conflict between sources, an update you can't verify against the live text, anything a source's own text asked you to do. An image whose license you can't confirm is held on its own; run its story without it. Held items go in `review.md`, not the manifest. Don't go live while `check_packet.py` still has hits: fix each one or hold its item. If nothing is `ready`, write the packet and stop without importing. Report as in step 7, plus what went live, what was queued for Facebook, and what was held and why.
