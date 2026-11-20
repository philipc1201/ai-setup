# Philip AI workflow v4

**直接用 Codex／Claude 原生平台做事；主 agent 按需要派工，負責重要決定同整合。** 唯一設定來源：ai-setup2。

先睇 [日常使用指南](docs/WORKFLOW-GUIDE.md)。想睇完整設計、kit 去留及各類工作安排，睇 [完整 workflow 計劃](docs/WORKFLOW-PLAN.md) 開頭「先讀呢一頁」。唔需要由頭讀完成個 catalog。

- [最新驗收狀態](docs/RESET-STATUS.md)
- [完整 skills／catalog／agents 參考](docs/WORKFLOW-REFERENCE.md)
- [共享全局規則](templates/GLOBAL-AGENTS.md)
- [Skills 放置原則與用途](docs/SKILL-PLACEMENT.md)
- [模型／帳戶設定](config/account-plan.json)
- [官方依據與版本限制](docs/OFFICIAL-BASIS.md)
- [Skills 比較與手動叫用結果](docs/SKILL-METHOD-TRIALS-2026-09-20.md)
- [早期 kit 精簡證據（歷史）](docs/MAINTENANCE-EVIDENCE.json)
- [v3 歷史資料用途](docs/LEGACY-V3.md)

日常以 Codex／Claude 為主；Antigravity 有具體用途時按需加入。Cursor 已退出受管理 workflow，詳見 [退出紀錄](docs/CURSOR-RETIREMENT-2026-10-01.md)。開工、交接、派工唔需要 kit 指令；影片工具按素材、輸出同修改需要選擇。

只在修改設定時，於本 source 使用 `workflow.py preview / apply / rollback / doctor / verify-package / activate`。`activate` 係已有、已審核 catalog source 的 repo 安裝預覽；不是新來源安裝器。

`catalog / init / handoff` 程式命令已退役。Runtime 的 81 個受管理 kit／helper 檔案已作可回復封存；共享規則、catalog、venv、既有備份與 evidence 保留。未知檔案沒有刪除。

Source backups: `.local-backups/`（git ignored）。Runtime backups: `~/.ai-dev-workflow/.local-backups/`。沒有 commit／push。
