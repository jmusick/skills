# Tells: the dated registry

A tell is a device that makes a page read as generated. Most began as good ideas on good sites. They became tells by being produced by default, everywhere, without a reason.

`scripts/lint_tells.py` catches the mechanical ones. The rest need eyes on a screenshot.

## Contents

1. First wave (2023 to 2024)
2. Second wave (2025)
3. Third wave (2025 to 2026): the fix that became the look
4. Structural tells
5. Copy tells
6. Motion tells

## 1. First wave (2023 to 2024)

| Tell | Why it reads as generated | Do instead | Fine when |
| --- | --- | --- | --- |
| Violet or indigo gradients on the hero, buttons, and glows | The single most common default in early generated UI | Flat color from the declared palette, or a real photograph | The brand's own color is violet |
| Gradient-filled headline text | Decoration standing in for hierarchy | Solid ink; emphasis from size and weight | Almost never |
| Glowing or gradient "Get started" button | Draws attention with effect instead of placement | A flat button named for what it does | Never |
| Soft grey shadow (`rgba(0,0,0,.1)`) under every card | One elevation applied to everything means elevation says nothing | A tone step between surfaces; shadows only on what truly floats (menus, dialogs) | The shadow marks real elevation |
| One border radius on everything, from buttons to cards to dialogs | Hierarchy flattened: every object reads as the same kind of thing | A small radius scale tied to size and role, or none | The design system sets one radius on purpose |
| Three identical feature cards, each with an icon in a rounded square | The stock container for "features" regardless of content | A section composed for this content: a list, a comparison, a demonstration, a picture with text | The content is truly a set of equal peers, and the cards aren't the page's whole structure |
| Emoji as icons or bullets | Cheapest available icon system | One icon library, one stroke weight, or words | The brand voice is truly playful and the user asked |
| The same typeface on every generated page, or a system face (Impact, Arial Black, the platform sans) as the display voice | Training-data default, or the closest installed font standing in for a choice | A face chosen for this subject and served with the page | The brand uses it |

## 2. Second wave (2025)

| Tell | Why it reads as generated | Do instead | Fine when |
| --- | --- | --- | --- |
| Eyebrow or kicker: tiny tracked uppercase label above every heading | Template chrome that carries no information | Fold the information into the heading or first sentence, or delete it | Never as a repeated pattern |
| Pill badge above the hero headline ("New", "Beta", "Introducing") | Borrowed launch-page chrome | Say it in the supporting sentence | There really is a new release and it's the news |
| One word of a headline in italic serif, a color, or underlined | Emphasis by formula | One face, one color; the words carry the emphasis | The brand's wordmark does it |
| Bento grid of rounded tiles as the feature section | The 2025 replacement for three cards, now just as common | A composed section; tiles only when the content is truly tiled, with strict sizes | A gallery or dashboard of real items |
| Near-black ground with one neon accent and glowing edges | "Developer tool" costume | A dark palette chosen from the use scene, no glow | The product really lives in a dark room |
| Monospace for labels and captions as a "technical" costume | Borrows the look of code for text that isn't code | The interface face; monospace only for code, data, and figures that must align | It's code, a terminal, or tabular data |
| Colored left border thicker than 1px on cards, callouts, or alerts | The stock callout device | A tinted surface, an icon, or a heading that says what kind of note it is | A real blockquote, or a status style the design system defines |
| Floating rounded pill navigation with blur | Copied from a few famous sites | A plain bar: wordmark, three to five links, one action | The brand's existing site already uses it |
| Fake dashboard hero built from grey bars and donut charts; sparklines and progress rings as filler | Pretends to show a product or data that isn't shown | A real interface fragment, cropped, or no image | Never |
| Decorative status dot ("Available for work", pulsing "live") | Motion and color with no state behind it | Remove it, or wire it to real state | The status is real and live |
| Glass panels, backdrop blur | Texture standing in for structure | Opaque surfaces one tone step from the ground | One specific effect, such as a sheet over live content |

