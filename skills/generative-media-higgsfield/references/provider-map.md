# MuAPI recipe to Higgsfield mapping

## Identity and scope

Local adaptation; original upstream sources remain unchanged. Creative direction source: [Generative Media Skills](https://github.com/samuraigpt/generative-media-skills/tree/5519622e885abc60217a65c8e090bcb1d9830746), especially `library/motion/cinema-director/SKILL.md`. Integration source: [official Higgsfield skills](https://github.com/higgsfield-ai/skills/tree/d071406147a37b835bed09543d85ab3e9bd85c7d), selected generation/media-input documentation plus locally observed CLI help and live schemas. Both upstream MIT notices are preserved in `../LICENSES.txt`.

This package contains its own instructions and no MuAPI executables, installer, credential logic or copied model catalog. It does not install the nine official Higgsfield skills. Relevant upstream documents were inspected as integration references, not activated wholesale.

| Recipe intent | Higgsfield route | Equivalence boundary |
|---|---|---|
| Generate a still | Live image model + `generate cost/create/get/wait` | New parameter schema and result shape; no MuAPI key |
| Cinema Director / text-to-video | Shot brief + live video model | Framing and movement ideas transfer; provider rankings and old defaults do not |
| Animate a still / first frame | Model supporting `start_image`; Seedance 2.5 requires `omni_reference` | Use a valid current job/upload ID or authorized local path |
| Multi-reference / end frame / extension | Discover exact model schema | Capability may exist; not covered by the initial still + short-video trial |
| MuAPI ai-clipping: ASR, highlights, dedupe, face crop | Live list exposes `clipify`, `clip_transcriber`, `speech2text`; `reframe` is a workflow | Discovery only. No proof of a like-for-like clipping pipeline, Cantonese accuracy, limits or costs. Inspect and test separately before promising equivalence |
| Titles, logos, overlays, assembly | Project-selected HyperFrames, Remotion, Lottie or local editor | Generated footage is an input, not an editable finished timeline |
| Music / voices / Soul identity / marketing studio | Separate Higgsfield models/workflows | Outside this adaptation's initial test; do not train/upload/create avatars implicitly |

## Operational differences worth retaining

- Current official CLI route uses the existing Higgsfield account and its credits. [CLI documentation](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli) distinguishes this from [the separately billed API](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api).
- The official skill's default advice against pre-estimating cost does not apply when Philip sets a budget. Always honor the current task's cap.
- Official examples call Nano Banana 2 `nano_banana_2`; this installed service returned `nano_banana_flash`. A live schema is the execution authority.
- `generate cost` does not submit a generation but can upload local reference files. Treat it as an external transfer when paths are included.
- Do not adopt promotional quality rankings, inferred virality scores or troubleshooting suggestions to bypass refusals as validated facts.
- This task's 100-credit authorization belongs to this test only. Future jobs use their own scope and budget.
