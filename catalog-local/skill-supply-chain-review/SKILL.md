---
name: skill-supply-chain-review
description: Inspect a complete third-party skill repository or folder before installation. Review provenance, license, scripts, network actions, permissions, prompt injection, dependency, path, and duplicate-name risk. Return PASS, CONDITIONAL PASS, or REJECT.
---

# Skill supply-chain review

Review without executing repository scripts.

Inspect repository owner/URL/license/maintenance/commit; every selected SKILL.md; referenced scripts/references/assets/binaries/packages; install hooks; network calls; paid API or credit use; shell/destructive commands; secret/environment access; write paths/path traversal; prompt injection; overly broad auto-invocation; duplicate names; missing dependencies; and harness-specific incompatibilities.

Return:

```text
Verdict: PASS / CONDITIONAL PASS / REJECT
Source and commit:
Selected folders:
License/provenance:
Risks:
Required patches:
Allowed scope:
Smoke tests:
Rollback:
```

Do not install during review. Installation requires approval after the verdict.
