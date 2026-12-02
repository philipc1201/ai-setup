---
name: talking-head-recut
description: Add timed, designed graphic cards (kinetic titles, lower thirds, stat callouts, quotes, side panels, picture-in-picture) over an existing talking-head, interview or podcast video with HyperFrames, synced to its transcript, on a 16:9, 9:16 or 4:5 canvas, keeping the speaker's footage and sound untouched underneath. Use when someone asks to package, dress up or add on-screen graphics to a recorded talking-head clip. Not for plain subtitles or for building a video from scratch.
---

# Talking Head Recut

Takes a local video of someone talking and layers a sequence of timed graphic cards over it, synced to what is said. The video plays in full with its own sound; cards and re-framing (split, stack, picture-in-picture) sit on top. You design the cards from the transcript, write each one as a small HyperFrames sub-composition, check, preview and render to MP4. There is no fixed card list: the cards come from what the transcript says.

Plain subtitles only: hyperframes `references/captions.md`. A video built from nothing: the `hyperframes` skill.

## Before you start

- Read the `hyperframes` skill's Contract and `references/overlays.md`. This skill adds the workflow, the storyboard, the design library and the card contract; general rules (timing, lanes, fonts, motion, review) live there and are not repeated here. Read `references/motion.md` and `references/review.md` when you reach those steps, `references/types/vertical.md` for 9:16 social delivery.
- Run the CLI through the hyperframes launcher, from the project folder. This skill sits beside `hyperframes` in the catalog, so:

  ```bash
  HF="node <SKILL_DIR>/../hyperframes/scripts/plugin-cli.mjs"
  $HF --version          # 0.10.4 when this skill was last tested (2026-12-01)
  ```

  Every `$HF <command>` below is what `hyperframes-cli` writes as `npx hyperframes <command>`.
- Everything here runs locally and free: ffmpeg, local Whisper, local Chrome render. Do not log in, use `cloud`, `lambda`, `cloudrun`, `share` or `publish`, or upload anything unless the person asks. This skill sends no feedback reports or usage notes of its own and does not run `skills update`. The HyperFrames CLI itself counts command usage by default (anonymous unless signed in to HeyGen); check with `$HF telemetry status`. Philip turned it off on this machine on 2026-12-02 (`$HF telemetry disable`); it does not change what the CLI can do. On a new machine, run that once.

## Project layout

A HyperFrames project folder, by default `videos/<input-name>/` in the current workspace (never inside the skill folder):

| Path | What |
| --- | --- |
| `metadata.json` | ffprobe: width, height, fps, duration |
| `assets/transcript.json` | word or phrase timings `[{ "id", "text", "start", "end" }]` |
| `storyboard.json` | your card plan (step 6) |
| `index.html` | root: the video, decorative frames, one host per card, the re-framing timeline |
| `compositions/card-XX.html` | one sub-composition per card |
| `assets/input-video.mp4` | the user's video, re-encoded only for seekable keyframes |
| `assets/fonts/`, `assets/vendor/gsap.min.js` | fonts and GSAP, staged from this skill |
| `output.mp4` | the render |

## Workflow

### 1. Check the environment

```bash
$HF doctor --json        # gate on .ok: Chrome, ffmpeg
ffprobe -version
```

### 2. Create the project and stage the assets

```bash
VIDEO="/absolute/path/input.mp4"
WORK="videos/<input-name>"
mkdir -p "$WORK/assets/fonts" "$WORK/assets/vendor" "$WORK/compositions"
cp -r "<SKILL_DIR>/assets/template/." "$WORK/"                 # index.html + compositions/card-01.html
cp "<SKILL_DIR>/assets/vendor/gsap.min.js" "$WORK/assets/vendor/"
cp "<SKILL_DIR>/assets/fonts/"*.woff2 "$WORK/assets/fonts/"     # Inter, Caveat (Latin only)
```

Then the Traditional Chinese font (Fonts, below) into `$WORK/assets/fonts/`.

### 3. Metadata and the seekable copy

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate \
  -show_entries format=duration -of json "$VIDEO" > "$WORK/metadata.json"
