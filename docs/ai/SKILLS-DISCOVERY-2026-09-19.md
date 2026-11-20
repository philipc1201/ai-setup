# 整套 workflow reset：Skills 搜尋與分層建議

版本：v2，2026-09-19（香港時間）。

本稿取代同日較早、偏重網站試點的版本。研究範圍是整套個人 AI workflow：development、網站／工具、圖像、剪片、social media、SEO、資料分析及 algo trading。個別網站只是其中一個驗收案例。

## Philip 先睇呢部分

今次最值得補的能力是：**技能效果評估、長任務狀態／交接、社交趨勢研究、量化研究方法**。設計、marketing、一般開發方法已有不少可重用來源。

| 決定 | 本次建議 |
|---|---|
| Global | 沿用 v0.2 的 10 個通用方法候選，按真正需要觸發；數量不是上限。暫時未有證據支持把新整包設成 global。 |
| Reset 自身 | 優先用現有 skill-creator 評估能力，研究 Context Engineering 的幾個單項，改善來源選擇、觸發及交接。 |
| 新 catalog 候選 | last30days、ML4T、Remotion、UI UX Pro Max、Addy 的個別方法；按實際需求安排審查及 repo 試驗。 |
| 現有 catalog | 重用 marketing、SEO、research、HyperFrames、中文文案及圖片製作能力；先補缺口，避免同用途副本。 |
| 完整 workflow 套件 | ECC、planning-with-files 等保留比較價值；若試，用作替代方案，不同現有整套控制器疊加。 |
| 平台能力 | Codex／Claude 已提供的工具、plugins、文件及媒體能力另列；global 自家 skills 數量不代表全部可用能力。 |

本次是研究與建議，**不是安裝批准或完整安全審查**。沒有執行任何上游 setup、hook、爬蟲、模型 API、交易或發布操作。

## 發現方法及證據界線

