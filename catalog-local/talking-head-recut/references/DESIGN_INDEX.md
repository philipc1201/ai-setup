# Talking Head Recut design library

Style, layout and video frame are three independent choices you can mix per card:

```
Style  x  Layout  x  VideoFrame
 (10)      (4)         (3)
```

Read a file when you decide to use that choice. Each file opens with a comment that holds the numbers and instructions; the HTML under it is a preview (a styled card for styles, a diagram for layouts and frames). The style files came from upstream; their sample copy and font fallbacks were converted to Traditional Chinese (Hong Kong) on 2026-12-01. Take the look, write the card in Traditional Chinese (Hong Kong) and load the fonts in SKILL.md (Fonts): the fallbacks in the style files name `Noto Serif HK` and `Noto Sans HK` but do not load them.

## Layouts: how video and card share the canvas

| key       | file                                         | what it does                                           | best for                                |
| --------- | -------------------------------------------- | ------------------------------------------------------ | --------------------------------------- |
| `split`   | [layouts/split.html](layouts/split.html)     | 50/50 side by side (16:9) or top and bottom (9:16, 4:5) | speaker and data with equal weight      |
| `stack`   | [layouts/stack.html](layouts/stack.html)     | video on top (44 to 52%), card below                   | talking head with a summary card        |
| `pip`     | [layouts/pip.html](layouts/pip.html)         | card fills the canvas, video in a corner window        | content-heavy moment, speaker secondary |
| `overlay` | [layouts/overlay.html](layouts/overlay.html) | video full-bleed, glass card floats on it              | cinematic or dramatic moments           |

A layout is two numbers: the video rectangle you pass to `reframe()` in `index.html` (the root moves the video with transforms and crops it with `clip-path`, see SKILL.md step 9) and the card rectangle you set on `.card` inside the card's sub-composition. Every layout file lists both for 16:9, 9:16 and 4:5. Record the layout name and `zone` on the card in `storyboard.json`.

## Styles: the card's visual language

| key          | file                                             | character                                            | accent    | suggested font           |
| ------------ | ------------------------------------------------ | ---------------------------------------------------- | --------- | ------------------------ |
| `academic`   | [styles/academic.html](styles/academic.html)     | warm paper · grid · serif · blue highlight           | `#2557a7` | serif                    |
| `editorial`  | [styles/editorial.html](styles/editorial.html)   | cream · coral block · big italic quote               | `#ff3a2d` | Playfair Display (Latin) |
| `minimal`    | [styles/minimal.html](styles/minimal.html)       | pure black and white · huge type · generous space    | `#000`    | Inter                    |
| `spotlight`  | [styles/spotlight.html](styles/spotlight.html)   | dark purple gradient · glow · dramatic               | `#a78bfa` | sans                     |
| `geom`       | [styles/geom.html](styles/geom.html)             | chartreuse, hot pink and black collision             | `#d4ff00` | Inter bold               |
| `whiteboard` | [styles/whiteboard.html](styles/whiteboard.html) | paper · Caveat handwriting · sketched borders        | `#ff6b35` | Caveat (Latin)           |
| `audit`      | [styles/audit.html](styles/audit.html)           | manila paper · justified serif · APPROVED stamp      | `#8b1d1d` | serif                    |
| `terminal`   | [styles/terminal.html](styles/terminal.html)     | dark · monospace · ASCII border · prompt cursor      | `#4ade80` | mono                     |
| `swiss`      | [styles/swiss.html](styles/swiss.html)           | white · Helvetica · strict double rules · red accent | `#e8190f` | Helvetica or Inter       |
| `xhs`        | [styles/xhs.html](styles/xhs.html)               | cream and hot pink · chips · hashtags · reaction row | `#ff2e63` | sans                     |

Choose by tone, not by content type: `academic` suits finance when the tone is reflective; `terminal` suits non-tech content when the tone is engineering rigour. Chinese text in any style uses the Traditional Chinese face; the Latin faces above cover Latin text only.

## Video frames: decoration around the video

| key        | file                                         | character                                          | when to skip                                    |
| ---------- | -------------------------------------------- | -------------------------------------------------- | ----------------------------------------------- |
| `clean`    | [frames/clean.html](frames/clean.html)       | no decoration; raw video                           | default; safest                                 |
| `hairline` | [frames/hairline.html](frames/hairline.html) | double stroke and four corner viewfinder ticks     | over `overlay` (clashes with full-bleed)        |
| `polaroid` | [frames/polaroid.html](frames/polaroid.html) | white photo frame, Caveat label, washi tape, no tilt | over `overlay`; a narrow 9:16 pip window      |

A frame is an untimed decorative div beside `#video-wrap` at the video's rectangle. Fade its opacity in the root timeline for its layout stretch; when the layout changes, fade in another frame div placed at the new rectangle. Never tween its `left`/`top`/`width`/`height`.

Frame auto-pick (the user is not asked):

