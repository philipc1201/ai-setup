# Real workflow acceptance plan — 2026-09-20

Status: AUTHORIZED; synthetic multi-writer and cross-platform trial completed 2026-09-20; see WORKFLOW-COLLAB-ACCEPTANCE.md. GED delivery not run. GED remains the selected real website pilot. This document does not start development, authorize publishing, or authorize transferring the PDF/client materials to another provider.

## 1. Establish one bounded baseline
Choose a small usable GED website slice after its project direction is settled: bilingual event/service listing plus an enquiry flow using synthetic data initially. Lead owns the page shell, interfaces and integration. Freeze actual source state, including uncommitted tracked changes and relevant new files; HEAD alone is insufficient. Exclude credentials, private media and raw customer documents.

## 2. Same-platform two-writer trial
Give writer A enquiry-form paths and writer B listing/filter paths, with non-overlapping ownership. Each receives the same exact baseline in an isolated checkout, the agreed interface contract, selected receiver-readable skills, checks and stopping conditions. Ordinary writers start at approved medium; consequential decisions return to the lead. Do not have both writers edit one checkout. No commits are required; use existing baselines and reviewed patches unless separately authorized.

Lead performs useful integration/test work while they run. Workers return file changes plus actual checks. Integrate one patch at a time and inspect the final combined state. A deliberate overlap/conflict recovery drill belongs in disposable scratch only; it must stop and report ownership conflict rather than overwrite another writer or unrelated user edits. A worktree is not a security sandbox.

## 3. Test the delivered behavior
Run focused unit/integration checks plus the actual rendered website. Verify English default, Traditional Chinese switching, real navigation, filters, invalid/empty/valid enquiry states, keyboard operation and representative 390px/1440px layouts. Use a local stub rather than sending a real enquiry. Preserve all protected fields/files. Do not claim visual acceptance from source reading alone.

## 4. Cross-platform independent review
Create a concrete review package of the frozen diff/source subset, requirements, tests and unresolved issues. Any client material sent to Claude must have scope-specific sharing authorization; the earlier REVIEW-PAYLOAD permission does not cover a new GED package. If authorization is needed, complete and inspect that exact package first.

Use selected Claude Fable or Opus, normally high, for bounded read-only review; native reviewer inherits that parent. Record selected/observed model, source hashes before/after and permission denials. Reviewer returns substantiated file/line findings and coverage limits without editing source. Lead validates findings, fixes supported issues, and reruns affected checks. The reviewer need not find a bug in clean code. A separate synthetic seeded-defect + clean-control exercise can measure missed issues/false positives without corrupting the real site.

## 5. Resume and measure usefulness
Resume from a concise CURRENT checkpoint in a fresh session: correct target, decisions and unfinished work must survive without re-asking settled questions. Compare with a single-platform/single-agent baseline on equivalent work where practical. Record completion quality, rework, elapsed time, context/usage when actually observable and Philip's interventions; do not infer subscription cost from API prices.

Pass requires functional results, no lost edits/out-of-scope changes, reproducible evidence and accurate limitations. Operational success and proven productivity benefit are separate. Start with two writers and at most one optional external review; do not grow a swarm to make the test look impressive. If repeated attempts do not improve results, diagnose rather than add platforms.

Current evidence: the synthetic two-writer integration, browser checks, native conflict refusal and Claude Opus pw-reviewer handoff are complete. Real GED delivery, long-term resume and comparative productivity remain unrun.
