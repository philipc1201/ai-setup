# 下一個可實作改動：只讀 reviewer 入口

狀態：設計已具體化；正式 kit reviewer command 尚未實作。第一輪 pilot 用一次性受限 CLI 已證明交接可行。

推薦在現有 kit 加獨立 read-only reviewer 入口，重用 authorize、資料政策、有限 timeout、native process、記錄及 post-check；唔把 reviewer 偽裝成 isolated writer。暫不重寫 orchestrator。

使用者流程只有：主 agent 準備可 review 成果 → 指出哪些資料送去哪個平台 → 在已有授權範圍內 review → 回傳 findings → 原 writer 修正及 fresh acceptance。

最小接口應分兩步：prepare 產生固定資料包、完整檔案清單／SHA、技能路徑及版本；run 只處理具體批准嘅 hash。預設 preview，只有明確 execute 才啟動模型。變更資料包要重新檢查批准範圍，舊 receipt 不繼承新內容。

首個原生 adapter 只做本輪已驗證嘅 Claude Fable／high Max 路線，Read／Glob／Grep、無 MCP、有限 turn／時間、輸出留獨立目錄；無寫入工具。主 writer 先停止修改同一批文件，review 前後核對來源。模型拒絕／auth／政策拒絕停止；模型 mismatch、timeout、非 JSON、實際 read 超範圍、來源或包漂移各自有明確狀態。

離線測試應檢查：未批准不啟動、hash／baseline 不同不啟動、timeout/cancel 可結束、source mutation 不算 PASS、錯誤模型不能被 success exit 掩蓋、tool calls 與 declared skills 可追溯、sensitive payload 不被 logs 擴散。合成測試過後，先做一輪具體批准嘅新 native packet 測試。

留未來：Codex 作 child reviewer、Cursor／Antigravity adapter、多 writer 合併、排程、自動掃 social data、TypeSafe API。唔把佢哋寫成現成支援。

成本：離線測試不呼叫模型。Native acceptance 原則一個正式 review round，修正後先用本機驗收；只有新問題需要獨立判斷先再開 round。CLI list-price estimate、實際訂閱扣額同人工介入分開記錄。
