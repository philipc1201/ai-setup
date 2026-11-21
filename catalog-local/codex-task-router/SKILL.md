---
name: codex-task-router
description: Choose who handles a Codex task, when to ask Philip for a decision, and how to route independent code or release reviews.
---

# Codex task router

For a new project or a consequential choice, explain the options briefly and recommend one. Ask only for decisions that would change the outcome. Once Philip agrees, continue within that scope.

- Keep small or tightly coupled edits with the lead. Use `pw-worker` for clearly specified mechanical work and `pw-worker-sol` for implementation. The lead chooses worker effort and keeps the model Philip selected for the session.
- Split independent reads when useful. Give concurrent writers separate worktrees and a clear scope. Follow the working agreement for consent before merging.
- For an independent code review, use `pw-reviewer` with `independent-code-review`. For a release decision, use `pw-reviewer` with `release-audit`. Report the evidence and anything the review could not verify.
- If a requested skill installation needs source inspection, use `codex-skill-supply-chain-review`. Proceed within the installation scope Philip authorized.

Follow the working agreement for external actions and Git operations. Reuse consent already given for the specific action.