| layout    | warm paper (academic, whiteboard, editorial, xhs) | clinical (audit, swiss, terminal, minimal) | experimental (geom, spotlight) |
| --------- | ------------------------------------------------- | ------------------------------------------ | ------------------------------ |
| `split`   | `polaroid`                                        | `hairline`                                 | `clean`                        |
| `stack`   | `polaroid`                                        | `hairline`                                 | `clean`                        |
| `pip`     | `clean` (the window has its own ring)             | `clean`                                    | `clean`                        |
| `overlay` | `clean` (full-bleed forbids frames)               | `clean`                                    | `clean`                        |

## Decision guide (loose)

| video content                    | suggested combos                                         |
| -------------------------------- | -------------------------------------------------------- |
| interview or dialogue            | `academic` x `stack`, `audit` x `split`                  |
| product launch or announcement   | `editorial` x `overlay`, `geom` x `pip`                  |
| data analysis, financial report  | `audit` x `split`, `swiss` x `stack`, `terminal` x `pip` |
| social clip (9:16)               | `xhs` x `overlay`, `editorial` x `stack`                 |
| technical tutorial               | `terminal` x `split`, `whiteboard` x `pip`               |
| emotional story or narration     | `spotlight` x `overlay`, `whiteboard` x `overlay`        |
| minimalist presentation          | `minimal` x `split`, `swiss` x `overlay`                 |

Starting points only: read the transcript, pick the tone, then the visual. A common rhythm: open `editorial` x `overlay` x `clean`, switch to `audit` x `split` x `hairline` for the data card, close on `whiteboard` x `pip` x `clean`.

## Sizes for each canvas

The style files are sized for a 1920x1080 preview. On a 9:16 or 4:5 canvas, scale type up so it reads on a phone held close:

| token                 | 16:9      | 9:16 and 4:5 | scale |
| --------------------- | --------- | ------------ | ----- |
| hero title (h1/h2)    | 64-96px   | 88-132px     | x1.35 |
| detail or body        | 24-30px   | 30-40px      | x1.30 |
| kicker, chip, meta    | 14-18px   | 18-22px      | x1.25 |
| primary number, stat  | 48-60px   | 64-88px      | x1.40 |
| horizontal padding    | 40-64px   | 24-36px      | /1.5  |

`check` warns on text under 2.6% of the short side (28 px on a 1080-wide canvas), so meta text never goes below 30 px. Traditional Chinese glyphs are square and full-width: a line of n characters at size s is about n x s wide, which makes widths easy to plan against the safe area.

For a card that must work at two sizes, use a container query on the card root: `container-type: inline-size` and `font-size: clamp(64px, 8.5cqi, 132px)`.

## Canvas and source aspect

| ratio  | canvas    | best for                                       |
| ------ | --------- | ---------------------------------------------- |
| `16:9` | 1920x1080 | YouTube, TV, desktop                           |
| `9:16` | 1080x1920 | Reels, TikTok, Shorts                          |
| `4:5`  | 1080x1350 | Instagram and Facebook feed, near-square sources |

Every layout file lists 4:5 rectangles. For a rectangle no file lists, 4:5 values come from 9:16 by keeping x and w and multiplying y and h by 1350/1920 (0.703).

- Source and canvas with the same aspect: the most natural; any layout.
- Any source whose aspect differs from the canvas: size `#bg-video` to the cover box and set `VW, VH` to match (SKILL.md step 9). Without that, stack and pip show a zoomed slice of the centre crop.
- Landscape source on a 9:16 or 4:5 canvas: the full-canvas video is a centre crop of about a third of the width; `stack` shows the whole source height, and a pip window sized to 16:9 shows the whole frame (tested 2026-12-01 on 9:16). `stack`, `pip` and `overlay` with the speaker centred work best.
- Portrait source on a 16:9 canvas: use `split` or `pip` with a 9:16 window (`pip` lists 248x440).

## Rules when copying from these files

1. A card is a sub-composition (`compositions/card-XX.html`, everything inside `<template>`), following the card contract in SKILL.md. The style files are fragments: copy the `.card[data-card-id="ref-<key>"]` style block, rename the id, and put it inside the card's `<template>`.
2. Animations are declared with `data-anim-*` and written as GSAP lines in the card's own `<script>` (SKILL.md, `data-anim` kinds).
3. No external URLs: no Google Fonts CDN, no remote images. Fonts live in the project's `assets/fonts/` with an `@font-face`, or are bundled with HyperFrames (Inter, Playfair Display and the rest listed in hyperframes `references/format.md`).
4. Every rule is prefixed with `.card[data-card-id="..."]` so cards never style each other.
5. No inline event handlers (`onclick=` and the like).
6. Colours through `var(--accent-N)` when a card should follow the theme; inline hex for a style's signature look.

Font fallbacks when a reference names a font you do not have:

- Playfair Display: bundled (Latin only); Chinese falls through to `"Noto Serif HK"` or `"Noto Sans HK"` with `@font-face`.
- Noto Serif SC, Songti SC: `"Noto Serif HK"` (Traditional, Hong Kong forms).
- Noto Sans SC, PingFang SC: `"Noto Sans HK"`.
- JetBrains Mono: bundled.
- Kalam: `"Caveat", cursive` (Latin only).
