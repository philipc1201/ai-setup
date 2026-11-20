# 模型更新 — 2026-10-01

本輪只更新已同意嘅模型路線及相關設定；原生平台工作方式、skills、MCP、Cursor Auto 同主要角色職責保留。主對話模型及 effort 仍由 Philip 選擇，唔會因建議路線更新而自動改 picker。

| 平台／角色 | 現行選擇 |
|---|---|
| Codex 主線 | Philip 選擇；建議 Astra/high 處理重要工作，GPT-6.1 Sol/medium 處理一般主線 |
| Codex `pw-worker` | GPT-6 Luna/high |
| Codex `pw-worker-sol` | GPT-6.1 Sol/medium；工作更難時可由主線明確提高 supported effort |
| Codex `pw-reviewer` | GPT-6 Astra/high，唯讀 |
| Claude 主線 | Philip 選 Fable 5.1／Opus 5.5 及 effort |
| Claude `pw-worker` | Sonnet 5.5/medium；較難、較長任務可由主線明確用 high |
| Claude `pw-reviewer` | inherit/high，唯讀 |
| Cursor | Auto；worker/reviewer inherit，不指定模型／effort |

可選外部路線：Codex 主線交 Fable 5.1 review／Sonnet 5.5 worker；Claude 主線交 Astra review／Luna worker。原主線保持決策、整合同交付。無新增 provider relay、模型 API billing 或付費後備。

## 設定同版本

`native-policy.json` 仍係角色設定來源，`roles.json` 為 checked mirror；account plan、產生器 model allowlist、共用 AGENTS、Claude addendum 同現行指引一齊更新。新 worker 路線不再接受舊 GPT-6 Sol／Sonnet 5 作 silent fallback。保留歷史記錄及測試中刻意用舊模型驗證「保留主線 picker」嘅案例。

Claude Code 本機 CLI 為 2.1.285，登入回報 claude.ai／firstParty／Max；符合 Sonnet 5.5 最低版本 2.1.284。版本／登入回報同實際模型執行分開記錄。

## 驗證紀錄

- 隔離副本先重現舊產生器拒絕新 model ID；修正後 40 項 native tests，39 PASS、1 host symlink SKIP。
- 測試涵蓋原生角色產生、跨平台路線一致、拒絕舊 worker fallback、reviewer 權限、Cursor Auto 及保留主模型／effort。
- 獨立 Astra/high reviewer 核對七份凍結 before/after（14 個 SHA），記憶體內比對七個角色；無可證實問題。Reviewer 未重跑完整測試或 provider invocation。
- GPT-6.1 Sol/medium：Codex 原生 subagent 明確指定新模型，在獨立合成資料夾寫 events.py；主線閱讀程式後重跑 10 項 acceptance，原始產物全數 PASS，protected 檔案不變。此為 requested-model dispatch；不冒充已刷新 named-role 調用或後端 effort attestation。
- Sonnet 5.5：Claude Code 2.1.285 經現有 claude.ai／firstParty／Max 登入，用 `--agent pw-worker`，無 invocation model／effort override。Native init 及 assistant stream 回報 `claude-sonnet-5-5`；configured effort medium。無 MCP、無工具、無權限拒絕；只返回合成程式，主線閱讀後原有 9 項 acceptance 全過；worker 自述 Unicode 日期可能過關，主線重現新增嚴格日期檢查 FAIL，保留原始產物，再把日期 regex 改成 ASCII 數字後 10 項全過。此為工具關閉嘅角色／模型相容性測試，不證明 native 寫入工具或供應商後端 effort。
- 首輪套用 23 個指定檔案、22 份 exact-byte backup 全部核對；98 份 source package PASS，七份角色投影吻合，Cursor 原文不變，主 picker 保留 Astra/high。完整 doctor 維持更新前同樣三份 drift，無新增 managed drift。
- Source review、設定生成、角色調用、小型功能驗收同長期實際項目品質分開；無聲稱新模型普遍比舊模型更好。

更新開始前 doctor 已有三份 drift：`.codex/config.toml`、`.claude/settings.json`、`.ai-dev-workflow/CATALOG-INDEX.md`。今次不覆寫或重新認領其舊 hash；其餘目標按預覽 baseline、exact-byte backup 及 transaction 驗證。無法從這次模型更新解釋先前差異，亦不聲稱全局 doctor 無差異。

原本已開啟對話可能保留舊角色清單；以新 session 載入更新。Claude named-role 載入、Codex requested-model dispatch、端到端任務品質係不同證據，唔應混稱全面驗收。

## 官方依據

- [OpenAI subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)：GPT-6.1 Sol 適合較有要求嘅 agent；Luna 適合明確、有界線工作；角色檔可指定 model／effort。
- [OpenAI model selection](https://learn.chatgpt.com/docs/model-selection)：按任務選模型及推理程度，唔以單次小試當成普遍能力排名。
- [Claude Code model configuration](https://code.claude.com/docs/en/model-config)：Sonnet 5.5 要求 2.1.284+，原生起點 medium；完整 model ID 固定版本。
- [Sonnet 5.5 prompting guidance](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-5)：有界線 agentic coding 可從 medium 開始，較難／較長任務用 high；重新評估 effort，不將舊等級當成相同效果。

資料來源讀取日期：2026-10-01。官方建議同 Philip 個人約定一齊形成路線，唔將個人偏好冒充官方強制設定。

Claude 首輪 CLI 執行 180 秒逾時，未保留有效回覆 trace；同一路線喺獲准網絡環境作一次有診斷輸出嘅重試成功。逾時原因未獨立定位，無改模型、無 provider fallback。

## 本機證據

本輪忽略版本控制嘅精簡證據：`.ai/local/model-refresh-20261001/evidence.json`、兩份合成 events.py 及共用 acceptance.py。完整 CLI trace／staging 留喺本機 Temp/workflow-model-refresh-20261001；無客戶資料。備份 receipt：`.local-backups/model-refresh-20261001/20261001T130120Z-c6965b4b/receipt.json`。

`.claude.json` 喺查證期間另有變化；無計劃寫入、無覆蓋、無重新認領 baseline，原因未核實。此次使用 OpenAI Docs 作官方相容性核對；reviewer／worker 回報無額外 skill。
