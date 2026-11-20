# Philip AI workflow — 完整參考 v4

盤點日期：2026-09-19；現行模型及平台範圍更新：2026-10-01（Cursor 退出）；下方舊 catalog 表保留當時盤點，完整現況查共用 CATALOG-INDEX.md。唯一設定來源：ai-setup2。**日常只需讀 [短版指引](WORKFLOW-GUIDE.md)；這份用來查 skills、來源、agent 配搭及回復位置。**

新版原生平台直接執行日常工作；維護程式只留 source，runtime kit／helper 受管理副本已封存。此清單是當日快照，不能當成之後所有平台、所有 skills 都已實測的保證。最新驗收見 [RESET-STATUS.md](RESET-STATUS.md)。

## 1. 舊資料與新版的分界

- [Reset 前完整快照](ai/ARCHIVE-PRE-RESET-2026-09-19.md)：保留原有 library、107 項 catalog、21 個 global entries、24 個當時平台 adapters、15 個更舊 agents、240 個 plugin skill 檔案及舊配搭。這些數字描述重建前，不能当現行設定。
- 2026-09-20 起步快照：1 個 global 方法（另 9 個程序方法轉 catalog）、當時三個平台各兩個角色、121 個 catalog records。現行為 Codex 三個角色／Claude 兩個角色、Antigravity 按需，Cursor 已退出；catalog 現況查共用 index。
- 舊 engine、proposal、canary 留作歷史；不能覆蓋目前 working agreement，也不代表 v4 的跨平台工作驗收。
- 舊快照與這份參考都不包含私人 memory 全文、credentials 或第三方完整 source。可回復原檔另在本機備份，不能把 Markdown 當完整 backup。

## 2. 規則與資料放哪裏

| 層 | 唯一用途／位置 |
|---|---|
| Global working agreement | 語言、協作、模型帳戶、權限界線、驗證；來源 templates/GLOBAL-AGENTS.md |
| Codex projection | ~/.codex/AGENTS.md；原生 agents 位於 ~/.codex/agents |
| Claude projection | ~/.claude/CLAUDE.md 明確 import 共享規則；agents 位於 ~/.claude/agents |
| Cursor（已退役） | 不再產生或維護規則／agents；原檔備份與界線見 [退出紀錄](CURSOR-RETIREMENT-2026-10-01.md) |
| Antigravity projection | ~/.gemini/GEMINI.md；repo .agents/rules/project.md 讀共享項目資料 |
| Repo AGENTS.md／CLAUDE.md | 項目的工作約定；CLAUDE.md 可 import AGENTS.md，不複製兩份不同真相 |
| Repo PROJECT.md | Stack、品牌、語言、資料、素材、測試、輸出規格與已決定限制 |
| Repo .ai/CURRENT.md | 一份當前進度、決定、檢查與下一步；memory 不取代這個 checkpoint |
| Catalog | ~/.ai-dev-workflow/CATALOG-INDEX.md 發現能力；catalog/<id>/ 是已有 source cache，並非全部都存在 |
| Repo skills | .agents/skills + 必要的 .claude/skills 相容副本；包括 stack、設計／中文排版、SEO、媒體、數據方法等 |

Global 個人技能部署在 ~/.agents/skills 與 ~/.claude/skills，內容逐檔相同。移除 Cursor 不會刪除 Codex／Claude 共用嘅 skills 或 catalog。Antigravity 不預設複製全部方法到兩個不同 Google surface；按 repo 需要選用。

## 3. 一個 global 方法；九個 catalog 按需方法

