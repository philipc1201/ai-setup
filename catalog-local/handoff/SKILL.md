---
name: handoff
description: Create a concise repository-grounded handoff for another agent or fresh session when explicitly requested. Records approved decisions, exact state, evidence, and next scope without copying private reasoning or chat transcripts.
disable-model-invocation: true
---

# Handoff

Create/update `docs/CURRENT-HANDOFF.md` unless overridden. Include goal, current state, approved decisions, changed files, exact verification/results, unresolved questions, next task, in/out-of-scope files, normal write owner, and last known good commit.

Do not include secrets, raw chain-of-thought, or long chat logs. Do not claim checks that did not run.
