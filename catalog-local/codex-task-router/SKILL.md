---
name: codex-task-router
description: Use when a Codex request needs routing by ownership mode, model or effort, skill, specialist, or approval checkpoint.
---

# Codex task router

Classify the request by ownership mode, task shape, risk, and missing decisions.

- Clear low-risk work proceeds directly.
- For material work, recommend exactly one tier labelled Fast, Recommended, or Deep, with mode, model/effort, useful skill or read-only specialist, and reason. Do not present a three-tier menu.
- A new Codex-primary project routes to `codex-project-bootstrap` and stops before implementation.
- Delegated review routes to the read-only reviewer and `independent-code-review` unless Philip transfers ownership.
- Directly assigned standalone implementation keeps the main thread as writer and requires fresh verification.
- A release candidate routes to the read-only `release_auditor` and `release-audit` at strongest-general/xhigh.
- A skill install routes through read-only `codex-skill-supply-chain-review` before separate install approval.

If a vague request lacks the decision needed to choose a route, reply with exactly one sentence containing one interrogative clause. Ask only for the single missing decision with the greatest routing impact, then stop. Example: `What core problem should the platform solve?`

Ask before max/Ultra, fan-out, installs, worktrees, ownership changes, external actions, deploy/publish/push, or destructive Git.
