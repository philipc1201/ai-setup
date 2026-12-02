---
name: codex-delegate
description: Delegate a bounded exploration, independent code review, release audit, or explicitly transferred implementation worktree to Codex. Requires user confirmation and preserves one-write-owner rules.
disable-model-invocation: true
---

# Codex delegate

Do not dispatch until confirmed. Choose explore, review, release, or implement. Under Philip's working agreement each platform normally finishes its own work, so use implement only when Philip explicitly asks to hand that implementation to Codex.

Create a bounded packet: goal, mode, repo/base, approved specs, in/out-of-scope files, acceptance criteria, verification, output format, and permissions. Detect current Codex syntax/models; never assume stale flags. Read-only modes require read-only sandbox. Implementation requires a separate worktree, named integration owner, no concurrent shared-file edits, tests, and diff review. Parent validates findings before acting.
