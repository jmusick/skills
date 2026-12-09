---
name: design-taste
description: Audits, polishes, or builds web UI so it stops reading as AI-generated, holding it to an accessibility, typography, and motion floor and checking it with a two-round screenshot critique. Use when the user types /design-taste, or asks whether a page, site, landing page, or component looks AI-generated, generic, templated, or like slop; asks to make a UI look less AI, more designed, or more tasteful; or asks for a design review, UI polish, or a taste pass on HTML, CSS, React, Vue, Svelte, or Tailwind front-end code. Not for back-end code, copy that isn't on an interface (humanize does prose), or charts and data visualization on their own.
---

# Design taste

A model builds the average of every page it has seen: centered headline, small label above it, three icon cards, a soft gradient. Nothing is wrong and nothing was decided. A tell is a device that shows up by default, whatever the subject; the fix is a decision made from the subject, never a different stock device. The last round of "fixes" (warm cream, serif display, terracotta accent, editorial hairlines) became the most recognizable generated look of all.

## Modes

- **Audit** (default on existing UI, or "review", "flag only", "does this look AI"): report findings, change nothing.
- **Polish:** fix in place with the smallest changes that clear the findings.
- **Build:** a new page, or a polish request that's really a redesign. If frontend-design is installed, let it set direction; otherwise follow Direction below first.

## Hard rules

1. **The brief wins.** If the user or brand pins a look, color, font, or one of the tells, follow it. Tells are defaults to avoid where the brief leaves a choice open.
2. **Never invent proof.** No customers, logos, testimonials, press, ratings, user counts, uptime, or benchmarks the user didn't supply; use a visible placeholder like `[metric]`. Sample content for gaps (dish names, project titles) is fine if the report lists it to replace.
3. **Refinement preserves.** In audit and polish, keep identity, components, tokens, density, copy, behavior, and everything outside the request. Ask before changing factual copy.
4. **Removal is half the job.** A page stripped of ornament and given nothing back reads thin and loses to the busier page. Fill the space with scale (make the main thing bigger), the full real content, a real picture of the subject (the project's own first), a field of flat color, or one deliberate empty area. Never a different ornament.
5. **Report only checks you ran.** If you couldn't take screenshots, say "not verified".

## The tells

A single hit is a question; a cluster is a finding. Each has a "fine when": the brand really uses it, or the content really is that shape.

- **Structure.** Same-size icon-heading-text cards as the page's structure, or bento tiles (compose a section for this content: a list, comparison, demonstration, picture with text). Nested cards (one level or none). Hero-metric template of big number, small label, gradient. The stock order: centered headline, subtitle, two buttons, screenshot, logos, three features, testimonial, pricing, CTA (write the page as claims with proof, one per section, and let them decide which sections exist; open with the most characteristic thing in the subject's world). Section numbers 01/02/03 on non-sequences. Every section in one layout family, or a distinctive first screen then stock blocks (carry the idea through pricing, FAQ, footer). Fake dashboards of grey bars, donuts, sparklines, progress rings (a real cropped interface, or no image). Sitemap footers. Modals for tasks that need no interruption.
- **Type.** Tiny tracked uppercase eyebrow above headings; pill badge ("New", "Introducing") over the hero. One headline word in italic, serif, color, or underline. Headlines of three or more lines, or a full sentence as a headline (about five words; ~32 characters fits two lines). Monospace as a "technical" costume for non-code. The face you'd reach for on any project, or a system face (Impact, Arial Black) as display voice.
- **Surface and color.** Violet or indigo gradients, gradient text, glowing buttons. The same soft grey shadow under every card (tone steps between surfaces; shadows only on what floats). One radius on everything. Glass panels and backdrop blur; floating pill nav (a plain bar: wordmark, three to five links, one action). Cream (near `#F4F1EA`) with high-contrast serif and terracotta (near `#D97757`); take warmth from the subject's real materials instead. Near-black with one neon accent and glow. Broadsheet cosplay (hairlines, zero radius, dense columns) on things that aren't publications. Neobrutalist hard offset shadows and thick outlines. A colored left border over 1px on callouts. Emoji or glyphs as icons.
- **Copy.** Elevate, seamless, unleash, supercharge, next-gen, empower. Middle-dot meta strings (`A · B · C`), `WORD — fragment` labels, `→` on every link. "Scroll to explore", bouncing chevrons, performative labels ("Field notes", "Quietly trusted by"). Acme, John Doe, Nexus, 99.9%, 10x. Agency micro-meta (local time, coordinates, weather).
- **Motion.** Fade-and-rise on every section; hover lift on every card; pulsing status dots, shimmer, typewriter, and other loops with no state behind them; custom cursors and parallax everywhere.

## Quality floor

Build to this without announcing it, and check it on the result.

