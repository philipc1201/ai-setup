---
name: skill-pack-manager
description: Enable, disable, install, update, or remove a declared skill pack after source audit and user approval. Maintains the install lock, avoids duplicate names, and respects global versus project scope.
disable-model-invocation: true
---

# Skill pack manager

Read `manifests/SKILL-PACKS.yml`, the source allowlist, and `docs/ai/INSTALL-LOCK.yml`.

Before changing anything: identify target harness/scope; show skills to add/remove; audit unpinned sources; detect duplicate names across visible roots; show rollback; obtain approval.

Install complete folders only, pin exact SHA, and record local patches/tests. Never bulk-install a whole repo when selected folders suffice. Never install the same project skill under both `.claude/skills` and `.agents/skills`. Verify in a fresh session.