- 先讀本機 CATALOG-INDEX.md，再對照 ai-setup2/config/registry.json、現有 scope review 及禁止安裝清單。
- 從 [SkillsLLM 首頁](https://skillsllm.com/) 的熱門／新上架項目開始，再到 GitHub 原作者或官方 repository；另外按工作缺口定向搜尋。
- 本次首頁見到 ECC、Matt Pocock、Superpowers 等；[last30days](https://skillsllm.com/skill/last30days-skill) 及 [planning-with-files](https://skillsllm.com/skill/planning-with-files) 亦有目錄條目。以下不是一張全都聲稱「今日 trending」的排行榜。
- SkillsLLM 混合 skill、技能庫、完整 agent、SDK 及工具。它的 Verified badge、星數與作者 benchmark 均不等於本機可用、授權適合、中文效果好或符合 Philip 的規則。
- 本次讀了 README，並抽讀下列 SKILL.md：skill-creator、context-compression、filesystem-context、multi-agent-patterns、constraint-driven-development、source-driven-development、last30days、ML4T data-leakage／backtest-overfitting。抽讀不等於完整 package、references、scripts、license 審查。
- 上游 main／develop 是可變來源。正式安裝前才固定 SHA、審完整依賴與 license、記錄安裝 lock，再做平台／行為實測。本稿不會把研究候選標成 VERIFIED。
- 本機 index 的 VERIFIED 是既有紀錄；repo registry 中也有來源種子仍標 NOT_FETCHED。兩者不能合併成「本輪已重新驗證所有安裝」。

## 18 組來源：值得保留、研究或試用的地方

「Catalog → repo」指先可發現，再按任務選到特定工作 repo；不是現在已加入 registry 或安裝。

| 來源 | 對整套 workflow 的用途／缺口 | 建議位置與決定 |
|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | 已有規劃、debug、測試、review 方法 | **重用**已審單項；global 方法去重先於新增另一整包 |
| [Matt Pocock skills](https://github.com/mattpocock/skills) | 已有 grilling、research、codebase-design、domain-modeling | grilling 可保留 global；其餘 catalog 按需。它的 plugin 與檔案安裝路線有重複安裝風險 |
| [Anthropic skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) | 比較有／無 skill 的結果、改善觸發，適合每次大模型更新後做小範圍回歸 | **優先重用現有平台入口**，用於 ai-setup2 維護；Codex 系統同名入口與 Anthropic 版本不能只按名字當成同一能力 |
| [Agent Skills for Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering) | 特別看 context-compression、filesystem-context、multi-agent-patterns：狀態保存、按需讀取、交接設計 | **新 catalog 候選，reset 優先研究**；先在 ai-setup2 用，不把全部 memory／自我修改／背景 agent 模組加入 global |
| [planning-with-files](https://github.com/OthmanAdi/planning-with-files) | 持久計劃、進度與 session recovery；另含多平台 hooks 和 completion gate | **替代方案候選**；與現有 writing-plans／handoff 比較後擇一，唔加第二套任務真相來源 |
| [Addy Osmani agent-skills](https://github.com/addyosmani/agent-skills) | constraint-driven-development 設 repo 品質標準；source-driven-development 對照版本與官方文件 | **挑單項研究**，catalog → repo；整包亦含規劃、TDD、review 等重複方法 |
| [Corey Haines marketingskills](https://github.com/coreyhaines31/marketingskills) | 社交內容、廣告素材、內容策略、SEO、分析及文案；不限網站 | **重用現有 catalog**，按品牌／campaign／網站選入 repo；方法同品牌資料分開 |
| [last30days](https://github.com/mvanhorn/last30days-skill) | 近期討論、品牌動態與跨來源研究，直接對應找熱門話題的需要 | **新 catalog 優先審查候選**；先查免 key 的公開來源路線，唔預設全部平台可用 |
| [Apify agent-skills](https://github.com/apify/agent-skills) | 抓取與整理大量公開網站／社交資料的工具入口 | **服務依賴候選，暫緩啟用**；有自己的帳戶與用量條件，現有模型訂閱不可當作已覆蓋 |
| [Remotion 官方 skills](https://github.com/remotion-dev/skills) | React 程式化影片、字幕、時間軸、預覽與 render | **新 catalog 候選**；做影片 repo 時同既有 HyperFrames 比較，按成片需要揀一個引擎 |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 設計系統與文字／responsive 指引 | **Repo 設計候選**；不能把中文 README 當繁中排版驗證 |
| [ML4T skills](https://github.com/ml4t/skills) | 資料洩漏、lookahead、回測過擬合、validation 與研究流程 | **新 catalog 優先候選**，只供量化研究 repo；先選 data-leakage、lookahead-bias、backtest-overfitting 及需要的驗證項 |
| [Graphify](https://github.com/Graphify-Labs/graphify) | 理解較大既有 codebase 與文件關係 | **Catalog 候選**；有接手／依賴分析問題才試，毋須每個 repo 建圖 |
| [Cloudflare security-audit-skill](https://github.com/cloudflare/security-audit-skill) | 專門的安全探索及獨立驗證流程 | **Catalog 後續候選**；先比較現有 Codex Security 的缺口，有安全審查任務才選 |
| [ECC](https://github.com/affaan-m/ECC) | 廣泛 skills、agents、rules、hooks 與研究方法 | **參考庫**；有 selective／no-hooks 路線，不必整包採用；記憶及自動學習功能未獲啟用 |
| [Anthropic Knowledge Work Plugins](https://github.com/anthropics/knowledge-work-plugins) | Claude Cowork／Code 的 marketing、data、productivity 等職能組合 | **Claude 平台候選**；先比對現有 Codex data／documents 等能力，不能假定整個 plugin 跨平台即用 |
| [vibe-coding-cn](https://github.com/tradecatlabs/vibe-coding-cn) | 教材、成熟能力重用、任務記錄、auto-skill／auto-tmux 參考 | **方法參考**；不是一個通用跨平台控制器，暫不安裝整套 |
| [TypeSafe 官方 skill](https://docs.typesafe.ai/agent-skill) | 教 agent 使用其分類／評分 API | **有集成需要的 repo 才用**；已有 account 不等於這次批准 API 調用或費用 |

## 幾項會改變選擇的發現

### Reset 本身先改善「有冇用到、用咗有冇好咗」

[skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md) 提供測試提示、結果比較及觸發改善方法。這比再加一個總指揮更貼近 Philip 目前的問題：裝好不代表被正確載入，也不代表新模型仍需要同樣提示。

建議每次模型大更新，用少量已知任務比較現有方法、原生做法及一個候選；看結果、返工、漏要求、耗時與額外輪數。這是下一階段驗收設計，今次沒有跑 A/B，亦不把一次輸出當穩定效果證明。

[context-compression](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/main/skills/context-compression/SKILL.md) 的結構化交接與 [filesystem-context](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/main/skills/filesystem-context/SKILL.md) 的按需讀取，值得借鏡到既有記錄格式。桌面 agent 的壓縮時機／KV cache 未必由使用者控制；skill 不會憑空增加平台控制能力。

[multi-agent-patterns](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/main/skills/multi-agent-patterns/SKILL.md) 可用來比較協作方法，但要以單 agent 基準量度有無幫助。它不是 Codex、Claude、Cursor、Antigravity 的共用 scheduler，也不表示應啟動 swarm。

### last30days 很貼近需要，但應先審有限來源

上游列出部分免 key 來源；TikTok／Instagram 等路線則涉及 ScrapeCreators，X 另有 API／登入 session 等路線。不能把「支援某平台」寫成這台電腦已能完整抓取該平台。[來源與成本矩陣](https://github.com/mvanhorn/last30days-skill#bring-your-own-keys)

抽讀到的 [SKILL.md](https://github.com/mvanhorn/last30days-skill/blob/main/skills/last30days/SKILL.md) 約 2,100 行，含強制輸出格式、安裝位置選擇等約束。完整審查要再確認 setup、來源選擇、fallback、Windows 依賴及收集範圍；本次沒有跟隨它的執行指令。

建議先評估「一次、有日期窗口、列清楚實際涵蓋來源」的研究；不從 skill 描述推斷能做全面社交監察，更不把互動量當成銷售效果或所有平台通用的熱門證明。

### 大量廣告／social 資料需要不同層配合

- **收集**：現有瀏覽／搜尋能力；若之後需要大量資料，再評估 Apify 等服務。其 [官方 prerequisite](https://github.com/apify/agent-skills#prerequisites) 包含獨立帳戶／CLI，能否在現有授權及費用範圍內使用須另確認。
- **研究與整理**：research／last30days 類方法，保留日期、出處及來源覆蓋。
- **分類與評分**：TypeSafe 可在資料已收集後，按品牌、題材、hook 或相關性回答結構化問題；這是對其 [Choice／Score／Noul 能力](https://docs.typesafe.ai/introduction) 的應用推論，未經本機驗證。
- **內容製作**：social、ad-creative、copywriting 等配合品牌 repo 的真實資料。

TypeSafe 的 agent skill 是 API 使用知識，不是廣告爬蟲。本次不新增 key、不取用 account credentials、不開付費調用。

### 專門工具包要驗能力，也要驗適用範圍

[Addy 的 README](https://github.com/addyosmani/agent-skills) 指出部分單項安裝不會帶上根目錄共用 references；要審到引用完整才可用。[constraint-driven-development](https://github.com/addyosmani/agent-skills/blob/main/skills/constraint-driven-development/SKILL.md) 的門檻應按 repo 定義；[source-driven-development](https://github.com/addyosmani/agent-skills/blob/main/skills/source-driven-development/SKILL.md) 可參考版本對照方法，毋須把每個小改字都變成研究流程。

ML4T 的 [data-leakage](https://github.com/ml4t/skills/blob/main/concepts/data-leakage/SKILL.md) 及 [backtest-overfitting](https://github.com/ml4t/skills/blob/main/concepts/backtest-overfitting/SKILL.md) 確有研究方法內容，但部分經驗門檻不可當通用判定公式。先以有已知錯誤的研究樣本驗證；不把整包中的 live-trading 納入 reset 預設。

Graphify 的 README 分開純程式本機處理與文件的模型處理路線；query logging 的不同段落亦有預設值矛盾，需看固定版本源碼。Cloudflare 安全 skill 需要特定驗證／隔離條件，不能只靠 worktree 聲稱符合。[Graphify](https://github.com/Graphify-Labs/graphify#environment-variables)、[Cloudflare](https://github.com/cloudflare/security-audit-skill)

[planning-with-files](https://github.com/OthmanAdi/planning-with-files) 另加 hooks 及完成門檻；應與既有計劃機制做替代比較。ECC 則有較小的安裝路線，可日後逐項比較，不用因為整包大就否定全部內容。

## Global、repo、catalog、平台能力的分工

### Global：通用方法，唔係每次全部讀

沿用 [SKILL-SCOPE-REVIEW v0.2](reset-vnext/SKILL-SCOPE-REVIEW.md) 的 10 個候選：

grilling、brainstorming、writing-plans、systematic-debugging、test-driven-development、verification-before-completion、requesting-code-review、receiving-code-review、dispatching-parallel-agents、using-git-worktrees。

保留係因為 Philip 常用開發＋dispatch；純文案／剪片不因 global 有 TDD 就自動套用。沒有固定四個或十個上限：新方法需跨不同任務重複證明有用、觸發清楚、沒有重複來源，才考慮提升。

新的 context／research 方法先在 catalog 試；若只需一兩句普遍規則，應放簡短協作指引，不為增加 skill 數量而另外包裝。

### Repo：實際工作的規格與選用能力

| 工作類型 | 從 catalog 選用的候選 | 留在 repo 的資料／規則 |
|---|---|---|
| 網站／工具開發 | 一個設計 lead、需要的 framework 及測試 skill | stack、啟動／檢查方法、主要用戶流程、性能及無障礙要求 |
| 品牌／social／廣告 | product-marketing、social、ad-creative、copywriting／copy-editing | 真實品牌主張、語氣、渠道、素材、發布範圍 |
| SEO | seo-audit／ai-seo／技術 seo，按問題選 | URL／內容策略、查詢與流量來源、分析期間、追蹤定義 |
| 圖像／設計 | 現有 imagegen／Adobe 能力配合 social-visual-production；需要時才加設計候選 | 尺寸、中文內容、品牌資產、字體、輸出格式及素材使用範圍 |
| 剪片／動畫 | 現有 reels-cut／HyperFrames；需要時比較 Remotion | 原片、剪輯意圖、字幕／時間軸、聲畫對齊、export 規格 |
| 資料分析 | 現有 data-analytics／spreadsheets；按任務加研究方法 | 資料版本、欄位定義、可重現計算及結論依據 |
| Algo trading | 經審的 ML4T 個別研究方法 | 資料時間、切分、成本／滑點假設、探索次數及樣本外驗證 |
| AI 工具維護 | skill-creator、需要的 context／handoff 方法 | 來源版本、觸發測例、平台記錄、安裝／回復規則 |

Repo 可以係品牌內容、影片或研究工作資料夾，不限有 application code 的 git repository。客戶素材仍留各自項目；ai-setup2 只存通用方法、來源與設定。

### Catalog：可找到、有狀態、按需使用

建議未來每個候選記錄：用途／觸發、global 或 repo 建議、上游與 SHA、依賴與引用、license、安裝方式、平台、額外服務／費用、來源審查狀態、實際載入狀態、行為驗收及替代對象。

這些是應記錄的欄位建議，今次沒有改 catalog schema／registry。可推薦、已審、已裝、已載入、實測有效要分開。

### 平台能力：另列，唔重複複製

目前 Codex 會話可見 imagegen、Adobe、HyperFrames、data-analytics、文件／試算表、瀏覽器及 security 等平台能力。它們不等於已在每個平台驗證，也不需要再複製進個人 global skills 才計作「有能力」。

Claude Knowledge Work Plugins 可以留作 Claude 原生工作方案，按需要選職能。Antigravity／Cursor 的 skill 相容描述只是來源聲稱；需要在各自平台實際載入與試用後才標成功。

## Agent 與 skills 怎樣配，才不會愈用愈亂

以下是角色選用建議，不建立新 agents、不批准本輪派工：

| 角色／任務 | 應看到的內容 | 交回甚麼 |
|---|---|---|
| 主導者 | 通用方法、當前目標、repo brief、所選階段技能 | 清楚決策、工作範圍、狀態及下一步 |
| 研究者 | research 或已審的來源專用 skill | 出處、日期、事實／推論／未知 |
| 程式 writer | 當前 stack、修改路徑、行為驗收及相關技能 | 修改與檢查證據 |
| 設計／內容 writer | 一個主導方法、品牌資料、中文及輸出要求 | 可檢視成果、引用的真實資料 |
| reviewer | 實際修改基線、驗收標準、需要的專門審查方法 | 具體問題及定位，唔自行改 source |
| 影片／量化專門任務 | 各自 repo 的少量領域方法及資料規格 | 可重現成片／研究結果與未驗證事項 |

預設仍然可以單平台完成。派工在工作可分開時才有價值；跨平台放在明確交接或有用的獨立 review。共用專案時靠寫入責任、可打開的檔案與清楚驗收協作，唔靠每個 agent 都裝全部 skills。

每次真正 dispatch／handoff，接收者讀到的任務都要帶所選 skill 的可開啟路徑及用途。這個要求沿用既有 contract，未新增一套 dispatcher。

## 建議先後次序與最小驗收

| 優先 | 下一步研究／試驗 | 成功應看甚麼 |
|---|---|---|
| 1 | 現有技能去重、用 skill-creator 方法檢查觸發與有無幫助 | 同一任務少漏要求、少返工；不是只有檔案 checksum |
| 2 | context-compression／filesystem-context 對照現有交接格式 | 新 session 能接續正確目標、檔案、未完成項，無需重問已答資料 |
| 3 | last30days 的有限、免額外憑證來源路線審查 | 真實日期／出處、清楚來源缺口、沒有自動安裝或付費 fallback |
| 4 | 按下一個領域工作選 ML4T、Remotion、UI UX Pro Max 或 Addy 單項 | 能改善該領域的真實交付；未用到的留 catalog |
| 後續 | Graphify、Cloudflare、Apify、TypeSafe 或完整替代 workflow | 有具體缺口、合理成本，才做對照 |

中文驗收會按工作分開：網站看真實渲染與換行，圖片看中文字形與尺寸，影片看字幕語意及時間，social 看香港用語與事實保留。已有某款設計 skill 不能替代所有中文驗收。

vibe-coding-cn 今次最值得借用的仍是 [〈拼好碼〉](https://github.com/tradecatlabs/vibe-coding-cn/blob/develop/docs/concepts/glue-coding.md)：先評估成熟能力，再寫必要整合。auto-tmux 的 Windows、權限與桌面協作仍未驗，詳見 [既有研究](reset-vnext/VIBE-CODING-TAKEAWAYS.md)。

## 本輪交付狀態

完成：擴至全 workflow 的來源搜尋、逐類推薦、現有能力對照、位置／成本條件／驗收方向整理。

未做：新來源完整安裝審查、固定 SHA 安裝 lock、新模型行為 A/B、跨平台實測、runtime 搬移或 memory 清理。上一版 global 分層提案仍未部署。

只更新本研究 MD；修改前保留舊版本備份。沒有安裝、啟用、建立 agent、提交或推送。

