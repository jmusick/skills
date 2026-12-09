---
name: sprite
description: Makes game-ready pixel-art sprites for Chomp Chomp Panic! with Codex CLI's image tool and the game repo's cleanup script, and drops them into the Unity project. Use when the user types /sprite or asks to make, draw, generate, redo, or animate a sprite, character, kaiju, enemy, or animation strip for Chomp Chomp Panic!. Not for other games or for art that isn't pixel art.
compatibility: Needs Codex CLI installed and logged in, and the Chomp Chomp Panic! Unity repo with ArtSource/sprite_clean.py.
---

# Sprites for Chomp Chomp Panic!

Chompy, the one sprite drawn by an image model and then cleaned up, looks far better than the hand-coded ones. Every new sprite is made that way: **Codex draws** a sheet from a structured prompt and a reference image, and the game's **`ArtSource/sprite_clean.py`** removes the background, finds frames, downscales them onto the grid, snaps to the palette, forces the outline, and writes the strips the importer expects.

## Before you start

- The repo is the current directory if it holds `Assets/Art` and `ArtSource`, else `C:\Users\JD\source\chomp-chomp-panic`. Its `AGENTS.md` "Art pipeline" section wins over this skill. If `ArtSource/sprite_clean.py` is missing, stop: there's nothing to clean up with.
- Check `codex --version` and `codex login status`; without Codex, stop and say how to install (`npm i -g @openai/codex`) and log in.
- Each image is billed to the user's Codex plan and takes about a minute. Say how many before a batch of more than a few (a full kaiju is about 9).

## House rules

