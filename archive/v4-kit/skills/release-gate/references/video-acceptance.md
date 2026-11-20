# Video acceptance method (short-form reel, 9:16) — release-gate reference

Added in kit 3.2.0 for the Ignite Marketing Reels pipeline (Philip's decisions of 2026-09-11; design in that repository's
`docs/ai/DESIGN.md` §S6 and `reels-cut/SKILL.md`). It defines what "publishable" means for one rendered reel. It grants nothing: the
promoted bundle binds the commands, `workflow.py acceptance --execute` runs them, and the human verdict stays a human-review item.

## Five checks, reported separately

| # | Check | Evidence that counts | Status it can earn |
|---|---|---|---|
| 1 | **Frames at every cut, with the safe-zone mask** — first and last frame of every EDL segment plus one frame per subtitle card, composited with the platform safe-zone mask into `frames/contact-sheet.png` (individual PNGs beside it) | The sheet **looked at** by the verifier in a rendered view (image opened, not inferred from the file's existence or size). No text inside the mask; no black or duplicated frame at a join | COMMANDS_PASSED for the render; HUMAN_REVIEW_REQUIRED for the look |
| 2 | **Subtitle text** — the `.ass` cues equal `subtitles.json` one-to-one; no spoken-form characters unless whitelisted in `corrections.md`; every glyph exists in the chosen font; line/character limits and reading speed within the project constants; no cue shorter than the minimum | `report.json` findings from the project checker, one entry per rule, each with pass/fail and the offending cue ids | COMMANDS_PASSED / BLOCKED |
| 3 | **Container and loudness spec** — `ffprobe`: canvas, fixed frame rate, codec/pixel format, audio codec, duration within the plan's range, moov atom at start; `ebur128`: integrated loudness within target ± tolerance, true peak at or under the ceiling | The `ffprobe`/`ebur128` numbers recorded in `report.json` next to the constants they were compared with, with the source of each constant (platform page and date, or "industry convention") | COMMANDS_PASSED / BLOCKED |
| 4 | **Hook gate** — the first-three-seconds frames (from check 1) and the hook line shown together; the muted-reading answer ("what reason does a silent viewer get to keep watching?") written down | `acceptance/hook-gate.md` with the answer, the three compared openings and why the chosen one won | HUMAN_REVIEW_REQUIRED |
| 5 | **Philip's verdict** — he watches the mp4 on a phone-sized view and says publishable or not | The verdict in the project's `docs/ai/EVIDENCE.md` together with the mp4 sha256 and the bundle digest; a later re-render is a new verdict | HUMAN_REVIEW_REQUIRED until recorded; never inferred from checks 1–4 |

## Binding it in a bundle

- Checks 1–3 are one `command` acceptance entry: the project's end-to-end command (for Ignite: `<absolute venv>/Scripts/python.exe -m
  reelscut all --plan reels/<slug>/edit-plan.json --transcript reels/<clip>/transcript.json --subtitles reels/<slug>/subtitles.json
  --work work/<slug> --report reels/<slug>/acceptance/report.json`, exit 0 only when `report.pass` is true), plus the project's test suite
  (`<absolute venv>/Scripts/python.exe -m pytest -v`). These are the `video-render-profile` tool-profile commands; the registry record
  carries the same argv. Bind `argv[0]` as an **absolute** interpreter path: Windows resolves a relative executable against the parent
  process cwd, not the command cwd (seen 2026-09-12 as a bare `WinError 2`; the kit resolves a relative one against cwd since 3.2.2, but
  the bound command should not depend on it).
- Checks 4 and 5 are `human-review` entries with the criterion text above; `workflow.py acceptance` reports them as
  HUMAN_REVIEW_REQUIRED and can never turn them green.
- Re-run only the affected checks after a remediation, but a new `final.mp4` (new sha256) re-opens all five.

## What this method cannot establish

- Rights in footage, music or generated B-roll: those live in the `asset-rights-register`; a hosted generator (see the `higgsfield`
  capability record) needs every clip logged with prompt and licence terms before the reel can pass.
- Platform acceptance or reach: the safe-zone and loudness numbers are guidance and convention, not enforcement; record their source and
  date next to the values.
- Editorial quality beyond the hook gate: only Philip's verdict covers it.
