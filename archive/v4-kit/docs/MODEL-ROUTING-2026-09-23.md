# 模型派工更新 — 2026-09-23

按 Philip 本次決定更新。唯一設定來源仍係 ai-setup2；普通工作直接用原生平台，唔加中央 router 或新批准程序。

## 現行分工

| 起手平台 | 主 agent／大腦 | 主要 worker | 較複雜 bounded worker | 可選外部 reviewer | 可選外部 worker |
|---|---|---|---|---|---|
| Codex | Philip 揀 GPT-6 Astra／Sol，保留原 effort | Luna/high | Sol/medium | Fable 5.1/high | Sonnet 5/medium |
| Claude Code | Philip 揀 Fable 5.1／Opus 5.5，保留原 effort | Sonnet 5/medium | 主線按工作複雜性決定有界線分工 | GPT-6 Astra/high | GPT-6 Luna/high |

正常流程喺起手平台完成；跨平台只喺有實際價值時做。原主 agent 保留重要決策、架構、整合及交付。每個 writer 有自己嘅 checkout／檔案範圍；reviewer 只讀。新客戶資料外傳仍需具體範圍授權，唔用轉平台避過拒絕。

共用 worker/reviewer 工作約定保留。Codex `pw-worker` 設為 Luna/high、新增 `pw-worker-sol` 為 Sol/medium，`pw-reviewer` 保持 Astra/high。Claude `pw-worker` 保持 Sonnet5/medium、`pw-reviewer` inherit/high。Cursor 保持 Auto／角色 inherit；Antigravity 保持原生角色。冇再將 Terra 或其他 GPT-5.6 當新派工後備。

未指定主線時，Astra/high 適用於重要決策／review；Sol/medium 適用於一般主線或較複雜 bounded worker。Opus5.5/medium 作普通工作起點，重要工作建議 high。這些係建議；唔自動改 Philip picker。較高數字唔代表不同供應商／型號之間 effort 完全等價。

## 設定更新範圍

- `config/native-policy.json` 係實際部署來源；`config/roles.json` 係經測試核對嘅 mirror，`account-plan.json` 記錄同一組路線。
- 共用約定、Claude addendum、完整 Cursor User Rules 文字、指南、計劃及 checkpoint 更新；舊實測保留當時模型與日期。
- Codex 主設定只更新 `[agents]` 內兩個 child defaults：`gpt-6-luna`／`high`。主 model、effort、service tier、MCP、plugins 及其他設定保留。兩個 keys 中 effort 原本已係 high。
- 使用 exact-byte 備份及有原始 hash 檢查嘅窄範圍交易；實際套用結果見本機 `.local-backups/model-routing-20260923/*/receipt.json`。唔執行整份 reset 去重新改 plugins、memory 或 catalog。
- 此前 Codex config 同舊 managed hash 已有差異；本次由當前實際內容起步，只改指定 child defaults，再記錄新 hash。冇將舊差異歸因於本次更新。
- 個人 global 仍只有 grilling；catalog 364 項、Impeccable 設計偏好及已設定 MCP 不因模型更新而改動。

## 本輪實際驗證

1. Claude Code 本機版本讀到 **2.1.280**；更新由 Philip 完成。冇調用付費模型 API。
2. Focused native suite **38 項：37 PASS、1 SKIP**；skip 因 host 無法建立 symlink。涵蓋角色模型／effort、舊模型拒絕、主 picker 及不相關設定保留、可重複生成、備份及回復。測試喺隔離 source copy 跑。
3. 獨立 Astra reviewer 發現帶註解／引號嘅合法 TOML 設定會被舊更新程式重複加入；先重現，再修正。Reviewer 以4個記憶體內案例重查通過，無剩餘可證實問題；冇改檔。
4. 以明確 `gpt-6-luna/high` 路線分派合成 coding 任務：只改活動篩選／排序函數；主線重跑 **2 PASS**，核對測試及 protected 檔內容未變。這證明此次 requested route 能回交正確結果；未獨立核實 provider 底層 model／effort，亦唔係全面質素排名。
5. 以上 fresh tests 同 source review，與早前 Terra／Sonnet／Fable 實測分開，唔移用舊測試聲稱新型號已全面驗收。

