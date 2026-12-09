---
name: prospect
description: Finds one local business in Stone Dragon Media's coverage area, matches it to the SDM service that would help it most, writes Justin Musick's first outreach message, and once he approves it, fills it in by email, contact form, or Facebook for him to send, keeping a record so no business is contacted twice. Also prepares follow-ups and records replies. Use when the user types /prospect, asks to find a prospect, lead, or local business to pitch for Stone Dragon Media, asks to follow up on outreach, or says a business replied or said no. Don't use it unasked, since it works in his Gmail and Facebook.
compatibility: Works in the agent's built-in browser, falling back to Claude in Chrome, signed in to Gmail and Facebook. Calls the humanize skill.
---

# Prospect

Find one local business Stone Dragon Media can actually help, show Justin why, and write a first message he'd be glad to sign. A badly aimed pitch from a local agency gets remembered around town, so one well-researched message beats ten generic ones.

**Modes.** **New** (default): `/prospect`, optionally with a town, industry, or named business; steps 1 to 7, once per business with its own approval. **Follow-up**: `/prospect follow-up`. **Update**: a reply, no, or opt-out ("Maple Street said no thanks"): find the record, update status and History, stop.

## Stone Dragon Media

Justin Musick founded Stone Dragon Media, LLC, in Sandusky, Ohio, and has worked in IT and development since 1998 ("more than 25 years"; don't stretch it). Usable facts: local, meets clients in person within about an hour; free consultation, reply within one business day; with a one-time build the client owns the code, no required subscription, and managed plans with little upfront cost exist; support continues after launch; SDM runs its own products (Firelands Current, Tagstash), so it handles hosting and payments daily. Phone (567) 450-0960. Never quote prices. If stonedragonmedia.com contradicts this, go with the site and tell Justin.

**Services:** Design & Development (sites, eCommerce, redesigns, migrations; booking, ordering, portals, tools, integrations). Marketing & Analytics (SEO, Google Business Profile, PPC, social, email, analytics). Hosting & Security (domains, SSL, hosting, speed, backups, updates, monitoring, maintenance plans). Branding & Consulting (logos, brand guides, platform and IT planning).

**Coverage, in person:** Sandusky, Huron, Castalia, Milan, Berlin Heights, Vermilion, Wakeman, Norwalk, Monroeville, Bellevue, Clyde, Willard, New London, Fremont, Tiffin, Port Clinton, Marblehead, Catawba Island, Oak Harbor, Kelleys Island, Put-in-Bay, Amherst, Oberlin, Lorain, Elyria, Toledo, Cleveland. Remote towns are allowed, but being local is SDM's strongest point. Island and lakeshore tourist businesses plan in winter but may not read messages until spring.

## Records

In `C:\Users\JD\projects\stone-dragon-media\Outreach\` unless he names another. `sender.md` holds his name, title, phone, the send-from address (always stonedragonmedia@gmail.com), a mailing address for emails, and which Facebook identity to use; ask once for anything missing and save it, never guess. One file per business, `<town>-<business-slug>.md`, with front matter `business`, `town`, `website`, `facebook`, `email`, `phone`, `status` (passed, drafted, sent, replied, declined, do-not-contact, followed-up), `channel`, `service`, `first_contact`, then `## Why this business` (evidence with sources), `## Message` (`Subject:` first for email), and `## History` (dated lines). A business checked and passed on gets a short `passed` file so later runs skip it; ones ruled out in step 1 get none.

**The browser** is the agent's built-in one, where he's signed in; fall back to his Chrome through Claude in Chrome only when it can't be reached or a site refuses it. Work in a new tab; never sign in, out, or change account settings.

## 1. Find candidates

A named business is the only candidate. Otherwise pick a town (when none was given, an in-person town with the fewest records) and gather five to eight local, independent businesses with web search, Maps, and Facebook, noting what each listing shows (no site, a dead domain, a published email, the last post). Facebook finds the strongest, businesses whose only presence is a Page: search Pages (`facebook.com/search/pages/?q=<category> <town>`) and read the town's public buy-local groups, a few searches at a person's pace, collecting only names and Pages (Meta restricts automated collection, and it's his personal account). Never like, follow, join, comment, or react. Stay off Nextdoor: its terms bar prospecting. Leave out chains and franchises, competitors (web, marketing, IT), government, schools, and churches unless asked, businesses that look closed, and SDM's clients.

## 2. Check the records

Businesses get filed under LLC or owner names, so grep every record for each candidate's name, website domain, phone digits, Facebook Page, and email. A similar name alone is a lead to compare by eye. Drop any candidate with a record, whatever its status; for a named business with one, show it and ask.

## 3. Check the strongest

Rank by the costliest problem the listings hint at, then check one at a time, strongest first, stopping at the first with a confirmed problem SDM fixes and a usable channel. Between two, prefer the visibly engaged owner (replies to reviews, recent posts). Read pages as text, not screenshots; use the browser for Facebook (search for the Page before writing "no Page") and the phone-width check, and click every link on the Google profile. Every problem must be one you saw on this run, never a guess at traffic or sales. Signals and the service each points to:

- No website, or only a Facebook Page; a weak way to act online where customers expect one (a restaurant with no menu or ordering, a salon with no booking, a contractor with no quote form, a shop with no store) → Design & Development.
- Dead, expired, or parked domain; no HTTPS or a security warning; very slow → Hosting & Security (then a site).
- Breaks at about 390px wide (unreadable text, sideways scroll, a menu that won't open); clearly unmaintained (old copyright, past-season menus, "coming soon", broken links); an outdated builder, Flash, or frames → a redesign, migration, or maintenance plan.
- Hours, phone, or address differ between site, Google, and Facebook; a thin, unclaimed, or misdirected Google profile; missing from a search for its own category and town → Marketing: Google Business Profile and local SEO.
- Facebook gone quiet for months → social media. A pixelated or inconsistent logo → Branding.

Not signals: a plain site that works, and reviews about the business itself. If nothing holds up, write `passed` records, say so, and offer another town or industry rather than stretching a weak case.

## 4. Service and channel

Search firelandscurrent.com for the business; if the paper has it in an active story, pass. Pitch the single service that fixes the most important problem. Channel, the first that exists: an email the business itself publishes; the contact form on its own site; a Facebook message to its Page; another inquiry channel it publishes (Instagram, LinkedIn). Note where and when you saw the one you use. Never guess `info@` addresses or use finders and brokers, and never use Yelp messaging, Google chat or review replies, public posts, or texts to their phone: those platforms ban solicitation, and a public pitch reads badly to their customers. Phone-only: write a `passed` record with the number, the problem, and a two-line talking point, and go back to step 3.

## 5. Write the message

To the owner, as Justin, in his plain voice, one local owner to another:
1. Greet the owner by name if their own site or Page names them, else the business ("Hi Maple Street Bakery team").
2. One sentence: founder of Stone Dragon Media, a web design and digital strategy company in Sandusky ("nearby" for other towns).
3. What you noticed and what it likely costs, as a customer's observation, never a verdict or jargon: "When I opened your site on my phone, the menu ran off the screen."
4. What SDM would do about it, concretely; then one sentence on what else SDM does.
5. One low-pressure ask, by default offering to send a few notes on what he found ("Want me to send them over?"), or a free conversation when the problem needs talking through, never both. Invite a reply on this channel.
6. An opt-out: "If this isn't useful, just let me know and I won't reach out again."
7. Sign-off: Justin Musick, Founder, Stone Dragon Media, his phone. Emails add the mailing address from `sender.md` (CAN-SPAM requires one; a P.O. box is fine).

Body (above the sign-off) 75 to 125 words for email and forms, 60 to 100 for Facebook, counted with code. Email subject: two to six plain words naming the business or topic, never a fake "Re:". **No links**: no URLs, bare domains, or email addresses anywhere, since a stranger's link looks like phishing. Never quote a customer's review or a resident's post, or say where you found something. Never invent a connection ("a friend recommended you") or promise results.

**Firelands Current**, which SDM owns, may get one clause when the business sells locally: "We also run Firelands Current, the local news site, if you ever want to reach readers in the area." Never mention a story the paper ran or might run, never suggest ads affect coverage, and never use anything learned through the newsroom.

Run **humanize** in Rewrite mode, telling it to keep every fact, the opt-out, the signature, and the no-links rule. Then write the record as `drafted` with the final text, and check it: body word count, no links or domains or emails, no phone in the body, sign-off present, subject rule, and every fact survived.

## 6. Get approval

Show the business, town, and why; the evidence with sources; the service; the channel and exact destination; for a form, every field and value; and the final message with its word count. Ask: fill it in, edit it, or pass. Open no compose window, form, or chat before his yes on this message; one stray keypress can send it.

## 7. Fill it in for him to send

Never click Send or Submit: he sends everything himself.
- **Gmail:** open `https://mail.google.com/mail/?authuser=stonedragonmedia@gmail.com` and confirm that account in the top right; if it isn't signed in, stop. Compose, check the From line, paste To, Subject, and body as plain text. Delete an inserted signature with links or icons, or one duplicating the sign-off. After 6 p.m., before 7 a.m., or on a weekend, suggest Schedule send for the next weekday about 9 a.m.
- **Form** (on the business's own site, or a service it links to): fill only approved fields from `sender.md`; ask about any other required field; tick no opt-ins; leave the CAPTCHA and Submit to him, and if it errors or clears without confirmation, it wasn't sent.
- **Facebook:** use the identity in `sender.md` (usually his profile messaging their Page; if the SDM Page can't start the chat, tell him rather than switching). Confirm the chat header names the business, paste, and mention it may land in their Message requests. Instagram and LinkedIn work the same way.

When he says it's sent, confirm it in Gmail's Sent or Scheduled, the Facebook thread, or the form's thank-you page, then set `status: sent`, `first_contact`, the final text if changed, and a History line, and give the follow-up date seven days out. If you can't find it, say so and keep `drafted`.

## Follow-ups

List `sent` records first contacted seven or more days ago, oldest first (and any with unreadable dates). For each he picks, ask whether they replied, offering to search his Gmail, never assuming. With no reply, draft one follow-up on the same channel, 40 to 80 words: refer back in a sentence, add one useful detail, repeat the opt-out; one link to stonedragonmedia.com or a portfolio page is allowed now. Humanize it, add it under `## Follow-up`, check it, get approval, and fill it in as above; once confirmed, set `followed-up`. One follow-up at most: a third unanswered message is pestering.
