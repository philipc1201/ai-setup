# Repo 設定模板 — 候選

此檔係模板說明，唔自動當本 repo 生效 AGENTS.md；每個正式 project 要填寫下列真實資料，唔虛構已測命令。

## 所有 project 共用嘅短入口

- 一份 `PROJECT.md` 記錄產品目標、使用者、保護事實、技術／素材／資料来源、驗收及當前決定。
- 一份 `docs/ai/CURRENT.md` 記錄目前 baseline、完成／未完成、下一步與證據位置；唔複製全部聊天。
- Codex `AGENTS.md`、Claude `CLAUDE.md`、Cursor／Antigravity 專用 rule 只放平台差異及指向共用文件嘅指引。普通 Markdown link 唔保證平台自動 import；native session 必須實際讀取確認。
- 每次 phase 只記本次用到嘅 skills、writer、reviewer 及驗收；模型／availability 喺執行時核實，唔寫死過往 quota 當永久限制。

## 網站／工具開發

`PROJECT.md` 列出經實跑嘅啟動、測試及 build 命令，資料保存方式，重要 user flows。Behavior code 用有意義嘅 regression。UI 新功能除 unit tests 外，要真實點擊導航、操作表單及查看錯誤／空結果。

Brand／style 放 `docs/design/`：品牌事實、可用字體與授權、色彩、內容密度、圖片規格、繁中排版及參考畫面。一個 design lead；另選 coding／QA 方法。用已審來源且固定版本嘅 repo skills；發現同名 plugin 先核對實際載入來源。

中文驗收：`lang="zh-HK"`、系統或已授權中文字體、完整長標題、合理標點換行、中文／英文／數字混排；測 375px 同桌面。所有控制項有 label、可鍵盤到達、可見 focus；不因「冇 overflow」而宣稱完整 a11y 通過。

## 其他領域只加所需部分

| 領域 | Repo 專用資料及驗收 |
|---|---|
| 社交內容／圖片 | 品牌事實、語氣、受眾、平台尺寸、安全區、素材權利、文案校對及輸出圖 |
| 剪片 | 原片索引、已批准剪輯意圖、字幕／繁中規格、音訊及 export profile；實看／實聽成片 |
| SEO | 真實網址、受眾、頁面目標、證據來源、technical／content 分工及量度期間 |
| 品牌廣告／熱話 | 合法可用來源、採集日期、語言／地區、互動指標定義；資料收集與分類分開 |
| Algo trading | 可重現資料版本、成本／滑價假設、時間切分、回測／paper evidence；live credentials、接駁及落盤另作具體授權 |

TypeSafe 只可於已批准嘅獨立試驗分析／分類文本；不能把供應商 confidence 當真確性或批准。風格技能唔替代品牌事實，SEO 技能唔替代新鮮資料，回測結果唔等於收益保證。
