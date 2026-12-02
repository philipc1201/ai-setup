---
name: website-production-flow
description: Manual production workflow for company websites, marketing sites, portfolios, campaign pages, and landing pages. Use after project discovery to turn approved evidence, content, references, and assets into a staged website build: role-based reference board, visual brief, bounded first slice, section-by-section expansion, media/motion pass, evidence-led review, and release QA.
disable-model-invocation: true
argument-hint: "[site, route, or milestone]"
---

# Website production flow

This is a production workflow, not a style preset.

It applies the useful principle behind reference-led, Hero-first AI website builds without assuming a cinematic aesthetic or a particular model.

## Working files

Create or read:

```text
PROJECT.md
DESIGN.md                       # once a direction is approved
docs/REFERENCE-BOARD.md
docs/VISUAL-BRIEF.md
docs/PAGE-CONTRACTS.md
docs/SECTION-STATUS.yml
docs/ASSET-MAP.csv
docs/WEBSITE-QA.md
```

When factual claims or client assets exist, also read the project's evidence/rights register.

## Phase 0. Readiness

Do not write application code until the project has approved:

- audience;
- primary action;
- page/site purpose;
- content hierarchy;
- real or clearly labelled placeholder content;
- asset availability and publication rights;
- primary harness and write owner.

Look up missing project facts first. Ask Philip about decisions that change the site. If he asks to challenge the plan through questions, use his installed `grilling` as directed in the working agreement.

## Phase 1. Build a role-based reference board

Do not give one reference image authority over the whole website.

Use separate reference roles:

1. **Structure / hierarchy**
   - heading position;
   - content order;
   - page rhythm;
   - navigation and CTA hierarchy.

2. **Graphic / material language**
   - image crops;
   - geometric forms;
   - illustration or photographic treatment;
   - surface and texture.

3. **Atmosphere**
   - color strategy;
   - lighting;
   - contrast;
   - typographic mood.

4. **Motion / interaction** (optional)
   - pacing;
   - reveal logic;
   - hover and scroll behavior;
   - transition character.

For every source record:

- what may be learned;
- what must not be copied;
- source/rights status;
- which axis it controls;
- conflicts with other references.

A reference is evidence for one role, not permission to clone a brand, composition, image, copy, or interaction wholesale.

Hallmark `study` may help extract design DNA, but its diagnosis must be assigned to these roles before implementation.

## Phase 2. Write the executable visual brief

Translate adjectives into testable decisions.

The brief must specify:

- what a visitor should understand within the first few seconds;
- primary and secondary CTA;
- approved message hierarchy;
- physical scene or use context;
- selected style lane;
- reference roles;
- color strategy rather than just color names;
- typographic roles;
- image/media rules;
- prohibited defaults;
- breakpoints or viewport checks;
- accessibility floor;
- media fallback;
- motion ceiling;
- content and claim boundaries;
- acceptance criteria.

“Premium”, “cinematic”, “modern”, and “clean” are not acceptance criteria.

For a Hong Kong Traditional Chinese site, take the page set, nav labels, home-section order and CTA wording for the client's industry from `zh-hk-website-copy` as the starting point, then adjust to the client's evidence.

## Phase 3. Explore bounded directions

When multiple directions are needed, invoke `style-lanes`.

Keep constant:

- copy;
- CTA;
- imagery;
- proof;
- prototype scope;
- accessibility and performance floor.

Vary only the approved design axes.

First-pass directions are static. Motion and heavy media come later.

## Phase 4. Build the first proof-bearing vertical slice

Do not generate the full website in the first implementation pass.

For a company, agency, service, or portfolio site, the default first slice is:

```text
Header
Hero
One proof-bearing module
Primary CTA path
Mobile adaptation
```

The proof module may be:

- a featured case opening;
- a client/result proof block;
- a product demonstration;
- a real portfolio excerpt.

A visually strong Hero without proof is not enough for a corporate website.

For a narrowly scoped campaign or concept landing page, Hero-only may be acceptable when the project brief explicitly says so.

### Layer separation

Keep separate:

- semantic HTML text and controls;
- background media;
- foreground subject/product media;
- decorative effects;
- fallback/poster assets.

Do not burn headings, buttons, logos, or navigation into images or video.

## Phase 5. Review, approve, and freeze

Review the first slice in this order:

1. message and content hierarchy;
2. CTA clarity;
3. structural composition;
4. typography and contrast;
5. imagery/crop;
6. mobile re-composition;
7. only then micro-polish.

After approval, mark the slice `frozen` in `docs/SECTION-STATUS.yml`.

Frozen means:

- do not casually rewrite or redesign it while adding later sections;
- change it only for an explicit request, a verified global-system issue, or an approved dependency;
- state the reason and affected files before unfreezing.

This prevents later prompts from repeatedly “improving” an already approved Hero.

## Phase 6. Expand one contract at a time

Every page or section needs a contract in `docs/PAGE-CONTRACTS.md`:

- job;
- audience question answered;
- source content;
- proof;
- CTA relationship;
- information structure;
- media;
- interaction;
- mobile behavior;
- acceptance criteria;
- dependencies;
- frozen surfaces that must not change.

Build one coherent contract at a time.

Do not make every section:

- a three-column card grid;
- the same image/text zig-zag;
- the same entrance animation;
- an invented proof block.

After each contract:

1. preview;
2. inspect at target widths;
3. run focused verification;
4. record the results and any open findings;
5. mark the section frozen when its design has been approved.

Continue within the approved scope. Commit only when Philip has authorized a commit covering these changes.

## Phase 7. Add media and motion as a separate pass

Invoke `web-media-contract` when the design uses prominent images, video, animated backgrounds, or cinematic assets.

Static hierarchy must work before motion.

Use no more than the approved motion primitives. Prefer a few distinct, purposeful behaviors over one identical reveal on every section.

Do not use Canvas frame buffering, scroll hijacking, smooth-scroll libraries, blend modes, or large background video as defaults.

## Phase 8. Evidence-led critique

Do not ask the agent to “make it more premium” or “more cinematic”.

Run a read-only review first across:

1. truth/content;
2. UX and CTA;
3. responsive behavior;
4. accessibility;
5. performance;
6. brand distinctiveness and AI-pattern risk;
7. implementation quality.

Each finding must include:

- evidence;
- location;
- severity;
- smallest correction.

Apply corrections within the approved scope. Ask Philip before changing an approved direction.

Hallmark can help review structural repetition and Impeccable can help review UI quality. Ask for an independent implementation or release review when a second opinion would affect the decision.

## Phase 9. Release

At minimum verify the project’s agreed viewport matrix, keyboard/focus, reduced motion, media fallbacks, forms, links, metadata, production build, and private-source/unsupported-claim leakage.

A good first impression is not release evidence.
