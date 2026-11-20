# Historical reset status snapshot

Captured before the 2026-09-20 native closeout cleanup. Superseded by ../RESET-STATUS.md; embedded latest/NOT RUN/counts refer to their original stages, not current state. Original text follows unchanged.

---

# Workflow reset v4 — 驗收狀態

目前狀態（2026-09-20 最新）：個人 model／effort 優先；Claude 可 Opus 起手；grilling global，其餘九方法在 catalog。以下較早驗收數字保留當日意義；最新實測見 WORKFLOW-COLLAB-ACCEPTANCE.md。
最新 2026-09-20：按任務分級 effort 已部署；catalog 121 條，global 10 個；詳見文末跟進及 evidence。以下 2026-09-19 表格保留初次 reset 記錄。

2026-09-19。**核心設定與 kit 精簡已落地。** 初次 v4 四平台原生載入已確認；最新自主派工條文在 Codex／Claude 新 session 再驗，Cursor／Antigravity 今次只核對同步檔案。整套真實項目及並行 writer 流程未驗收。

這次以 ai-setup2 為唯一來源，原生平台為主。GED 網站開發維持暫停。沒有 commit／push。

## 實際改動

| 範圍 | 已完成 |
|---|---|
| 全局規則 | 重寫共享 working agreement，部署 Codex AGENTS.md、Claude CLAUDE.md import、Cursor global rule、Antigravity GEMINI.md |
| Skills | 保留 10 個通用方法，封存 11 個旧全局入口；107 項 catalog 留作發現與按需 repo 選用 |
| Agents | 原來 8 個角色 × 3 平台改成 pw-worker／pw-reviewer；主 session 負責決策及整合 |
| 工具程式 | source-only preview／apply／rollback／doctor／verify-package／activate；catalog／init／handoff CLI 與 runtime kit/helper 的 81 個受管理檔案已退役並備份 |
| 項目規則 | 新模板涵蓋 stack、測試、品牌／语言／排版、SEO、媒體、資料方法；已識別的一個舊 managed project 只更新通用工作規則並保留項目進度 |
| Memory | 封存 28 份已過時 Claude workflow notes，更新 3 個索引，保留 24 份其他項目／參考 notes；Codex 舊 memory recall／generation 關閉 |
| Plugins | 停用與新流程重複或應按需使用的專業 plugin 設定；新 Codex 原生清單確認 33 個 skills，沒有那些已停用套件 |
| 文件 | 提供短版日常指引、完整現況參考、reset 前快照與本機回復紀錄 |

保留的 upstream skills 內容沒有改寫。沒有安裝新第三方技能、加入 credentials、啟用 API billing 或改動客戶網站。

## 最新 kit 精簡與自主派工驗證

- 18 項維護測試：17 pass、1 skip；新測試先在舊行為上失敗，再驗封存、回復、未知檔保留及下次同步不重建。
- 89 個 runtime 原檔已核對 exact-byte 備份；81 個屬退役 kit/helper。原生 99 檔一致，重跑 0 變更。4 個未登記 no-hooks 檔及未知／快取內容保留，沒有整個目錄遞迴刪除。
- Codex 新 Astra/high 訂閱 session：實際修改唯一假 JSON 標題並保留其他值；冇額外文件，確認 lead 可按範圍派工。
- Claude 新 Fable 5.1/high、firstParty Max session：只讀正確 fixture，確認自主派工、決策歸 lead、普通工作不需 kit 或新項目文件；canonical response model 為 claude-fable-5-1，無 permission denial。
- 本次用一個同平台只讀 agent 檢查引用，再覆核固定的 7 份 source hash；無 actionable finding。這是實際只讀協作，不是並行 writer／跨平台驗收。

原生測試後 Codex 在 config 加入該臨時項目紀錄，曾令全檔 hash 不同。已重建並核實舊基準，確認唯一語義變動；保留 config 原檔，只更新核對清單。模型、effort、memory 及工作政策沒有改動，最新 99 檔檢查通過。

新證據：[MAINTENANCE-EVIDENCE.json](MAINTENANCE-EVIDENCE.json)。下表保留初次 v4 的分層驗收背景，不能將舊 UI 回報當成這次新條文測試。

## 初次 v4 驗收層次