# keyframe spacing: if keyframes are more than ~1 s apart the renderer freezes on seek
ffprobe -v error -select_streams v:0 -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 "$VIDEO" | head
# re-encode with a keyframe every second (-g = fps); picture and sound content stay the same
ffmpeg -y -i "$VIDEO" -c:v libx264 -crf 18 -g 30 -keyint_min 30 -pix_fmt yuv420p \
  -movflags +faststart -c:a aac "$WORK/assets/input-video.mp4"
```

fps is the `r_frame_rate` fraction evaluated (`30000/1001` is 29.97). If the keyframes are already at most 1 s apart, copy the file instead of re-encoding. HEVC sources need no conversion for render.

### 4. Transcribe

Follow media-use `audio/references/transcribe.md`: always pass `--model`, since the default `small.en` translates non-English speech into English.

```bash
$HF transcribe "$WORK/assets/input-video.mp4" --model small.en             # English
$HF transcribe "$WORK/assets/input-video.mp4" --model small --language zh  # Cantonese or Mandarin
$HF transcribe subtitles.srt                                                # import an existing SRT or VTT
```

It writes `assets/transcript.json`, a flat array `[{ "id": "w0", "text", "start", "end" }]`. For Chinese, Whisper returns whole phrases as one entry and may write standard written Chinese or Simplified characters for Cantonese speech: correct against what is said (captions.md, unspaced scripts). Cantonese accuracy with these models was not tested for this skill. The person may also hand you a transcript; write it in the same shape.

### 5. Correct the transcript

- Fix homophones, names, product and technical terms, punctuation; keep each entry's `start` and `end`.
- Group entries into sentences yourself (terminal punctuation, pauses of 150 ms or more) for card timing.
- Clamp everything to the ffprobe duration: the last word's `end` can run past the file, which renders as black.

### 6. Draft the storyboard

`storyboard.json` is your plan; no command reads it. Keep this shape so card ids and times stay in sync while you write the cards:

```json
{
  "schemaVersion": 4,
  "composition": { "fps": 30, "width": 1080, "height": 1920, "durationSeconds": 121.2, "ratio": "9:16", "themeId": "noir" },
  "videoTrack": { "sourcePath": "assets/input-video.mp4", "startSec": 0, "endSec": 121.2 },
  "cards": [
    {
      "id": "card-01",
      "intent": "Hook with the speaker's late-night question",
      "startSec": 0.5,
      "endSec": 6.0,
      "accentIndex": 0,
      "layout": "overlay",
      "zone": "video-overlay",
      "contentHints": { "kicker": "一個問題", "title": "夜晚十一點嘅疑問", "detail": "..." }
    }
  ]
}
```

| Card field | Type | Purpose |
| --- | --- | --- |
| `id` | string | `card-01`...; the file name, host id, composition id and timeline key |
| `intent` | string | what the card is for, in plain words |
| `startSec`, `endSec` | number | absolute seconds, `endSec > startSec`, inside the video |
| `accentIndex` | 0 to 4 | which theme accent the card pulls; vary for rhythm, repeat within one beat |
| `layout` | `split`, `stack`, `pip`, `overlay` | how video and card share the canvas (drives the re-framing in step 9) |
| `zone` | see below | where the card's panel lives |
| `contentHints` | object | kicker, title, detail, data, quote: any shape that holds the content |
| `transition` (optional) | `cut`, `fade`, `slide`, `wipe` | card-to-card transition |

Zones, in pixels for each canvas (x, y, w×h):

| zone | 16:9 (1920×1080) | 9:16 (1080×1920) | 4:5 (1080×1350) | use |
| --- | --- | --- | --- | --- |
| `fullscreen` | whole canvas | whole canvas | whole canvas | hero moments, big numbers, pip cards |
| `whiteboard-area` | inset 40 px | bottom 45%: 0, 1056, 1080×864 | bottom 45%: 0, 743, 1080×607 | dense data |
| `lower-third` | bottom 30%: 0, 756, 1920×324 | bottom 30%: 0, 1344, 1080×576 | bottom 30%: 0, 945, 1080×405 | annotation over visible video |
| `side-panel` | right 42%: 1114, 0, 806×1080 | bottom 40%: 0, 1152, 1080×768 | bottom 40%: 0, 810, 1080×540 | data on one side, video on the other |
| `video-overlay` | whole canvas, transparent root | same | same | glass card on full-bleed video |

On 9:16 for social, the lower-third and side-panel bands sit under the platform's UI: move their text into the safe area (Design rules).

No prescribed card roles or narrative arc: cards could be all quotes or all data, open on a number or a story. Let the transcript drive the rhythm.

**Card count: from duration and density.** Only the floor is fixed: at least 5 cards, so even short videos have rhythm. No upper limit.

Base pace by video length (seconds per card at medium density):

| video length | base pace | why |
| --- | --- | --- |
| under 60 s | 6 to 8 s | short-form viewers expect fast cuts |
| 60 s to 3 min | 8 to 12 s | normal social pace |
| 3 to 10 min | 12 to 20 s | room to breathe; each card carries more |
| 10 to 30 min | 20 to 35 s | long lecture or interview rhythm |
| over 30 min | 30 to 60 s | episodic, near-chapter feel |

Density multiplier on the base pace:

| transcript signal | multiplier |
| --- | --- |
| High: many numbers, distinct claims, staccato pacing, lists, a new idea every sentence or two | × 0.7 |
| Medium: data and narrative mixed | × 1.0 |
| Low: one extended story, repeated reframing, slow reflection, a single argument unfolding | × 1.5 |

```
secPerCard = basePace × densityMultiplier
autoCount  = max(5, round(videoSec / secPerCard))
```

Examples: a 30 s single-punchline reel (7 × 1.5 = 10.5 s) gives 3, floored to 5; a 121 s data-rich talking head (10 × 0.7 = 7 s) gives 17; a 5 min mixed interview (16 s) gives 19; a 10 min dense deep-dive (11 s) gives 55; a 30 min lecture (28 s) gives 64; a 1 h low-density podcast (67.5 s) gives 53.

A static card goes dead after about 8 s; a card held over about 15 s needs a staged reveal (a data block, several sub-points unfolding). Leave gaps of 0.5 to 0.7 s wherever the layout changes, since the video re-frames only between cards.

**Optional outro.** This skill ships no brand outro. If the person wants a closing card, design a neutral one (wordmark and a one-line tagline, about 1.5 to 2 s: fade in, short hold, fade out), append it to `cards`, and raise `durationSeconds` and the root `data-duration` to its end; the video holds its last frame under it. Otherwise end on the last content card, which holds at least 2 s with no exit.

### 7. Ask before you build

Before designing cards, ask the person four things in one round: output ratio, layout, style group and card count. Precompute first:

1. `recommendedRatio` from `metadata.json`: `sourceAspect = width / height`; 1.5 or more recommends 16:9, 0.7 or less recommends 9:16, in between recommends 4:5. Mark it "(recommended, matches the source W×H)".
2. `autoCount` from step 6, so the "auto" option shows a real number.

Use the host's question tool when there is one (Claude: `AskUserQuestion`, recommended option first); otherwise one plain message:

```
Before I start cutting cards, four choices:

