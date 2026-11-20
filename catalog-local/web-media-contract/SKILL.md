---
name: web-media-contract
description: Manual workflow for prominent website images, background video, animated media, blend modes, posters, responsive crops, and reduced-motion fallbacks. Use when a website direction relies on media as a structural layer rather than a simple content image.
disable-model-invocation: true
argument-hint: "[asset, hero, route, or page]"
---

# Web media contract

Media is a separately engineered layer. It must not carry essential text or become the only way the page communicates.

## Create the asset contract

Record each asset in `docs/ASSET-MAP.csv`:

- id;
- source;
- owner/license/publication rights;
- role;
- semantic or decorative;
- desktop source;
- mobile source;
- poster/fallback;
- crop-safe area;
- focal point;
- text baked into asset;
- loading priority;
- reduced-motion behavior;
- failure behavior;
- compression/format status;
- approval status.

Reject or remediate any asset that burns essential heading, CTA, navigation, or logo text into the media.

## Background video

When a background video is justified:

- use real HTML text and controls above it;
- provide a poster;
- use `muted`, `playsinline`, and `loop` only when appropriate;
- do not rely on autoplay succeeding;
- preserve the poster on failure;
- reduced-motion mode uses the poster or a materially weaker alternative;
- mobile may use a static asset when the performance or crop is poor;
- do not make video the only source of contrast or meaning;
- keep controls/accessibility requirements appropriate to whether the media is decorative or informative.

Do not automatically add a dark overlay. First test:

1. content placement;
2. local contrast treatment;
3. crop;
4. media grade;
5. then a restrained overlay if needed.

## Seamless loops

Prefer producing the loop in the asset pipeline.

For forward/reverse “boomerang” motion:

- prefer a pre-rendered forward + reverse asset;
- trim duplicate seam frames;
- use FFmpeg or the approved media pipeline;
- keep front-end playback ordinary.

Do not decode and retain large frame sequences in Canvas by default. Use it only after profiling proves the simpler asset-side solution cannot meet a real requirement.

## Transparency and background matching

Preferred order:

1. transparent export when supported;
2. exact background-color match;
3. image/video preprocessing;
4. `mix-blend-mode` as an experiment and only after cross-browser comparison.

Blend modes are not alpha removal. Revert when they distort brand colors, highlights, or text contrast.

## Crop and responsive behavior

Do not scale the desktop composition down mechanically.

Define:

- focal point;
- safe text zone;
- desktop crop;
- tablet crop;
- mobile crop or alternative asset;
- object-position rules;
- maximum allowed occlusion.

Test the real approved copy, including the longest language version.

## Performance and failure

The project must define a media budget rather than assuming “cinematic” justifies cost.

Verify:

- asset dimensions and codecs;
- poster size;
- loading priority;
- whether the Hero media delays the main content;
- no blank state on failure;
- low-bandwidth and reduced-motion fallback;
- layout stability;
- browser/device behavior.

Report the selected implementation and rejected alternatives with reasons.