| 方法 | 何時使用 |
|---|---|
| [grilling](<C:/Users/phili/.agents/skills/grilling/SKILL.md>) | Philip 明確要求 stress-test／grill 時用；普通澄清由主 agent 判斷。Codex／Claude 已設手動叫用，平台驗收界線見最新狀態 |
| [brainstorming](<C:/Users/phili/.ai-dev-workflow/catalog/brainstorming/SKILL.md>) | 新功能／新方向需要先選方案；已批准範圍可直接落實 |
| [writing-plans](<C:/Users/phili/.ai-dev-workflow/catalog/writing-plans/SKILL.md>) | 多步工作需要可跟進的實作計劃 |
| [systematic-debugging](<C:/Users/phili/.ai-dev-workflow/catalog/systematic-debugging/SKILL.md>) | 有重現得到的 bug、failure 或意外行為 |
| [test-driven-development](<C:/Users/phili/.ai-dev-workflow/catalog/test-driven-development/SKILL.md>) | 行為改動適合用 regression test 表達；不套用到每份文案 |
| [verification-before-completion](<C:/Users/phili/.ai-dev-workflow/catalog/verification-before-completion/SKILL.md>) | 報完成前核對實際執行及證據 |
| [requesting-code-review](<C:/Users/phili/.ai-dev-workflow/catalog/requesting-code-review/SKILL.md>) | 重要變更有值得獨立覆核的風險 |
| [receiving-code-review](<C:/Users/phili/.ai-dev-workflow/catalog/receiving-code-review/SKILL.md>) | 收到意見先核實再改，不盲從 |
| [dispatching-parallel-agents](<C:/Users/phili/.ai-dev-workflow/catalog/dispatching-parallel-agents/SKILL.md>) | 主 agent 按已同意範圍判斷；有可獨立並行、能節省時間或增加有用覆核的具體工作 |
| [using-git-worktrees](<C:/Users/phili/.ai-dev-workflow/catalog/using-git-worktrees/SKILL.md>) | 並行 writer 或風險隔離需要不同 checkout |

上表只有 grilling 保留 global；其餘九項係 dormant catalog 參考，用途說明唔代表原版可無條件直接還原。舊 namespace／executor 依賴、強制批准／commit 等衝突須按具體任務處理。規劃、debug、測試、review 及派工由共用約定繼續處理；upstream SKILL.md 沒有改寫。三組短版候選比較均與 baseline 通過，暫未見額外增益，亦未證明一個 global 最優；見 [方法短報告](SKILL-METHOD-TRIALS-2026-09-20.md)。

## 4. Agents 與 skills 配搭

| 接收者 | 模型／effort | 權責 | 接收的 skills |
|---|---|---|---|
| 主 session | 尊重 Philip 起手 model／effort；Codex Astra／GPT-6.1 Sol；Claude Fable5.1／Opus5.5 | 做決策、重要實作、整合及最後報告 | 按問題選方法與 repo context，不預載 catalog |
| pw-worker | Codex gpt-6-luna/high；Claude claude-sonnet-5-5/medium | 普通有界線任務，在獨立 checkout／指定 paths 寫入 | 明列 stack／測試／領域技能的接收端路徑及用途 |
| pw-worker-sol | Codex gpt-6.1-sol/medium（只設於 Codex） | 較複雜有界線實作；主線保留架構決策 | 接收端可讀嘅相關技能及測試要求 |
| pw-reviewer | Codex gpt-6-astra/high；Claude inherit/high（跟當前主模型） | 只讀獨立 review，交文件／行號及證據 | review 方法加任務所需專門規則；不靠另一 session 已讀過的 skill |

Codex reviewer sandbox=read-only，worker=workspace-write；Claude reviewer tools=Read/Glob/Grep、permissionMode=plan，worker 有 Edit/Write/Bash、permissionMode=default。這些是已驗證可解析的設定，不是越界能力測試。

每次派工包含：目標、revision／目前 diff、owner、可改及保護 paths、選用 skills 的可讀路徑和用途、檢查、回傳格式、停止條件。禁止 worker 再自行派工。兩個 writer 使用不同 checkout；worktree 不是 OS sandbox。

researcher、designer、marketing、SEO、video 等先是任務職責；有穩定重複需求才建立 repo agent，不設常駐八階段隊列。

角色檔：
- codex：[pw-worker](<C:/Users/phili/.codex/agents/pw-worker.toml>)、[pw-worker-sol](<C:/Users/phili/.codex/agents/pw-worker-sol.toml>)、[pw-reviewer](<C:/Users/phili/.codex/agents/pw-reviewer.toml>)
- claude：[pw-worker](<C:/Users/phili/.claude/agents/pw-worker.md>)、[pw-reviewer](<C:/Users/phili/.claude/agents/pw-reviewer.md>)

可選跨平台：Claude 主線 → Astra review／Luna worker；Codex 主線 → Fable5.1 review／Sonnet5.5 worker。原主線保持決策及整合，資料範圍另按已授權交接處理。

## 5. Catalog：2026-09-20 歷史盤點（121 項）

身份／審查狀態沿用既有 local evidence；不是本輪全量重新審核。VERIFIED 只談來源身份，REVIEWED／PACKAGE_REVIEWED 只談已有 source 審查紀錄；都不等於新模型的行為或端到端驗收。