1) Output ratio
   A. 16:9 landscape (1920×1080): YouTube, desktop
   B. 9:16 portrait (1080×1920): Reels, TikTok, Shorts
   C. 4:5 (1080×1350): Instagram or Facebook feed
   My recommendation: <recommendedRatio> (source is <W>×<H>)

2) Layout (how video and card share the canvas)
   A. split: side by side (top and bottom on 9:16 and 4:5)
   B. stack: video on top, card below
   C. pip: card fills the canvas, video in a corner window
   D. overlay: video full-bleed, glass card on top

3) Style group
   A. warm paper: academic, editorial, whiteboard, xhs
   B. clinical: audit, swiss, terminal, minimal
   C. experimental: geom, spotlight

4) Card count
   A. Auto (recommended): about <autoCount>
   B. Fewer: about round(<autoCount> × 0.6)
   C. More: about round(<autoCount> × 1.5)
   D. A number

Reply like "1A 2C 3B 4A", or "default" for all recommendations.
```

Accept loose answers; re-ask only what is ambiguous. Skip the questions when the person said to use defaults, not to ask, or to decide for them: use `recommendedRatio`, `stack`, a style from the most neutral group that fits the tone, and `autoCount`, and say what you picked in one sentence.

Resolve the answers:

| Ratio | Canvas | |
| --- | --- | --- |
| 16:9 | 1920 × 1080 | landscape |
| 9:16 | 1080 × 1920 | portrait |
| 4:5 | 1080 × 1350 | portrait; every layout file lists 4:5 rectangles |

| Card count answer | Final count |
| --- | --- |
| Auto | `autoCount` |
| Fewer | `max(5, round(autoCount × 0.6))` |
| More | `round(autoCount × 1.5)` |
| A number n | `max(5, n)`; anything unreadable falls back to `autoCount` |

Pick the specific style inside the chosen group from the transcript's tone (ask once more with 2 to 4 styles if torn). The frame follows from layout and style (`references/DESIGN_INDEX.md`, frame auto-pick); do not ask. A free-text style name outside the library is a hint for a fresh design anchored on the chosen layout. Tell the person in one sentence: ratio and canvas, layout, style, frame, card count.

### 8. Design the cards

Read `references/DESIGN_INDEX.md`, then the files you chose:

- `references/styles/<key>.html`: a card fragment with that style's tokens (colours, type, ornament). Copy its `.card[data-card-id="ref-<key>"]` style block into your card and rename the id.
- `references/layouts/<key>.html`: the video rectangle and card rectangle for 16:9, 9:16 and 4:5.
- `references/frames/<key>.html`: the decorative frame and how to fade it in and out.

Layout, style and frame can change per card. You can mix layouts across cards, for example open `overlay`, switch to `split` for a data card, close on `pip`.

**Theme palettes** (root CSS variables `--bg`, `--text`, `--accent-0` to `--accent-4`):

| themeId | accents | bg | text |
| --- | --- | --- | --- |
| classic | `#1971c2 #e03131 #2f9e44 #e8590c #9c36b5` | `#FFF9E3` | `#1e1e1e` |
| noir | `#4cc9f0 #f72585 #4ade80 #fb923c #a78bfa` | `#1a1a1a` | `#f1f1f1` |
| mint | `#0077b6 #d62828 #2d6a4f #e76f51 #7209b7` | `#e8faf0` | `#1b4332` |
| craft | `#bf5700 #d62728 #6c757d #e9b54a #3d5a80` | `#f6efe1` | `#2d2d2d` |
| slate | `#0ea5e9 #ef4444 #22c55e #f97316 #a855f7` | `#1e293b` | `#f1f5f9` |
| mono | `#000 #555 #888 #aaa #ccc` | `#fff` | `#000` |

