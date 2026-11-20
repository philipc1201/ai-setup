# Cursor 退出受管理 workflow — 2026-10-01

Philip 已明確選擇今次直接退出。日常以 Codex／Claude 為主；Antigravity 有具體用途時按需加入。原主線負責重要決策、整合及交付，兩個主平台之間嘅可選 reviewer／worker 路線照常保留。

| 平台 | 現行安排 |
|---|---|
| Codex | 起手模型／effort 由 Philip 揀；Luna/high 普通 worker、GPT-6.1 Sol/medium 較複雜 worker、Astra/high reviewer |
| Claude Code | Fable 5.1／Opus 5.5 起手；Sonnet5.5/medium worker、inherit/high reviewer |
| Antigravity | 按需 Google 原生工作台，使用前核實模型／帳戶／權限 |
| Cursor | 不再派工、產生規則／agents、安裝或要求原生驗收 |

## 實際退出範圍

移除現行 Cursor role/account routing、未完成 memory 操作提示及部署生成分支。來源共用規則、平台指引、repo 起步指引、參考手冊及狀態文件一併更新。舊 Cursor User Rule／驗收 prompt 原文逐 byte 存在 `docs/archive/cursor-2026-10-01/`；原來源入口只留退役提示。

以下四份受管理 runtime 檔案已先存 exact-byte backup，再從原載入位置移除：

- `~/.cursor/rules/00-philip-global.mdc`
- `~/.cursor/agents/pw-worker.md`
- `~/.cursor/agents/pw-reviewer.md`
- `~/.ai-dev-workflow/CURSOR-USER-RULE.txt`

只接受同 managed hash 相符嘅檔案。自行修改過或未受管理嘅同名檔案會拒絕處理；唔會掃整個 Cursor 目錄刪檔。後續同步不再重建 Cursor；doctor 會指出曾退役檔案被重新放回嘅情況。

## 保留內容

Cursor 程式、訂閱、MCP、憑證、專案、專案內 `.cursor` 規則、自訂非 workflow 規則、聊天／memory 歷史原樣保留。退出並不等於取消訂閱或移除軟件，亦不表示清空舊 memory。Codex／Claude／Google 仍用到嘅 shared skills、catalog、網站 references 及 MCP 不受影響。

現有 Codex config、Claude settings、catalog index 嘅三份基準差異保留，唔藉退出重設或重新認領。今次無跨平台模型試跑、收費生成、commit、push 或 project 變更。

## UI 邊界

Philip 已於 2026-10-01 回覆「已清除 user rules」，UI 步驟記為 USER_REPORTED_COMPLETE；本次工具未獨立查看 Cursor 原生介面。配合已核對嘅四份受管理檔案封存，Cursor 退出設定已收尾。不需要再開 Cursor Agent 重跑驗收，亦不重新追問舊 memory。

## 驗證及回復

隔離副本測試：46 項 native tests，45 PASS／1 host symlink SKIP。新增六項涵蓋新安裝、精確封存／回復、未知／修改過檔案保護、阻止重新生成角色、再次同步及 doctor 復活偵測。實際套用後檔案／source package／protected hashes 核對另記本輪 receipt。

原檔備份及 receipt 留喺 source `.local-backups/cursor-retirement-20261001/`，不提交 Git。需要恢復 Cursor 時先明確決定重新啟用，再依當時狀態還原或重做設定；不要把歷史 template 自動裝返。Skills：無額外 skill；文件盤點及唯讀 review 按原生職責處理。

## 實際套用核對

- 首次套用共 36 個指定檔案變更，31 份非空原檔 exact-byte backup 全部核對通過；四份 Cursor 檔案已不在載入位置。
- 101 份其餘受保護來源／runtime 檔案雜湊吻合；Codex／Claude 五份角色逐 byte 不變，既有 Cursor MCP、Claude adapter、模型設定及 catalog 都保留。
- 103 份 source-package inventory 及 SHA256SUMS 核對 PASS。三份歷史貼文與退出前原文雜湊相同。
- 再次計算四個退役目標為 0 operations；完整 fresh-install／repeat／rollback 行為由隔離測試覆蓋，無對真實 home 重跑全套 reset。
- Runtime doctor 檢查 23 份 managed files，仍為 NEEDS_ATTENTION，只得退出前同樣三份差異：Codex config、Claude settings、catalog index。沒有新增 manifest error 或 retired file restored；唔把舊差異重新認領成 PASS。
- 準備期間偵測到 `.claude.json` 外部變動，原因未核實；完全不在寫入清單，保留套用前現有 bytes，套用後亦相同。
- 原生獨立 reviewer 覆核凍結八檔差異，未發現 production defect；一項測試獨立性問題已修正，六項退役測試重跑 PASS。完整 46 項結果為 45 PASS／1 Windows symlink SKIP。

首次 receipt：`.local-backups/cursor-retirement-20261001/20261001T132124Z-5ae880cd/receipt.json`。精簡核對證據保留在 ignored `.ai/local/cursor-retirement-20261001/`。今段紀錄與 inventory 的收尾同步亦先留原檔備份；無 commit 或 push。新開 Codex／Claude session 會讀取最新磁碟規則；本次未另做新 session 或 Cursor UI 驗收。