- **Contrast:** body and placeholder text 4.5:1, large text and control boundaries 3:1. Running text in full ink, not soft grey. Secondary text on a colored surface is tinted from it, not grey. Color never carries meaning alone.
- **Focus and semantics:** visible `:focus-visible` on everything interactive; never `outline: none` without a replacement. `<button>` for actions, `<a>` for navigation, no click handlers on `<div>`. Icon-only buttons get `aria-label`; one `<h1>`, no skipped heading levels; async updates in `aria-live="polite"`. Everything works by keyboard; sticky bars don't cover focus.
- **Forms:** visible labels (a placeholder isn't one), the right `type`, `inputmode`, `autocomplete`; 16px inputs on mobile; never block paste; errors beside the field saying the fix.
- **Type:** body 16px+, line length 45 to 75 characters, unitless line height 1.4+ on wrapping text, weights under 400 only at 28px+. `text-wrap: balance` on headings, `pretty` on paragraphs. `tabular-nums` on prices, counters, timers, number columns. Real `…`, curly quotes, `10&nbsp;MB`. Load every weight you use. Left-aligned; center at most one moment.
- **Layout:** one grid and margin pair; gaps between sections clearly larger than within; works at 390px with no horizontal scroll, as its own composition; touch targets 44px; never disable zoom; `100dvh` not `100vh`; outer radius = inner radius + padding.
- **Media and content:** `<img>` with width, height, alt; lazy below the fold. Long words, URLs, and user content can't break layout (`overflow-wrap`, `min-width: 0` on flex children). Designed empty, loading, and error states; hover, active, focus, disabled states. Buttons say what happens ("Save changes"), and errors name problem and fix. Destructive actions get confirm or undo.
- **Browser surfaces:** theme `::selection`, focus rings, caret, scrollbars, `color-scheme`, and `<meta name="theme-color">` from the palette. These are the cheapest sign a page was built, not assembled.

## Motion

Decide by frequency: anything seen hundreds of times a day (shortcuts, typing, command palette) never animates; tens of times (hovers, tabs) gets nothing or ≤150ms on opacity or color; occasional (menus, modals, toasts) gets standard motion; rare (first load, success) may get one expressive moment. Motion must give feedback, show a state change, or keep spatial continuity, and always leaves a static cue too.

Use a strong custom ease-out such as `cubic-bezier(0.23, 1, 0.32, 1)` for enter and exit, ease-in-out for on-screen movement, never `ease-in`. About 150ms for press feedback and tooltips, 150 to 250ms for menus, up to 450ms for modals and drawers; exits shorter than entrances. Press scales to ~0.97. Never from `scale(0)`: start near 0.95 with opacity 0. Popovers scale from their trigger. Transitions for interactive state (they reverse), keyframes for one-off sequences. One orchestrated moment per page; content visible by default if scripts fail; stagger only rare entrances. Animate only `transform`, `opacity`, `filter`; name properties, never `transition: all`. Every motion has a `prefers-reduced-motion` path that keeps the state change and drops the travel.

## Direction (build mode)

1. Name the subject, audience, and the surface's one job. Marketing can be expressive; working screens favor scannability and density; reading surfaces favor measure and wayfinding. Pick light or dark from where people use it.
2. Inventory 6 to 10 things that belong to this client and no competitor: name, place, materials, numbers in the brief, constraints, rituals, the printed things of its world. Test each idea by swapping in the nearest competitor's name; if it still works, it belongs to the category.
3. Declare the system before code: named colors with hex and roles, one or two faces each with its job and a sentence on why it fits, a short type scale, spacing base, one radius strategy, how surfaces separate, the one motion moment. Save it to the project's design doc (`DESIGN.md` if none).
4. Ask whether you'd have made the same plan for any similar brief, and revise what you would. Spend boldness in one place and keep the rest quiet.

**Type.** Use no list of "premium" or banned faces; every such list becomes the next tell. Choose from the subject's feeling and era, then check: a workhorse for body text; `Il1`, `O0`, `a`, `g` and figures legible at body size; regular, italic, bold, bold italic; tabular figures; Western European Latin at least; the served files (not the specimen) have the glyphs and features; the license covers the use, or say it's unverified. Start with one family and add a second only for a named job (data beside prose, a missing tone or weight). A pair matches in one trait (x-height, contrast, era) and differs clearly in one (structure, tone). Each face keeps one job everywhere; switch only at block boundaries.

## Critique loop

Audit runs steps 1 to 3 and reports; polish and build fix and run step 4.

1. **Read the source** for the floor: grep for `outline: none`, `<img>` without `alt`, `user-scalable=no`, `transition: all`, click handlers on `<div>`, motion without `prefers-reduced-motion`. Source alone isn't a pass.
2. **Capture** the full page at 1440px and 390px (plus the user's viewport if known), with entrance motion settled. In polish, capture before the first edit too. If the browser won't open a local file, `python -m http.server` and use localhost. Open every capture to confirm it shows what you think.
3. **Look** at the pictures, not the code. What would someone remember an hour after the first screen? (A mood means the idea hasn't landed.) Does each screen have one dominant thing? Any tells, or neighbors sharing a layout? Overflow, bad wraps, low contrast at either width? Is every section the brief asked for present and findable? In polish, what did the old page do better?
4. **Fix and look once more.** Fix the top problems in one batch, recapture, look again. Two rounds is the ceiling; open-ended self-review makes pages worse.

Judgment calls (near-black vs black, sentence vs title case, shadows vs borders, square vs pill buttons): follow the project's convention. The same detail done two ways is a finding; a consistent choice isn't.

## Report

Group by Tells, Floor, Motion, Critique, most severe first, one row per root cause listing every place it occurs:

| Severity | Location | Before | After | Why |
| --- | --- | --- | --- | --- |

`HIGH` breaks use or accessibility, `MEDIUM` is a visible tell or inconsistency, `LOW` is isolated polish. Location is `path/to/file:line`. Then list sample content to replace, tells kept because the brief asked, and checks "not verified". If nothing needs fixing, say so and stop; over-polishing is its own fingerprint.