A real brand or a design spec in the project wins over these (hyperframes `references/look.md`).

**Fonts.** Philip's videos are in Traditional Chinese (Hong Kong). No Chinese font is bundled with this skill or with HyperFrames, so every card with Chinese text needs an `@font-face` to a file in the project's `assets/fonts/`:

- Use a file the person supplies (their brand font), or copy one from the system. On Windows, `C:/Windows/Fonts/NotoSansHK-VF.ttf` (Hong Kong glyph forms; tested 2026-12-01, about 12 MB) or `NotoSansTC-VF.ttf`; `NotoSerifHK-VF.ttf` for a serif look. `msjh.ttc` (Microsoft JhengHei) also exists on Windows but is a collection file; prefer the Noto files. Check the licence before shipping a font the person supplies.
- Declare it in every file that uses it (lint checks per file), as the template card does:

  ```css
  @font-face {
    font-family: "Noto Sans HK";
    src: url("assets/fonts/NotoSansHK-VF.ttf") format("truetype");
    font-weight: 100 900;
    font-display: block;
  }
  ```

- Put it in the family chain with a Latin face: `font-family: "Noto Sans HK", "Inter", sans-serif`. Never rely on `local()` alone: a machine without the font renders a fallback.
- Bundled with this skill, Latin only: Inter 400 and 700, Caveat (the same file under two names, `-400-` and `-700-`). Inter, Playfair Display, JetBrains Mono and the rest in hyperframes `references/format.md` resolve by name; Caveat needs `@font-face` to `assets/fonts/Caveat-400-latin.woff2`.

