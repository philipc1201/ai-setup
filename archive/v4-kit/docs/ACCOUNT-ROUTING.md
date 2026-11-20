> Historical v3 record. For current native-first operation read [WORKFLOW-GUIDE.md](WORKFLOW-GUIDE.md) and [RESET-STATUS.md](RESET-STATUS.md). Do not execute old bootstrap/promotion procedures.

# Philip 現有訂閱分工（2026-09-10）

Cursor 的 `cursor_policy` 仍由同一 account-plan 供 adapter／bundle／fallback 使用；不釘 backend。

同一份 config/account-plan.json、roles.json、registry 與 SKILL-MATRIX.csv 供兩個 launch 使用。Cursor 維持 Auto-only。

| 工作 | 起點 |
|---|---|
| Codex 高階規劃、架構、研究綜合、重要實作／修復、独立 review | GPT-6 Astra；不可用即保存 checkpoint、停止該高階工作，不自動降級 |
| 普通且有明確範圍的 Codex 工作 | 已驗證的 Terra **high**（3.1.15 起 effort 下限 high；Luna 按 Philip 2026-09-11 陳述列 high，但未有 binding，probe 前仍不可派）；不含 Sol |
| Claude 主控、另一方向的獨立 review | 偏好 Fable 5.1 high；2026-09-10 正式覆核遇 Fable 訂閱額度上限，目前使用原有已允許 Opus **high**，普通工作 Sonnet **high**（3.1.15 起 effort 下限 high；xhigh／max 按任務難度） |
| Cursor 實作 | 主 session Auto；八個 native adapter inherit、readonly，沒有逐角色 backend／effort |
| Hash、parse、diff、格式及已定義測試 | 本機工具，無需另開模型 |

Codex 高階工作按語意分類；worker、researcher、content 亦可能屬高階。此時在 bundle agent 加 `work_class: high`，不可用改 role 名或標為 ordinary 迴避。`codex_policy` 一份規則供 adapter preflight、bundle validate 與 fallback 共用：Sol 一律拒絕；判斷型 role／control-tower／high agent 必須 Astra。普通工作可用 `work_class: ordinary`；Astra 仍可做普通工作。腳本不會判斷工作語意，分類由 Astra 主控負責。

Fallback 只是候選提案，不自動呼叫模型。沒有 role／work-class 的 OpenAI 提案保守按高階處理。普通提案例：`workflow.py fallback --reason rate_limit --platform codex --role researcher --work-class ordinary --approved-alternatives gpt-5.6-terra`。安全、權限、資料／residency、認證拒絕一律 STOP，不換 provider。

Codex pw profile 預設 Astra high／on-request／read-only，只影響明確 `--profile pw` 入口。`templates/CODEX-NATIVE-OVERRIDES.toml` 是 Codex base config 中兩個 child 預設 key 的原稿，採 semantic merge；不要覆蓋整份 user config。四個普通 native role 明確選 Terra medium；高階 child 要觀察實際模型。Effort 按難度獨立選擇，不因 Astra 一律開最高。

Claude Max 20x、ChatGPT Pro 5x（一個帳戶）、Cursor Pro+ 是獨立訂閱，不合併用量。禁止 Mythos、API/BYOK、auto top-up、paid fallback。帳戶及額外用量設定要實測；模型存在於 config 不是 AVAILABLE。讀寫、原生拒絕、完整 pilot 分開記錄。保留目前 service_tier；從未測量的成本不猜。

一次一個 frontier lead，順序交另一平台 review；普通 bounded worker 可按批准範圍派工。Astra 不可用時其他獨立機械工作仍可進行。兩輪修正無新證據就重新診斷，不無限重測。

Cursor 的 hidden backend 由平台決定。直接 Codex 排除 Sol 不等於能控制 Auto 內部模型；沒有實際 Cursor 操作不得填 native PASS。舊固定 Cursor binding 原樣留 history，不能借為 Auto 證據。

Cross-platform triad 分成順序 phase bundle：例如 Claude 規劃 → Cursor Auto 實作 → Astra review，或 Astra 規劃 → Cursor Auto 實作 → Claude review。每一 phase 只放一個 frontier lead；promote 下一 phase 會取代上一 phase 的執行資格，不將兩個 frontier 塞進同一 bundle。普通有範圍的工作可直接交 Sonnet／Terra，不需要重新 init／kickoff。
