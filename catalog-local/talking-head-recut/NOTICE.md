# Attribution

`talking-head-recut` (its card design library of styles, layouts and frames, the storyboard and card-count rules, the card contract and the GSAP-driven composition workflow) is adapted from the open-source **vtake-skills** project (`vtake-cut`), https://github.com/notedit/vtake-skills (MIT), by way of **HyperFrames**, https://github.com/heygen-com/hyperframes (Apache-2.0), which shipped it as `talking-head-recut` and retired it upstream on 2026-10-21.

Maintained locally by Philip from 2026-12-01.

## Changes made in HyperFrames (from vtake-cut)

Renamed to `talking-head-recut`; transcription moved to local Whisper via `hyperframes transcribe` (dropping the `@notedit/vtake` CLI and the `vtake.app` proxy); audio and metadata extraction inlined with `ffmpeg` and `ffprobe`; the fixed third-party brand outro replaced by an optional neutral outro; artifacts aligned to the `videos/<project>/` convention.

## Changes made locally (2026-12-01)

- Invoked directly: removed the `/hyperframes` intent-layer routing, `BRIEF.md`, `npx hyperframes skills update talking-head-recut` and `--skill=talking-head-recut`; the CLI runs through the hyperframes skill's launcher; the skill sends no feedback of its own (the CLI's own usage counters are covered in SKILL.md).
- One sub-composition per card (`compositions/card-XX.html`) instead of every card in one `index.html`, following the current guidance against dense single-file timelines.
- The video moves with transforms on an inner wrapper and is cropped with `clip-path` on its outer wrapper; no more `left`/`top`/`width`/`height` tweens on `#video-wrap`. Frames fade in and out per layout instead of moving.
- The video keeps its own sound (`data-has-audio="true"`) instead of a muted video plus a separate `<audio>` of the same file. `media-contract.test.mjs` rewritten to pin this and the re-framing math.
- Removed `LXGWWenKaiTC-400-latin.woff2` (a Latin-only subset under a Chinese font's name) and the unreferenced `Virgil.woff2`; added guidance to load a Traditional Chinese face (Noto Sans HK or TC) from a file the user supplies or from the system.
- Explicit 4:5 rectangles in every layout file and in the zone table; 9:16 social safe area from HyperFrames `check`.
- A tested template (`assets/template/`) for the root and a card; storyboard schema 4 adds a per-card `layout`.
- The style files' Simplified Chinese sample copy converted to Hong Kong Traditional Chinese (characters and wording), their Simplified Chinese font fallbacks (`Songti SC`, `PingFang SC`, `Hiragino Sans GB`) switched to `Noto Serif HK` and `Noto Sans HK`, and `lang` set to `zh-Hant-HK`; structure and CSS otherwise unchanged.
- Kept: the step-by-step workflow, the storyboard schema and card-count rules (including long-video tiers and the outro guidance), the design library and `DESIGN_INDEX.md`, the `data-anim` kinds and the four questions asked before building.

## Licences

Both upstream licences are in `_UPSTREAM_LICENSES/`: `0-LICENSE` (HyperFrames, Apache-2.0) and `1-LICENSE` (vtake-skills, MIT, Copyright (c) 2026 leeoxiang, fetched from the repository on 2026-12-01). The MIT notice:

```
MIT License

Copyright (c) 2026 leeoxiang

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Bundled fonts: Inter (Copyright 2020 The Inter Project Authors) and Caveat (Copyright 2014 The Caveat Project Authors) are under the SIL Open Font License 1.1; the full licence texts are in `assets/fonts/OFL-Inter.txt` and `assets/fonts/OFL-Caveat.txt`, fetched from https://github.com/google/fonts (`ofl/inter/OFL.txt`, `ofl/caveat/OFL.txt`) on 2026-12-01. GSAP (`assets/vendor/gsap.min.js`, 3.15.0) is under GreenSock's standard licence, https://gsap.com/standard-license.