**Design rules** (on top of overlays.md):

- Size for the canvas: the style files are drawn at 1920×1080; on 9:16 and 4:5 multiply type by about 1.3 (titles 1.35, stats 1.4) and use 24 to 36 px side padding. Nothing under 30 px.
- 9:16 for social: platform UI covers the top, the bottom and the right. Keep every word inside y 288 to 1248 and x 120 to 888, and x 120 to 780 below y 840; `check` warns `outside_safe_zone` and names the platform. Place text in that band whatever the zone; scrims and panels may extend past it. 4:5 and 16:9: keep text inside the 80% title-safe box.
- Cards that share the canvas with visible video (overlay, lower third, pip around the window) have a transparent root; an opaque background belongs only to a card that owns its area (split and stack panels, pip). Over bright footage, put a dark scrim behind glass.
- Pick 2 or 3 `data-anim` patterns and repeat them; vary title entrances across the film (motion.md, Titles).
- The video is the person's: no CSS filters, grades or blur on it. Treatments go through `media-treatment` only if they ask.

### 9. Write the cards and assemble

**Card contract.** One card is one file, `compositions/<card-id>.html`. Start from `assets/template/compositions/card-01.html` (overlay card shown):

- Everything inside `<template>`. The root is `<div id="root" data-composition-id="<card-id>" data-width="W" data-height="H">`, styled as `#root { position: absolute; inset: 0; }`.
- One `.card` element `data-card-id="<card-id>"` with a short id (`c01`); every CSS rule starts with `.card[data-card-id="<card-id>"]`, apart from `#root` and `@font-face`.
- Element ids unique across the whole project: prefix them (`c01-title`).
- The panel's position comes from the layout's card rectangle or the zone table, set on elements inside `.card`.
- One paused timeline, registered after its tweens: `window.__timelines["<card-id>"] = tl`. Times are seconds from the card's start. Use `fromTo`, never `from`.
- Enter: fade `.card` opacity 0 to 1 over 0.4 s (`power2.out`) at 0. Exit: opacity to 0 over 0.35 s (`power2.in`), finishing just before the host's duration. Never tween `visibility`, `display` or `autoAlpha`.
- No `<script src>` and no other external URL, no inline event handlers, no `Math.random()`, `Date.now()`, timers or `repeat: -1`.

**`data-anim` kinds.** Declare motion on the element with `data-anim-*` attributes (readable in Studio and in review), then write the matching GSAP line in the card's script. The list is closed on purpose; reach other looks with CSS inside the card. `T` is `data-anim-at` (card-local seconds), `D` the duration, `SEL` the element's id selector.

