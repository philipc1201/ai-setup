---
name: codex-skill-supply-chain-review
description: Codex-specific read-only inspection of third-party agent skills before installation. Reviews provenance, commit, license, scripts, permissions, network, prompt injection, path access, dependencies, and duplicate names.
disable-model-invocation: true
---

# Codex skill supply-chain review

Inspect complete selected source without executing scripts. Return PASS, CONDITIONAL PASS, or REJECT with source/commit, folders, license, script/network behavior, secret/path/write risk, prompt-injection risk, dependencies, duplicates, patches, smoke tests, and rollback. Do not install during review.
