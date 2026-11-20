# Workflow follow-up acceptance — 2026-09-20

今次用 **ai-setup2 真實維護程式**完成多 writer 整合及 Claude 獨立覆核；唔係 GED／客戶素材覆核。主線仍然負責重要決定、整合同驗證，日常工作無需強制第二平台。

## 實際修正

- 舊 `doctor` 對空檔案清單誤報 PASS，而且偵測到設定差異仍然 exit 0。已重現兩個問題，修正後無效清單會報錯，非 PASS 回傳 exit 2。
- 清單需為 schema 4、非空 mapping、合法 SHA256 及 home 內安全絕對路徑；任何清單驗證失敗，唔讀目標內容。呢個係受管理清單檢查，唔係外部清單真偽保證，亦唔等於所有平台行為已驗。
- `reset_plan` 會將已審核原版 global skill 複製到 Antigravity `.gemini/config/skills`；保留原文、license、metadata，Codex／Claude overlay 保持分開。重跑及後來用戶改動保護已有回歸測試。

## 真實協作及覆核

兩名 Codex worker 分別負責 CLI 回傳狀態及清單驗證，requested Terra／medium，各有一份基於 74 檔案基線嘅隔離工作副本。呢啲係 exact source snapshots，唔係 Git worktrees，亦唔係 OS 隔離。實際差異各限兩個獲分配路徑，無互相覆蓋、commit 或 push。

主線檢查差異，發現非 object JSON 邊界錯誤，交回原 writer 修正；再合併兩份成果，加入 Antigravity projection。32 項測試：31 PASS、1 host symlink SKIP。測試涵蓋真實 CLI 子程序、無效清單、越界拒絕、部署重跑、後來改動保護及既有 transaction／rollback。略過項目唔當通過。

Philip 明確批准凍結嘅 10 檔案／76,406 bytes 包後，Claude 原生 `pw-reviewer` 使用現有 Max、firstParty、claude.ai subscription。沿用設定 Fable 5.1／high，無 model／effort override。實際 assistant 訊息模型：claude-fable-5-1；effort 只核對到沿用設定，未獨立證明後端執行級別。

覆核只提供維護程式、tests、相關 policy 及 diff；無 GED、PDF、客戶素材、憑證或 memory。工具關閉、MCP 空、hooks／auto-memory 暫時關閉、不保存 session。29 份受保護檔案維持原樣。實際覆核：無阻擋性發現；7 項可選建議已由主線核對，其中 overlay 斷言已有既有測試覆蓋，其餘非本次必要修正。Reviewer 未執行測試；主線驗證同裁決結果分開記。

## 已安裝與仍需分清

- Antigravity grilling：原版 3 檔已安裝並列入 managed inventory，來源為 mattpocock/skills commit `6654f6b60cd9d5be8b54c6fafe44346dabeb3b76`。Philip 已貼回成功用 view_file 讀檔及完成首輪嘅原生回報；Cursor 亦回報用 Read 讀 `.claude/skills/grilling/SKILL.md` 成功。兩份原文已獨立核對同 catalog SHA 相同；工具執行證據係用戶回報，唔係本 session 擷取嘅 raw trace。
- Cursor／Antigravity 嘅 explicit-only 行為目前靠共用約定；唔聲稱同 Codex metadata／Claude visibility 有相同原生 enforcement。保持 upstream SKILL.md 不變。
- Philip 確認新增 data viz plugin 後，現行設定逐檔符合 workflow projection，只更新 manifest 內 Codex config SHA。最新 doctor 26 檔 PASS，repeat preview 0；26 份設定檔原文不變，維持 Astra／high。舊 config 全文未找回，歷史差異原因未獨立證明，唔聲稱全由 plugin 引起。
- Cursor 歷史 memory：Philip 確認 Command Palette 冇 Export memories；載入內容亦無 inventory／管理工具。此路線已收尾，清理狀態維持未知；無 export／刪除，唔重複要求 setup 或清空 chat database。

以上剩餘項目唔係每次日常工作嘅前置閘。GED 只做過單 writer 實際初版；今次工具專案嘅協作驗收唔替代日後客戶專案／媒體／SEO／交易效果驗證，亦未證明多 agent 比單一 agent 更快。

## 官方依據及 skills

- [OpenAI Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)：清晰任務及寫入歸屬，主線負責整合。
- [Cursor Skills](https://cursor.com/docs/skills)：`/skill-name` 與其 frontmatter invocation 控制；未改 upstream 原文。
- [Antigravity Skills](https://antigravity.google/docs/skills)：global `.gemini/config/skills`；[migration 指引](https://antigravity.google/docs/migration/workflows-to-skills)列舊 workflows 退役路線，今次無新增舊 wrapper。
- [Cursor 官方 support](https://forum.cursor.com/t/are-my-memories-gone/144057/3)曾提供 Export memories；Philip 已喺今次 UI 確認冇呢個指令。

主線實際用 OpenAI Docs skill 核對原生派工文件；grilling 只作 source inspection／安裝，未由主線進行 workshop。兩名 writer 及 Claude reviewer 回報無額外 skill。無完整隱藏行為追蹤聲稱。

機器證據、凍結交接包、原始 Claude trace、裁決及 exact hashes：ignored `.ai/local/finish-acceptance-20260920/`。Source／runtime exact-byte 備份保留於各自 `.local-backups/`，無 commit／push／publish。

## 原生回報收尾

上述三項跟進已交齊，無待用戶操作。Cursor／Antigravity 首輪明確叫用記為 USER_REPORTED_PASS；隱含叫用限制、完整 workshop 及比較質素仍未證明。兩份回答過早偏向省略登入，Antigravity 另有資料量推測，唔視為獲批架構決定。最新摘要及基準更新 receipt 見 ignored `.ai/local/native-replies-20260920/`。本輪 Codex 無額外套用 skill；兩個平台嘅 grilling 使用按用戶回報記錄。