| kind | use | key params | GSAP line |
| --- | --- | --- | --- |
| `fade-in` | enter | `at`, `duration` | `tl.fromTo(SEL, {opacity:0}, {opacity:1, duration:D, ease:"power2.out"}, T)` |
| `fade-out` | exit | `at`, `duration` | `tl.to(SEL, {opacity:0, duration:D, ease:"power2.in"}, T)` |
| `slide-in` | slide enter | `from=left/right/top/bottom`, `distance` | `tl.fromTo(SEL, {opacity:0, x:-80}, {opacity:1, x:0, duration:D, ease:"power2.out"}, T)` (from left, 80 px) |
| `kinetic-chars` | per-character pop | `stagger`, `pattern=pop/fade`; children `<span class="char">` | `tl.fromTo(SEL+" .char", {opacity:0, y:24, scale:0.85}, {opacity:1, y:0, scale:1, duration:D, ease:"expo.out", stagger:S}, T)` |
| `typewriter` | per-character fade | as kinetic-chars, slower stagger | `tl.fromTo(SEL+" .char", {opacity:0}, {opacity:1, duration:D, stagger:S}, T)` |
| `count-up` | animate a number | `from`, `to`, `format=.0f/.1f/.2f/,d` | `const n={v:FROM}; tl.fromTo(n, {v:FROM}, {v:TO, duration:D, ease:"power2.out", onUpdate:()=>{document.querySelector(SEL).textContent=fmt(n.v)}}, T)` |
| `draw-path` | SVG path reveal | element is a `<path>` | `const L=document.querySelector(SEL).getTotalLength(); tl.fromTo(SEL, {strokeDasharray:L, strokeDashoffset:L}, {strokeDashoffset:0, duration:D, ease:"power2.inOut"}, T)` |
| `grow-x` | bar width | `target-w` (px); starts `width:0` | `tl.fromTo(SEL, {width:0}, {width:W, duration:D, ease:"power2.out"}, T)` |
| `grow-y` | bar height | `target-h` (px); starts `height:0` | `tl.fromTo(SEL, {height:0}, {height:H, duration:D, ease:"power2.out"}, T)` |
| `scale-pop` | pop entrance | | `tl.fromTo(SEL, {opacity:0, scale:0.6}, {opacity:1, scale:1, duration:D, ease:"back.out(1.6)"}, T)` |
| `blur-in` | unfocused to focused | | `tl.fromTo(SEL, {opacity:0, filter:"blur(8px)"}, {opacity:1, filter:"blur(0px)", duration:D, ease:"power2.out"}, T)` |
| `mask-reveal` | clip reveal | `direction=left/right/top/bottom` | `tl.fromTo(SEL, {clipPath:"inset(0% 100% 0% 0%)"}, {clipPath:"inset(0% 0% 0% 0%)", duration:D, ease:"power2.inOut"}, T)` (from left) |
| `morph-to` | tween any CSS | `props='{...}'` | `tl.to(SEL, {...props, duration:D}, T)` |

`fmt` for count-up: `.Nf` is `v.toFixed(N)`, `,d` is `Math.round(v).toLocaleString("en-US")`, otherwise `Math.round(v)`. `grow-x`, `grow-y` and `count-up` change size or text, which is fine inside a card; the video itself only moves with transforms.

**Root `index.html`.** Start from `assets/template/index.html` and edit the values marked `EDIT`:

- The video: `<video id="bg-video" class="clip" playsinline data-has-audio="true" data-start="0" data-duration="<duration>" data-track-index="0" src="assets/input-video.mp4">`, inside two untimed wrappers, `#video-wrap` and `#video-move`. Its own sound is the program audio: no separate `<audio>` of the same file. Link a detached `<audio>` (format.md, Linked clips) only if the sound needs its own volume or effects.
- The video box: `#bg-video` is the source scaled to cover the canvas and centred, and `VW, VH` in the script repeat its CSS width and height. When the source has the canvas's aspect, that is the template as shipped: left 0, top 0, canvas size. Otherwise, with the source `sw`×`sh` from `metadata.json`: `k = max(W / sw, H / sh)`, `VW = ceil(sw × k)`, `VH = ceil(sh × k)`, `left = round((W - VW) / 2)`, `top = round((H - VH) / 2)`. A 1920×1080 source on 1080×1920 is 3414×1920 at left -1167, top 0. The full canvas is then a centre crop, a stack band keeps the whole source height and a pip window sized to the source's aspect shows the whole picture (tested 2026-12-01). Leaving the box at canvas size crops twice: stack and pip then show a zoomed slice of the centre crop. Do not use `object-fit: contain` instead; it letterboxes the full-canvas stretch.
- The root `data-duration` is the ffprobe duration (or the outro's end); every card ends at or before it.
- One host per card: `<div id="<card-id>" data-composition-id="<card-id>" data-composition-src="compositions/<card-id>.html" data-start data-duration data-track-index="1" data-track-kind="graphics" data-width data-height>`. Cards that never overlap share lane 1. Paint order is CSS `z-index` (cards 2, video 1).
- Re-framing: list the layout rectangles for your canvas, then one `reframe(RECT, t, 0.5 to 0.7)` call in each gap where the layout changes, and `setFrame(...)` at 0 for the first card's layout. `reframe` scales and moves `#video-move` uniformly so the video covers the rectangle, and crops `#video-wrap` with `clip-path: inset(...)`. Never tween `left`, `top`, `width` or `height` on the video or its wrappers.
- Pip: raise `#video-wrap` above the opaque card (`tl.set("#video-wrap", { zIndex: 4 }, t)`) and fade the `#pip-ring` chrome in; reverse both when the pip stretch ends (layouts/pip.html).
- Frames (hairline, polaroid) are untimed siblings at the video's rectangle; fade their opacity per layout stretch (frames/*.html). A polaroid over a pip stretch sits between the opaque card and the raised video (`z-index: 3`) and replaces `#pip-ring`.

This structure keeps the root at a handful of timed elements and gives Studio one editable scene per card. With more cards than the person can comfortably edit, group neighbouring cards into chapter files (one sub-composition per chapter) the same way.

### 10. Check, look, fix

```bash
cd "$WORK"
$HF lint
$HF check --json          # fix every error; weigh every warning
$HF snapshot --at <mid-point of each card>,<each re-frame> --output snapshots
```

Open the PNGs and look: the speaker visible where intended, cards readable, no text over the face, the Chinese glyphs in your font (not a fallback), re-frames landing on the intended rectangles. Warnings worth knowing here: `outside_safe_zone` (9:16 platform UI), `line_unread` (a line on screen too briefly: about 0.5 s plus 0.3 s a word, and `check` counted a 9-character Chinese line as 5 words, so a short Chinese line needs about 2 s; the film's last line needs at least 2 s), `text_below_floor`, `content_overlap`. Two that can be transient: `contrast_aa_failure` measured while a card is still fading in over the video (recheck the colours at full opacity), and the runtime `console_warning` "fonts still loading after 5000 ms ... Noto Sans HK", since the 12 MB variable font loads slowly; in the 2026-12-01 tests the snapshots and the render still showed Noto Sans HK, so confirm the glyphs in the frames rather than trusting the warning either way. For a long piece, run `snapshot --review` and follow hyperframes `references/review.md`.

### 11. Preview, then render

Render when the person approves the preview, asks for the file or asked for no stops (hyperframes Work loop). Preview: `$HF preview --background`, check the URL answers 200, give the Studio URL.

```bash
$HF render --quality looks -o output.mp4     # draft while iterating, delivery for the final
ffprobe -v error -show_entries stream=codec_type,width,height:format=duration -of compact output.mp4
ffmpeg -ss <t> -i output.mp4 -frames:v 1 frame-<t>.png   # look at 2 or 3 decoded frames
```

Confirm the duration equals the root `data-duration`, the size equals the canvas and an audio stream is present. On the test machine a 12 s 1080×1920 render took 2.5 minutes (local Chrome, screenshot capture), so budget about 13 times real time; a render longer than your tool's timeout runs detached as hyperframes-cli describes.

### 12. Report

Tell the person: the project folder; `storyboard.json`; the card files; `output.mp4` with its duration, size and audio check; the transcription route (Whisper model, imported file or manual) and what you corrected; the card count and how you chose it, in one sentence; the font used for Chinese; warnings you kept and why. Keep the project folder unless asked to delete it.

## Maintenance

Last tested 2026-12-01 against HyperFrames CLI 0.10.4: the template and a four-card 9:16 test (overlay, stack, pip, overlay; Traditional Chinese title in Noto Sans HK) passed `check` with 0 errors and 0 warnings and rendered with sound. Three more 8 s renders the same day, each with Traditional Chinese cards, passed `check` with 0 errors: 16:9 (overlay, then split and stack with hairline frames), 4:5 (overlay, then pip with a polaroid around a 4:5 window) and a 1920×1080 source on 1080×1920 (overlay, stack, pip with a 16:9 window), which led to the cover-box rule for `#bg-video`. `media-contract.test.mjs` (`node --test`) pins the media and re-framing contract in the template. When HyperFrames changes its contract, update the template first, re-run `check` on it, then this file.
