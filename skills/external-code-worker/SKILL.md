---
name: external-code-worker
description: "Delegate a bounded source change to a Claude or Codex CLI in an isolated worktree."
---

# external-code-worker

Require explicit consent receipt, baseline SHA, observed availability, branch/worktree, allowed/protected paths, commands and timeout. workflow.py dispatch defaults to preview. --execute uses native restrictions; no bypass flags, API keys or recursive delegation. Worktrees are NOT hostile-code sandboxes; trusted repositories only. Parent runs workflow.py acceptance and inspects diff; worker never merges/pushes. Default CLI runner serializes one external run per repo. Record actual results, no fabricated success.

Use the installed workflow.py or the current kit absolute path. Do not guess missing tools. Runtime behaviour is verified by native acceptance, not by this file existing.
