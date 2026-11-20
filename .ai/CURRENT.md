# Current checkpoint — 2026-10-02

Sole active source: C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2. Current desktop cwd may still be historical ai-setup; never redeploy its manifests. Native platforms first; no daily kit, promotion or standing provider relay.

## Claude worker routing: Fable leads, Opus implements (2026-11-20)

Philip decided his preferred Claude arrangement: Fable is the lead (planner, orchestrator, integrator, reviewer, gatekeeper), Opus 5.5 is the main implementation worker, Sonnet 5.5 takes simple, clearly specified work, and the lead chooses the worker per task. New Claude-only role worker-opus (pw-worker-opus, claude-opus-5-5/high, same tools as pw-worker, effort floor high) is in config/native-policy.json with the roles.json mirror; native/deploy.py binds each Claude worker model to its own role so the ordinary worker cannot silently become Opus and the Opus worker cannot fall back to Sonnet. Routing rule in templates/GLOBAL-AGENTS.md and templates/CLAUDE-ADDENDUM.md: lead does very small or tightly coupled edits; pw-worker for mechanical work and noisy reading; pw-worker-opus for behavior-changing, multi-file or ambiguous implementation; one escalation from pw-worker to pw-worker-opus; route by choosing the agent, not by switching the main model mid-session (prompt cache). Lighter mode: Opus leads with Fable as advisor, chosen at session start. Basis: Claude Code subagent, model-config and advisor docs, plus Anthropic's "Maximizing the value of Claude Code" webinar (captions read).

Installed by hand on 2026-11-20, not through workflow.py apply: ~/.ai-dev-workflow/global/AGENTS.md, ~/.codex/AGENTS.md, ~/.claude/CLAUDE.md and ~/.claude/agents/pw-worker-opus.md. The first three equal the rendered templates byte for byte. The runtime managed manifest (native-v4-managed.json) was not updated, so doctor will report these as drift until an inspected apply or baseline reconcile. All three installed Claude role files carry maxTurns 60 while the generator writes 30; that difference predates this change for pw-worker and pw-reviewer and was kept, not resolved. ~/.gemini/GEMINI.md is still the 2026-10-02 text.

Checks: native tests 47 total, 46 PASS, 1 host symlink SKIP (one new binding test, one updated role count). Native execution read from subagent transcripts, not self-report: pw-worker-opus ran claude-opus-5-5 at effort high in a fresh headless Claude Code 2.1.319 session whose lead was Sonnet; pw-worker ran claude-sonnet-5-5 at effort medium. Both had the Fable advisor tool attached, so workers can consume Fable quota; frequency unmeasured. Not tested: a real Fable-led task routing between the two workers. The `fable` advisor alias resolved to claude-fable-5-1 in the headless run and claude-fable-5-2 in the desktop session; cause not investigated, and the agreement text still says Fable 5.1. Branch claude-opus-worker-routing, not committed. Backups: .local-backups/2026-11-20-claude-opus-worker/.

## Copy punctuation preference: 2026-10-02

Philip requested no dash punctuation in drafted or revised copy. The shared GLOBAL-AGENTS source and Codex/shared/Antigravity projections now specify Chinese and English copy without em/en dashes, paired Chinese dashes or double-hyphen substitutes. Use normal punctuation or separate sentences; preserve lexical/technical hyphens and verbatim quotations. Claude continues importing the shared agreement through its existing CLAUDE.md. Upstream skills, roles, model/MCP settings and retired Cursor files are unchanged. File synchronization and package consistency are checked; fresh-session loading and model compliance are not separately tested.

## Current platform scope — Cursor retired 2026-10-01

Philip explicitly approved retiring Cursor now from the managed workflow. Primary platforms are Codex and Claude; Antigravity remains optional. Preserve Cursor application, subscription, MCP, projects and history; no subscription cancellation or credential change. Four exact owned Cursor files are archived with recoverable byte backups; native synchronization no longer generates Cursor rules, agents or paste text. Source entry points are retired notices with exact historical text under docs/archive/cursor-2026-10-01/.

