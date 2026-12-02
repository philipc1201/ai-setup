---
name: generative-media-higgsfield
description: Create cinematic stills and short generated video shots through an existing Higgsfield account, including image-to-video. Use when Higgsfield is the chosen provider for a media brief; also identify which MuAPI recipes need separate editing or transcription support.
---

# Generative Media — Higgsfield adaptation

A local adaptation of the useful shot-direction ideas in Generative Media Skills, using the official Higgsfield CLI instead of MuAPI wrappers. It is not a port of every MuAPI feature. Read [provider-map.md](references/provider-map.md) when translating an existing recipe or resolving a model mismatch. For the exact CLI commands, current model IDs and cost checks, the catalog skill `image-gen-cli` (tested 2026-11-21) is the authority; where the two differ, follow image-gen-cli.

## Direct the shot

Turn the agreed brief into a compact description of subject, environment, composition, lighting, action, camera movement and intended output. For short clips prefer one readable action; name the start and end state. Match audio or silence to the brief. Do not add cinematic effects, brand claims or busy motion merely because a recipe suggests them.

Keep creative intent independent of provider-specific IDs, quality tiers and reference syntax. Do not carry over MuAPI Chinese/global/VIP tiers, endpoint names, request IDs, character IDs or scripts.

## Resolve the available route

- Reuse the installed official `higgsfield` CLI. On Windows, use `higgsfield.cmd` if PowerShell blocks the `.ps1` shim; do not relax execution policy. If missing, explain the required installation before changing the environment.
- `higgsfield account status --json` checks the account and credits. Do not print email, tokens or credential files. If login is needed, use the official browser login; never substitute the separately billed developer API.
- Use `higgsfield model list --json`, then `higgsfield model get <job_type> --json` to resolve current IDs and accepted parameters. The installed CLI, upstream skill examples and live service can differ. Use `workflow list/get` for workflow-only capabilities.
- A local path in a media flag is **automatically uploaded**, even during `generate cost`. Confirm the agreed asset scope first. A previous job UUID can reuse an already generated image without uploading personal files. Raw output URLs are not interchangeable with job UUIDs or local paths.

## Quote, generate and resume

1. Use `higgsfield generate cost <job_type> <same media and parameter flags> --json` before each paid submission. Apply the current task's total credit limit, including earlier and unresolved jobs. Website Unlimited is not a CLI entitlement. If the quote is missing, ambiguous or above the remaining limit, stop that submission and discuss the constraint. Never buy a top-up.
2. Keep the quote, exact parameters and submitted job IDs in the current task's evidence/output folder. Do not create a central usage controller. For a budgeted test submit one job at a time; do not generate unrequested batches.
3. Run `higgsfield generate create <job_type> <quoted flags> --json` once and record its returned IDs immediately. Then `higgsfield generate wait <job_id> --json` to obtain its result. This two-step route preserves the ID if a long wait is interrupted. `--wait` on create is also suitable when the task's logging reliably captures the job ID.
4. A timeout is not proof of failure. Query/wait on the existing job before considering any resubmission, which needs a fresh quote and remaining budget. If create returned no ID, inspect this task's record and the supported job history/account Assets; if the submission or charge cannot be uniquely identified, keep it unresolved and request only the missing information instead of resending. A refusal is not permission to rephrase around safeguards or change providers.
5. Inspect the image or playable video export. Check requested dimensions/duration, subject consistency, clipping, movement and any required audio. A successful job alone does not prove quality, Chinese typography or downstream editing compatibility. Report observed cost separately from the quote; account-wide balance changes may include other work.

## Current observed examples (2026-09-20; rediscover before reuse)

- Nano Banana 2 is exposed as `nano_banana_flash`, with `--resolution 1k` and `--aspect_ratio 16:9`.
- Seedance 2.5 is `seedance_2_5`. For a generated first frame use `--mode omni_reference --start-image <image_job_id>`, then supported duration/resolution/aspect and `--generate_audio false` when silence is requested. `t2v` forbids reference media.
- Image-to-video means a newly generated shot. It does not automatically trim, transcribe, assemble captions or edit a multi-track timeline.

Deliver usable output plus the model, actual checks, spend evidence and remaining limits. Apply this skill only to the selected media task; it does not select a global website style or change the main agent/model.