## 套用後核對

28個指定目標逐一核對吻合，25份原有檔案有 exact-byte 備份；97份 source package 核對 PASS。Codex config 除普通 child model 由 Astra 改 Luna 外，其餘 bytes 完全相同；角色及共用規則投影一致。

整體 doctor 檢查27份 managed 檔案，26份吻合；`.claude/settings.json` 在本輪開始時吻合舊基準，但套用後發現已被另一來源改動。今次兩個部署交易都冇寫入此檔；未找到能還原本輪開始原文嘅備份，唔推測具體差異原因，保留現有內容及舊 managed hash。`.claude.json` 亦有同時發生嘅外部變動，保留原狀。故模型遷移目標核對通過，整體 doctor 仍為 NEEDS_ATTENTION，唔將全部設定描述為無差異。

此限制與新版 roles 本身核對分開。詳細本機 evidence 在 `%TEMP%/workflow-model-routing-20260923/post-deployment-verification.json`；私有原文只留 ignored 備份，唔放入 catalog 或交接資料。

## 使用與剩餘界線

開新 Codex／Claude task 載入新角色；現有 task 可能保留舊角色清單。檔案核對唔代表新角色已喺所有 UI 被發現。新 `pw-worker-sol`、Opus5.5 lead、兩條跨平台 worker 路線嘅實際執行尚未驗證，按真實任務再做有界線測試；舊跨平台 review 證據保留原日期。

Cursor managed rule 檔會同步。若 Settings → Rules → User Rules 曾貼過舊完整文字，需要用 `C:/Users/phili/.ai-dev-workflow/CURSOR-USER-RULE.txt` 替換，避免舊「禁止 Sol」同新版衝突。此 UI 未於本輪自動操作；唔要求重測 Cursor 舊 memory。

Skills 實際使用：主線 `openai-docs` 核對模型／subagent 設定；reviewer／Luna worker 回報無額外 skill。研究、設定安裝、原生執行及比較效益係不同證據。

## 官方依據（本輪已查閱）

- [OpenAI — Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)：custom role 設定及 child model／effort 優先次序。
- [OpenAI — Models](https://learn.chatgpt.com/docs/models)：Luna 適合清晰有界線工作、Sol 處理一般及較複雜工作；模型 effort 支援及起點。
- [OpenAI — Latest model prompting](https://developers.openai.com/api/docs/guides/latest-model#prompting-best-practices)：清晰授權／委派、主線持續完成工作及適度驗證。
- [Claude Code — Model configuration](https://code.claude.com/docs/en/model-config)：Opus5.5 版本要求、picker／effort／inherit 行為。
- [Claude — Opus5.5 prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-5)：medium 起點與新模型調校，唔盲目沿用舊 effort 假設。

上述建議用作 Philip 個人 workflow 設定；唔保證每個型號喺所有任務都更好，亦唔用 API 價格推算訂閱實際 allowance。


## Cursor Auto 補充 — 2026-09-23

Philip 明確指定 Cursor 全 Auto，唔需模型 routing。移除 Cursor 全文內其他平台型號／effort／禁用清單；Cursor managed rule 保留共用工作、skills、設計、權限及驗證約定，只將 model／跨平台 routing 改成原生 Auto。worker/reviewer 保留職責及 readonly 分別，均 inherit，無固定型號／effort；正常同平台派工繼續由主 agent 自主安排。跨平台只按 Philip 明確要求。

同步程式現在產生 Cursor 專用投影，唔再將其他平台模型清單複製過去；User Rules 唔再要求讀共用 global/AGENTS.md 重新引入嗰段清單。Codex／Claude 路線及角色、MCP、skills 保留。完整 User Rules 檔已更新，Settings UI 若有舊版仍需替換；冇聲稱已操作 UI 或核實 Auto 後端。

本次 Cursor 投影回歸：38項測試，37 PASS、1 host symlink SKIP；先重現舊同步仍帶入模型清單，再驗修正後不再帶入。未做新 Cursor UI／backend 執行測試，既有 Claude settings 差異保持原狀。
