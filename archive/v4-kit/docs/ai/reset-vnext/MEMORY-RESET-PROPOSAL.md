# Memory reset 提案 — 未刪除

本輪只檢查相關 tooling memory index／檔案 metadata。原文同 raw backups 不放入 repo；客戶／其他 project memory 未讀取內容。

| 範圍 | 實際觀察 | 下一步具體處理 |
|---|---|---|
| Codex global 指令 | `C:/Users/phili/.codex/AGENTS.md` 存在，7,058 bytes | 用本輪 global 候選做 diff；呢個係 instruction，唔當 auto memory 刪除 |
| Codex local memory | `C:/Users/phili/.codex/memories/` 不存在；`memories_1.sqlite` 存在，45,056 bytes | 用平台支援控制核實／重設；不直接刪 SQLite，亦不據資料夾不存在判定停用 |
| Claude tooling memory | `C:/Users/phili/.claude/projects/C--Users-phili-OneDrive-Documents-GitHub-ai-setup2/memory/`，20 個 Markdown；index 4,811 bytes | 先把現行產品／路由／工程事實放回 repo，再精簡此 project index；其他三個 project memory index 不在本次提案範圍 |
| Cursor | `.cursor` 存在；user rules、skills 同對話狀態係不同來源 | 先在 Cursor native 設定核對 active rules／memory；不直接刪內部資料庫或歷史 |

Claude index 同時有 Kit 3.2.3 CURRENT 及舊 Codex 3.1.6／Claude 3.1.x CURRENT 標記，容易混淆。候選 index 應只有一個「目前狀態」，舊狀態清楚列歷史。

準備移出 active index、先留本機 archive 嘅候選：`ai-setup2-kit-3-0-1-state.md`、`ai-setup2-kit-3-2-0-video.md`、`ai-setup2-kit-3-2-1-first-dispatch.md`、`ai-setup2-kit-3-2-2-relative-argv.md`、`codex-setup-2026-09-10-current.md`。呢個分類依 index 年代／標籤；完整正文未重審，所以唔批准刪除，亦唔假設全部工程教訓失效。

要保留並用 repo 現況核對嘅內容：effort high 下限、不可用 Sol、視覺驗收、handoff 點名 skills、OneDrive／相對 argv 教訓、當前 kit 基線。舊額度／舊 AVAILABLE 記錄要標日期同重新 probe，唔當永久規則。

清理唔包括 login、credentials、subscriptions、conversation history、其他 project memory、plugin cache、媒體或個人檔案。實際動作前，先交出逐檔 keep／archive／replace 清單及備份位置，再按 Philip 對具體清單嘅授權執行。現時 delete／move／replace 數目全為 0。

官方分層參考：[Codex memories](https://learn.chatgpt.com/docs/customization/memories)、[Claude memory](https://code.claude.com/docs/en/memory)、[Cursor customization](https://cursor.com/docs/customize-cursor)。本輪冇宣稱已驗收各平台 reset 控制。
