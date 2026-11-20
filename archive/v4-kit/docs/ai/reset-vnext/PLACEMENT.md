# Skills、agents 與 catalog：候選分工

既有 `config/registry.json`、`docs/SKILL-MATRIX.csv` 同已部署 catalog 繼續係來源；此文件及 `scope-proposal.json` 只記擬議變更，唔另建第二套可執行 catalog。

## Global 個人方法

Global instructions 放跨項目都成立嘅偏好、授權、費用／模型及驗證底線；global skills 放經常跨 repo 重用嘅方法。可被發現唔等於每次完整讀取，repo skills 亦只在相關任務啟動。

撤回四個上限。v0.2 建議保留十個方法入口：`grilling`、`brainstorming`、`writing-plans`、`systematic-debugging`、`test-driven-development`、`verification-before-completion`、`requesting-code-review`、`receiving-code-review`、`dispatching-parallel-agents`、`using-git-worktrees`。逐項理由、使用／不使用條件在 [審閱表](SKILL-SCOPE-REVIEW.md)。觸發條件屬候選，原始 SKILL.md 保持原樣。

其餘十一個入口留 catalog 按需，其中 `evidence-ledger`、`release-gate`、`writing-skills` 適合再選到相應 repo；`grill-me` 只係手動 alias，唔係額外訪談能力。沒有使用頻率量度，所以不把這份分組稱為最佳配置。

Catalog 同 global／repo 唔互斥：catalog 管來源、版本、適用條件；global／repo 管使用範圍。現有 kit 有硬編碼分類行為：`activate-core` 處理 15 個 global-method，bootstrap 處理 6 個 global-control；不能只搬資料夾、保留舊安裝器，亦不能先移除其仍然依賴嘅控制器。候選 JSON 唔會改動 registry 或 runtime。

## Repo／catalog

| 類別 | 選法 |
|---|---|
| UI style | `frontend-design`、`impeccable`、`hallmark`、`emil-design-eng`、`gpt-taste`、專門風格等留 catalog；repo 按畫面／phase 選一個 lead，保留原上游內容 |
| 中文與品牌 | `zh-hk-copy-craft`、`social-visual-production` 及該 repo 字體／版面規格；唔再新增被禁止嘅舊技能 |
| 技術棧與整合 | React／Next.js、Cloudflare、資料庫 migration、付款串接等按真實 stack 選；React 兩項目前 index 仍係 NOT_FETCHED，唔當已可裝 |
| 測試與交付 | `webapp-testing`、technical SEO、效能、accessibility 按實際驗收 phase 選；repo 記真實啟動／build／test 命令 |
| Marketing／SEO | 依任務選 `copywriting`、`copy-editing`、`social`、`ads`、`ad-creative`、`seo-audit`／technical `seo` 等，唔全部一起啟動 |
| Video | `reels-cut`／相關剪輯 leaves／HyperFrames 由該影片 project 選；保留媒體及權利驗收 |
| 數據／trading | 數據格式、清洗、回測重現與結果檢查留相應 repo；本次未找到／核准專用 trading skill，先用項目規格及測試，不虛構現成能力 |
| Security | 通用原則可在 global；具體 threat model、掃描設定、身份／API 測試跟 repo 與風險選 |
| 平台能力 | OpenAI Docs、文件／試算表／圖片／Adobe／browser 等按平台提供；唔把所有 plugin cache 中嘅檔案視為 active |

產品事實放 `PROJECT.md`，品牌資料放 brand 文件，重複操作方法才做 skill；可機械檢查嘅要求落到腳本／tests。資料與方法分開，避免把一個客戶嘅內容變成 global。

SkillsLLM 作搜尋入口；來源審查、SHA、license、scripts、network／permissions 仍以真正上游為準。不能因網站 badge 或「最新」就直接安裝。TypeSafe 與 vibe-coding-cn 本輪不安裝。

## 平台路徑同重複來源

Codex repo 用 `.agents/skills/`；Claude 用 `.claude/skills/`。Cursor 同時支援 `.agents/skills/` 同多個兼容路徑，故唔應無條件再複製一份到 `.cursor/skills/`。保持一份已審 source，由明確安裝計劃產生必要平台副本，再在 native skill list 查實。

Codex 同名 skills 可同時出現；Claude 同名 personal skill 可能優先過 project，plugin 名稱有 namespace。故任何專項 skills 搬到 repo 前要處理實際 active global／plugin 嘅重疊，唔單靠把檔案放入 repo。[Codex skills](https://learn.chatgpt.com/docs/build-skills)、[Claude skills](https://code.claude.com/docs/en/skills)、[Cursor skills](https://cursor.com/docs/skills)

Antigravity 官方按 2.0／CLI／IDE 分開 skill 路徑；repo `.agents/skills/` 可作共同起點。Global 位置及實際 version 先用 native discovery 查清，唔照舊教學大量複製。官方亦預告舊 Workflows 轉向 Skills，新設計以 Skills 為先。[Agent skills](https://antigravity.google/docs/skills?tab=ide)、[Migration](https://antigravity.google/docs/migration/workflows-to-skills)

## Agents

日常只需要清楚三種職責：主 writer／整合者、bounded worker、只讀 reviewer。Research、design、content 可以係 task 指定職責，唔需要每次都開一個常駐 agent。現有 8 種角色 × 3 平台先保留；待 native coverage 與使用記錄齊備，先決定刪邊啲 adapter，唔把職責精簡冒充已改 runtime。

派工／handoff 每次都要真實來源路徑、用途、baseline、寫入範圍、回傳格式。平台獨有工具工作留喺最適合嘅入口；唔為用盡訂閱而安排無必要交接。

## 搬移前要完成嘅檢查

1. 逐平台選定每個方法嘅唯一預期 provider，保留已審原始來源；唔因同名就當內容一樣。
2. 解決上游 package 依賴、相對引用及 namespace；同包被移走嘅依賴需要明確按需讀取路徑。
3. 更新 installer／bootstrap／worker 投影對 scope 嘅處理，測試重跑不會復活已搬走項目，再同步 registry 與 catalog。
4. 在新 native session 驗證實際發現來源及不重複載入；Codex、Claude、Cursor、Antigravity 各自記結果。
5. 用小修正、bugfix、網站、派工、媒體五類代表工作檢查觸發與成果，再決定移出哪些舊副本。

以上係遷移前置工作，未在本輪執行。現有能力在候選驗證前保留。
