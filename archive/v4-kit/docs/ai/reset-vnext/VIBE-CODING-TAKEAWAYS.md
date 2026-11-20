# vibe-coding-cn：可借用內容與取捨

研究日期：2026-09-19。狀態：參考研究，未安裝、未做整包安全／license 審核，沒有 native／行為驗證。SkillsLLM 係發現入口；以下以已讀 GitHub 上游入口為依據。連結使用 develop，屬可變研究來源；若要安裝，另需固定 SHA 及完整來源審查。

## 給 Philip 嘅選讀

只想讀一篇：先讀 [〈拼好碼〉](https://github.com/tradecatlabs/vibe-coding-cn/blob/develop/docs/concepts/glue-coding.md)。佢提出先找成熟能力，再評估接入同維護成本，最後做必要整合。今次 reset 可用作檢查：自製 dispatcher、memory 或 routing 是否仍有原生工具補唔到嘅價值。這是採用原則，不是所有自建工具都必須刪除。

## 借用方式

| 上游內容 | 本次建議 | 放邊 |
|---|---|---|
| 先評估可重用能力 | 新增工具層前，比對原生功能、相容、成本、可替換性 | 架構決定／計劃；唔為每個 typo 開研究 |
| 目標、修改、驗證、差異檢查 | 一份簡短任務記錄交代成果、驗收、狀態、下一步 | Repo CURRENT／task 記錄 |
| auto-skill 嘅觸發、邊界、例子及 references 結構 | 改善自家技能可讀性；按需選既有 skill-creator | ai-setup2／catalog 維護工作 |
| auto-tmux 嘅任務狀態、owner、鎖及結果記錄 | 借鏡 dispatch 可見性；與現有 kit 比對後才考慮工具引入 | Catalog 研究候選 |

[上游開發流程](https://github.com/tradecatlabs/vibe-coding-cn/blob/develop/docs/workflow/development-process.md) 有作者 repo 專用嘅 make test、commit、push develop 等預設；只借任務推進方法，不照搬操作權限或命令。

## 兩個真正技能入口

[`auto-skill`](https://github.com/tradecatlabs/vibe-coding-cn/blob/develop/skills/auto-skill/SKILL.md) 由資料整理 reusable skill，包含觸發、邊界、references 與 validator 思路，亦依賴 Skill Seekers／submodule／scripts。與既有 skill-creator 有重疊，暫時不建議多裝一套；如有新資料轉技能需求，再比較結果與成本。

[`auto-tmux`](https://github.com/tradecatlabs/vibe-coding-cn/blob/develop/skills/auto-tmux/SKILL.md) 列有多終端讀寫、任務隊列、file locks、狀態、commander／worker／reviewer 模板與報告；不只係顯示多個 terminal。它依賴 tmux／Bash，文件亦有自動回覆確認提示嘅範例。尚未驗證符合 Philip 嘅人工授權界線及 Windows 環境，更沒有證據可直接統一控制 Codex／Cursor／Antigravity 桌面任務。故保留研究候選，不作新 workflow 核心。

上游 [skills 目錄](https://github.com/tradecatlabs/vibe-coding-cn/blob/develop/skills/README.md) 主要保留 auto-skill、auto-tmux 同官方 skills 入口。整個 vibe-coding-cn 係中文教材／資源庫，並非裝一個技能就得到完整跨平台協作。

## 下一步取捨

本次吸收方法，不安裝整套。先把現有日常單平台＋dispatch 嘅來源、觸發及狀態交接做清楚；只有真實任務顯示原生工具不足，才對 auto-tmux 等候選做完整審核及隔離試驗。Fresh reviewer 可在同平台另一個獨立 context；跨平台係可選分工，不係獨立 review 必要條件（此句是本次工作流建議）。