Codex/Claude models, efforts and role files remain unchanged. Personal grilling and catalog/shared skills remain. Six retirement regressions plus the existing suite: 46 total,45 PASS,1 host symlink SKIP. Actual retirement applied: 36 targets,31 exact backups,101 protected files and five unchanged Codex/Claude roles verified; 103 source-package members PASS. Doctor checks23 and retains only the same three pre-existing drift entries. Receipt/evidence: docs/CURSOR-RETIREMENT-2026-10-01.md and ignored .ai/local/cursor-retirement-20261001/. Existing Codex config, Claude settings and catalog-index drift stays preserved, not silently rebased. Philip confirmed on 2026-10-01 that Cursor User Rules were cleared (USER_REPORTED_COMPLETE; no independent native UI inspection). Cursor retirement setup is closed. No further memory-cleanup or Cursor native acceptance loop is required. Details: docs/CURSOR-RETIREMENT-2026-10-01.md.

## Historical base acceptance and remaining limits (2026-09-20)

Core setup and the earlier agreed bounded native/collaboration acceptance are complete. Philip answered the earlier follow-up items. For the 2026-09-22 design preference below, the Cursor UI User Rules paste is separate from the updated files; fresh-session loading and design quality are not claimed by the file update. This is not a claim of complete memory deletion, all-platform hidden-behavior tracking, every specialty's effectiveness, or universal skill quality.

- Core acceptance before subsequent catalog additions: 78 source files PASS. Runtime: 26 managed files PASS, repeat preview 0 operations. Existing native tests: 32 total, 31 PASS, 1 host symlink SKIP. Those counts describe the 2026-09-20 revision; the 2026-09-23 model-routing change below has its own tests and independent review.
- Philip confirmed adding a data viz plugin. Current Codex config is policy-conformant and kept byte-for-byte; only its managed SHA baseline was reconciled with exact backup. Current selected Astra/high preserved, not imposed as a permanent main route. Full previous config bytes were unavailable; do not claim the plugin explains all historical differences.
- Cursor grilling: Philip reports Read of C:/Users/phili/.claude/skills/grilling/SKILL.md, five first-round questions with recommendations, purpose/use/limits notice, no denial or writes/web/delegation.
- Antigravity grilling: Philip reports view_file of C:/Users/phili/.gemini/config/skills/grilling/SKILL.md (29 lines / 2,015 bytes), four first-round questions and the same notice/limits behavior, no denial or other files/writes/web/delegation.
- Both explicit first-round invocations are USER_REPORTED_PASS. Codex independently verified both installed bodies equal audited catalog SHA d806733216b16e51adad834e724bfec5540a436d06395bfc75b843cda9f7404b. No raw native tool trace or provider/effort attestation captured here. Cursor/Antigravity native implicit-use enforcement parity remains unproven; use shared explicit-only agreement without modifying upstream.
- Cursor memories: Philip checked Command Palette; Export memories does not exist. Earlier context exposed no applicable inventory/tools. Historical cleanup remains UNVERIFIED_NO_NATIVE_INVENTORY_OR_EXPORT_AVAILABLE, not empty/cleared. This route is closed with a limit: do not repeat questions, require another setup action, wipe chat databases, downgrade or infer personal memory from built-ins.
- Recommendation quality is separate: both first-round outputs prematurely favor no login before privacy/deployment answers; Antigravity assumes CSV size. Those are not approved project decisions. No full-workshop quality or cross-skill ranking established.

Current truth: docs/RESET-STATUS.md. Native replies: docs/PLATFORM-NATIVE-CHECKS.md and ignored .ai/local/native-replies-20260920/. Exact runtime/source backups are under their .local-backups directories.

## Settled workflow

