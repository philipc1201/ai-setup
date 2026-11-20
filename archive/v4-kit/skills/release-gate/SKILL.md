---
name: release-gate
description: "Assess release readiness from fresh, scoped evidence without publishing or merging."
---

# release-gate

Read requirements and actual phase bundle. Run workflow.py acceptance for commands, and the media renderer/copy-check when relevant. For a rendered short-form video, apply `references/video-acceptance.md` (per-cut frames with the safe-zone mask looked at, subtitle text check, ffprobe/loudness spec, hook-gate record, the owner's verdict with the mp4 sha256). Separate COMMANDS_PASSED, HUMAN_REVIEW_REQUIRED, BLOCKED and NOT_RUN. No checksum or prompt existence can establish model behaviour, legal asset rights or WCAG conformance. Browser/performance/security tools require actual execution. Re-run only affected evidence after remediation. Never deploy, merge, pay or promote a safety-denied provider.

Use the installed workflow.py or the current kit absolute path. Do not guess missing tools. Runtime behaviour is verified by native acceptance, not by this file existing.
