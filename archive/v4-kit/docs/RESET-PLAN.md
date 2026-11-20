# Historical initial v4 implementation plan — approved 2026-09-19

This initial implementation plan is retained as history. Its optional daily utilities and runtime helper were superseded by [WORKFLOW-PLAN.md](WORKFLOW-PLAN.md); see [RESET-STATUS.md](RESET-STATUS.md) for current deployed scope. Do not reintroduce catalog/init/handoff CLI commands or runtime program copies from this document.

Philip approved: native platforms first; the kit becomes an optional helper. ai-setup2 is the sole source of configuration. GED work is parked until this reset is usable.

## Deliverables and acceptance
1. Replace global templates and native projections for Codex, Claude, Cursor and Antigravity. Keep stable preferences, subscription boundaries, task ownership and truthful verification; remove routine bundle/promotion requirements. Keep Claude's explicit @ import because installed 2.1.260 predates native AGENTS support.
2. Keep ten reviewed global methods. Retire eleven global entries to the existing catalog without editing upstream SKILL.md. Preserve unknown files. Reduce eight generated roles to an ordinary worker and independent reviewer; the native main session leads and integrates.
3. Replace workflow.py with optional preview/apply/rollback/doctor/catalog/init/activate/handoff utilities. Old control engine is historical, not a fallback execution path. All runtime replacements have exact backups and drift checks.
4. Publish project templates covering stack, language/brand, tests, data, assets and publishing. Repo skills are not limited to style. Catalog remains a discoverable library, not preloaded instructions.
5. Archive obsolete workflow memory, preserve project facts and durable lessons. Never mutate internal app databases. Report native memory controls separately from files.
6. Verify parseability, exact native deployment, idempotence, rollback and conflict handling, then fresh native CLI behavior where supported. Record source, installation, discovery, behavior and end-to-end status separately.

## Implementation order
- Transaction utility: RED tests for preview, drift, scope, backup/restore, failure recovery and unknown file preservation; then implement.
- Deployment builder: RED tests for retired entrypoints, ten-method selection, model floors and project initialization that preserves existing facts.
- Templates/config/docs and native inventory.
- Inspect the exact runtime plan, apply reversible changes, archive selected workflow memory.
- Fresh local acceptance and native probes; one concise user entrypoint with concrete remaining UI actions, if any.

## Constraints
One source writer. No commit/push/deploy, new credentials, API billing or automatic plugin installation. No client data in this repository. Tests use synthetic files. Source backups go to ignored .local-backups; runtime backups stay under the user's local workflow state. Upstream skill files remain byte-for-byte unchanged.

## Test evidence
Initial transaction suite failed because the implementation did not exist (RED). Windows sandbox temporary-directory ACL behavior was handled by using explicitly scoped test fixtures. Subsequent results are recorded in RESET-STATUS.md.