| 層次 | 結果 | 可證明的範圍 |
|---|---|---|
| 來源審查 | 沿用已有 audit，10 個 global sources 的 hash／review evidence 驗證成功 | 不是本輪重新逐份審核全部 107 項 |
| 本機回歸 | 16 項測試：15 pass，1 skip | Preview、drift、防越界、備份／回復、失败還原、保留未知檔案、重跑無變更、角色格式、退役命令 |
| 安裝 | runtime doctor 與 package inventory 驗證 | 檔案一致性；不代替模型行為或 agent 權限測試 |
| Codex native | PASS：讀 fixture、普通工作不需 kit、看見兩個角色及十個方法 | Astra/high 訂閱路線成功；輸出沒有獨立 provider canonical-model 欄位 |
| Claude native | PASS：讀 fixture、普通工作不需 kit、看見兩個角色及十個方法 | firstParty／claude-fable-5-1，high；沒有 permission denial 或 subagent 啟動 |
| Cursor native | PASS（Philip 回報） | 新 Auto 對話確認不需 kit／bundle／promotion，及 pw-reviewer、pw-worker；不代表 writer 隔離實測 |
| Antigravity native | PASS（Philip 回報） | 原生介面 view_file 讀到 NATIVE-V4-ANTIGRAVITY-20260919，确认普通工作不需 kit／promotion；無寫入 |
| 真實項目／跨平台 writer | NOT RUN | 尚未用 GED 或其他真實工作證明派工、整合及最終交付 |

Symlink 測試因本機不能建立測試 symlink 而 skip，沒有當作 pass。
近期 canary 與載入證據摘要見 [NATIVE-EVIDENCE.json](NATIVE-EVIDENCE.json)。最新本機驗證記錄放 ignored 的 .ai/local/，不提交原始設定、memory 或 session logs。

## 仍需清楚保留的限制

- Codex 新程序列到 **33 個 skills：10 個個人方法 + 23 個系統／plugin skills**。停用效果有原生清單支持；skill descriptions 截短警告仍出現。没有改 upstream 描述來掩蓋警告。這個長時間運行中的舊 task 不會自動重載所有變動。
- Codex canary 同時出現 PowerShell profile 及未使用 MCP 連接警告；fixture 讀取成功，沒有據此宣稱全部 MCP 已登入／可用。CLI strict-config 不接受一項 Desktop 設定；保留該設定，使用 CLI 正常非 strict 載入。
- Claude 2.1.260 仍使用明確 CLAUDE.md import。設定檔的工具／權限限制與真正派工執行是不同證據。
- Cursor Settings User Rules 由 Philip 確認空白。初次 v4 global rule 已被 Auto 對話讀到；**沒有清除或驗證 Cursor 內部歷史 memory**。現行官方舊 Memories 連結已轉至 Rules 頁，不再假設舊 UI 一定存在；沒有直接改內部 DB。[官方頁](https://cursor.com/docs/rules)
- Codex memory DB 只讀盤點：stage1_outputs 0、jobs 0、consolidation_progress 1；沒有直接改 DB。沒有生成 memory 檔案可刪。
- Antigravity headless 曾因無法彈出權限提示而拒絕工具，空 response 不算 PASS；之後 Philip 在原生介面完成只讀驗收。沒有放寬全局權限、使用 skip-permissions 或轉平台繞過拒絕。回報沒有 provider canonical-model／帳戶方案欄位，不能由這次讀檔推定其已驗證。

## 回復與繼續

所有被替換／封存的原檔有 exact-byte 備份。來源備份以 ai-setup2/.local-backups 為主，runtime／memory 備份位於 ~/.ai-dev-workflow/.local-backups；一次 source follow-up 的 receipt 亦在 runtime 備份根目錄。舊 ai-setup 的來源指向變更另備份在該 repo 的 .local-backups/native-v4。

回復工具會拒絕覆蓋之後的新修改。應按 receipt 逐次倒序檢查，不要以舊目錄全覆蓋新設定。詳見 [完整參考](WORKFLOW-REFERENCE.md)。

日常由 [WORKFLOW-GUIDE.md](WORKFLOW-GUIDE.md) 開始；Codex 之後在 **ai-setup2 開新 task**，使新的角色／技能清單生效。Antigravity 保留為按需使用的 Google 工作台。

## 2026-09-20 跟進（較新）

普通 Terra／Sonnet medium 各通過七個行為案例，保護檔不變，無額外 task 文件。Codex 第一次測試因命令設定格式未啟動，修正後成功；不當模型失敗。這些是獨立原生程序，不能當 native child-agent 隔離或多 writer 整合驗收。Catalog 121 項、10 global，14 新候選未完整審查／安裝。TypeSafe read-only models HTTP 200，零 inference、零 credential 持久化。詳見 [follow-up evidence](FOLLOWUP-EVIDENCE-2026-09-20.json)；平台 UI prompt、多 writer 及 cross-platform project 驗收仍 NOT RUN。

最新檢查：20 項中 19 pass、1 symlink skip；99 runtime 檔一致，重跑零變更，11 份 runtime 原檔備份核對。獨立覆核發現的 Claude 個人 effort 覆蓋問題已重現、修正及關閉；原有設定保留，缺省才用 high。

最新驗收：[WORKFLOW-COLLAB-ACCEPTANCE.md](WORKFLOW-COLLAB-ACCEPTANCE.md)。兩個 writer 整合、12 功能測試、43 瀏覽器檢查及 Claude Opus 原生子 reviewer 已完成；GED 真實項目及比較效率尚未驗收。
