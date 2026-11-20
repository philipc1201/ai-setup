---
name: project-bootstrap
description: Create a minimal project AI profile before implementation by interviewing the user one question at a time, choosing a primary harness/write owner, selecting only relevant skill packs, and generating project instruction files after approval. For website projects, also selects the staged website-production flow and first vertical slice.
disable-model-invocation: true
argument-hint: "[project or repository]"
---

# Project bootstrap

Do not write application code.

## Preflight

Read repository files, Git status, existing instructions, package manifests, source materials, and current assets before asking questions.

## Interview

Ask exactly one question per turn. Prefer bounded choices with a recommendation.

Determine:

1. outcome and stop conditions;
2. audience and primary action;
3. confidentiality/source boundaries;
4. primary harness;
5. normal write owner;
6. project type and stack;
7. required packs;
8. design exploration need;
9. verification/release standard.

Do not ask for facts already present.

## Website-specific routing

When project type is any of:

```text
company website
marketing site
agency site
portfolio
campaign page
landing page
```

recommend the `website-production` pack.

Also determine:

- what must be understood in the first few seconds;
- whether proof is central to conversion;
- whether the first slice is Hero-only or proof-bearing;
- whether prominent image/video/media is required;
- whether multiple visual directions are worth the cost.

Default for corporate/service/agency websites:

```text
Header + Hero + one proof-bearing module + CTA path + mobile
```

Do not default to a complete homepage or full site in the first build.

## Proposal

Present:

- project profile;
- chosen skill root;
- active packs;
- excluded packs;
- agent roles;
- model route;
- first milestone;
- for websites, the first vertical slice and approval/freeze rule.

Wait for approval.

## Generate

After approval, create from templates:

```text
AGENTS.md
CLAUDE.md
PROJECT.md
SKILL-PROFILE.yml
.cursor/rules/project.mdc
docs/DECISIONS.md
docs/CURRENT-HANDOFF.md
```

For website projects, also create:

```text
docs/REFERENCE-BOARD.md
docs/VISUAL-BRIEF.md
docs/PAGE-CONTRACTS.md
docs/SECTION-STATUS.yml
docs/ASSET-MAP.csv
docs/WEBSITE-QA.md
```

Install only approved project packs into the primary harness root.

Stop before implementation.
