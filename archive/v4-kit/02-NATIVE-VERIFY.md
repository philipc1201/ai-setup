# 原生驗收

現行路線更新：2026-10-01；Cursor 已退出，不再有 Cursor 安裝／驗收步驟。分開記錄 source/config、files installed、native discovery、behavior、end-to-end，唔用同一個 PASS 代替全部。

1. Codex 新 session：保留 Philip 起手揀嘅 Astra／GPT-6.1 Sol 同 effort。可見 pw-worker=Luna/high、pw-worker-sol=GPT-6.1 Sol/medium、pw-reviewer=Astra/high；未指定模型嘅普通 child 預設 Luna/high。新派工不得回落 GPT-5.6。核實角色成功調用同實際模型，唔只看檔案。
2. Claude Code：核實版本至少 2.1.284（本機 2026-10-01 核實為 2.1.285）、現有訂閱登入同 CLAUDE.md import。Philip 可直接用 Fable5.1 或 Opus5.5；Sonnet5.5/medium worker，reviewer inherit/high。Opus 無 Fable quota 前置條件；主線 effort 保留 picker。
3. Antigravity（按需）：確認 GEMINI.md、用戶選定 Gemini high、訂閱登入及工具權限。唔虛構 pw roles；models 清單同空白 SUCCESS 均唔係工作成功證明。
4. Global personal skill 仍只有 grilling；catalog 係按需來源，唔將 plugin／平台內建能力計入個人 global 數量。保留既有明確叫用證據及限制。
5. 一個代表性 bounded writer task、一個有已知答案嘅查找任務，可驗新模型基本派工。核對 protected files、實際結果、角色／模型回報及權限；唔把一次測試稱為全面質素排名。
6. 可選跨平台路線：Claude lead → Astra review／Luna worker；Codex lead → Fable5.1 review／Sonnet5.5 worker。凍結來源、交清檔案 ownership、用隔離 checkout、由原主線整合。只分享已授權範圍；未實跑嘅新版本路線列為待驗，舊實測保留原日期。

最新結果見 [RESET-STATUS.md](docs/RESET-STATUS.md) 及 [本次模型更新](docs/MODEL-ROUTING-2026-10-01.md)。GED 屬獨立客戶項目，唔作今次模型升級嘅資料交接包。