121 項分為：1 global、110 catalog／repo 按需、6 legacy controllers、4 registry 中的禁止項。新增 14 項來源與限制見 [2026-09-20 擴充清單](ai/CATALOG-EXPANSION-2026-09-20.md)。完整禁止清單另有 3 項未收錄在 registry。NOT_FETCHED／NOT_APPLICABLE 的項目可能由原生工具提供，不能只為湊 catalog 數量再裝一份。

| ID | 位置 | 用途 | 身份 / source review | 來源 | 本機 source |
|---|---|---|---|---|---|
| ad-creative | Catalog → repo | paid-creative-strategy-and-production | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/ad-creative/SKILL.md>) |
| apple-design | Catalog → repo | physical-interaction-and-fluid-motion-lens | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/apple-design/SKILL.md>) |
| vercel-composition-patterns | Catalog → repo | React-composition-reference | NOT_FETCHED / NOT_REVIEWED | S21 | 未有此 catalog 檔案 |
| content-strategy | Catalog → repo | content-portfolio-strategy | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/content-strategy/SKILL.md>) |
| copy-editing | Catalog → repo | existing-copy-editor | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/copy-editing/SKILL.md>) |
| copywriting | Catalog → repo | new-marketing-copy-writer | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/copywriting/SKILL.md>) |
| cro | Catalog → repo | conversion-diagnosis-and-experiment-method | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/cro/SKILL.md>) |
| emil-design-eng | Catalog → repo | broad-design-engineering-craft-lens | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/emil-design-eng/SKILL.md>) |
| frontend-design | Catalog → repo | general-frontend-design-engine | VERIFIED / REVIEWED | S09 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/frontend-design/SKILL.md>) |
| gpt-taste | 禁止啟用 | opinionated-marketing-page-build-engine | VERIFIED / REVIEWED | S05 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/gpt-taste/SKILL.md>) |
| hallmark | Catalog → repo | verb-routed-design-suite | VERIFIED / REVIEWED | S06 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/hallmark/SKILL.md>) |
| high-end-visual-design | Catalog → repo | high-end-style-specific-design-engine | VERIFIED / REVIEWED | S05 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/high-end-visual-design/SKILL.md>) |
| image | Catalog → repo | marketing-image-production-director | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/image/SKILL.md>) |
| impeccable | Catalog → repo | command-routed-design-quality-suite | VERIFIED / REVIEWED | S19 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/impeccable/SKILL.md>) |
| industrial-brutalist-ui | Catalog → repo | brutalist-style-specific-design-engine | VERIFIED / REVIEWED | S05 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/industrial-brutalist-ui/SKILL.md>) |
| minimalist-ui | Catalog → repo | minimal-style-specific-design-engine | VERIFIED / REVIEWED | S05 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/minimalist-ui/SKILL.md>) |
| product-marketing | Catalog → repo | derived-marketing-context-builder | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/product-marketing/SKILL.md>) |
| vercel-react-best-practices | Catalog → repo | React-Next-performance-reference | NOT_FETCHED / NOT_REVIEWED | S21 | 未有此 catalog 檔案 |
| research | Catalog → repo | focused-primary-source-research | VERIFIED / REVIEWED | S15 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/research/SKILL.md>) |
| site-architecture | Catalog → repo | marketing-information-architecture | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/site-architecture/SKILL.md>) |
| social | Catalog → repo | organic-social-content-strategy | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/social/SKILL.md>) |
| webapp-testing | Catalog → repo | Playwright-local-webapp-execution-primitive | VERIFIED / REVIEWED | S09 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/webapp-testing/SKILL.md>) |
| accessibility | Catalog → repo | WCAG-2.2-audit-and-remediation | VERIFIED / REVIEWED | S07 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/accessibility/SKILL.md>) |
| best-practices | Catalog → repo | browser-security-and-quality-hygiene | VERIFIED / REVIEWED | S07 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/best-practices/SKILL.md>) |
| core-web-vitals | Catalog → repo | LCP-INP-CLS-specialist | VERIFIED / REVIEWED | S07 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/core-web-vitals/SKILL.md>) |
| performance | Catalog → repo | field-and-lab-performance-diagnostician | VERIFIED / REVIEWED | S07 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/performance/SKILL.md>) |
| seo | Catalog → repo | technical-rendered-SEO-release-check | VERIFIED / REVIEWED | S07 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/seo/SKILL.md>) |
| web-quality-audit | Catalog → repo | evidence-led-web-quality-router | VERIFIED / REVIEWED | S07 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/web-quality-audit/SKILL.md>) |
| ab-testing | Catalog → repo | experiment-design-method | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/ab-testing/SKILL.md>) |
| ads | Catalog → repo | paid-media-campaign-method | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/ads/SKILL.md>) |
| ai-seo | Catalog → repo | AI-search-visibility-strategy | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/ai-seo/SKILL.md>) |
| analytics | Catalog → repo | marketing-measurement-method | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/analytics/SKILL.md>) |
| animate | Catalog → repo | single-motion-implementation-leaf | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/animate/SKILL.md>) |
| animation-vocabulary | Catalog → repo | motion-language-reference | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/animation-vocabulary/SKILL.md>) |
| brandkit | Catalog → repo | brand-world-concept-board-generator | VERIFIED / REVIEWED | S05 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/brandkit/SKILL.md>) |
| codebase-design | Catalog → repo | deep-module-and-interface-design | VERIFIED / REVIEWED | S15 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/codebase-design/SKILL.md>) |
| customer-research | Catalog → repo | customer-insight-method | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/customer-research/SKILL.md>) |
| deep-research | Catalog → repo | formal-long-form-research-pipeline | VERIFIED / REVIEWED | S11 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/deep-research/SKILL.md>) |
| domain-modeling | Catalog → repo | domain-language-and-ADR-discipline | VERIFIED / REVIEWED | S15 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/domain-modeling/SKILL.md>) |
| find-animation-opportunities | Catalog → repo | motion-opportunity-discovery | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/find-animation-opportunities/SKILL.md>) |
| grill-with-docs | Catalog → repo | documented-grilling-entrypoint | VERIFIED / REVIEWED | S15 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/grill-with-docs/SKILL.md>) |
| improve-animations | Catalog → repo | whole-codebase-motion-audit-leaf | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/improve-animations/SKILL.md>) |
| pick-ui-library | Catalog → repo | UI-library-selector | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/pick-ui-library/SKILL.md>) |
| prototype | Catalog → repo | multi-variant-interactive-prototyper | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/prototype/SKILL.md>) |
| review-animations | Catalog → repo | motion-diff-review-leaf | VERIFIED / REVIEWED | S12 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/review-animations/SKILL.md>) |
| seo-audit | Catalog → repo | strategic-content-SEO-diagnosis | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/seo-audit/SKILL.md>) |
| video | Catalog → repo | marketing-video-production-director | VERIFIED / REVIEWED | S10 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/video/SKILL.md>) |
| social-visual-production | Catalog → repo | brand-controlled-social-layout-render-export-QA | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/social-visual-production/SKILL.md>) |
| zh-hk-copy-craft | Catalog → repo | Hong-Kong-Traditional-Chinese-and-Cantonese-copy-craft | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/zh-hk-copy-craft/SKILL.md>) |
| brainstorming | Catalog method | design-before-build | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/brainstorming/SKILL.md>) |
| dispatching-parallel-agents | Catalog method | parallel-dispatch-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/dispatching-parallel-agents/SKILL.md>) |
| executing-plans | Catalog → repo | sequential-plan-executor | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/executing-plans/SKILL.md>) |
| finishing-a-development-branch | Catalog → repo | branch-finish-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/finishing-a-development-branch/SKILL.md>) |
| grill-me | Catalog → repo | manual-grilling-entrypoint | VERIFIED / REVIEWED | S15 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/grill-me/SKILL.md>) |
| grilling | Global method | decision-tree-interview-engine | VERIFIED / REVIEWED | S15 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/grilling/SKILL.md>) |
| receiving-code-review | Catalog method | review-response-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/receiving-code-review/SKILL.md>) |
| requesting-code-review | Catalog method | review-request-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/requesting-code-review/SKILL.md>) |
| subagent-driven-development | Catalog → repo | delegated-plan-executor | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/subagent-driven-development/SKILL.md>) |
| systematic-debugging | Catalog method | root-cause-debugging-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/systematic-debugging/SKILL.md>) |
| test-driven-development | Catalog method | red-green-refactor-discipline | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/test-driven-development/SKILL.md>) |
| using-git-worktrees | Catalog method | worktree-isolation-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/using-git-worktrees/SKILL.md>) |
| verification-before-completion | Catalog method | task-completion-evidence-gate | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/verification-before-completion/SKILL.md>) |
| writing-plans | Catalog method | implementation-plan-author | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/writing-plans/SKILL.md>) |
| writing-skills | Catalog → repo | skill-authoring-method | VERIFIED / REVIEWED | S17 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/writing-skills/SKILL.md>) |
| capability-router | Legacy，重寫先用 | single-capability-bundle-router | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/capability-router/SKILL.md>) |
| cross-platform-handoff | Legacy，重寫先用 | sha-bound-platform-handoff | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/cross-platform-handoff/SKILL.md>) |
| evidence-ledger | Legacy，重寫先用 | unified-claims-decisions-rights-traceability-governor | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/evidence-ledger/SKILL.md>) |
| external-code-worker | Legacy，重寫先用 | isolated-writer-contract-controller | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/external-code-worker/SKILL.md>) |
| project-kickoff | Legacy，重寫先用 | project-preflight-and-profile-builder | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/project-kickoff/SKILL.md>) |
| release-gate | Legacy，重寫先用 | single-release-readiness-controller | VERIFIED / PACKAGE_REVIEWED | S22 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/release-gate/SKILL.md>) |
| threat-modeling | Catalog → repo | full-system-STRIDE-risk-assessment-suite | NOT_FETCHED / NOT_REVIEWED | S13 | 未有此 catalog 檔案 |
| hk-tw-marketing | 禁止啟用 | denylisted | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| humanizer-zh | 禁止啟用 | denylisted | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| redesign-existing-projects | 禁止啟用 | denylisted | NOT_FETCHED / NOT_REVIEWED | S05 | 未有此 catalog 檔案 |
| using-superpowers | Catalog → repo | denylisted | NOT_FETCHED / NOT_REVIEWED | S17 | 未有此 catalog 檔案 |
| openai-docs | Catalog → repo | authoritative-OpenAI-docs-model-selection-and-migration | NOT_FETCHED / NOT_REVIEWED | S18 | 未有此 catalog 檔案 |
| security-review | Catalog → repo | diff-aware-semantic-security-review | NOT_FETCHED / NOT_REVIEWED | S08 | 未有此 catalog 檔案 |
| api-contract-profile | Catalog → repo | API-schema-compatibility-lane | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| asset-rights-register | Catalog → repo | structured-media-rights-register | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| database-migration-profile | Catalog → repo | expand-contract-migration-safety-lane | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| observability-release-profile | Catalog → repo | logging-metrics-tracing-rollback-lane | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| requirements-traceability-register | Catalog → repo | requirement-decision-task-test-trace | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| security-scanner-profile | Catalog → repo | deterministic-secret-SAST-dependency-lane | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| visual-regression-profile | Catalog → repo | Playwright-snapshot-and-viewport-profile | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| lconcept-case-study | Catalog → repo | L-Concept-specific-capability | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| lconcept-discovery | Catalog → repo | L-Concept-specific-capability | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| lconcept-release-review | Catalog → repo | L-Concept-specific-capability | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| lconcept-style-lab | Catalog → repo | L-Concept-specific-capability | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| agentic-qe-fleet | Catalog → repo | not-installed | NOT_FETCHED / NOT_REVIEWED | S20 | 未有此 catalog 檔案 |
| canvas-design | Catalog → repo | not-installed | NOT_FETCHED / NOT_REVIEWED | S09 | 未有此 catalog 檔案 |
| naksha-full-plugin | Catalog → repo | not-installed | NOT_FETCHED / NOT_REVIEWED | S03 | 未有此 catalog 檔案 |
| resolving-merge-conflicts | Catalog → repo | not-installed | NOT_FETCHED / NOT_REVIEWED | S15 | 未有此 catalog 檔案 |
| visual-diff | Catalog → repo | not-installed | NOT_FETCHED / NOT_REVIEWED | S04 | 未有此 catalog 檔案 |
| web-design-guidelines | Catalog → repo | not-installed | NOT_FETCHED / NOT_REVIEWED | S21 | 未有此 catalog 檔案 |
| reels-cut | Catalog → repo | Cantonese-9x16-Reel-cut-subtitle-and-mechanical-acceptance | PROJECT_SOURCE / NOT_REVIEWED | S02 | 未有此 catalog 檔案 |
| cut-silences | Catalog → repo | word-timestamp-silence-cutter-EDL | NOT_FETCHED / NOT_REVIEWED | S16 | 未有此 catalog 檔案 |
| cut-mistakes | Catalog → repo | retake-and-stutter-detector-needs-CJK-wrapper | NOT_FETCHED / NOT_REVIEWED | S16 | 未有此 catalog 檔案 |
| short-form-edit | Catalog → repo | hook-gate-open-loop-editorial-method-with-local-validators | NOT_FETCHED / NOT_REVIEWED | S16 | 未有此 catalog 檔案 |
| hyperframes-core | Catalog → repo | HTML-timeline-media-contract-for-hyperframes-render | VERIFIED / REVIEWED | S14 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/hyperframes-core/SKILL.md>) |
| hyperframes-cli | Catalog → repo | hyperframes-render-command-contract-0.8.34 | VERIFIED / REVIEWED | S14 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/hyperframes-cli/SKILL.md>) |
| talking-head-recut | Catalog → repo | overlay-only-9x16-recut-with-Traditional-Chinese-font | VERIFIED / REVIEWED | S14 | [SKILL.md](<C:/Users/phili/.ai-dev-workflow/catalog/talking-head-recut/SKILL.md>) |
| embedded-captions | Catalog → repo | reference-only-not-selectable | NOT_FETCHED / NOT_REVIEWED | S14 | 未有此 catalog 檔案 |
| media-use | Catalog → repo | reference-only-not-selectable | NOT_FETCHED / NOT_REVIEWED | S14 | 未有此 catalog 檔案 |
| hyperframes-video-beats | Catalog → repo | reference-only-not-selectable | NOT_FETCHED / NOT_REVIEWED | S16 | 未有此 catalog 檔案 |
| edit-video | Catalog → repo | reference-only-not-selectable | NOT_FETCHED / NOT_REVIEWED | S16 | 未有此 catalog 檔案 |
| video-render-profile | Catalog → repo | reel-render-and-mechanical-acceptance-lane | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |
| higgsfield | Catalog → repo | hosted-AI-B-roll-generation-with-rights-logging | NOT_APPLICABLE / NOT_REVIEWED | S01 | 未有此 catalog 檔案 |

