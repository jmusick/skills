# Without Python

Use these only when the helper scripts can't run.

## Opening the packet (instead of `open_packet.py`)

1. Create `editorial/<date>/` in the library, with `drafts/`, `evidence/` and `images/`. If the folder already has a `packet.json` or `local-import.json`, stop: that day has a run in progress, and the tool won't adopt it.
2. Snapshot the site to `evidence/existing-content.json` with read-only `npx wrangler d1 execute DB --local --json --command "SELECT ..."` queries: `news_articles` (slug, headline, summary, section, community, status, featured, published_at, lead_media_id), `events` (slug, title, category, starts_on, start_time, venue, community, status) and `media` (id, filename, alt, caption, credit, created_at). If there's no local database, run `npm run db:migrate:local` and retry. Write it as one JSON object, `{"taken", "date", "articles", "events", "media"}`, the shape the paper's tools read.
3. From it, list stories from the last 21 days and their count by section, sections with fewer than three current stories, events in the next 30 days, and the newest library photos. Find the newest earlier `review.md` in `editorial/`.

## Checking the packet (instead of `check_packet.py`)

Check by eye:
- Every file is UTF-8, with no `â€` damage.
- Summaries are under 160 characters, and each story body links a source inline.
- Alt text is under 300 characters and doesn't repeat the caption, and a reused library photo's caption ends "File photo."
- No event is already over on the budget date.
- `publish_window.until` is the end of the budget date, and `expect` is set.
- Every weekday-and-date pair ("Tuesday, Oct. 14") agrees, in `packet.json` and `review.md`.
- Links in `review.md` to drafts and evidence resolve.
