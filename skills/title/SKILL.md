---
name: title
description: Renames the current chat session so its title says what was actually done, not just what the first message asked. Use when the user types /title or $title, asks to rename, retitle, or fix the title of this chat, session, conversation, or thread, or says its title is wrong, stale, or out of date. Not for writing titles of other things (posts, documents, PRs, commits, headlines), and don't use it unasked at the end of other work.
---

# Title

Chats drift: a session that opens with "fix the login button" can end as a rewrite of the auth middleware while its title still says "Fix login button". Rename this session to what was really done, so the user can find it later in a sidebar of fifty others. This is quick housekeeping: don't redo or re-verify the work, and don't write a summary.

**Arguments.** An exact title (`/title Stripe webhook retry fix`) is used as written, without rewording or recasing: the user chose those words. Other text (`/title focus on the deploy fix`, `/title shorter`) is guidance on emphasis or form. With nothing, decide the title yourself.

## A good title

- Names where the session ended up (what was built, fixed, decided, or learned), since that's what the user will search for and the opening request often turned out wrong. Weigh topics by how much of the session they took and how much they mattered; detours and meta turns (this call, thanks, wording tweaks) don't count. If earlier turns were compacted, the summary is the record of the beginning.
- Has concrete anchors: the project, feature, library, file, or the bug's symptom, plus the issue or PR number when the session centered on one. "Migrate billing tables to Postgres 16", not "Database work".
- Reads as the work, not the conversation: "Fix race condition in upload queue", not "Chat about upload issues".
- Is 3 to 8 words and under about 60 characters (sidebars cut long titles off), in sentence case, with no trailing period, quotes, or emoji, in the language the conversation was held in.
- Joins at most two genuinely separate threads ("Add CSV export + fix date parsing"); with more, names the one that mattered most.
- Claims only what happened: unfinished work is named as in progress ("Debugging flaky Playwright login test"), an open decision as the choice ("Redis vs Memcached for sessions"), a barely started session by its request.
- Holds no secrets: tokens, passwords, keys, private hostnames, NDA client names, or contact details. Titles show in sidebars, on shared screens, and on synced devices.
- After the user rejected a rename, takes a different angle (another anchor, a shorter form), not a near-copy.

## Rename

In the Claude desktop app, read the current title with `mcp__ccd_session_mgmt__get_session` and set it with `mcp__ccd_session_mgmt__set_session_title`, both with `session_id: "self"`. They're often deferred; load both in one `ToolSearch` call with `select:mcp__ccd_session_mgmt__get_session,mcp__ccd_session_mgmt__set_session_title`. Elsewhere, look for the agent's own rename tool.

If the current title already fits, say so and leave it, unless the user asked for a different or shorter one: renaming for its own sake makes the sidebar harder to scan. If the user set the title by hand, the app may ask them to approve the change; let it. Rename only this session, even though the tools can reach others.

Reply in one line, `Renamed: **Old title** → **New title**`, adding a short clause on why only when the change isn't self-explanatory ("the session moved from the login bug to the auth middleware rewrite"). If you couldn't read the old title, show only the new one.

With no rename tool, don't say or imply you renamed it. Give `Suggested title: <title>` in a code span, and where to set it: `/rename <title>` in the Claude Code CLI, the thread's sidebar entry in the Codex app, or the chat's rename option elsewhere.