- Main owns important decisions, integration and final report; may arrange useful same-platform delegation without repeated permission. One source writer per checkout; parallel writers get isolated copies/worktrees and non-overlapping paths. Cross-provider client data requires exact-scope authorization.
- Respect Philip's selected starting model AND effort. Claude starts Fable5.1/Opus5.5, uses pw-worker-opus (Opus5.5/high) for important implementation when Fable leads and Sonnet5.5/medium for ordinary work, and may use Astra review or Luna worker externally. Codex starts Astra/GPT-6.1 Sol, ordinarily uses Luna/high (GPT-6.1 Sol/medium for a complex bounded task), and may use Fable5.1 review or Sonnet5.5 worker externally. Original lead owns decisions/integration. No new GPT-5.6 dispatch or Mythos. Cursor retired from managed workflow; Antigravity optional. Existing subscriptions only, no model API keys/paid fallback.
- Codex native pw-worker, pw-worker-sol and pw-reviewer; Claude pw-worker, pw-worker-opus and pw-reviewer; Cursor roles retired. Antigravity uses its native roles; do not invent pw roles. This desktop session may still expose historical cached roles.
- Only grilling is the personal global method, for explicit stress-testing. Nine old procedural methods remain dormant unchanged. Catalog 364: 1 global,353 on-demand/reference (including archived source cards),6 legacy,4 prohibited records (full prohibited list seven). Source-review and activation conditions differ by record; see the catalog. Two experimental short methods remain uninstalled references; six comparative native trials showed no additional benefit, not proof that one global skill is universally optimal.
- Tell Philip selected skill, purpose and reason before use; proceed for ordinary authorized work. Return actual use/contribution/limits, aggregate delegate-reported evidence; source inspection is not application. No central usage log/controller or per-skill approval ritual.
- Project facts, stack, brand/language/layout, SEO, content claims, media and trading/data methodology belong in projects. Consult C:/Users/phili/.ai-dev-workflow/CATALOG-INDEX.md before personal-library recommendations. Preserve upstream and review/pin complete external source before installation.
- Memory: Codex generated recall/generation disabled; 28 obsolete Claude workflow notes archived,24 project/reference notes retained. Cursor limitation above. TypeSafe only had a prior read-only auth check; no stored key or inference. Never recover/store credentials from old chat.

## Evidence and follow-on work

Real ai-setup2 maintenance: two source-snapshot writers requested Terra/medium, lead integration, approved frozen 10-file Claude packet; native pw-reviewer used existing Max/firstParty Fable5.1/high without model override. Actual assistant model claude-fable-5-1; 29 protected files unchanged, no tools/denials. No blockers; optional findings adjudicated. See docs/WORKFLOW-FOLLOWUP-20260920.md and .ai/local/finish-acceptance-20260920/.

Earlier synthetic multiwriter/browser/Git-overlap/Claude Opus review acceptance stays separate in docs/WORKFLOW-COLLAB-ACCEPTANCE.md. Method experiments and invocation tests retain their original evidence scopes in docs/SKILL-METHOD-TRIALS-2026-09-20.md and prior ignored receipts. Do not rerun adequate checks without new changes or unresolved concerns.

GED Website is a separate project at C:/Users/phili/OneDrive/Documents/GitHub/GED Website. GED is an L Concept sub-brand targeting government/public-body corporate PR/events, formal expos/conferences. English default + Traditional Chinese; institutional direction approved. Local first homepage/case/contact slice completed with 7 tests and actual 1440/390 browser actions, one source writer plus read-only content/review assistance. No client material transferred in the helper review; GED was not edited during follow-up. Continue there from its PROJECT.md/.ai/CURRENT.md and docs/PILOT-RESULT.md. Don't re-ask settled facts. Future media/SEO/trading and client-specific collaboration are validated in their actual projects.

No commit, push, publish, credential storage or additional workflow controller authorized by this checkpoint. Preserve unrelated edits; back up nonempty replacements. Old records cannot override the current agreement.


## Signai MCP — 2026-09-20

Philip explicitly authorized the motionsites.dev signai HTTP MCP in Codex and Claude Code. Both user-scope configs are installed with SIGNAI_MCP_TOKEN environment authentication; no literal key in the source or MCP entries. Codex native discovery and Claude native connection passed; prompt and component access passed for bounded samples. Component download currently requires the documented same-service origin correction because the server returns 0.0.0.0:3000. Starter-repo access and broader tier coverage remain untested. The already-open clients need a full restart to inherit the new environment. Existing workflow/skills/model choices are unchanged. See docs/SIGNAI-CONNECTION.md and docs/ai/signai-20260920/.


## 21st MCP — 2026-09-20

