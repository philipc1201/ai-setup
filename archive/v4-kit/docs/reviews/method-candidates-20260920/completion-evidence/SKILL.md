---
name: completion-evidence
description: Assess whether a completion or readiness claim is supported by the current artifacts and relevant execution evidence, especially after delegated work or when reports and outputs disagree. Use for consequential completion checks, not every positive sentence or trivial update.
---

# Match a completion claim to evidence

Use the current working agreement and the task's acceptance criteria. Reviewing readiness does not authorize fixing, publishing or deploying.

Identify the concrete claims that matter for the user's requested outcome. For each one, select evidence that could actually establish it: a behavior run for a bug, parsing/round-trip for a data export, the actual rendered page and action for UI, or the exported media for a video. A source inspection or a passing unrelated check supports only its narrower claim.

Check whether supplied evidence belongs to the current artifact/state. Historical summaries and worker statements are useful leads but are not independent verification. Inspect the actual result and any material diff before relying on them.

Run the smallest sufficient set of appropriate checks, inspect both status and substantive output, and compare with the intended outcome. A zero exit status with failures in the output is not a pass. Tests that discover no relevant cases or never exercise the claimed behavior do not establish completion.

Keep evidence for the current state; do not rerun unchanged adequate checks just because another progress message is sent. Rerun when relevant files change or an unresolved concern warrants it. Avoid generating extra tests or paperwork that merely repeat the implementation.

Report what is established, what failed, and what was not checked. Explain the consequence for readiness. For delegated work, validate material claims rather than merely restating the worker's confidence.

Keep the result concise and proportional. No extra approval, checklist file, skill, commit or release is required by this method.