## 6. 來源身份與 pinned revision

| ID | Source | Revision |
|---|---|---|
| S01 | — | — |
| S02 | C:/Users/phili/OneDrive/Documents/GitHub/ignite-marketing | — |
| S03 | [https://github.com/Adityaraj0421/naksha-studio](https://github.com/Adityaraj0421/naksha-studio) | faa38ceaca2ae058bd5cad9e90d8a3d8e2d361ba |
| S04 | [https://github.com/DiffyWebsite/diffy-cli](https://github.com/DiffyWebsite/diffy-cli) | dc1b72bd97d018416ecb5f207e61cdd7a454435f |
| S05 | [https://github.com/Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | ccbc15639c97057cbfcf32ecebc38ef716e4bb37 |
| S06 | [https://github.com/Nutlope/hallmark](https://github.com/Nutlope/hallmark) | 13ac0ec7e148655948100b6396439e481361d690 |
| S07 | [https://github.com/addyosmani/web-quality-skills](https://github.com/addyosmani/web-quality-skills) | afa8da942115f2961fdbfa80807ea0b232ff6c00 |
| S08 | [https://github.com/anthropics/claude-code-security-review](https://github.com/anthropics/claude-code-security-review) | 0c6a49f1fa56a1d472575da86a94dbc1edb78eda |
| S09 | [https://github.com/anthropics/skills](https://github.com/anthropics/skills) | 53048666b05b4799081517d00e09e0a2dd688678 |
| S10 | [https://github.com/coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | d4ff28a9c8d56c06809860bf2800d4f5224b52db |
| S11 | [https://github.com/daymade/claude-code-skills](https://github.com/daymade/claude-code-skills) | ca4477f739ac066f47098deef87a98a1dafda060 |
| S12 | [https://github.com/emilkowalski/skills](https://github.com/emilkowalski/skills) | d23d7f88a2e21c9e4b1418c7abe420f5c1052ba7 |
| S13 | [https://github.com/fr33d3m0n/threat-modeling](https://github.com/fr33d3m0n/threat-modeling) | a0962b739591b41e7b86168c899ee9feda3c316c |
| S14 | [https://github.com/heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | ea7e1dbd0bd2afb77370b946461c4ea16afdb387 |
| S15 | [https://github.com/mattpocock/skills](https://github.com/mattpocock/skills) | 6654f6b60cd9d5be8b54c6fafe44346dabeb3b76 |
| S16 | [https://github.com/nateherkai/hyperframes-student-kit](https://github.com/nateherkai/hyperframes-student-kit) | b1afdb1dcbcad39dd27638ea699f132fe44ce6df |
| S17 | [https://github.com/obra/superpowers](https://github.com/obra/superpowers) | b36e0829c6d0140e93cfef2ca599b1b07d4a7797 |
| S18 | [https://github.com/openai/skills](https://github.com/openai/skills) | 49f948faa9258a0c61caceaf225e179651397431 |
| S19 | [https://github.com/pbakaus/impeccable](https://github.com/pbakaus/impeccable) | 5a7e2837d2036b2ea8386031c2cd9a539b0dab13 |
| S20 | [https://github.com/proffesor-for-testing/agentic-qe](https://github.com/proffesor-for-testing/agentic-qe) | 38523b92944211bb24525f11f3ac50db5e92a55c |
| S21 | [https://github.com/vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | 063bee94c3f4df8453406c830b0a7df0f2860278 |
| S22 | package | package-3.2.3 |

同一個 source 名稱不代表同一版本。個別記錄可能缺 license、完整 references 或審查結果；activate 會核對 pinned SHA、cache tree hash、審查 evidence hash 與禁止名單。舊控制器必須先改寫才可重用。

完整禁止項：hk-tw-marketing、humanizer-zh、redesign-existing-projects、gpt-taste、image-to-code、full-output-enforcement、claude-handoff。

## 7. Codex 真正載入的其餘 23 個入口

透過原生 skills/list forceReload 在 ai-setup2 讀取，沒有模型呼叫。當時連同十個 global 方法共 33 個（歷史 discovery；現已退役九個 global 入口）、0 discovery errors。清單證明 discovery，並不證明帳戶連線、付費範圍或每個工具都可執行。

| Skill | Scope | 真正來源路徑 |
|---|---|---|
| chrome-devtools:a11y-debugging | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/a11y-debugging/SKILL.md>) |
| chrome-devtools:chrome-devtools | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/chrome-devtools/SKILL.md>) |
| chrome-devtools:chrome-devtools-cli | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/chrome-devtools-cli/SKILL.md>) |
| chrome-devtools:cookie-debugging | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/cookie-debugging/SKILL.md>) |
| chrome-devtools:debug-optimize-lcp | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/debug-optimize-lcp/SKILL.md>) |
| chrome-devtools:memory-leak-debugging | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/memory-leak-debugging/SKILL.md>) |
| chrome-devtools:troubleshooting | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/troubleshooting/SKILL.md>) |
| computer-use:computer-use | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-bundled/computer-use/26.915.31945/skills/computer-use/SKILL.md>) |
| documents:documents | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/documents/26.904.11930/skills/documents/SKILL.md>) |
| pdf:pdf | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/pdf/26.904.11930/skills/pdf/SKILL.md>) |
| presentations:Presentations | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/presentations/26.904.11930/skills/presentations/SKILL.md>) |
| receipts:receipts | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/receipts/local/skills/receipts/SKILL.md>) |
| skill-creator:skill-creator | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/skill-creator/local/skills/skill-creator/SKILL.md>) |
| spreadsheets:Spreadsheets | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.904.11930/skills/spreadsheets/SKILL.md>) |
| spreadsheets:excel-live-control | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.904.11930/skills/excel-live-control/SKILL.md>) |
| template-creator:template-creator | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/template-creator/26.904.11930/skills/template-creator/SKILL.md>) |
| visualize:visualize | user | [SKILL.md](<C:/Users/phili/.codex/plugins/cache/openai-bundled/visualize/1.0.38/skills/visualize/SKILL.md>) |
| imagegen | system | [SKILL.md](<C:/Users/phili/.codex/skills/.system/imagegen/SKILL.md>) |
| openai-docs | system | [SKILL.md](<C:/Users/phili/.codex/skills/.system/openai-docs/SKILL.md>) |
| plugin-creator | system | [SKILL.md](<C:/Users/phili/.codex/skills/.system/plugin-creator/SKILL.md>) |
| review-agent | system | [SKILL.md](<C:/Users/phili/.codex/skills/.system/review-agent/SKILL.md>) |
| skill-creator | system | [SKILL.md](<C:/Users/phili/.codex/skills/.system/skill-creator/SKILL.md>) |
| skill-installer | system | [SKILL.md](<C:/Users/phili/.codex/skills/.system/skill-installer/SKILL.md>) |

description 截短警告仍存在。已停用的專業 plugin、啟用方式與平台範圍限制見 [PLUGIN-SCOPE.md](PLUGIN-SCOPE.md)。舊 task 不會即時重載清單。

## 8. 研究候選與工作類型

[完整 18 組來源研究](ai/SKILLS-DISCOVERY-2026-09-19.md) 保留 SkillsLLM／GitHub 來源及抽讀限制；候選不是已安裝清單。

- vibe-coding-cn：吸收成熟組件重用、清楚 task notes、目標驗收；不搬入整套 auto-skill／tmux 控制流程。
- Context Engineering：借用按需讀取與 durable checkpoint 的方法；不增加中央控制器。
- last30days：社交趨勢研究候選，先查來源覆蓋、登入與額外成本；不聲稱已能抓全平台。
- TypeSafe：已收集資料的分類／抽取／評分候選，不是廣告資料爬蟲。尚未安裝、加入 key 或呼叫付費 API。
- 網站／工具：repo 放 stack、測試、設計、a11y、語言與 SEO，按需從既有 catalog 選。
- 品牌／social／圖片：repo 放真實品牌 claims、素材／權利、內容策略、渠道及中文排版，沿用原生 imagegen／Adobe 等能力時仍核對權限。
- 剪片：repo 放原片、字幕／聲畫／輸出規格；HyperFrames、Remotion 或 CapCut 按實際需求選；不固定全局引擎，CapCut 接駁仍未在本機驗證。
- Algo trading：repo 放資料時間、leakage、成本、樣本外驗證；ML4T 先審單項，沒有本轮 live trading 授權。

## 9. Memory、備份與下次更新

歷史紀錄（2026-09-20，唔代表目前 Cursor UI 狀態）：28 份舊 Claude workflow notes 已封存，3 個索引已更新，24 份其他 project／reference notes 保留。Codex generated memory recall／generation 已停；沒有直接改 native DB。Cursor User Rules 空白且新規則已確認，但歷史 native memory 沒有清除。

來源 exact-byte 備份主要在 ai-setup2/.local-backups；runtime 與 memory 在 ~/.ai-dev-workflow/.local-backups。後者亦存一次 source follow-up。receipt 記錄每個 before/after hash 與備份檔；含個人設定，保持本機，不 commit。

只在 ai-setup2 執行的 workflow.py rollback 會拒絕覆蓋後來修改，應按時間倒序逐筆核對。舊 ai-setup 已改成歷史來源指向，原文備份在其 .local-backups/native-v4。

模型大更新時：核對最新官方提示 → 選少量代表任務 → 比較原生與現有 skill 是否改善結果 → 更新少量規則／來源 → 重新驗原生載入。不要從一次成功推定全部 skills 都有幫助。

官方依據見 [OFFICIAL-BASIS.md](OFFICIAL-BASIS.md)。本輪新模型原生規則測試已完成；一次小任務產物及同平台只讀協作已驗；技能效果 A/B、並行 writer、跨平台 review 與 GED 真實交付仍須各自的具體工作驗收。

## 10. 快照 fingerprints

| 項目 | SHA-256 |
|---|---|
| pre-reset Markdown (exact copy) | 0b10d1e95b781be046d93528df36f20911c3e8d6aede51d21e406393ced80e1f |
| catalog-state at inventory time | 85f003fa5989984dd6669422adbdf7a571b895ec5ea52a6ba4a095322c9dd6b3 |
| native skill inventory | bbf0501962daecb28c26bd0a739977c21138904bbb76e84cd9ada3f998ba15d6 |

本次範圍：沒有 commit／push、沒有新外部 skill 安裝、沒有 credentials 或客戶素材收入此文件。

較早協作驗收：Codex discovery 24 enabled（1 個人方法 + 23 其他工具型／system skills），Claude Opus 看見 grilling／pw 角色並執行原生子 reviewer；見 [協作驗收](WORKFLOW-COLLAB-ACCEPTANCE.md)。之後 grilling 已改明確叫用；discovery enabled 唔代表仍列在模型可自行選用清單。最新觸發設定與待驗項見 [驗收狀態](RESET-STATUS.md)。
