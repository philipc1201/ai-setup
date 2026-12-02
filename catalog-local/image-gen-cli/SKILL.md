---
name: image-gen-cli
description: Generate or edit images and short videos from the terminal on Philip's machine, using the Higgsfield CLI or Codex's built-in imagegen. Use when a task needs a real generated image, a reference-image edit, a transparent cutout or an image-to-video clip. Covers which route to pick, the exact commands, cost checks and the pitfalls found in testing.
---

# Image and video generation from the CLI

Two routes are installed and signed in with Philip's own accounts. Neither needs an API key. Everything below was run on 2026-11-21; treat versions, model names and prices as of that date and re-check them with the commands shown.

## Which route

| Need | Route |
|---|---|
| Fast, one command, choose the model, know the cost first | Higgsfield |
| Edit that must keep the original framing and size | Higgsfield |
| Video | Higgsfield (Codex has none) |
| Several different images in one request | Codex |
| No Higgsfield credits spent, or already working inside Codex | Codex |

In one same-prompt comparison Codex's image had a richer look and Higgsfield's stayed closer to the brief. That is one sample, not a rule.

## Before spending

Before a paid run that Philip has not already asked for, say what it will cost and wait for his go-ahead. Images are about 1 credit each; video is 5 to 15 credits for five seconds.

```bash
higgsfield account status                      # plan and credits
higgsfield model list --image                  # or --video
higgsfield model get <job_type>                # accepted params for that model
higgsfield generate cost <job_type> --prompt "..." [same flags as create]
```

## Higgsfield

Params are passed as `--name value`, using the names from `model get`.

Text to image:

```bash
higgsfield generate create gpt_image_2_6_flare --prompt "..." \
  --aspect_ratio 4:5 --quality medium --wait --wait-timeout 5m --json > job.json
```

Edit with a reference (a local path is uploaded automatically, also by `generate cost`; upload only files Philip has agreed to send):

```bash
higgsfield generate create gpt_image_2_6_flare --prompt "Keep unchanged: ... Change only: ..." \
  --image ./source.png --aspect_ratio 4:5 --quality medium --wait --json > job.json
```

Transparent cutout: add `--background transparent --output_format png`.

Image to video:

```bash
higgsfield generate create seedance_2_0_mini --prompt "..." --start-image ./first-frame.png \
  --aspect_ratio 3:4 --duration 5 --resolution 720p --wait --wait-timeout 15m --json > job.json
```

Then read `result_url` from the JSON and download it with `curl -fsSL "<url>" -o <file>`.

### Pitfalls

- **Avoid `--batch_size`.** It creates and charges for every image, but the CLI returns only the first job id and URL, with or without `--wait` and `--json` (six runs, CLI 1.1.20 and 1.2.2). The other jobs do exist: with `flux_3_image` both showed up in `generate list` straight afterwards and could be fetched with `generate get <id>`. With `gpt_image_2_6` and `gpt_image_2_6_flare` the jobs never appear in `generate list`, so the extra images cannot be reached from the CLI at all. `gpt_image_2` and `gpt_image_2_5` have no `batch_size` param. For several images run `generate create` once per image; they can run side by side (two took 12 seconds together):

  ```bash
  gen(){ higgsfield generate create gpt_image_2_6_flare --prompt "$2" --wait --json > "job-$1.json"; }
  gen 1 "first prompt" & gen 2 "second prompt" & wait
  ```

- **Keep the job JSON until the file is downloaded.** `generate list` showed the day's Seedance, FLUX 3, GPT Image 2 and GPT Image 2.5 jobs but none of its GPT Image 2.6 or 2.6 Flare images, and the transaction list has no job ids, so for the 2.6 models a lost URL means paying again. `generate get <id>` works if you still have the id.
- **Strip carriage returns from URLs written by Python on Windows.** A URL file written with `\n` gets `\r\n` and `curl` rejects it. Print with `sys.stdout.write` or pipe through `tr -d '\r'`.
- The CLI was updated from 1.1.20 to 1.2.2 on 2026-11-21 (`npm install -g @higgsfield/cli`). Check `higgsfield version` against `npm view @higgsfield/cli version` when something behaves oddly.
- **Read the JSON as UTF-8.** Prompts contain Chinese; Python on Windows defaults to cp1252 and fails. Use `open(path, encoding='utf-8')`.
- **Seedance has no 4:5.** Choices are 16:9, 9:16, 4:3, 3:4, 1:1, 21:9. Make the first frame in one of those ratios or expect a padded edge.
- Some video models (`seedance_2_5`, `wan3_0`) need model-specific params before `generate cost` will answer. Run `model get` first.

## Codex

Codex's system skill `imagegen` uses the built-in `image_gen` tool on the ChatGPT account. Ask for it by name and tell it where to put the file, because the tool saves under `~/.codex/generated_images/` and cannot take a destination.

```bash
codex exec --skip-git-repo-check -s workspace-write [-i ./source.png] -- \
  "Use the imagegen skill with the built-in image_gen tool (not the CLI fallback). \
   Generate exactly one image, then copy it into the current working directory as <name>.png. \
   Do not create any other files. Image prompt: ..."
```

- Attach a local image with `-i` for an edit. Codex redraws the whole image: content follows the instruction but framing and size can change.
- For several images, list them in one request and ask for one `image_gen` call each.
- For transparency, ask for a transparent background and to keep the alpha channel.
- No model choice and no cost estimate. A run takes about 80 to 110 seconds and 20,000 to 35,000 tokens at medium effort. Add `-c model_reasoning_effort="low"` when the lead does not need to think.
- Its fallback CLI mode needs `OPENAI_API_KEY`. Do not switch to it unless Philip asks.

## Prompt habits that held up

- Layout and canvas before subject.
- Text to render goes in quotes, word for word, with "no other text, no watermark". Short Traditional Chinese headlines rendered correctly on both routes; keep long copy for post-production.
- For edits, list what stays unchanged first, then number the changes.
- For video from a still, say the first frame is used exactly, the camera is locked, which areas must not move, and name each small motion.

Prompt material in the catalog: `gpt-image-skills`, `gpt-image-2-style-library`, `image-video-prompts`, `ecommerce-visual-copywriting`, `seedance2-prompt`.

## Check the result

Open the file and look at it before reporting. For rendered text, read every string. For cutouts, confirm the PNG is RGBA and the corner pixels have alpha 0. For video, pull a few frames with `ffmpeg` and compare the text across them; audio cannot be checked by reading frames, so say so.
