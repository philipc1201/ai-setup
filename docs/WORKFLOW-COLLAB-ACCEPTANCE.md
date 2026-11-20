# Workflow reset／協作驗收 — 2026-09-20
本輪設定重整已落地；假資料協作試驗已完成。GED 真實網站未開始製作，不能把本次示範當作 GED 交付驗收。

## 目前設定
你起手揀嘅 model／effort 優先，主 session 不再固定 Astra/max；Claude 可以直接 Fable 5.1 或 Opus 5 起手，毋須先耗盡 Fable。Claude pw-reviewer 跟當前主模型，預設 high；普通 Terra／Sonnet worker 預設 medium。這些 worker／reviewer defaults 不會改你的主對話 picker。

個人 global skill 由十個減至 grilling 一個；其餘九份長程序方法原文、來源及備份仍在 catalog。原生規劃、debug、測試、review、隔離和派工保留在短工作約定。原因是來源含強制批准、commit、刪碼重寫、重複測試或失去隔離等衝突，而不是減少可用能力。Catalog 仍有 121 項（1 global／110 按需／6 legacy／4 registry 禁止項）；工具型與 system skills 另計。

Codex 新 skills/list：24 enabled、個人只有 grilling、0 discovery errors。Claude 新 session 載入 grilling 及 pw-worker／pw-reviewer。四平台規則已同步，23 個受管理檔核對一致，重跑 0 改動。89 個被替換／封存檔先做原樣備份，沒有改寫 upstream。

## 真正跑過甚麼
| 項目 | 結果 |
|---|---|
| 兩個 Codex writer | 指定 Terra/medium，各自獨立副本，只改 enquiry.mjs／events.mjs；未共用寫入 checkout |
| 主線整合 | 逐份審查和整合；protected 原文及 baseline 之後加入的 user note 都保留 |
| 原生 Git 衝突演練 | 原始版本 patch check 成功；另一 writer 改過後 apply 拒絕，保留後來修改，無 kit／commit 依賴 |
| 功能測試 | 12/12 pass；原本 runner 因子程序 spawn EPERM 被擋，使用 test-isolation=none 跑同一測試；沒有冒充 baseline RED |
| 瀏覽器 | 390／1440、英／繁中實際操作，共 43 assertions pass；四張輸出已目視；沒有頁面錯誤或外站請求 |
| Claude 跨平台只讀 review | Max／Opus 5/high，真正呼叫一次 pw-reviewer；父、子訊息均有 claude-opus-5 model 欄；沒有 invocation model override／permission denial／改檔 |
| 新 context 接手 | 新 Claude 程序按 CURRENT 讀回目標、已做事項和下一步；不代表所有長期 session／memory resume 已驗 |
| 設定維護 | 修正 Windows atomic replace 有限重試後 22 pass、1 symlink skip；獨立 review 找到 test runner 次序問題，修正後直接入口 11 pass、1 skip |

瀏覽器實際驗咗 navigation、英文／繁中搜尋、類型交集、空結果、語言切換保留輸入、空白／無效／有效查詢、首個錯誤焦點及鍵盤送出。查詢只作本機示範，沒有送真訊息。這不是完整 WCAG 或 screen-reader 認證。

## 跨平台 review 有用，但仍要主 agent 判斷
13 檔交接包全部是虛構 HTML/CSS/JS、測試、合約和 checkpoint，沒有客戶 PDF／圖片／憑證。整輪約 331.9 秒。CLI 的 costUSD 是 list-price telemetry，不用來推算訂閱實際收費。

Reviewer 找到刻意放在獨立 variant-a 的 innerHTML 缺陷，也正確認出 variant-b 的 textContent 安全版本。主 agent 用實際瀏覽器 DOM 驗證：前者把文字解讀成元素，後者保留原文。兩個 variant 都沒有被 app 載入；這不是已上線網站漏洞。

其餘意見已分辨：標題與按鈕同名、未使用 CSS 不是今次合約缺陷；不支援語言 fr 會出空白標題，屬目前只接受 en／zh 呼叫以外的限制，並非 reviewer 所說的 undefined 字串；Safari/VoiceOver 懷疑未經該平台實測，沒有當作已證實問題。本輪沒有驗到合約內需要修正的 blocking app defect。

原始工具紀錄另驗到 28 次 Read，以及一次 Bash、一次 Glob 嘗試。Bash 只是想列目錄，但仍超出「不執行指令」要求；兩次都由平台回覆 disabled，完全沒有執行。這證明只讀工具邊界守住，不代表 prompt 遵循完美；permission_denials 空陣列亦不等於零工具錯誤。

Reviewer 因父程序 tool allowlist 只剩 Read，未能列舉全部檔案，也沒有獨立重跑瀏覽器／保護檔檢查；那些由主 agent 驗證。將來需要列舉時，交接應明確提供 manifest 並允許 Read/Glob/Grep。實際 effort 仍只驗到選擇／配置，不能用 thinking tokens 冒充 provider effort 證明。

## 四平台狀態
- Codex：新載入、兩個原生 worker 子任務及整合已驗；此次用內建 worker role，並非直接呼叫已安裝 pw-worker adapter。
- Claude：新載入及實際 pw-reviewer／Opus 繼承路線已驗。
- Cursor：你提供的第二步 JSON 修改已獨立核對；今次沒有新的第一步答案，較早角色發現保留歷史身分。
- Antigravity：你提供的政策回答與 JSON 修改已核對；沒有 pw-* 是預期，未部署那些角色。Gemini 3.8 Flash (High) 是你提供的 UI 選擇，Google 帳戶／provider 執行未獨立核實。
- 最新 picker／skill placement 改動未再要求你重跑 Cursor／Antigravity UI；檔案同步與之前行為證據分開記。

## 下一階段
用 GED 的真實小切片再驗：實際中英文內容、案例歸屬、responsive、查詢流程、repo skills。GED 是 L Concept sub-brand，英文預設／中英雙語、目標政府與公營大型活動客戶，這些已決定的事不重問。需要交另一 provider 的客戶素材，先準備具體資料包，按當次授權處理。

本次證明協作路徑可行，尚未證明比單 agent 快或更好；不要為了使用所有訂閱而每件事跨平台。單平台先完成，需要另一觀點或能力才加一次有界線覆核。

證據：[機讀摘要](WORKFLOW-COLLAB-EVIDENCE-2026-09-20.json)。本機完整 synthetic source／原始結果／截圖保留在 C:/Users/phili/.ai-dev-workflow/live-evidence/workflow-collab-20260920；沒有把私人 backup／憑證加入 repo。日常用法見 [短版指引](WORKFLOW-GUIDE.md)，完整盤點見 [參考手冊](WORKFLOW-REFERENCE.md)。