- **Look:** Chompy (`ArtSource/Kaiju/preview/kaiju_preview_8x.png`) is the bar: chubby, cute-menacing, big readable features, flat shading, navy outline `#10152D` on everything. Sprites must read against a dark, desaturated city: kaiju bold and saturated, people warm and small, New York snow moonlit blue-grey, never white. Characters face right; vehicles have side, up (from behind), and down (from the front) views.
- **Sizes** (game pixels; check the group's `Assets/Art/<Group>/sprite_frames.json` first): kaiju 64×64, `idle` 4, `walk` 6, `chomp` 4, `death` 5 + 1 blank, anchor bottom, baseline 57 (Chompy) or 59 (hand-drawn kaiju, whose `#0B0E1C` ground shadow fills rows 60-62), height ~52, plus `<prefix>_evo_<clip>` versions (bigger, spikier). People 32×32, `run` 6, `idle` 4, baseline 26 (NYC reskins `nyc_person_<kind>_<clip>`); police and soldiers add `idle` 2, `shoot` 3. Bikes 48×32, cars 64×32, tank 128×64: `side`/`up`/`down`, 4 each, bottom. Jet 176×176 `fly` 4, center. Tokens and ability icons 32×32 (4 and 1 frames), center. Poop 64×64, 1, `<prefix>_poop.png`. Relic 64×64, 4, center.
- **Palettes:** snap to the family's: Chompy `Assets/Art/Kaiju/kaiju_palette.png`; people the `HEX` list in `ArtSource/People/build_people.py`; hand-drawn kaiju and props their existing strips (via `palette_from`). A new kaiju gets 12-20 colors: the navy outline, a 4-5 step body ramp, a 3-step belly ramp, a mouth or accent ramp, white and a pale highlight.
- **Files:** nothing under `Assets/Art/` is edited by hand. Sources `ArtSource/<Group>/source_<prefix>_<clip>.png` (model sheet `_model`), spec `ArtSource/<Group>/<prefix>.sprite.json`, preview `ArtSource/<Group>/<prefix>_preview_8x.png`, strips `Assets/Art/<Group>/<prefix>[_<variant>]_<clip>.png` (the importer assigns by this name). PNGs are in Git LFS. Leave a replaced group's old `build_<x>.py` until the user decides.

## 1. Pin down the asset

From the request, the house rules, and the group's `sprite_frames.json`: what it is (one recognizable sentence plus 2-4 signature features; for a bare name, propose a design in a line and go on), group, prefix and clips, frame size, counts and anchor, palette, and background key (magenta `#FF00FF`, or green `#00FF00` if the design has pink or purple; never black, white, or navy). For a redo, look at the current preview, say what to fix, and run `python ArtSource/sprite_clean.py inspect` on the current strip to copy its feet row and figure height. Hand-drawn kaiju stand on a soft shadow inspect counts as figure, so their feet are row 59 though the box reaches 62. A redo even 3 px off floats or sinks into the street.

## 2. Write the prompts

Write each prompt to a file in your scratch directory (the game doesn't commit prompts), sharing these blocks word for word across the model sheet, every clip, and every reroll:

- **CHARACTER:** `<Name>, <character>`: silhouette, one or two colors, a signature detail, attitude.
- **PIXEL ART CONSTRUCTION:** a logical `<w> x <h>` grid with the figure about `<height>` pixels tall, enlarged exactly by an integer factor with nearest-neighbor so every logical pixel is a uniform block (model sheet: 1024px canvas). Consistent pixel size, no antialiasing, crisp boundaries; at most N solid colors, only `<palette, outline first>`; no gradients or dithering.
- **ART DIRECTION:** "Authentic, deliberately constructed retro arcade pixel art, not a high-resolution illustration converted into pixels. Prioritize large connected pixel clusters over small details." Then one line per material saying how to simplify it ("Scales are broad flat areas of green, not individual scales"), "One light source from the upper left. About three values per material," and the one-pixel navy outline.
- **DETAIL BUDGET:** only details needed to recognize it at game size, ranked: 1. Silhouette, then up to four more (the face for characters). "Eliminate decorative micro-details, texture, seams, rivets, ornaments and reflective spots."
- **VISUAL STYLE:** "Restrained, clean, readable, handcrafted pixel art. Flat colors, controlled contrast, simplified anatomy, deliberate pixel placement. Cute-menacing and full of attitude, not realistic or gory." People and vehicles need their own style and game lines.
- **Negative prompt:** multiple characters, text, labels, watermark, scenery, ground shadow, cropped body, movie-monster realism, gore, plastic skin, symmetrical face, stiff or heroic pose, broken anatomy, invented accessories, armor plating, chains, straps, extra spikes or horns, excessive detail, individual scales, texture, noise, tiny highlights, cinematic or rim lighting, bloom, glow, gloss, oversaturation, fake pixelation, uneven pixels, antialiasing, gradients, dithering, flat personality, expressionless face, overly simplified design; then "Removing these clichés does not mean making the character plain, stiff, expressionless or unremarkable." (A model told what not to do overcorrects into blandness.) People add generic anime features, oversized eyes, doll-like skin, excessive hair strands, overcomplicated folds; a mecha drops armor plating and names its plates under materials.

The **model sheet** opens "Create ONE standalone 2D pixel-art character sprite for a top-down retro arcade game about a kaiju rampaging through a city at night," asks for full body, side view facing right, a neutral pose with personality, and ends OUTPUT: exactly one sprite on a flat solid key background edge to edge, no scenery, shadow, text, borders, or sheets. A **clip** opens "Create ONE horizontal sprite strip: an N-frame <clip> animation of the character in the attached reference image," says the character is identical to the reference (do not redesign), lists FRAMES with each pose and "make the movement big enough to see at game size," and LAYOUT: exactly N frames in one row, evenly spaced, same size, feet on one ground line (or centered), clear gaps, nothing touching the edge.

**Poses** (exaggerate; small motion vanishes): idle: neutral, breathe in (rise 1-2 px), neutral, breathe out. Kaiju walk: right foot far forward weight down; low, legs crossing; left leg high, body high; left foot forward; low, crossing; right leg high; tail and arms swing opposite. People run: contact right; down; push off airborne; contact left; down; push off; panicked, arms flailing. Chomp: jaws wide leaning in; snapping shut, lunging; chewing, cheeks full; neutral stand. Death: shocked; staggering; collapsing; flat; a puff of smoke. Shoot: aim, fire with small flash, recoil. Vehicles: wheels turning, small bounce on 2 and 4. Tokens: spinning or bobbing.

## 3. Generate

Prepend "Use your built-in image_gen tool to generate exactly one image from the spec below. Do not write code, do not draw the image yourself, and do not edit any files. If reference images are attached, they show the character or style to match exactly." Then pipe the prompt on stdin (long prompts survive Windows quoting) to `codex exec --skip-git-repo-check -s read-only --json --image=<ref> -`. The JSON events carry a `thread_id`; copy the newest PNG from `~/.codex/generated_images/<thread_id>/` to `ArtSource/<Group>/source_<prefix>_<clip>.png`, keeping extras as `.alt1.png` to choose from. On a login, quota, or rate-limit error, stop: every attempt is billed. Otherwise retry a failed run once.

**New characters:** generate the model sheet first with Chompy's preview attached, show it and the palette, and wait for the user's OK. It's the one stop: every later sheet copies this design. Existing characters use their `*_preview_8x.png`. Then generate the clips in parallel in the background, each with the model sheet attached.

**Judge every sheet** and reroll if identity, frame count and separation, visible motion between frames (a walk that barely moves reads as a slide; the most common failure), equal size, the detail budget, completeness (nothing cropped, no text or grid lines), or readability at game size fails. Don't reroll for soft edges, uneven pixels, near-palette colors, outline gaps, specks, or centering: the cleanup fixes those. Reroll with one change, naming the failure in the clip's FRAMES ("The legs must clearly alternate: frame 1 right foot far forward, frame 4 left foot far forward"). After two failed rerolls, simplify: fewer frames, bigger poses, a plainer design. Never mix frames from different sheets.

## 4. Clean up

1. `python ArtSource/sprite_clean.py inspect <sheet.png>` reports the background and figures per row. Fix a wrong count with `min_gap` or reroll.
2. Write `ArtSource/<Group>/<prefix>.sprite.json` (paths relative to it): `frame` `[w,h]`, `anchor` (`bottom` or `center`), `baseline`, `height` (reference frame height; every frame in a source scales by the same factor), `margin` (2), `palette` (or `palette_from` a PNG), `outline` `"#10152D"`, `background` (`auto`, `alpha`, or a hex key), `tolerance` (40; raise if a key halo survives), `min_area` (48), `min_gap` (6; raise if a figure splits, lower if frames merge), `out_dir` `"../../Assets/Art/<Group>"`, `frames_json`, `preview`, `report`, and `clips`: each `{name, source, frames, out}` plus optional `row`, `pad_blank` (1 on death), and `replace`: `{"3": ["idle", 0]}` on chomp ends the bite on the rest pose.
3. `python ArtSource/sprite_clean.py build ArtSource/<Group>/<prefix>.sprite.json`, then look at the preview and report: every clip the same size (similar `scale`s), feet on the baseline (`y1` = `baseline + 1`), nothing clipped, no speckle from a missing palette color (add it to both prompt and spec), features surviving at game size. Compare with an existing preview when relative size matters. Fix the spec or reroll.

## 5. Put it in the game

For a kaiju, rerun `python ArtSource/Variants/build_variants.py` (and `ArtSource/Rivals/build_rivals.py` if Chompy changed). In Unity run **Chomp Chomp Panic > Import Art** (through the Unity MCP if available, else ask the user), then play it: walk, eat, get hit, die, since animation problems only show in motion. Don't commit unless asked; then include the sources, spec, preview, strips, `sprite_frames.json`, and `.meta` files, never prompts.

## Report

The preview and each strip's path; how many images were generated and rerolled, and why; the final prompt blocks, quoted, since they're saved nowhere else; and anything left: accepted warnings, weak clips, an in-game check you couldn't run, and roster, `PreyType`, or code a new character still needs.