## 3. Third wave (2025 to 2026): the fix that became the look

| Tell | Why it reads as generated | Do instead | Fine when |
| --- | --- | --- | --- |
| Warm cream ground (near `#F4F1EA`) with a terracotta, rust, or clay accent (near `#D97757`) | The default "warm and human" palette; the accent is also Claude's own interface color | Take warmth from the subject's real materials, a deep ink, a photograph, or a full warm field | The subject's own colors are exactly these |
| High-contrast or soft serif display, often oversized and italic, as the shortcut to "premium" | Signals taste without making a choice | A face chosen for this subject, of whatever class | The subject calls for it and you can say why |
| Broadsheet cosplay: hairline rules everywhere, zero radius, dense columns, small tracked mono labels | The editorial look applied to subjects that aren't publications | Structure from space, scale, and tone | It's actually a publication |
| Neobrutalist costume: hard zero-blur offset shadows (`4px 4px 0`), thick black outlines, flat primaries | The loud alternative to the soft defaults, now as common as them | Depth from tone steps, or real shadows with blur where something floats | The brand truly lives in that world |
| Bookish, family, or child subjects rendered as cream, serif, and lamplight | The subject's softest, most obvious rendition | The subject's saturated materials: book cloth, thread, toys, paint | The brief asks for exactly that warmth |

## 4. Structural tells

| Tell | Do instead |
| --- | --- |
| Stock section order: hero, logos, three features, testimonial, pricing, call to action | Write the page as claims with proof, one line per section, and let the claims decide which sections exist and in what order. Delete any section with no claim. |
| Centered headline, subtitle, two buttons, screenshot below | Open with the most characteristic thing in the subject's world, at the scale it has in life. |
| Headline of three or more lines at display size; a full sentence set as a headline | A title of about five words; the rest goes in the supporting sentence. About 32 characters fits two lines almost everywhere. |
| Every section in the same layout family | Neighboring sections differ in composition. |
| A distinctive first screen followed by stock blocks | Carry the idea into every section, including pricing, FAQ, and footer. |
| Big number, small label, supporting stats, gradient accent as the hero | Only if a number truly is the most important fact, and then with nothing decorative around it. |
| Section numbers 01 / 02 / 03 | Order shown by position, size, or the words. A real `<ol>` when the order matters to the reader. |
| Footer as a sitemap of every link | A designed close: the name, the one action, the essentials. |
| A modal for a task that needs neither interruption nor protected focus | Inline, or a new page. |
| Nested cards | One level of container, or none. |

## 5. Copy tells

| Tell | Do instead |
| --- | --- |
| Elevate, seamless, unleash, supercharge, next-gen, empower, revolutionize | Say what the thing does, in the user's words. |
| Meta strings joined with middle dots, `WORD — fragment` labels | Plain sentences, or a real list. |
| `→` appended to every link and button | A label that says what happens: "Save changes", not "Submit →". |
| "Scroll to explore", bouncing chevrons, "Learn more" next to every primary action | Content that pulls the reader on; one primary action. |
| Performative labels: "Field notes", "On our desks", "Quietly trusted by" | Plain section names. |
| Generic names (Acme, John Doe, Nexus) and round invented numbers (99.9%, 10x, 50,000+ teams) | Real names and numbers from the brief, or visible placeholders. |
| Agency micro-meta: local time, coordinates, weather, version stamps | Remove. |

## 6. Motion tells

| Tell | Do instead |
| --- | --- |
| Fade-and-rise on every section | One orchestrated moment; content visible by default. |
| Hover lift and shadow on every card | Hover feedback only on things that are actually clickable, and quiet. |
| Perpetual loops: shimmer, pulse, float, typewriter | Motion that answers an action or shows a change of state. |
| Custom cursors, parallax on everything | Remove unless it is the page's one idea. |

Motion that breaks a rule rather than reading as generated (`scale(0)`, `ease-in`, animating keyboard actions) is in `references/motion.md`. To fill the space a removed tell leaves, see hard rule 4 in `SKILL.md`.