Philip authorized the official 21st HTTP MCP in Codex and Claude Code. Both user-scope configs use API_KEY_21ST environment authentication; no literal key in the MCP entries or source. Fresh Codex native discovery returned 34 tools; Claude native connection passed. Direct MCP search and one component-code retrieval passed. The account reported free tier, one of two daily retrievals remaining after the sample, and hosted AI disabled. Existing Signai and other configuration were preserved; only the exact verified Codex managed hash was reconciled. Already-open clients need a full restart to inherit the environment. No CLI/plugin/skill installation or hosted generation. See docs/21ST-CONNECTION.md and docs/ai/21st-20260920/.


## Video catalog additions — 2026-09-20

Philip requested four GitHub sources. Existing 164 records preserved; four new video-production source records bring the catalog to 168. Seedance prompt source is reviewed (prompt only); video-use runtime source is reviewed with activation conditions; Chengfeng and MuAPI are partially reviewed collection references with complete immutable source snapshots. No additional global/project skill, plugin/runtime/dependency installation, credentials, paid calls or media uploads. Both collection cards are local metadata, not rewritten upstream SKILL.md. All upstream files were checked against pinned Git blob identities. Three conditional entries deliberately fail direct activation. See docs/VIDEO-SKILL-CATALOG.md and evidence/video-catalog/2026-09-20/review.json. Source-package inventory is refreshed only for the changed checkpoint/registry/placement guide and these two new records; the pre-existing checkpoint/registry hash drift is recorded, not attributed to this task.


## Local skills / website references / Lottie — 2026-09-20

188 dormant records added; all prior 168 registry/state/runtime rows preserved. 174 downloaded SKILL.md packages deduplicate to 170 complete package identities; original files preserved in namespaced local source caches. Individual purpose/output/limits documented, but complete source/reference/script/license audit and behavior testing remain pending. No old same-name trusted source overwritten. 16 private website repositories recorded as browser-reviewed reference cards with observed root HEAD (no full clone or source audit). Lottie adds a complete 80-blob verified snapshot with partial executable-route review. One local Autoresearch plugin reference is held as incomplete (skills/scripts/root README absent); not a new workflow controller.

Global remains grilling only; no project activation, model/agent/config/account changes, package install, generation, media upload or paid calls. Higgsfield can supply generation through official CLI/MCP using its own plan credits (not website Unlimited); separate API billing is distinct. MuAPI method ideas can transfer but execution wrappers and clipping features are not drop-in compatible. No Higgsfield connection or quality comparison performed. See docs/LOCAL-SKILL-CATALOG.md, docs/WEBSITE-REPO-CATALOG.md, updated docs/VIDEO-SKILL-CATALOG.md and evidence/catalog-import/2026-09-20/review.json.


## Higgsfield adaptation / catalog triage / MotionSites — 2026-09-20

Philip authorized a maximum 100 Higgsfield credits. Existing CLI1.1.20 and account login reused; one Nano Banana 2 still and one Seedance2.5 i2v clip completed. Quotes and model/time-matched spend transactions total36.5 credits; no retries, no client files, no top-up or new credentials. Actual video1280x720,24fps,121frames,5.041667s,no audio; complete decode, five sampled frames and browser replay to end checked. New three-file local skill generative-media-higgsfield is reviewed, validated and catalog-only (no global/project install). Original MuAPI upstream untouched; full clipping/Cantonese/audio/multi-platform execution not claimed. Two independent text-only forward-test scenarios applied the draft; missing-create-ID recovery clarified. See docs/HIGGSFIELD-ADAPTATION.md.

All170 downloaded candidates received an explicit recommendation disposition; this is NOT a complete source/runtime or comparative-effectiveness audit. Twenty-one local skills and one incomplete plugin are archived from normal recommendation, original files retained. 67style packages are65references+2repair holds; paid-acquisition-plan is another repair hold. Ten chosen original SKILL.md fully read by independent reviewer; see evidence/catalog-triage/2026-09-20/review.json.16website repos remain purpose-ranked engineering references with observed prior HEADs, not newly audited products.

MotionSites four MCP tools remain reachable. Service returned counts1094sections/557sites/41apps/160backgrounds/32skill-mcp. Three full prompt samples, one code-file retrieval and shipany-two scaffold access passed. One component is a wrapper around external MP4; no whole-library rights/quality claim. Current task used an authenticated protocol client because its native tool list lacked signai; earlier fresh native-client discovery remains separate. Global/model/account config unchanged; no commits/push/install/deploy.

Protected paths with newer hashes than the preceding import task baseline were preserved, not overwritten or rebased: C:\Users\phili\.claude.json. This task does not edit those files.


## Emil completion and three visual references — 2026-09-22

Philip accepted the reviewed recommendation. Seven dormant records added: mobile-native, ask-sonner, animate-expo, write-swift, mono-color, muji-style-skill, saas-illustration. Catalog now364; Emil coverage13/13, original9 retain their existing pinned package bytes and review evidence. Only stale registry source/review/license status fields reconciled. All new source files checked against pinned Git blobs; original SKILL.md preserved. Three visual sources use local explanation cards with separate upstream text; no global/project activation. mono-color builder remains repair-held;29 restricted examples images are source links only, not cached in catalog. Media, CJK, native invocation and production benefit not tested. See docs/DESIGN-SKILL-CATALOG.md and evidence/design-catalog/2026-09-22/review.json.

Pre-existing managed drift: C:/Users/phili/.codex/config.toml differed before this task. Preserve the current file and its old baseline; catalog update does not resolve or explain that separate change. All protected settings are hash-checked against this task start. No credentials, API calls, generation, model change, installs into personal skill directories, commits or push.


## Website/UI design: no fixed primary skill (2026-11-13)

Philip replaced the 2026-09-22 Impeccable default below. Reason in his words: he does not want one method locked in, he wants each project to mix and match what suits it, because a single default makes every site look cast from one mould. The "Website/UI design preference" section now says there is no default primary design skill; one to three catalog design skills are chosen and combined per project, all candidates are equal, the selection and reasons are stated first, and Philip is asked once for visual references. Changed in templates/GLOBAL-AGENTS.md, the installed ~/.ai-dev-workflow/global/AGENTS.md and ~/.codex/AGENTS.md (only that section's first two paragraphs; the template's other uncommitted edits were left alone). Also PC WEB1/AGENTS.md and the motion-reference-design SKILL.md files. Pre-change copies in .ai/local/agents-backup-2026-11-13. Not committed. Cursor rules untouched (Cursor is retired). The section below is historical.

## Website/UI default — Impeccable — 2026-09-22

Philip chose pbakaus/impeccable as the default primary website/UI design method and asked to update Cursor User Rules plus the shared Claude/AGENTS guidance. Standalone frontend-design stays in the catalog but is not co-loaded by default; high-end-visual-design stays an optional style-specific choice. Relevant Emil skills and external visual/code/template references remain useful from the design stage onward. Do not encode the earlier inference that Philip rejects these skills or that skills can only act as quality gates.

Source GLOBAL-AGENTS and its existing runtime projections carry the preference. Claude's existing global CLAUDE.md import already reaches the shared agreement and is preserved. Cursor's complete paste text and a website project-start prompt are maintained in source; changing files does not prove the Settings UI was updated. Project instruction templates are updated for future use; no client project is edited. Existing project-specific choices remain authoritative.

This is a documentation/selection-preference update, not skill installation, native invocation or comparative design acceptance. Global skill count remains one, catalog remains364, upstream packages, agents/models/accounts/MCP/credentials and existing Codex config drift are preserved. No source behavior code, hooks, provider calls, paid generation, commits or push. Exact backups and the inspected change receipt are local under .local-backups/design-default-20260922/.


## Model routes — 2026-09-23

Philip selected native-platform-led workflows with the optional cross-platform reviewer/worker routes above. Shared worker/reviewer contracts remain; effort_by_platform only records model-specific settings. GPT-6 Luna/high is the normal Codex child/worker, GPT-6 Sol/medium is the explicit more-complex worker, Astra/high is its important reviewer. Claude Sonnet5/medium and inherit/high roles stay native. No new central router or recurring orchestration. See docs/MODEL-ROUTING-2026-09-23.md for exact validation and remaining limits.

Claude Code version read on this host:2.1.280; the user performed the update. Preserve the selected main model/effort. Remove active Terra routing and broad Sol ban; native-policy.json is authoritative and roles.json is a checked mirror. Historical evidence and old-model preservation test fixtures are not rewritten. The narrow Codex config update changes only two child defaults; pre-existing unrelated config differences are preserved and backed up, not explained by this change. No client material, credentials, model API billing, commits or publishing.

Model-routing checks:38 focused tests,37 passed,1 host symlink skip. A reviewer-found commented/quoted TOML compatibility issue was reproduced, fixed and independently rechecked. Requested Luna/high synthetic writer completed; parent reran2 checks and verified protected contents. Native Sol/Opus5.5 and new cross-platform executions remain untested; open fresh sessions for role discovery. Files/config are not execution attestation.

Post-apply:28 intended targets verified,25 exact backups,97 package members PASS; unchanged role projections. Doctor checked27 managed paths and reports only .claude/settings.json drift. Its hash matched the old managed baseline at task start, then changed concurrently; no migration write targeted it. Original task-start bytes not recovered, reason unknown; preserve current content AND old managed hash. .claude.json also changed externally and was not written. Migration is verified in scope; global no-drift PASS is not claimed. See the dated model report and RESET-STATUS.


## Cursor Auto 補充 — 2026-09-23

Philip 明確指定 Cursor 全 Auto，唔需模型 routing。移除 Cursor 全文內其他平台型號／effort／禁用清單；Cursor managed rule 保留共用工作、skills、設計、權限及驗證約定，只將 model／跨平台 routing 改成原生 Auto。worker/reviewer 保留職責及 readonly 分別，均 inherit，無固定型號／effort；正常同平台派工繼續由主 agent 自主安排。跨平台只按 Philip 明確要求。

同步程式現在產生 Cursor 專用投影，唔再將其他平台模型清單複製過去；User Rules 唔再要求讀共用 global/AGENTS.md 重新引入嗰段清單。Codex／Claude 路線及角色、MCP、skills 保留。完整 User Rules 檔已更新，Settings UI 若有舊版仍需替換；冇聲稱已操作 UI 或核實 Auto 後端。

本次 Cursor 投影回歸：38項測試，37 PASS、1 host symlink SKIP；先重現舊同步仍帶入模型清單，再驗修正後不再帶入。未做新 Cursor UI／backend 執行測試，既有 Claude settings 差異保持原狀。


## Model refresh — 2026-10-01

Philip approved GPT-6.1 Sol/medium for the Codex complex worker and lead recommendation, and Sonnet5.5/medium for Claude native/optional external workers. Main picker/effort preserved. Luna/high, reviewers, Cursor Auto and skills/MCP unchanged. Source policy, mirror, account plan, generator allowlist, global projections and current docs synchronized. Superseded worker IDs are not automatic fallback; historic evidence and old-main preservation fixtures remain intact.

Fresh evidence: 40 native tests (39 PASS, 1 host symlink SKIP), independent read-only review with no findings, Codex explicit GPT-6.1 Sol/medium synthetic writer and Claude native pw-worker (assistant stream claude-sonnet-5-5, configured medium) were parent-tested: Sol passed 10 checks as returned; Claude passed the original 9 checks but failed a worker-identified Unicode-date edge case, then passed all 10 after a one-line lead correction. Original Claude output is retained separately. Claude used existing Max/firstParty auth with tools/MCP disabled and no invocation model override. This does not establish backend effort, long-term comparative quality, Codex fresh named-role discovery, or Claude tool-enabled writer behavior.

Initial apply: 23 intended files, 22 exact backups, 98 package members verified. Runtime doctor retains three pre-existing drifts: .codex/config.toml, .claude/settings.json, .ai-dev-workflow/CATALOG-INDEX.md; preserve content and old baseline. .claude.json also changed outside the migration writes. No settings reset, client transfer, credentials, provider API billing, commit or push. See docs/MODEL-ROUTING-2026-10-01.md and ignored .ai/local/model-refresh-20261001/evidence.json. Historical dated sections above describe their original revisions.
