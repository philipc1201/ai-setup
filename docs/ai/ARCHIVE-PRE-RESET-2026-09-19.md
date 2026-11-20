# AI workflow reset 前參考冊 — 2026-09-19

呢份文件保存 Philip 喺重新設計 Codex、Claude、Cursor workflow 前嘅 **skill library、catalog、agent 定義、agent–skill 配搭、部署差異，以及新 flow 研究起點**。可獨立交畀下一個 task 參考。

**本輪交付係盤點與研究。未清除 memory、未安裝／移除 skills、未改 agent 或全域設定、未呼叫 TypeSafe API、未 commit／push。** 下文「建議」均未變成新政策。`VERIFIED` 等舊紀錄值按原樣保存，唔代表今輪重新做過來源審計或行為驗收。

呢份係可追溯嘅參考快照，**唔係完整可還原備份**：保留名稱、用途、版本、來源、路徑、指紋及配搭；唔內嵌全部第三方原始碼、私人對話、memory 內容或憑證。若之後要刪除 deployment directories，必須先另外完成可還原備份。

## 1. 閱讀方法與範圍

- **事實**：本機讀取、設定欄位、來源紀錄、官方文件支持嘅內容。
- **推論／建議**：根據以上資料對下一套 flow 作嘅判斷；未做實驗嘅效果唔寫成事實。
- **未核實**：帳戶即時額度、Claude／Cursor 今輪 native discovery、全部 skills 行為、中文畫面品質，以及 TypeSafe 實際效益。

今輪涵蓋目前 repo、安裝中 workflow kit、三平台個人 skills／agents、plugin cache，以及 catalog 指向嘅來源 metadata。無掃描所有客戶 repo；project-resident skill 只記 catalog 所載位置，無讀取其專案內容。對 memory 只盤點存在位置同數量，無抽取內容。

請分清三件事：**有檔案／有 cache、已被設定啟用、目前 task 真正可見可用**。三者唔等價；平台可能即時更新 plugin，亦可能同時顯示兩個同名 skill。

## 2. 最影響今次 reset 嘅發現

1. **來源有兩代。** 此 repo `ai-setup` 保留舊 v3 library、15 個 agent 定義及預載配搭；已部署 kit 係 `3.2.3`，bootstrap 指向 `ai-setup2`。兩邊 Git 基線見附錄。按目前 repo 規則，本 repo 仍被宣告為 source of truth；呢個來源歸屬差異要喺重建前決定，唔可以將舊 manifest 當作現行部署。
2. **現行係 8 個角色 × 3 個平台。** `pw-*` adapters 全部預設只讀，連 `pw-isolated-code-worker` 都一樣；實際寫入另經隔離 runner／native worktree contract。角色名有 worker 唔等於已取得寫權。
3. **新角色冇固定預載整包 skills。** 現行 adapter 明文按 phase 選 skills；舊 `AGENT-SKILL-MATRIX.csv` 只代表舊方案。下一次 dispatch 必須將該 phase 使用嘅可開啟 skill 路徑直接放入交畀 agent 嘅指示。
4. **catalog 同平台內建項目唔同步。** 例如 catalog 對 `openai-docs` 記 `NOT_FETCHED`，但 Codex 系統副本實際存在而且今輪可用；唔應為咗令 catalog 顯示「已裝」再安裝一份。
5. **存在多份同名方法。** 受管理 global skills 同多個 Superpowers plugin cache 有重疊；目前 task 亦明示有 unprefixed 同 `superpowers:*` 兩條路。關閉某一個 plugin ID 唔代表所有供應來源都關閉。
6. **重跑期間真的有版本變更。** Codex Chrome DevTools cache 由 `1.8.0` 變成 `1.9.0`，新增 `cookie-debugging`；remote Superpowers 由 `6.3.0` 變成 `6.4.1`，新增 `diagnosing-superpowers`。呢啲更新唔係本 task 執行；附錄使用第二輪盤點。
7. **有政策衝突要保留。** 現行 catalog 列 `gpt-taste` 為已核對來源；本 repo `DO-NOT-INSTALL.md` 仍禁止安裝。今輪保留兩邊事實，冇解除禁令。Impeccable catalog 版本亦有既有高風險執行紀錄，唔能夠因為 `VERIFIED` 就自動 promote。
8. **舊 source 有兩項 frontmatter 問題。** `website-production-flow`、`zh-hant-register` 嘅 description 使用未加引號嘅 `: `，標準 YAML parser 解析失敗。今輪只記錄，未修檔；兩項都唔喺目前 21 項共用 global deployment 內。

## 3. 官方更新對新 flow 嘅影響

### GPT-6 Astra

OpenAI 2026-09-11 嘅文章建議重新檢查 skill descriptions、`AGENTS.md` 同舊任務 prompts：保持觸發條件窄、減少一開始載入嘅描述、按需要讀 references，避免舊模型時代嘅固定步驟過度限制新模型。呢點支持你趁大模型更新做整理，但唔支持無差別清空已核實嘅專案事實。[Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)

現行 model guide 特別提到 Astra 可能過早追問、對 skill 指示更敏感、delegation 未必自行發生、細改動可能驗證過多。建議新提示清楚交代已授權範圍內持續完成、何時真係需要問、何時派子 agent、驗證做到幾多先足夠。呢啲係行為校準，唔係越多硬規則越好。[GPT-6 Astra model guidance](https://developers.openai.com/api/docs/guides/latest-model#prompting-best-practices)

Codex skills 用 progressive disclosure，但初始名稱／描述清單仍有 context 預算，太多會縮短描述甚至省略項目。同名 skills 唔會自動合併。下一版應該只有一份主要供應來源，repo 用到先帶入領域 skills。[Build skills](https://learn.chatgpt.com/docs/build-skills)

### Claude Fable 5.1

Fable 5.1 專屬 prompting guide 涵蓋工作中進度說明、合併獨立 tool calls、減少已授權工作中途停低，以及 compaction 保留目標、決定、限制同未完成工作。建議只抽取適合 Philip 互動方式嘅小段指示；唔直接照搬「使用者唔會即時觀看」之類唔符合當前場景嘅前提。[Prompting Claude Fable 5.1](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1)

官方 model overview 將 Fable 5.1 定位於困難推理同長程 agent 工作，亦建議一般 workload 先考慮 Opus 5。呢個係供應商使用建議，唔等於你嘅 Max 帳戶當下有足夠 Fable 額度；亦唔會自動覆蓋你已決定嘅模型政策。[Fable 5.1 overview](https://platform.claude.com/docs/en/models/fable-5-1/overview)

API migration 有工具強制選擇、thinking blocks 同歷史修改等相容性變化；由 Claude Code 管理嘅對話同自建 API harness 要分開看。今次先保留為日後寫 adapter 時嘅參考，唔因為讀咗 API 文件就改用 API billing。[Fable 5.1 migration guide](https://platform.claude.com/docs/en/models/fable-5-1/migration-guide)

Claude Code 官方建議精簡 `CLAUDE.md`、提供可執行嘅完成標準、按複雜程度計劃，同用新 context 做獨立 review。唔需要每個小改字都開完整流程。[Claude Code best practices](https://code.claude.com/docs/en/best-practices)

### 跨模型共同原則 — 本報告建議

保留短嘅穩定偏好與權限界線；project facts 放 repo；模型特有修正放小型平台補充指示；重複程序先做窄 scope skill；可以由程式明確驗證嘅事用程式驗證。每次大模型更新做一次有代表性嘅比較，再決定刪除邊條 workaround，唔靠「模型新咗應該得」判斷。

## 4. Global、repo、catalog 同 plugin 應點分

以下係下一版建議，未執行安裝或刪減。

| 層 | 適合內容 | 建議做法 |
| --- | --- | --- |
| Global instructions | 香港繁中、事實／推論分離、誠實回報、訂閱與授權底線 | 短而穩定，唔擺完整開發教科書或全部角色表 |
| Global skills | 經常跨 repo 使用嘅 debugging、verification、按需 grilling／planning | 留少量、觸發清晰；其餘方法可保留 catalog，唔必須每次出現 |
| Repo skills | 視覺風格、中文排版、框架、品牌文案、SEO、影片、網站驗收 | 該 repo 選定才安裝；同 repo 嘅內容、字體、工具同測試綁定 |
| Catalog | 可搜尋 metadata、來源 SHA、審計狀態、依賴、scope | 保留廣度，但內容唔全部常駐；選中後先讀完整 skill |
| Native/system skills | 官方文件查詢、文件／表格／簡報、平台操作 | 優先用平台副本，避免再複製同功能 skill；平台狀態另外記 |
| Plugins／MCP | 真正需要嘅連接器、瀏覽器或服務工具 | Plugin 唔等於 skill；按用途啟用，唔為咗一個 skill 帶入整套重複控制層 |
| Agent | 需要獨立 context、特定工具界線或獨立判斷嘅角色 | 角色短而明確；任務指定 skills、inputs、output、完成證據 |

**Style skills 全部列為 repo 層候選**：`frontend-design`、`hallmark`、`impeccable`、`emil-design-eng`、`apple-design`、`high-end-visual-design`、`industrial-brutalist-ui`、`minimalist-ui`、`brandkit`、舊 `style-*`。一個 surface／phase 只選一個設計主導來源；其他只在清楚分工下做參考或 review。

安裝順序建議：平台已有能力 → catalog 有已審查版本 → 該 repo 明確揀入 → 有缺口先審新來源。保留完整 folder、license、references／scripts；來源固定 SHA；description 或中文適配由自己嘅 wrapper／repo 指示處理，唔改 upstream 原檔。今輪無 promote，亦無重建已禁止嘅 skills。

## 5. 中文 layout：下一版需要補嘅驗收層

**現況證據**係 Philip 反映 style skills 做中文 layout 較弱；今輪未以相同 brief 對各 skill 做畫面比較，所以唔對任何 skill 宣稱實測勝負。

建議每個中文視覺 repo 都有一份排版規格／測試樣本；有重複需要先將方法抽成 catalog skill。`zh-hk-copy-craft` 處理語言同受保護事實，style skill 處理視覺方向，中文 layout 檢查處理以下項目：

- 實際使用字體包含所需繁中字形；檢查中文字重、中英 baseline、fallback、標點同數字。
- 以真實香港繁中內容決定字級、行高、行長、按鈕寬度及卡片高度；唔靠英文 placeholder 推定。
- 檢查行首／行尾禁則、長標題、括號、全半形混排、英文品牌名與數字；CSS 設定由 render 結果決定，唔全站盲目套同一個斷字規則。
- 以 repo 決定嘅手機／平板／桌面 viewport 加埋 200% zoom 檢查溢出、遮擋、閱讀順序、鍵盤操作同真實導覽點擊。
- 交付比較要固定同一份文案、同一組素材、同一 SHA／served state，同時保存畫面及問題紀錄。

W3C《中文排版需求》可作字形、標點、斷行同中西文混排嘅參考；具體品牌美感仍要用你認可嘅例圖判斷。呢份文件本身唔代表已做過視覺驗收。[中文排版需求](https://www.w3.org/TR/clreq/)

## 6. 點樣令多個 agent 同一個 project 做得順

**建議以單平台做預設，確實有獨立工作先 dispatch；跨平台先從順序 review／handoff 開始。** 多平台本身唔會自動帶來更好協作。

| 模式 | Writer／整合者 | Reviewer | 適合用途 | 代價與尚未證明嘅地方 |
| --- | --- | --- | --- | --- |
| 單平台、單 agent | 同一個主 agent | deterministic checks；重要改動另開 fresh review | 大部分連續、強依賴工作 | 最少協調成本；自身判斷唔算獨立 review |
| 單平台＋dispatch | 一個主 agent；worker 有各自範圍／worktree | fresh subagent 按 pinned diff review | 獨立研究、測試、可分割實作 | 多 agent 會額外耗用同一訂閱；要算整合時間 |
| 跨平台、順序 handoff | 同一時間一個指定 writer | 另一平台按相同證據 review | 第二意見、某平台獨有工具 | 要重新交代 context、確認環境；效果未量度 |
| 跨平台、並行 writers | 每個 writer 一個 branch／worktree；唯一整合者 | 整合後再做完整驗收 | 邊界清楚、幾乎唔碰同一批檔案 | 協調最多；唔建議做新 flow 嘅起步預設 |

官方 Codex 文件建議先將探索、測試、摘要等讀取密集工作交畀子 agent，並提醒多 writer 會增加衝突；Cursor 子 agent 預設共用 parent checkout，需要另外要求隔離。獨立 context 同獨立 working tree 係兩件事。[Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)、[Cursor subagents](https://cursor.com/docs/subagents)、[Cursor worktrees](https://cursor.com/docs/configuration/worktrees)

每份工作卡最少講清：目標與 non-goals、baseline SHA、可寫路徑、禁止碰嘅共用檔、依賴、要讀嘅 skills 絕對路徑、完成標準、輸出／diff 位置、失敗點樣報告、停止條件。主 agent 負責合併結果、處理衝突同跑整合驗收。子 agent 唔自行擴 scope 或再派下一層。

Cross-platform 最有機會幫到你嘅起點係：主平台完成一個可 review 嘅變更 → 第二平台 fresh context 檢查 → 主 writer 修正 → fresh acceptance。唔需要一開始三個平台都同時改檔。

## 7. SkillsLLM 與 vibe-coding-cn

已查看 SkillsLLM 主頁、Recent 排序、你指定嘅詳情頁，以及 `tradecatlabs/vibe-coding-cn` 上游首頁。該 repo 主要係教程、方法、prompts 同工具嘅集合；唔等於一個已完成來源審計、可以整個放入 global skill directory 嘅單一 skill。

值得借鑑嘅部分係固定目標與驗收條件、工作結果由外部證據判斷、重要成果 fresh review，以及先找現有工具。呢啲可以融入你嘅短流程。至於「所有中間層最終都被模型取代」之類說法，屬作者觀點，唔係工程保證；唔應變成全域強制規則。[vibe-coding-cn upstream](https://github.com/tradecatlabs/vibe-coding-cn)

SkillsLLM 個頁同時顯示 `Verified`／`PASSED`，又列出停用 permission prompts 嘅命令警示，網站自己亦話自動掃描唔係安全認證。故此只用作發現入口；安裝前仍然睇原 repo、全部內容、license、scripts、network／permission 行為同固定版本。[SkillsLLM 詳情與掃描](https://skillsllm.com/skill/vibe-coding-cn)

| 候選／類別 | 今輪判斷 | 建議位置 |
| --- | --- | --- |
| `vibe-coding-cn` | 方法參考，唔整套照搬 | 研究書籤 |
| 已有 `grilling`、`research`、`codebase-design` | 現有 catalog 已覆蓋；先用代表任務驗證 | global 按需／repo |
| Superpowers 指定 leaves | 已有；先消除多副本同重複 ceremony | 選一個來源，按任務 |
| `webapp-testing`＋現有 browser tools | 中文畫面／互動驗收比再加風格名稱更直接 | repo QA |
| 中文排版規格與樣本 | 真正值得補嘅缺口；先用 project 文件，未必立即要做 skill | repo；成熟後入 catalog |
| `TypeSafe typesafe-ai` | 有 skill 選擇實驗價值，詳細見下一節 | catalog 候選／獨立試驗 repo |
| Recent 頁嘅 `jev-review`、`EvoOntology`、Stagehand | 只見到目錄候選；未逐一核實來源、成本或效果，唔構成安裝建議 | 暫存候選 |
| 整套 ECC／另一個 agent＋memory framework | 暫無證據能減少你現有控制層；今輪唔建議增加第二套 | 先不選 |

Recent 係目錄新增／排序訊號，唔等於 upstream release 日期或品質。呢輪無聲稱已審查全站五千幾個項目。[SkillsLLM Recent](https://skillsllm.com/?sort=recent)

## 8. TypeSafe AI：對你有冇幫助

**結論：值得列作有邊界嘅試驗候選。最貼近你現時需要嘅係替大型 catalog 建議 skills；唔建議即刻放入每個 task 嘅必經核心。** 今輪只研究，未登入 console、未取 key、未安裝、未發出推理請求。

### 佢實際做乜

TypeSafe 嘅 Jev 接收文字 state 同具體問題，回傳 `Choice`、`Score` 或 `Noul` 結構化判斷。多個問題可以一齊評估，但依賴管理、派 agent、worktrees、retry、整合同權限仍要由你嘅程式或平台負責。因此，佢可以做 routing 嘅一部分，唔會單靠裝 skill 就幫你管理三平台 agents。[Introduction](https://docs.typesafe.ai/introduction)

官方 skill 教 coding agent 點整合 API 同設計問題；支援 Claude plugin、skills.sh 或 manual copy，官方提醒揀一種安裝方法以免重複。今輪讀過 `SKILL.md` 同 repo 入口，但未完成整個 repo 嘅固定 SHA 來源審計，所以無標為安裝通過。[Agent skill](https://docs.typesafe.ai/agent-skill)、[upstream skill](https://github.com/typesafe-ai/skills)

### 最有關嘅官方實驗

`Skill suggestion` cookbook 對 182 個 Hermes skills 做兩階段選擇：先排候選並判斷是否需要 skill，再讀前三名詳情，可以全數拒絕，最後最多建議一個。佢保留 agent 原有判斷。公布嘅 488 個請求用 `jev-1.12`＋`claude-haiku-4-5-20251001`：揀錯 skill 由 16.8% 變 7.3%，唔需要 skill 卻載入由 9.8% 變 4.0%。**呢個係供應商喺該實驗嘅結果，唔係 Astra／Fable、Philip 廣東話 prompt 或你現有 catalog 嘅成效。**[Skill suggestion cookbook](https://docs.typesafe.ai/cookbooks/skill_suggestion)

### 成本、資料同適用限制

- 官方當前 model 頁列 `jev-1.13.0`，文字輸入，US$0.042／百萬 input tokens、output 免費；alias 會隨版本移動。呢個係另行 API 計量，唔係你三個現有 AI 訂閱共用額度。Philip 帳戶嘅免費 credits／限額未核實。[Models](https://docs.typesafe.ai/models)
- 官方話英文係主要訓練語言，其他語言包括 CJK 表現不一。中文／廣東話 task 必須另測；文字輸入亦唔能夠直接判斷 render 後嘅 layout。[Models — language support](https://docs.typesafe.ai/models#language-support)
- `confidence` 反映輸出機率分佈嘅集中程度，唔係結果必然正確，更唔係授權。唔可以用佢自動批准刪 memory、部署、付款、擴權。[Confidence](https://docs.typesafe.ai/confidence)
- 官方列出字面理解、數字精度、多層間接推理、大量無關 context 等限制；計數、SHA、schema、日期排序應留畀程式。[Jev 1.13 jaggedness，2026-09-17 檢視](https://docs.typesafe.ai/model-jaggedness/jev-1.13)
- 官方聲明唔用客戶 requests／responses 訓練，ZDR 為 enterprise 選項；唔能因此假設你新開嘅 account 已係 ZDR。若試驗，先只用虛構／公開 task 同已審查 metadata，唔上傳真實客戶資料或整份 memory。[Legal](https://docs.typesafe.ai/legal)

### 可 review 嘅試驗方案 — 未執行

先做一個只提供建議、唔執行 task 嘅 catalog selector。輸入係公開／虛構任務＋精簡 skill metadata；輸出係 0–3 個候選同「無適合項目」。現行權限、禁止項、platform availability 同 scope filters 先由程式檢查；TypeSafe 唔可以放寬佢哋。

比較三組：A 原生主 agent；B 精簡 catalog＋按需讀詳情；C 同一個 B 再加 TypeSafe 建議。至少涵蓋中文／英文、有 skill／無需 skill、相似名稱、誤觸、禁止安裝、資訊不足等案例；先由 Philip／人手定可接受答案，再量度錯選、漏選、誤觸、所需人工介入、延遲、完整費用。先跑一小組、設定硬 budget，再決定擴大；唔因熱門而全域安裝。

目前「不新增 API keys／不改 API billing」係現行明文規則。你話已開 account 並要求 study，足以做本輪研究，唔等同授權接入 API。若之後決定真測，到時先針對資料範圍同最高費用作一次明確決定；今輪無此依賴所以唔需要停喺等待批准。

## 9. Memory reset 前應保留與分開處理嘅內容

| 類別 | 建議歸宿 | 清理原則 |
| --- | --- | --- |
| 語言、溝通、帳戶／費用、權限偏好 | 短 global instructions | 由 Philip 確認要變先改 |
| 已批准架構、產品事實、品牌／字體、專案決定 | 各自 repo 文件 | 唔因換模型而失去 |
| 模型舊 workaround、已失效額度、重複 router／角色規則 | archive／待移除清單 | 先記來源同替代，再按清單處理 |
| 自動生成嘅 task 記憶／失效工作狀態 | 平台 memory 管理 | 先分類，再審一份明確清理範圍 |
| Conversation history、login、credential、plugin cache | 各自獨立狀態 | 唔同於 memory，唔一併刪除 |

Codex 官方將 local Codex memory 同 ChatGPT web memory 分開；必要規則應留 `AGENTS.md`／repo 文件。今輪本機見到 `memories_1.sqlite`，但文件所述 `~/.codex/memories/` 資料夾不存在；呢個差異唔能證明 memory 無啟用，亦唔係直接改 database 嘅理由。[Codex memories](https://learn.chatgpt.com/docs/customization/memories)

Claude 嘅 `CLAUDE.md`／rules 同 auto memory 屬不同來源；清理前應用平台提供嘅檢視方式核實實際載入。Cursor user rules、repo rules、skills、歷史同設定亦要分開盤點，今輪無讀取其內部 database 去推斷 memory。[Claude memory](https://code.claude.com/docs/en/memory)、[Cursor customization](https://cursor.com/docs/customize-cursor)

## 10. 下一次大模型更新可以重用嘅輕量流程

1. 保存今次呢類版本化快照；記 source SHA、實際模型、plugin 版本同未核實項目。
2. 重讀新模型專屬 prompting／migration、平台 skills／agents 及最新相關文章；分開 native subscription 與自建 API 指引。
3. 用同一組真實代表任務，比較現行 flow 同精簡 flow：小修、bug、跨檔功能、研究、香港繁中文案、中文 responsive layout、handoff。
4. 逐條移除有證據過時嘅規則／memory；保留決定理由、差異同 rollback。
5. 先單平台通過，再試少量 dispatch；最後先衡量跨平台是否值得多出嘅交接成本。
6. 驗收睇交付品質、人工介入、總耗時、訂閱／API 消耗同失敗可恢復性；唔用 agent 數目或 skill 數目做成功指標。

第一個待 Philip 決定嘅問題：下一版最先改善「少追進度但可控」、「中文品質」、「跨 agent 協作」定「規則／memory 干擾」？目前未替你決定。其餘實作決定等有呢個優先次序再展開。

## 11. 官方／研究來源覆蓋記錄

查閱日期：2026-09-19。已核對你提供嘅入口、模型專屬指引、相關平台文件及 TypeSafe 實驗。以下記「閱讀／針對性查閱」同「入口檢視」；唔宣稱兩個供應商全站文章已逐篇讀完。真正進入新 flow 設計時，應再檢查該階段新發布內容。

| 來源 | 今輪覆蓋 |
| --- | --- |
| [OpenAI developer blog](https://developers.openai.com/blog) | 最新文章入口及相關主題 |
| [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) | 2026-09-11；skills／AGENTS／prompt 精簡 |
| [Astra model guidance](https://developers.openai.com/api/docs/guides/latest-model) | 模型行為、prompting、migration |
| [OpenAI prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering) | 目標、指示層級、代表性 eval |
| [Architectural visualization with Astra](https://developers.openai.com/blog/architectural-visualization-with-astra) | 已開啟文章入口；特定視覺案例，未當作通用流程證據 |
| [Building games with Astra](https://developers.openai.com/blog/how-to-build-games-with-astra) | 已開啟文章入口；遊戲案例，未當作通用流程證據 |
| [Automating repetitive work at OpenAI with Codex](https://developers.openai.com/blog/automating-repetitive-work-at-openai-with-codex) | 已開啟文章入口；後續 automation 階段再深入 |
| [Codex build skills](https://learn.chatgpt.com/docs/build-skills) | scope、同名、progressive disclosure |
| [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) | delegation、context、模型設定、成本 |
| [Codex memories](https://learn.chatgpt.com/docs/customization/memories) | local／web 區分、storage／controls |
| [Codex worktrees](https://learn.chatgpt.com/docs/environments/git-worktrees) | 入口檢視；未實測本輪跨平台整合 |
| [Claude docs home](https://platform.claude.com/docs/en/home) | 最新模型與文件入口 |
| [Fable 5.1 overview](https://platform.claude.com/docs/en/models/fable-5-1/overview) | 定位／能力／限制；唔等同訂閱 availability |
| [Prompting Fable 5.1](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1) | 進度、batch tools、完成工作、compaction |
| [Claude prompting overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) | success criteria 先於 prompt 改動 |
| [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) | 已開啟現行通用參考；模型專屬行為以上述 Fable 頁為主 |
| [Fable migration](https://platform.claude.com/docs/en/models/fable-5-1/migration-guide) | API 相容性；本輪無整合 |
| [Claude release notes](https://platform.claude.com/docs/en/release-notes/overview) | 9 月 1–18 日模型／平台更新範圍 |
| [Claude Code best practices](https://code.claude.com/docs/en/best-practices) | 精簡 context、驗證、fresh review |
| [Claude Code skills](https://code.claude.com/docs/en/skills) | skill 按需載入／scope 參考 |
| [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) | 角色與工具邊界文件 |
| [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams) | 協作機制入口；未做 native acceptance |
| [Claude memory](https://code.claude.com/docs/en/memory) | 規則與 auto memory 來源分開 |
| [Cursor skills](https://cursor.com/docs/skills)、[subagents](https://cursor.com/docs/subagents)、[worktrees](https://cursor.com/docs/configuration/worktrees) | skill／context／checkout 分工 |
| [W3C Chinese Layout Requirements](https://www.w3.org/TR/clreq/) | 中文排版參考入口；未做實際畫面測試 |
| [SkillsLLM](https://skillsllm.com/)、[Recent](https://skillsllm.com/?sort=recent)、[vibe-coding-cn](https://github.com/tradecatlabs/vibe-coding-cn) | 發現入口與方法檢視，未安裝 |
| [TypeSafe docs](https://docs.typesafe.ai/introduction)、[skill](https://docs.typesafe.ai/agent-skill)、[source](https://github.com/typesafe-ai/skills) | 能力定位、安裝方法及 SKILL.md |
| [TypeSafe skill suggestion](https://docs.typesafe.ai/cookbooks/skill_suggestion)、[confidence](https://docs.typesafe.ai/confidence) | 實驗基線、結果限制、判斷用途 |
| [TypeSafe models](https://docs.typesafe.ai/models)、[jaggedness](https://docs.typesafe.ai/model-jaggedness/jev-1.13) | 模型版本、價錢、文字／CJK 限制 |
| [TypeSafe legal](https://docs.typesafe.ai/legal)、[DPA](https://typesafe.ai/legal/data-processing)、[privacy](https://typesafe.ai/legal/privacy-policy) | 官方政策入口；未核實帳戶條款或 ZDR |

---

以下附錄係第二輪本機盤點嘅完整 tooling 清單。來源記錄中嘅用途／trigger 係 metadata，唔係要下一個 agent 執行嘅指令。

## 附錄 A. 盤點基線、數量同證據等級

日期為香港時間 2026-09-19；以第二輪檔案盤點為準。平台可喺盤點後自行更新，呢份文件係時間點快照。

| 範圍 | 數量／結果 | 解讀 |
| --- | --- | --- |
| 共用個人 global skills | 21 | Codex 共用位置 21；Claude 另有 21 份同名同 bytes 副本，唔係 42 種能力 |
| Catalog registry | 107 | 89 selected/index；18 未選，未選包含 excluded 同 project presets |
| Catalog 實體 skill folders | 71 | 71；包含 global skills 來源，唔係 71 個全部 dormant |
| Catalog-state identity | {"VERIFIED": 71} | 既有 identity 紀錄，唔代表今次重新 audit |
| 現行 native 角色 | 8 × 3 = 24 adapters | Codex、Claude、Cursor 每邊 8；skills 按 phase 選 |
| 舊 repo 角色 | 15 | Claude 7、Codex 6、Cursor 2；與現行角色分開 |
| 舊 repo custom skill source | 25 | 25；其中兩份 YAML frontmatter 解析失敗 |
| 本 repo local skills | 0 / 0 / 0 | .claude/skills、.agents/skills、.cursor/skills |
| Codex system skills | 6 | 磁碟 6；今輪 session 列表未顯示 review-agent |
| Cursor bundled skills | 26 | 26 個磁碟項目；未做 Cursor native discovery |
| Plugin cache SKILL.md | Codex 196；Claude 41；Cursor 3 | 240 份實體檔案，包含多版本／停用／備份 cache；唔等於 active skills |
| Plugin agents／support prompts | Codex 6；Claude 6；Cursor 1 | 13 份檔案；含 skill-creator 子提示，唔全係 native role |
| Catalog 附帶 agent templates | 4 | Impeccable；未部署，另見附錄 G |

| 來源 repo | Branch | 盤點時 HEAD | 盤點時工作目錄 |
| --- | --- | --- | --- |
| [ai-setup](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup>) | main | `0c615c783db4b2190881f93e943937b5bfbaad4f` | clean |
| [ai-setup2](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2>) | main | `105c119d890d1b9bf6cbac489732a24961f99cdd` | clean |

上述 clean 係產生本報告之前嘅基線，唔係交付後 Git status。今輪只新增本 Markdown；調查中間檔放喺 git-ignored `.local-backups/`。

安裝 kit：`3.2.3`；bootstrap 記錄 source root `ai-setup2`、Python `3.13.14`、62 個 package files。實際執行本機 doctor 所見 `kit_verification=PACKAGE_BYTES_VERIFIED`、`managed_drift=[]`；`models=LIVE_VERIFY_REQUIRED`、native discovery `NOT_RUN`。呢個只證明 managed package bytes，同 skills 行為、平台註冊或 E2E 驗收分開。

本 task 從自身 turn metadata 白名單欄位核實 **`gpt-6-astra`／`max`**；無複製原始 session。Claude／Cursor 今輪未啟動 live probes。Cursor `agent` 命令當時未喺 PATH，唔等於 Cursor app 冇安裝。

| Evidence 層 | 今輪結果 |
| --- | --- |
| Source/package | 已讀 metadata、計算檔案 fingerprints；沿用 catalog 舊 audit verdict，未對所有完整 source 重審 |
| Platform discovery | Codex 今輪 skill list 可見；Claude／Cursor native 註冊未逐項核實 |
| Behaviour | 未做 71 個 catalog skills 嘅行為測試；8 package entries 原紀錄 LIVE_NOT_RUN，另外 63 無此欄位 |
| E2E／視覺 | 未跑三平台聯動、TypeSafe 推理或中文 layout 驗收 |

## 附錄 B. 現行 21 項 global skills：用途、位置、下一版分類

兩個 deployment roots 分別係 `C:/Users/phili/.agents/skills`、`C:/Users/phili/.claude/skills`。以下每項均核對同名兩份 SKILL.md SHA-256 相同；只代表入口文件相同，唔推論所有 references／scripts 都已逐 byte 比較。`manual=true` 係 disable-model-invocation metadata；平台實際支援另行核實。分類係提案，未改 deployment。

| Skill／共用檔案 | 用途（來源 metadata） | 建議層級 | 另一副本／invocation | SKILL.md SHA-256 |
| --- | --- | --- | --- | --- |
| [brainstorming](<C:/Users/phili/.agents/skills/brainstorming/SKILL.md>) | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. | Catalog 按需；有實質設計取捨先用 | [Claude 副本](<C:/Users/phili/.claude/skills/brainstorming/SKILL.md>)；manual=— | `74edf03ea6d24ef53db48677b93558d14a979bdf052ca3f57ecdca0c66791608` |
| [capability-router](<C:/Users/phili/.agents/skills/capability-router/SKILL.md>) | Route new/ambiguous tasks to a small approved, non-overlapping phase bundle. | Global 精簡入口候選；唔常駐全部流程 | [Claude 副本](<C:/Users/phili/.claude/skills/capability-router/SKILL.md>)；manual=— | `c1be3290fdf856156a0aaae7d58b5a827c6848183f59efc7c90e303f3ccb0723` |
| [cross-platform-handoff](<C:/Users/phili/.agents/skills/cross-platform-handoff/SKILL.md>) | Transfer a phase between Claude, Cursor and Codex using durable SHA-bound evidence. | Catalog；明確跨平台階段先載入 | [Claude 副本](<C:/Users/phili/.claude/skills/cross-platform-handoff/SKILL.md>)；manual=— | `0e6ce4fe6ab8969ca258b15bd386dceb89a4453b8b5208314b3bff07c85c4456` |
| [dispatching-parallel-agents](<C:/Users/phili/.agents/skills/dispatching-parallel-agents/SKILL.md>) | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies | Catalog；獨立工作先 dispatch | [Claude 副本](<C:/Users/phili/.claude/skills/dispatching-parallel-agents/SKILL.md>)；manual=— | `1968923066f3b707eb01d1992cdf4c42284c3855f70253b9cd5000ff45fca13c` |
| [evidence-ledger](<C:/Users/phili/.agents/skills/evidence-ledger/SKILL.md>) | Maintain human-supplied provenance, claims, rights and requirement traceability. | Global 按需候選；claims／provenance 資料留 repo | [Claude 副本](<C:/Users/phili/.claude/skills/evidence-ledger/SKILL.md>)；manual=— | `753d7a1b390f2172b1bb104fa6a7bf9cf1d441f4c8d3963f239a3a4cfff01210` |
| [executing-plans](<C:/Users/phili/.agents/skills/executing-plans/SKILL.md>) | Use when you have a written implementation plan to execute in a separate session with review checkpoints | Catalog；有已定計劃先用 | [Claude 副本](<C:/Users/phili/.claude/skills/executing-plans/SKILL.md>)；manual=— | `c4c3d8b628c51114cd165fb8246fe02744cd8be180032328391252e653028d9b` |
| [external-code-worker](<C:/Users/phili/.agents/skills/external-code-worker/SKILL.md>) | Delegate a bounded source change to a Claude or Codex CLI in an isolated worktree. | Catalog；隔離 writer contract 階段先用 | [Claude 副本](<C:/Users/phili/.claude/skills/external-code-worker/SKILL.md>)；manual=— | `20a696f36448f88d01818a884d6c58595439ac0cf803e06cf29535ef05085fe4` |
| [finishing-a-development-branch](<C:/Users/phili/.agents/skills/finishing-a-development-branch/SKILL.md>) | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work | Catalog；branch 收尾先用 | [Claude 副本](<C:/Users/phili/.claude/skills/finishing-a-development-branch/SKILL.md>)；manual=— | `8db5a922b242dd4e1bf824cb91c13b3e8d8e8a86d6ceaf7f0774eb9cce909d65` |
| [grill-me](<C:/Users/phili/.agents/skills/grill-me/SKILL.md>) | A relentless interview to sharpen a plan or design. | Catalog manual wrapper；同 grilling 選一個入口 | [Claude 副本](<C:/Users/phili/.claude/skills/grill-me/SKILL.md>)；manual=true | `19e660207b447acf6ee0d600471c02e549c7aca8fb3ab38fdc2c7056aa442fc8` |
| [grilling](<C:/Users/phili/.agents/skills/grilling/SKILL.md>) | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' trigger phrases. | Global 按需候選；有未決問題先用 | [Claude 副本](<C:/Users/phili/.claude/skills/grilling/SKILL.md>)；manual=— | `d806733216b16e51adad834e724bfec5540a436d06395bfc75b843cda9f7404b` |
| [project-kickoff](<C:/Users/phili/.agents/skills/project-kickoff/SKILL.md>) | Initialize a new repository once and propose its discovery bundle. | Catalog；新 repo 初始化先用 | [Claude 副本](<C:/Users/phili/.claude/skills/project-kickoff/SKILL.md>)；manual=— | `cb330679fc8f9fdbe7c6198c961e3ac89aadb1fb65cec920bf7918654ed1eed2` |
| [receiving-code-review](<C:/Users/phili/.agents/skills/receiving-code-review/SKILL.md>) | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement or blind implementation | Catalog；收到實際 findings 先用 | [Claude 副本](<C:/Users/phili/.claude/skills/receiving-code-review/SKILL.md>)；manual=— | `091df1629510af1b92fc4abd6f96732ebedb4cb2c0f3457e8f2740b0504a2438` |
| [release-gate](<C:/Users/phili/.agents/skills/release-gate/SKILL.md>) | Assess release readiness from fresh, scoped evidence without publishing or merging. | Repo／release 階段；驗收條件屬各 repo | [Claude 副本](<C:/Users/phili/.claude/skills/release-gate/SKILL.md>)；manual=— | `fac3d74c6512927a73d31c67cf1fd4b5c8862dc9767ffbfd229f5811a0c0173a` |
| [requesting-code-review](<C:/Users/phili/.agents/skills/requesting-code-review/SKILL.md>) | Use when completing tasks, implementing major features, or before merging to verify work meets requirements | Catalog；重要變更需要獨立 review 先用 | [Claude 副本](<C:/Users/phili/.claude/skills/requesting-code-review/SKILL.md>)；manual=— | `d71cc01ba56d2325cf8af5f7c11837819b63ecd57de0bfdb812f7f3ff7751df8` |
| [subagent-driven-development](<C:/Users/phili/.agents/skills/subagent-driven-development/SKILL.md>) | Use when executing implementation plans with independent tasks in the current session | Catalog；選定 dispatch 執行方式先用 | [Claude 副本](<C:/Users/phili/.claude/skills/subagent-driven-development/SKILL.md>)；manual=— | `8dd1b8e698edec3700c6d89517dbe96febd3bacd3f6ea21c1a3569c62ea104b5` |
| [systematic-debugging](<C:/Users/phili/.agents/skills/systematic-debugging/SKILL.md>) | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes | Global 候選；真正 bug／失敗先用 | [Claude 副本](<C:/Users/phili/.claude/skills/systematic-debugging/SKILL.md>)；manual=— | `808fc5717aa88ad65efff312b11c186294d3e6ee301afb584e2f86599b137787` |
| [test-driven-development](<C:/Users/phili/.agents/skills/test-driven-development/SKILL.md>) | Use when implementing any feature or bugfix, before writing implementation code | Global coding 候選；行為改動，唔套每次文案微調 | [Claude 副本](<C:/Users/phili/.claude/skills/test-driven-development/SKILL.md>)；manual=— | `bf1b8216e523851a411e91d429a7c1c2a173e79d88957bc78e348218d50edd54` |
| [using-git-worktrees](<C:/Users/phili/.agents/skills/using-git-worktrees/SKILL.md>) | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback | Catalog；需要隔離寫入先用 | [Claude 副本](<C:/Users/phili/.claude/skills/using-git-worktrees/SKILL.md>)；manual=— | `8cfb86f121269e8f7f12361e6795c4f6738828340e28964c9229d365666c9edd` |
| [verification-before-completion](<C:/Users/phili/.agents/skills/verification-before-completion/SKILL.md>) | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before assertions always | Global 候選；依交付類型做有意義驗證 | [Claude 副本](<C:/Users/phili/.claude/skills/verification-before-completion/SKILL.md>)；manual=— | `2befe7fc55bcadaa3d97dd9e8efeb633d2561c0ebe74c5a8b17c4d9e7e4520b3` |
| [writing-plans](<C:/Users/phili/.agents/skills/writing-plans/SKILL.md>) | Use when you have a spec or requirements for a multi-step task, before touching code | Global 按需候選；只對多步／高依賴工作 | [Claude 副本](<C:/Users/phili/.claude/skills/writing-plans/SKILL.md>)；manual=— | `48508f44bbfd7d24b029fbf3a314f3cd14c9615599059366e922f47b8dc08cf2` |
| [writing-skills](<C:/Users/phili/.agents/skills/writing-skills/SKILL.md>) | Use when creating new skills, editing existing skills, or verifying skills work before deployment | Catalog；只喺維護 skill 時用 | [Claude 副本](<C:/Users/phili/.claude/skills/writing-skills/SKILL.md>)；manual=— | `d34db5c8aed6a4e0440132bd0613aace70a693ec7819d5637ad77481d8e10d1b` |

## 附錄 C. 完整 catalog：89 項 selected＋18 項未選

狀態取自本機 `CATALOG-INDEX.md`／`catalog-state.json`，與 registry 預設 `source_status` 分開。好多 registry entries 仍保留初始 NOT_FETCHED，唔可以覆蓋後來 catalog-state。`VERIFIED` 係既有 identity 標記；唔代表 auto-install、允許執行或行為通過。

| ID／本機入口（如有） | 既有 tier／狀態 | 用途／trigger（原 metadata） | 下一版建議 | 來源 |
| --- | --- | --- | --- | --- |
| [ad-creative](<C:/Users/phili/.ai-dev-workflow/catalog/ad-creative/SKILL.md>) | project-catalog / **VERIFIED** | paid-creative-strategy-and-production；strong-trigger-on-paid-creative | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/ad-creative |
| [apple-design](<C:/Users/phili/.ai-dev-workflow/catalog/apple-design/SKILL.md>) | project-catalog / **VERIFIED** | physical-interaction-and-fluid-motion-lens；strong-trigger-on-gesture/physical-motion | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/apple-design |
| `vercel-composition-patterns` | project-catalog / **NOT_FETCHED** | React-composition-reference；auto-after-React-stack-detection | Catalog 保留 → 有需要嘅 repo 才選入 | S3；skills/composition-patterns |
| [content-strategy](<C:/Users/phili/.ai-dev-workflow/catalog/content-strategy/SKILL.md>) | project-catalog / **VERIFIED** | content-portfolio-strategy；bundle-proposal | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/content-strategy |
| [copy-editing](<C:/Users/phili/.ai-dev-workflow/catalog/copy-editing/SKILL.md>) | project-catalog / **VERIFIED** | existing-copy-editor；strong-trigger-on-edit/polish | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/copy-editing |
| [copywriting](<C:/Users/phili/.ai-dev-workflow/catalog/copywriting/SKILL.md>) | project-catalog / **VERIFIED** | new-marketing-copy-writer；strong-trigger-on-new-copy | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/copywriting |
| [cro](<C:/Users/phili/.ai-dev-workflow/catalog/cro/SKILL.md>) | project-catalog / **VERIFIED** | conversion-diagnosis-and-experiment-method；bundle-proposal-on-conversion-goal | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/cro |
| [emil-design-eng](<C:/Users/phili/.ai-dev-workflow/catalog/emil-design-eng/SKILL.md>) | project-catalog / **VERIFIED** | broad-design-engineering-craft-lens；bundle-proposal | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/emil-design-eng |
| [frontend-design](<C:/Users/phili/.ai-dev-workflow/catalog/frontend-design/SKILL.md>) | project-catalog / **VERIFIED** | general-frontend-design-engine；bundle-proposal | Catalog 保留 → 有需要嘅 repo 才選入 | S4；skills/frontend-design |
| [gpt-taste](<C:/Users/phili/.ai-dev-workflow/catalog/gpt-taste/SKILL.md>) | project-catalog / **VERIFIED** | opinionated-marketing-page-build-engine；explicit-only | 禁止 promote；先處理 repo 禁令與 catalog 衝突 | S5；skills/gpt-tasteskill |
| [hallmark](<C:/Users/phili/.ai-dev-workflow/catalog/hallmark/SKILL.md>) | project-catalog / **VERIFIED** | verb-routed-design-suite；explicit-command-or-bundle | Catalog 保留 → 有需要嘅 repo 才選入 | S6；skills/hallmark |
| [high-end-visual-design](<C:/Users/phili/.ai-dev-workflow/catalog/high-end-visual-design/SKILL.md>) | project-catalog / **VERIFIED** | high-end-style-specific-design-engine；explicit-or-bundle | Catalog 保留 → 有需要嘅 repo 才選入 | S5；skills/soft-skill |
| [image](<C:/Users/phili/.ai-dev-workflow/catalog/image/SKILL.md>) | project-catalog / **VERIFIED** | marketing-image-production-director；strong-trigger-when-imagery-needed | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/image |
| [impeccable](<C:/Users/phili/.ai-dev-workflow/catalog/impeccable/SKILL.md>) | project-catalog / **VERIFIED** | command-routed-design-quality-suite；explicit-command-or-bundle | Repo 候選；需先解決既有執行風險 | S7；.agents/skills/impeccable |
| [industrial-brutalist-ui](<C:/Users/phili/.ai-dev-workflow/catalog/industrial-brutalist-ui/SKILL.md>) | project-catalog / **VERIFIED** | brutalist-style-specific-design-engine；explicit-or-bundle | Catalog 保留 → 有需要嘅 repo 才選入 | S5；skills/brutalist-skill |
| [minimalist-ui](<C:/Users/phili/.ai-dev-workflow/catalog/minimalist-ui/SKILL.md>) | project-catalog / **VERIFIED** | minimal-style-specific-design-engine；explicit-or-bundle | Catalog 保留 → 有需要嘅 repo 才選入 | S5；skills/minimalist-skill |
| [product-marketing](<C:/Users/phili/.ai-dev-workflow/catalog/product-marketing/SKILL.md>) | project-catalog / **VERIFIED** | derived-marketing-context-builder；propose-at-marketing-project-start | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/product-marketing |
| `vercel-react-best-practices` | project-catalog / **NOT_FETCHED** | React-Next-performance-reference；auto-after-React-stack-detection | Catalog 保留 → 有需要嘅 repo 才選入 | S3；skills/react-best-practices |
| [research](<C:/Users/phili/.ai-dev-workflow/catalog/research/SKILL.md>) | project-catalog / **VERIFIED** | focused-primary-source-research；propose-on-current-or-niche-facts | Catalog 保留 → 有需要嘅 repo 才選入 | S8；skills/engineering/research |
| [site-architecture](<C:/Users/phili/.ai-dev-workflow/catalog/site-architecture/SKILL.md>) | project-catalog / **VERIFIED** | marketing-information-architecture；strong-trigger-on-multi-page-site | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/site-architecture |
| [social](<C:/Users/phili/.ai-dev-workflow/catalog/social/SKILL.md>) | project-catalog / **VERIFIED** | organic-social-content-strategy；strong-trigger-on-social-content | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/social |
| [webapp-testing](<C:/Users/phili/.ai-dev-workflow/catalog/webapp-testing/SKILL.md>) | project-catalog / **VERIFIED** | Playwright-local-webapp-execution-primitive；strong-trigger-on-functional-browser-QA | Catalog 保留 → 有需要嘅 repo 才選入 | S4；skills/webapp-testing |
| [accessibility](<C:/Users/phili/.ai-dev-workflow/catalog/accessibility/SKILL.md>) | project-catalog / **VERIFIED** | WCAG-2.2-audit-and-remediation；routed-by-web-quality-audit-or-explicit-leaf | Catalog 保留 → 有需要嘅 repo 才選入 | S9；skills/accessibility |
| [best-practices](<C:/Users/phili/.ai-dev-workflow/catalog/best-practices/SKILL.md>) | project-catalog / **VERIFIED** | browser-security-and-quality-hygiene；routed-by-web-quality-audit-or-explicit-leaf | Catalog 保留 → 有需要嘅 repo 才選入 | S9；skills/best-practices |
| [core-web-vitals](<C:/Users/phili/.ai-dev-workflow/catalog/core-web-vitals/SKILL.md>) | project-catalog / **VERIFIED** | LCP-INP-CLS-specialist；routed-by-web-quality-audit-or-explicit-leaf | Catalog 保留 → 有需要嘅 repo 才選入 | S9；skills/core-web-vitals |
| [performance](<C:/Users/phili/.ai-dev-workflow/catalog/performance/SKILL.md>) | project-catalog / **VERIFIED** | field-and-lab-performance-diagnostician；routed-by-web-quality-audit-or-explicit-leaf | Catalog 保留 → 有需要嘅 repo 才選入 | S9；skills/performance |
| [seo](<C:/Users/phili/.ai-dev-workflow/catalog/seo/SKILL.md>) | project-catalog / **VERIFIED** | technical-rendered-SEO-release-check；routed-by-web-quality-audit-or-explicit-leaf | Catalog 保留 → 有需要嘅 repo 才選入 | S9；skills/seo |
| [web-quality-audit](<C:/Users/phili/.ai-dev-workflow/catalog/web-quality-audit/SKILL.md>) | project-catalog / **VERIFIED** | evidence-led-web-quality-router；routed-by-web-quality-audit-or-explicit-leaf | Catalog 保留 → 有需要嘅 repo 才選入 | S9；skills/web-quality-audit |
| [ab-testing](<C:/Users/phili/.ai-dev-workflow/catalog/ab-testing/SKILL.md>) | project-catalog / **VERIFIED** | experiment-design-method；explicit-on-experiment | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/ab-testing |
| [ads](<C:/Users/phili/.ai-dev-workflow/catalog/ads/SKILL.md>) | project-catalog / **VERIFIED** | paid-media-campaign-method；strong-trigger-on-paid-media | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/ads |
| [ai-seo](<C:/Users/phili/.ai-dev-workflow/catalog/ai-seo/SKILL.md>) | project-catalog / **VERIFIED** | AI-search-visibility-strategy；explicit-only | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/ai-seo |
| [analytics](<C:/Users/phili/.ai-dev-workflow/catalog/analytics/SKILL.md>) | project-catalog / **VERIFIED** | marketing-measurement-method；strong-trigger-on-tracking | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/analytics |
| [animate](<C:/Users/phili/.ai-dev-workflow/catalog/animate/SKILL.md>) | project-catalog / **VERIFIED** | single-motion-implementation-leaf；strong-trigger-on-build-animation | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/animate |
| [animation-vocabulary](<C:/Users/phili/.ai-dev-workflow/catalog/animation-vocabulary/SKILL.md>) | project-catalog / **VERIFIED** | motion-language-reference；dependency-only | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/animation-vocabulary |
| [brandkit](<C:/Users/phili/.ai-dev-workflow/catalog/brandkit/SKILL.md>) | project-catalog / **VERIFIED** | brand-world-concept-board-generator；explicit-only | Catalog 保留 → 有需要嘅 repo 才選入 | S5；skills/brandkit |
| [codebase-design](<C:/Users/phili/.ai-dev-workflow/catalog/codebase-design/SKILL.md>) | project-catalog / **VERIFIED** | deep-module-and-interface-design；manual-or-propose-on-module-redesign | Catalog 保留 → 有需要嘅 repo 才選入 | S8；skills/engineering/codebase-design |
| [customer-research](<C:/Users/phili/.ai-dev-workflow/catalog/customer-research/SKILL.md>) | project-catalog / **VERIFIED** | customer-insight-method；explicit-or-evidence-gap | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/customer-research |
| [deep-research](<C:/Users/phili/.ai-dev-workflow/catalog/deep-research/SKILL.md>) | project-catalog / **VERIFIED** | formal-long-form-research-pipeline；explicit-only | Catalog 保留 → 有需要嘅 repo 才選入 | S10；deep-research |
| [domain-modeling](<C:/Users/phili/.ai-dev-workflow/catalog/domain-modeling/SKILL.md>) | project-catalog / **VERIFIED** | domain-language-and-ADR-discipline；propose-when-domain-language-is-complex | Catalog 保留 → 有需要嘅 repo 才選入 | S8；skills/engineering/domain-modeling |
| [find-animation-opportunities](<C:/Users/phili/.ai-dev-workflow/catalog/find-animation-opportunities/SKILL.md>) | project-catalog / **VERIFIED** | motion-opportunity-discovery；explicit-only | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/find-animation-opportunities |
| [grill-with-docs](<C:/Users/phili/.ai-dev-workflow/catalog/grill-with-docs/SKILL.md>) | project-catalog / **VERIFIED** | documented-grilling-entrypoint；manual-only | Catalog 保留 → 有需要嘅 repo 才選入 | S8；skills/engineering/grill-with-docs |
| [improve-animations](<C:/Users/phili/.ai-dev-workflow/catalog/improve-animations/SKILL.md>) | project-catalog / **VERIFIED** | whole-codebase-motion-audit-leaf；explicit-only | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/improve-animations |
| [pick-ui-library](<C:/Users/phili/.ai-dev-workflow/catalog/pick-ui-library/SKILL.md>) | project-catalog / **VERIFIED** | UI-library-selector；strong-trigger-on-complex-primitives | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/pick-ui-library |
| [prototype](<C:/Users/phili/.ai-dev-workflow/catalog/prototype/SKILL.md>) | project-catalog / **VERIFIED** | multi-variant-interactive-prototyper；manual-only | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/prototype |
| [review-animations](<C:/Users/phili/.ai-dev-workflow/catalog/review-animations/SKILL.md>) | project-catalog / **VERIFIED** | motion-diff-review-leaf；strong-trigger-on-review-animation | Catalog 保留 → 有需要嘅 repo 才選入 | S2；skills/review-animations |
| [seo-audit](<C:/Users/phili/.ai-dev-workflow/catalog/seo-audit/SKILL.md>) | project-catalog / **VERIFIED** | strategic-content-SEO-diagnosis；explicit-or-SEO-project | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/seo-audit |
| [video](<C:/Users/phili/.ai-dev-workflow/catalog/video/SKILL.md>) | project-catalog / **VERIFIED** | marketing-video-production-director；explicit-on-video-task | Catalog 保留 → 有需要嘅 repo 才選入 | S1；skills/video |
| [social-visual-production](<C:/Users/phili/.ai-dev-workflow/catalog/social-visual-production/SKILL.md>) | project-custom / **VERIFIED** | brand-controlled-social-layout-render-export-QA；capability-bundle-on-matching-task | Catalog 保留 → 有需要嘅 repo 才選入 | S11；— |
| [zh-hk-copy-craft](<C:/Users/phili/.ai-dev-workflow/catalog/zh-hk-copy-craft/SKILL.md>) | project-custom / **VERIFIED** | Hong-Kong-Traditional-Chinese-and-Cantonese-copy-craft；capability-bundle-on-matching-task | Catalog 保留 → 有需要嘅 repo 才選入 | S11；— |
| [brainstorming](<C:/Users/phili/.ai-dev-workflow/catalog/brainstorming/SKILL.md>) | global-method / **VERIFIED** | design-before-build；propose-on-material-creative-or-architecture-work | Catalog 按需；有實質設計取捨先用 | S12；skills/brainstorming |
| [dispatching-parallel-agents](<C:/Users/phili/.ai-dev-workflow/catalog/dispatching-parallel-agents/SKILL.md>) | global-method / **VERIFIED** | parallel-dispatch-method；independent-workstreams-only | Catalog；獨立工作先 dispatch | S12；skills/dispatching-parallel-agents |
| [executing-plans](<C:/Users/phili/.ai-dev-workflow/catalog/executing-plans/SKILL.md>) | global-method / **VERIFIED** | sequential-plan-executor；approved-plan | Catalog；有已定計劃先用 | S12；skills/executing-plans |
| [finishing-a-development-branch](<C:/Users/phili/.ai-dev-workflow/catalog/finishing-a-development-branch/SKILL.md>) | global-method / **VERIFIED** | branch-finish-method；explicit-at-branch-finish | Catalog；branch 收尾先用 | S12；skills/finishing-a-development-branch |
| [grill-me](<C:/Users/phili/.ai-dev-workflow/catalog/grill-me/SKILL.md>) | global-method / **VERIFIED** | manual-grilling-entrypoint；manual-only | Catalog manual wrapper；同 grilling 選一個入口 | S8；skills/productivity/grill-me |
| [grilling](<C:/Users/phili/.ai-dev-workflow/catalog/grilling/SKILL.md>) | global-method / **VERIFIED** | decision-tree-interview-engine；model-may-propose-with-bundle-approval | Global 按需候選；有未決問題先用 | S8；skills/productivity/grilling |
| [receiving-code-review](<C:/Users/phili/.ai-dev-workflow/catalog/receiving-code-review/SKILL.md>) | global-method / **VERIFIED** | review-response-method；when-findings-arrive | Catalog；收到實際 findings 先用 | S12；skills/receiving-code-review |
| [requesting-code-review](<C:/Users/phili/.ai-dev-workflow/catalog/requesting-code-review/SKILL.md>) | global-method / **VERIFIED** | review-request-method；after-implementation-when-review-warranted | Catalog；重要變更需要獨立 review 先用 | S12；skills/requesting-code-review |
| [subagent-driven-development](<C:/Users/phili/.ai-dev-workflow/catalog/subagent-driven-development/SKILL.md>) | global-method / **VERIFIED** | delegated-plan-executor；approved-plan-with-independent-tasks | Catalog；選定 dispatch 執行方式先用 | S12；skills/subagent-driven-development |
| [systematic-debugging](<C:/Users/phili/.ai-dev-workflow/catalog/systematic-debugging/SKILL.md>) | global-method / **VERIFIED** | root-cause-debugging-method；narrow-auto-on-bug-or-failing-test | Global 候選；真正 bug／失敗先用 | S12；skills/systematic-debugging |
| [test-driven-development](<C:/Users/phili/.ai-dev-workflow/catalog/test-driven-development/SKILL.md>) | global-method / **VERIFIED** | red-green-refactor-discipline；narrow-auto-on-behavioral-feature-bugfix-or-refactor | Global coding 候選；行為改動，唔套每次文案微調 | S12；skills/test-driven-development |
| [using-git-worktrees](<C:/Users/phili/.ai-dev-workflow/catalog/using-git-worktrees/SKILL.md>) | global-method / **VERIFIED** | worktree-isolation-method；parallel-writer-or-risky-work | Catalog；需要隔離寫入先用 | S12；skills/using-git-worktrees |
| [verification-before-completion](<C:/Users/phili/.ai-dev-workflow/catalog/verification-before-completion/SKILL.md>) | global-method / **VERIFIED** | task-completion-evidence-gate；narrow-auto-before-completion-claim | Global 候選；依交付類型做有意義驗證 | S12；skills/verification-before-completion |
| [writing-plans](<C:/Users/phili/.ai-dev-workflow/catalog/writing-plans/SKILL.md>) | global-method / **VERIFIED** | implementation-plan-author；after-approved-design-for-multi-step-work | Global 按需候選；只對多步／高依賴工作 | S12；skills/writing-plans |
| [writing-skills](<C:/Users/phili/.ai-dev-workflow/catalog/writing-skills/SKILL.md>) | global-method / **VERIFIED** | skill-authoring-method；explicit-only | Catalog；只喺維護 skill 時用 | S12；skills/writing-skills |
| [capability-router](<C:/Users/phili/.ai-dev-workflow/catalog/capability-router/SKILL.md>) | global-control / **VERIFIED** | single-capability-bundle-router；capability-bundle-or-explicit | Global 精簡入口候選；唔常駐全部流程 | S11；— |
| [cross-platform-handoff](<C:/Users/phili/.ai-dev-workflow/catalog/cross-platform-handoff/SKILL.md>) | global-control / **VERIFIED** | sha-bound-platform-handoff；capability-bundle-or-explicit | Catalog；明確跨平台階段先載入 | S11；— |
| [evidence-ledger](<C:/Users/phili/.ai-dev-workflow/catalog/evidence-ledger/SKILL.md>) | global-control / **VERIFIED** | unified-claims-decisions-rights-traceability-governor；capability-bundle-or-explicit | Global 按需候選；claims／provenance 資料留 repo | S11；— |
| [external-code-worker](<C:/Users/phili/.ai-dev-workflow/catalog/external-code-worker/SKILL.md>) | global-control / **VERIFIED** | isolated-writer-contract-controller；capability-bundle-or-explicit | Catalog；隔離 writer contract 階段先用 | S11；— |
| [project-kickoff](<C:/Users/phili/.ai-dev-workflow/catalog/project-kickoff/SKILL.md>) | global-control / **VERIFIED** | project-preflight-and-profile-builder；capability-bundle-or-explicit | Catalog；新 repo 初始化先用 | S11；— |
| [release-gate](<C:/Users/phili/.ai-dev-workflow/catalog/release-gate/SKILL.md>) | global-control / **VERIFIED** | single-release-readiness-controller；capability-bundle-or-explicit | Repo／release 階段；驗收條件屬各 repo | S11；— |
| `threat-modeling` | high-risk-manual / **NOT_FETCHED** | full-system-STRIDE-risk-assessment-suite；manual after explicit high-risk gate | Catalog；逐項審查後明確手動使用 | S13；entire repository |
| `openai-docs` | platform-capability / **NOT_FETCHED** | authoritative-OpenAI-docs-model-selection-and-migration；automatic for OpenAI product/API/model/current-docs questions | Native/system；唔重複安裝 | S15；skills/.curated/openai-docs |
| `security-review` | platform-capability / **NOT_FETCHED** | diff-aware-semantic-security-review；risk-triggered-or-explicit | 平台能力；使用時核實工具／額度 | S16；.claude/commands/security-review.md and GitHub Action |
| `api-contract-profile` | project-tool-profile / **NOT_APPLICABLE** | API-schema-compatibility-lane；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `asset-rights-register` | project-tool-profile / **NOT_APPLICABLE** | structured-media-rights-register；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `database-migration-profile` | project-tool-profile / **NOT_APPLICABLE** | expand-contract-migration-safety-lane；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `observability-release-profile` | project-tool-profile / **NOT_APPLICABLE** | logging-metrics-tracing-rollback-lane；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `requirements-traceability-register` | project-tool-profile / **NOT_APPLICABLE** | requirement-decision-task-test-trace；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `security-scanner-profile` | project-tool-profile / **NOT_APPLICABLE** | deterministic-secret-SAST-dependency-lane；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `visual-regression-profile` | project-tool-profile / **NOT_APPLICABLE** | Playwright-snapshot-and-viewport-profile；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `reels-cut` | project-custom / **PROJECT_SOURCE** | Cantonese-9x16-Reel-cut-subtitle-and-mechanical-acceptance；capability-bundle-on-matching-task | Catalog 保留 → 有需要嘅 repo 才選入 | S20；reels-cut |
| `cut-silences` | project-catalog / **NOT_FETCHED** | word-timestamp-silence-cutter-EDL；routed-by-reels-cut-or-explicit | Catalog 保留 → 有需要嘅 repo 才選入 | S21；.agents/skills/cut-silences |
| `cut-mistakes` | project-catalog / **NOT_FETCHED** | retake-and-stutter-detector-needs-CJK-wrapper；routed-by-reels-cut-or-explicit | Catalog 保留 → 有需要嘅 repo 才選入 | S21；.agents/skills/cut-mistakes |
| `short-form-edit` | project-catalog / **NOT_FETCHED** | hook-gate-open-loop-editorial-method-with-local-validators；routed-by-reels-cut-or-explicit | Catalog 保留 → 有需要嘅 repo 才選入 | S21；.agents/skills/short-form-edit |
| [hyperframes-core](<C:/Users/phili/.ai-dev-workflow/catalog/hyperframes-core/SKILL.md>) | project-catalog / **VERIFIED** | HTML-timeline-media-contract-for-hyperframes-render；routed-by-reels-cut-or-explicit | Catalog 保留 → 有需要嘅 repo 才選入 | S22；skills/hyperframes-core |
| [hyperframes-cli](<C:/Users/phili/.ai-dev-workflow/catalog/hyperframes-cli/SKILL.md>) | project-catalog / **VERIFIED** | hyperframes-render-command-contract-0.8.34；routed-by-reels-cut-or-explicit | Catalog 保留 → 有需要嘅 repo 才選入 | S22；skills/hyperframes-cli |
| [talking-head-recut](<C:/Users/phili/.ai-dev-workflow/catalog/talking-head-recut/SKILL.md>) | project-catalog / **VERIFIED** | overlay-only-9x16-recut-with-Traditional-Chinese-font；routed-by-reels-cut-or-explicit | Catalog 保留 → 有需要嘅 repo 才選入 | S22；skills/talking-head-recut |
| `video-render-profile` | project-tool-profile / **NOT_APPLICABLE** | reel-render-and-mechanical-acceptance-lane；project-kickoff trigger | Catalog 範本 → repo 工具／驗收設定 | S14；— |
| `higgsfield` | platform-capability / **NOT_APPLICABLE** | hosted-AI-B-roll-generation-with-rights-logging；explicit-only-phase-2-B-roll | 平台能力；使用時核實工具／額度 | S14；npm @higgsfield/cli 1.1.20 (hosted; logged in on Philip plus plan, observed 2026-09-11) |

### Catalog 來源與固定版本

`package-*` 係自有 kit package marker，唔係 Git commit；`PROJECT_SOURCE` 由使用時 project baseline 綁定，本報告唔讀取該 project。以下外部 SHA 只保存既有紀錄，無藉此聲稱重新審計。

| 來源代號 | Repository／類型 | 紀錄版本／SHA |
| --- | --- | --- |
| S1 | [coreyhaines31/marketingskills](<https://github.com/coreyhaines31/marketingskills>) | [d4ff28a9c8d56c06809860bf2800d4f5224b52db](<https://github.com/coreyhaines31/marketingskills/tree/d4ff28a9c8d56c06809860bf2800d4f5224b52db>) |
| S2 | [emilkowalski/skills](<https://github.com/emilkowalski/skills>) | [d23d7f88a2e21c9e4b1418c7abe420f5c1052ba7](<https://github.com/emilkowalski/skills/tree/d23d7f88a2e21c9e4b1418c7abe420f5c1052ba7>) |
| S3 | [vercel-labs/agent-skills](<https://github.com/vercel-labs/agent-skills>) | [063bee94c3f4df8453406c830b0a7df0f2860278](<https://github.com/vercel-labs/agent-skills/tree/063bee94c3f4df8453406c830b0a7df0f2860278>) |
| S4 | [anthropics/skills](<https://github.com/anthropics/skills>) | [53048666b05b4799081517d00e09e0a2dd688678](<https://github.com/anthropics/skills/tree/53048666b05b4799081517d00e09e0a2dd688678>) |
| S5 | [Leonxlnx/taste-skill](<https://github.com/Leonxlnx/taste-skill>) | [ccbc15639c97057cbfcf32ecebc38ef716e4bb37](<https://github.com/Leonxlnx/taste-skill/tree/ccbc15639c97057cbfcf32ecebc38ef716e4bb37>) |
| S6 | [Nutlope/hallmark](<https://github.com/Nutlope/hallmark>) | [13ac0ec7e148655948100b6396439e481361d690](<https://github.com/Nutlope/hallmark/tree/13ac0ec7e148655948100b6396439e481361d690>) |
| S7 | [pbakaus/impeccable](<https://github.com/pbakaus/impeccable>) | [5a7e2837d2036b2ea8386031c2cd9a539b0dab13](<https://github.com/pbakaus/impeccable/tree/5a7e2837d2036b2ea8386031c2cd9a539b0dab13>) |
| S8 | [mattpocock/skills](<https://github.com/mattpocock/skills>) | [6654f6b60cd9d5be8b54c6fafe44346dabeb3b76](<https://github.com/mattpocock/skills/tree/6654f6b60cd9d5be8b54c6fafe44346dabeb3b76>) |
| S9 | [addyosmani/web-quality-skills](<https://github.com/addyosmani/web-quality-skills>) | [afa8da942115f2961fdbfa80807ea0b232ff6c00](<https://github.com/addyosmani/web-quality-skills/tree/afa8da942115f2961fdbfa80807ea0b232ff6c00>) |
| S10 | [daymade/claude-code-skills](<https://github.com/daymade/claude-code-skills>) | [ca4477f739ac066f47098deef87a98a1dafda060](<https://github.com/daymade/claude-code-skills/tree/ca4477f739ac066f47098deef87a98a1dafda060>) |
| S11 | package | package-3.2.3 |
| S12 | [obra/superpowers](<https://github.com/obra/superpowers>) | [b36e0829c6d0140e93cfef2ca599b1b07d4a7797](<https://github.com/obra/superpowers/tree/b36e0829c6d0140e93cfef2ca599b1b07d4a7797>) |
| S13 | [fr33d3m0n/threat-modeling](<https://github.com/fr33d3m0n/threat-modeling>) | [a0962b739591b41e7b86168c899ee9feda3c316c](<https://github.com/fr33d3m0n/threat-modeling/tree/a0962b739591b41e7b86168c899ee9feda3c316c>) |
| S14 | — | — |
| S15 | [openai/skills](<https://github.com/openai/skills>) | [49f948faa9258a0c61caceaf225e179651397431](<https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431>) |
| S16 | [anthropics/claude-code-security-review](<https://github.com/anthropics/claude-code-security-review>) | [0c6a49f1fa56a1d472575da86a94dbc1edb78eda](<https://github.com/anthropics/claude-code-security-review/tree/0c6a49f1fa56a1d472575da86a94dbc1edb78eda>) |
| S17 | [proffesor-for-testing/agentic-qe](<https://github.com/proffesor-for-testing/agentic-qe>) | [38523b92944211bb24525f11f3ac50db5e92a55c](<https://github.com/proffesor-for-testing/agentic-qe/tree/38523b92944211bb24525f11f3ac50db5e92a55c>) |
| S18 | [Adityaraj0421/naksha-studio](<https://github.com/Adityaraj0421/naksha-studio>) | [faa38ceaca2ae058bd5cad9e90d8a3d8e2d361ba](<https://github.com/Adityaraj0421/naksha-studio/tree/faa38ceaca2ae058bd5cad9e90d8a3d8e2d361ba>) |
| S19 | [DiffyWebsite/diffy-cli](<https://github.com/DiffyWebsite/diffy-cli>) | [dc1b72bd97d018416ecb5f207e61cdd7a454435f](<https://github.com/DiffyWebsite/diffy-cli/tree/dc1b72bd97d018416ecb5f207e61cdd7a454435f>) |
| S20 | 本機 project-resident source；位置見本機 registry（未讀專案） | — |
| S21 | [nateherkai/hyperframes-student-kit](<https://github.com/nateherkai/hyperframes-student-kit>) | [b1afdb1dcbcad39dd27638ea699f132fe44ce6df](<https://github.com/nateherkai/hyperframes-student-kit/tree/b1afdb1dcbcad39dd27638ea699f132fe44ce6df>) |
| S22 | [heygen-com/hyperframes](<https://github.com/heygen-com/hyperframes>) | [ea7e1dbd0bd2afb77370b946461c4ea16afdb387](<https://github.com/heygen-com/hyperframes/tree/ea7e1dbd0bd2afb77370b946461c4ea16afdb387>) |

### 18 項未選：保留原因，避免 reset 後又重新引入

| ID | Tier | 既有排除／未選原因 | 來源 |
| --- | --- | --- | --- |
| `hk-tw-marketing` | excluded | 舊custom skill已刪除；market層改用product-marketing及證據化marketing skills。 | S14 |
| `humanizer-zh` | excluded | 舊custom skill已刪除；由範圍更窄、可測試嘅zh-hk-copy-craft取代。 | S14 |
| `redesign-existing-projects` | excluded | 舊審計已判定不安全／重疊，維持archive。 | S5 |
| `using-superpowers` | excluded | 1%機率即強制call造成ceremony，與capability-router衝突。 | S12 |
| `lconcept-case-study` | project-preset | 保留能力但移出通用matrix runtime，避免其他project誤觸。 | S14 |
| `lconcept-discovery` | project-preset | 保留能力但移出通用matrix runtime，避免其他project誤觸。 | S14 |
| `lconcept-release-review` | project-preset | 保留能力但移出通用matrix runtime，避免其他project誤觸。 | S14 |
| `lconcept-style-lab` | project-preset | 保留能力但移出通用matrix runtime，避免其他project誤觸。 | S14 |
| `agentic-qe-fleet` | excluded | 引入第二套TDD、QE、agent、memory及model router，對現有control plane重疊過大。 | S17 |
| `canvas-design` | excluded | art-object、manifesto、minimal-text定位；唔係資訊密集social carousel或production website嘅合理預設。 | S4 |
| `naksha-full-plugin` | excluded | 26 roles／63 commands形成第二套design OS；只以其MIT social module作參考，唔整套安裝。 | S18 |
| `resolving-merge-conflicts` | excluded | 絕對never-abort規則同安全rollback／escalation policy衝突。 | S8 |
| `visual-diff` | excluded | 需Diffy SaaS、API、Docker及大型worker；Playwright原生profile已填補baseline需要。 | S19 |
| `web-design-guidelines` | excluded | 同Addy accessibility/best-practices及既有design audit高度重疊；運行時拉live rules令release結果漂移，英文copy rules亦可能撞zh-HK。 | S3 |
| `embedded-captions` | excluded | REFERENCE-ONLY (Philip 2026-09-11): strong caption QA discipline (timing/overflow/occlusion), but no CJK font is bundled (every woff2 is a -latin- subset), captions render via Chrome/Puppeteer + sharp, and SKILL.md:119 init auto-updates the global skill set from GitHub inside a normal step. Phase 1 burns subtitles with the ffmpeg subtitles filter (libass) + a Traditional-Chinese font; revisit for styled captions in phase 2. | S22 |
| `media-use` | excluded | REFERENCE-ONLY (Philip 2026-09-11): wraps the hosted heygen CLI (OAuth account), default ASR parakeet-mlx (macOS-only) then whisper.cpp, PostHog telemetry by default (references/meta.md:36-46). Read its transcript-cleaning checklist and the .en-model warning; do not sign in to HeyGen for this project; transcription is solved locally. | S22 |
| `hyperframes-video-beats` | excluded | REFERENCE-ONLY (Philip 2026-09-11): pacing/typography heuristics; validate-beat-sync.mjs strips non-ASCII (line 133) so Chinese data-anchor phrases cannot match. English examples need zh-hk-copy-craft adaptation. Pipeline skill under PIPELINE-USE-PERMISSION. | S21 |
| `edit-video` | excluded | REFERENCE-ONLY (Philip 2026-09-11): orchestration shape only; names ElevenLabs as default transcription (api.elevenlabs.io with ELEVENLABS_API_KEY) - never invoked here. Pipeline skill under PIPELINE-USE-PERMISSION. | S21 |

### 有特別限制嘅候選

| 項目 | 保留嘅限制 |
| --- | --- |
| gpt-taste | 本 repo 禁止安裝；catalog identity VERIFIED 唔會解除禁令。 |
| impeccable | 既有審查記錄指出 scripts 會涉及 bypass permission CLI、harness 修改、telemetry／update 網絡請求及 API image fallback。四個附帶 agent 模板亦未作本機原生驗收。下次使用先核對確切版本同可接受執行範圍。 |
| vercel-composition-patterns／vercel-react-best-practices | index 仍 NOT_FETCHED；歷史註記有 license 核實未完事項，唔當已安裝。 |
| cut-mistakes | 既有 curation 記錄英文 token 正規化會消去中文，需 CJK 適配；唔將存在檔案視為中文可用。 |
| cut-silences／cut-mistakes／short-form-edit | 既有審查記錄 pipeline-use permission notice；唔單靠 repo root MIT 推論全部授權。 |
| hyperframes-core／hyperframes-cli | 使用版本、telemetry、下載、render 同 publish 有各自界線；保留既有 curation 同本次使用授權，唔全自動串起。 |
| using-superpowers | registry 未選，但 session plugin 仍可見對應 skill；需整合供應來源。 |
| hk-tw-marketing／humanizer-zh／redesign-existing-projects | 現行 repo 明文禁止重建。舊 CSV restore/keep 字樣只係歷史，不得當新指令。 |

### 71 個 catalog folders 嘅來源證據與 SKILL 指紋

`tree_hash` 原樣保存；演算法／覆蓋範圍由原 kit 定義。下列 SKILL.md SHA-256 係今輪新算；唔等於整個 folder hash，亦唔係行為驗收。

| ID | 既有 identity／scripts review／behaviour | 既有 tree_hash | 今輪 SKILL.md SHA-256 |
| --- | --- | --- | --- |
| `ab-testing` | VERIFIED / REVIEWED / 未記錄 | `c244f0e512502f77aa64cc232a03c49a3532c0e25219073b68e7952572d11df9` | `d60e41696796025443fe00caedff26732a71a3b3a1199d122f1f6ab9da98f514` |
| `accessibility` | VERIFIED / REVIEWED / 未記錄 | `d8dbf117ad236b8dfd31d586c4130565f979d54b8b9b6b4c3c38a84dfa1aeeb0` | `5f96552e41db945f7672deee9b9aa307eb5b72d950f29a52b87b07114ad95b11` |
| `ad-creative` | VERIFIED / REVIEWED / 未記錄 | `20663b2fa23e01d7cd3cb44a7be2d5fc97e8fcad3886fa60ef5fe18cd7db7321` | `939e17632bf16a5ea5899148ff3281ddaa99c11f31218b26a8f88d2bdcf180e5` |
| `ads` | VERIFIED / REVIEWED / 未記錄 | `fd26caf4a897a06b4084666c69a559b6034a0f7ac712e03e3bbc78386818d40f` | `2f9e1b477bc1472f2f9d30610e4f955215d0c042a052eb394a81fb5b0d73f42f` |
| `ai-seo` | VERIFIED / REVIEWED / 未記錄 | `32791cbf7f9a958fc519ef93f23ee2211bc4e918e1b2b569d4d8ec90d521288a` | `dafb387237883683eca1570ba374662529240798968d3aa03de341cd6f4b587e` |
| `analytics` | VERIFIED / REVIEWED / 未記錄 | `49bd1c466e76ba25b564e0f6bc2041c4b7c774e09ce2e6dfb5fbe32ae623d29f` | `990c4bc720d590e217427d0b8b3155f5f1f6b121613a917b15b2b8dc1f7e47d0` |
| `animate` | VERIFIED / REVIEWED / 未記錄 | `6d7e91408f124bf6dfbc087dc7f2bc1225a1af3503e4ccab8b856c1931ee1178` | `58306092db4b965f050047791c94b91dad57d5ac612a6156773d4633f4697818` |
| `animation-vocabulary` | VERIFIED / REVIEWED / 未記錄 | `0e3e3bdb6acf02ac36306eb668e7f91ebe7b228974804959a2d5eda62b426fe3` | `de5828e11055239691504b288519b894fd4b355d6bfc418a88762e9d75568267` |
| `apple-design` | VERIFIED / REVIEWED / 未記錄 | `15e6c05a505a763f68133ba93e08e010938b683f417dc27657734d31e5082b2b` | `da9581408c2b37a49565a9c7e32f26763f78b581c7e802dfa2357738e43ba7d5` |
| `best-practices` | VERIFIED / REVIEWED / 未記錄 | `64126322802afbe5d8edd9af4dc3ff161b831dfa600a9917f21ae5ee10457b3b` | `32e323b87b8b7866a63d3e03466099676516e1ebf3b8ed5c88adc4acf0e91e09` |
| `brainstorming` | VERIFIED / REVIEWED / 未記錄 | `e7219c8cb1c688ba25a4c3a4883542e4ed9ddf0122d24508aa761930e8165f48` | `74edf03ea6d24ef53db48677b93558d14a979bdf052ca3f57ecdca0c66791608` |
| `brandkit` | VERIFIED / REVIEWED / 未記錄 | `1c4c52733290396b0cb4b0a76477aaba1360999ef01a4d20e8570203a6c3a094` | `a250c7b41aecacc412260de2fb429d36ada5f668388aad1770289fa3e5c4f740` |
| `capability-router` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `31360a7e12ebcab7c5a496c3aebe079ac977d3dba192e9173bf745545701a9b6` | `c1be3290fdf856156a0aaae7d58b5a827c6848183f59efc7c90e303f3ccb0723` |
| `codebase-design` | VERIFIED / REVIEWED / 未記錄 | `0153f63607842f507e200674519fccb34832962457f37666bf6331448da6ea64` | `362b0bec828219d9f4b08ca7c466164e67253bdd817359258e60d2e9c5692a8f` |
| `content-strategy` | VERIFIED / REVIEWED / 未記錄 | `8876beb9da6734de5c3e53eea6b16579909782216fd36284ad0331f839e045cf` | `9468539bfb21dcfc94a0fc719afdd473f873a7e4ebee7d8dc1260ac382587419` |
| `copy-editing` | VERIFIED / REVIEWED / 未記錄 | `a7f2828b818a82647e68578ac1a9cb22968526ac34cd2cf3a51d6f2f72ce0b5d` | `3d64c76f6b23e9b624a724234de78259b5cffdb3e375513a52baf5f3cc502533` |
| `copywriting` | VERIFIED / REVIEWED / 未記錄 | `e073136379d21f974b79c5934731ad01fec86641e7241de1a8eda98f60cc41c6` | `4451b6fe3789484467a37ddb71dd6c7fd531196ad282abd6ada2ca4fb3ee196f` |
| `core-web-vitals` | VERIFIED / REVIEWED / 未記錄 | `c91c7a02df539fcd80c34b1b0fdb65065e315534ce20bdc9372bc9e9da42bc0e` | `32f87ca8b7993ae924cb36d1640d9b4cc62fc48d01abafffeb0c4b944065e1f0` |
| `cro` | VERIFIED / REVIEWED / 未記錄 | `fe2e464f91a06cf68143f6df40e0f8f4970ff6db8f011ed7c65f1183b3ec31bd` | `fb4f8601c3c723b3167a21bd2a7ce7d4b6530f39fc28cc9f1e09d56530c9c5ce` |
| `cross-platform-handoff` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `28e3e151419ab087885dedc891fcefcf84c6e5185a1917d80622be53ec1d53a6` | `0e6ce4fe6ab8969ca258b15bd386dceb89a4453b8b5208314b3bff07c85c4456` |
| `customer-research` | VERIFIED / REVIEWED / 未記錄 | `2252e5be75bc428eaef6a7faab6cd14a1e88135a09e8f5f2bf6c254b8979b5e5` | `f1cbda92e8537808c96b76186c357af22e4e98568125db607571acd472d85b14` |
| `deep-research` | VERIFIED / REVIEWED / 未記錄 | `44efe8eef875919259129da194333589d2ef4ee0f4230649db76fdfe71bf5918` | `b5cf32f3134e4dc4687aedf38c44252f23b1ea5bea096d4926aaccff72e16bd6` |
| `dispatching-parallel-agents` | VERIFIED / REVIEWED / 未記錄 | `32130e1049ec3ae067245cb575f2311c45c124fe7e5df30552cf02fa1cbd1008` | `1968923066f3b707eb01d1992cdf4c42284c3855f70253b9cd5000ff45fca13c` |
| `domain-modeling` | VERIFIED / REVIEWED / 未記錄 | `d25d55c062b49b11f3a60be3c5a9fff0b2e8bc0b7a7a2d907b93bac8383504b5` | `dd4c753a617bd7db97c34fd3e049581c4bc0c0590e8a8b1f97d3b9d6013131dc` |
| `emil-design-eng` | VERIFIED / REVIEWED / 未記錄 | `53c760e0ff69e9234d2f542d5870134c9bf9a4041a656f83dc87307f6e243bf9` | `defffff8bea4583897b001b9173ccd6fb6f8341fffc63a1891a38372137a1848` |
| `evidence-ledger` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `6599c13011392fea360f62e1d9315ab4eacd0ca0d9b08164508387e71bd0e38c` | `753d7a1b390f2172b1bb104fa6a7bf9cf1d441f4c8d3963f239a3a4cfff01210` |
| `executing-plans` | VERIFIED / REVIEWED / 未記錄 | `a9dad865b4c965a5a9bc439d161b063fe4b3542984959551506a9943e6b1cbe5` | `c4c3d8b628c51114cd165fb8246fe02744cd8be180032328391252e653028d9b` |
| `external-code-worker` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `77500668b7cc0c84a310574a2fef73a1c0b7a0b87a770ee2bdb15339783cc1e2` | `20a696f36448f88d01818a884d6c58595439ac0cf803e06cf29535ef05085fe4` |
| `find-animation-opportunities` | VERIFIED / REVIEWED / 未記錄 | `fb47e6ddb7ed5902c2ff3f300fd4cc0fad80e371e76d1949bb600d6574b5a6bc` | `38edd3c52f6fad37a27934b947c9e807736459ba0eeebf6ccf1fc869aadc01cc` |
| `finishing-a-development-branch` | VERIFIED / REVIEWED / 未記錄 | `6d37b173bd44d934e3f135bcae85d198b2d2de38bff47ad81919d4c74730df44` | `8db5a922b242dd4e1bf824cb91c13b3e8d8e8a86d6ceaf7f0774eb9cce909d65` |
| `frontend-design` | VERIFIED / REVIEWED / 未記錄 | `e62105c23141111ed9936e388c46314ca21bc6aeef9d71c1a5386635bbe0e04b` | `35c43b9d10c2388dbb228047ad028c989a14033750812125f351c85aa42c7a4a` |
| `gpt-taste` | VERIFIED / REVIEWED / 未記錄 | `132aea9f0abf31d07bfbcc776df17962a2b2dbca800adc7ed2e110f26664b03d` | `6a19b70e6b53761d5788f284c615bf93a07cd9f94d5f0a452520260d9d951523` |
| `grill-me` | VERIFIED / REVIEWED / 未記錄 | `b52a7a25366050cc87f5740ede16aa4f5b005ca2018a1303d9e1ecc7ba0e8361` | `19e660207b447acf6ee0d600471c02e549c7aca8fb3ab38fdc2c7056aa442fc8` |
| `grill-with-docs` | VERIFIED / REVIEWED / 未記錄 | `70a4a9e761775333d700d73e5cee76745ab3359146ed09f64dd4abab0e6f3d79` | `abc0fa7948db18b5fb0e1cc1c522ac5ff47d874e2da1e5df60619d79be11f38b` |
| `grilling` | VERIFIED / REVIEWED / 未記錄 | `ca128d6e661455cec6c9dc5109ccf477bf65561af1bf4addc97bcff39935c525` | `d806733216b16e51adad834e724bfec5540a436d06395bfc75b843cda9f7404b` |
| `hallmark` | VERIFIED / REVIEWED / 未記錄 | `41e77bd8dc265c196d07610cb694d54eb23d90fdf0e47e7a2d25c2f537c336a8` | `814fcf95a17ac8ce45b7d9c22584e1dcc592ce7a22c86d23bce20f297139366b` |
| `high-end-visual-design` | VERIFIED / REVIEWED / 未記錄 | `9f232ac99a149b0a3cd0eb57d20a941b782dcc4ec20afa98e6b5b8fb7f6ed3ea` | `2d11cdcefc8bf319429ee17d94d69a390802e2acf7163662d1eacbcf5be3ff79` |
| `hyperframes-cli` | VERIFIED / REVIEWED / 未記錄 | `7b9dab22eef553c76fd362a40cfc7e2dbcb4b871af8a94ce655eecc701a868de` | `1ea0ee445a628d1f7e8308b9b44ffdf9cd6b012d352476443afdbf26f02db093` |
| `hyperframes-core` | VERIFIED / REVIEWED / 未記錄 | `542d9416f8058b641641b8bde41ceb1f6d048a1774b01675eae1ceac47dbda7f` | `4dda519b1ed10ccbefffd001bef6e72c091ccdcf57ff68aaf4563100130cf002` |
| `image` | VERIFIED / REVIEWED / 未記錄 | `80fcf9b2eac11bb407e11cd6114fd39f00e74e039f5bd009cd58d6c9ac237d89` | `9bd0e962508d134fab19c48d34dfec132e2d1b3e88089352f3581dae9d9c090d` |
| `impeccable` | VERIFIED / REVIEWED / 未記錄 | `a08153795f2c3e0aa9d33b75525c0b4a2bfac45d00b6a054f252b41e9a13caaf` | `9fecbfd12fc742410dda295090a28d303dfb4c958b0757cec047e4659cadb66d` |
| `improve-animations` | VERIFIED / REVIEWED / 未記錄 | `91e72e8b26e81bb8402b88ff027bc1491da48f3c7ee4ad605c553488c0034d2f` | `f7bcd002f28be07c3c4d53a57af59950cff80645a9b4b94f59fa1f4810b66d5b` |
| `industrial-brutalist-ui` | VERIFIED / REVIEWED / 未記錄 | `3b2721dda4566f79d769a4744d1f26113dc1ef9e598181d51fd4b4f62a8a9492` | `bd9c7fd04ae149531eb6bd0d4e8dceee57aa6877fcef3d67ced90e68e755affa` |
| `minimalist-ui` | VERIFIED / REVIEWED / 未記錄 | `f76f27e11d9cd2ef86b41a9778d85be10c16674b0d2757376307a410b6c28b43` | `1a292d1459292649dc5b422e029093259b6127e7df2f37ad8c22033174333a57` |
| `performance` | VERIFIED / REVIEWED / 未記錄 | `87b1f9a0fe6a500fd992dcd87a762e915f403f80d89f478a06eb7206fc660e45` | `3abf4a1dbcb60143dcc351f85093bcf01420d274583ceeceaad8dcf6c6024de1` |
| `pick-ui-library` | VERIFIED / REVIEWED / 未記錄 | `a0ebae080df496d3a7ecf92462962d8027e98fd5f0f4293bc464927684cc9b50` | `26c7dc79e9f38550076bd2643f591bbbd2b839895e4861fdd3e8354af4f0775d` |
| `product-marketing` | VERIFIED / REVIEWED / 未記錄 | `96d9321ee176e69a7d10320d61f2aa65ae9efd382c7559b1f83d85c798a7079e` | `75bbf1e4a8803417ffd51c33c718e6831d2b6e35732c6861cd18c74a8512c4da` |
| `project-kickoff` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `b72aca36e120c45cf10219ebc4dc43a6307ea4cffe95003b52de7e6212fe084e` | `cb330679fc8f9fdbe7c6198c961e3ac89aadb1fb65cec920bf7918654ed1eed2` |
| `prototype` | VERIFIED / REVIEWED / 未記錄 | `efb336c30a1f6853eeab538a71d3a1eb7f1530e56070bb3bf2d8324b5142172a` | `848a67552f2df8cd61cdcbacdbf7eb6f59567ae0bb79dfbb56ba7e762793a88a` |
| `receiving-code-review` | VERIFIED / REVIEWED / 未記錄 | `f6844841cb4ef5ebb90ce73831cd03e8262c2b78d3aba877a5ff4581bbe069de` | `091df1629510af1b92fc4abd6f96732ebedb4cb2c0f3457e8f2740b0504a2438` |
| `release-gate` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `bd71f1003343a210ed0cc2c975544b965cca218699749071abdf0f4cf5bed526` | `fac3d74c6512927a73d31c67cf1fd4b5c8862dc9767ffbfd229f5811a0c0173a` |
| `requesting-code-review` | VERIFIED / REVIEWED / 未記錄 | `801a7179db831f18c19b15c26f728865c21bff49c6f9fa40f045d7a5ebe2346a` | `d71cc01ba56d2325cf8af5f7c11837819b63ecd57de0bfdb812f7f3ff7751df8` |
| `research` | VERIFIED / REVIEWED / 未記錄 | `88abf8b3c8bb7bfa23dcc1577e26089d141e1c517665b744085ce10fddbd56e0` | `524b404b1ca373a8b00f63a64667ec4b0a61c3c9cf4e8f246e639be859bb6979` |
| `review-animations` | VERIFIED / REVIEWED / 未記錄 | `d8a5f428f939c05cb0192d44baa99548b34a0be95efe374a1c6462c76ece22ab` | `9b9766965a0d9ca2afd0a1b44e74386810008a1afdd968c62b6aa84c150cc20f` |
| `seo` | VERIFIED / REVIEWED / 未記錄 | `1c69f65ce0f318e0846ee40c6f444237a5ca6c7e86a73d10c08c72a02511f30c` | `29598896bc085d1491f0b3f5bc78b04dc228d582a108a0179e919e3908fd3541` |
| `seo-audit` | VERIFIED / REVIEWED / 未記錄 | `a8b8b60081bd126084639a1e6ca2e3a02965af38a72d9c745dc563337e8b7d87` | `cc06b656a518e421086ebd33657e46974e0375663a331b161ec9ac56711bb7cd` |
| `site-architecture` | VERIFIED / REVIEWED / 未記錄 | `09decdcb8d52631a80aab22e0a2796770b390510818fcd1d465e183c46d71c64` | `e04808dc4d2b3cd20640de970ca21e8c337637522620e6a257a5938c8d15b0a4` |
| `social` | VERIFIED / REVIEWED / 未記錄 | `cfaeef0d22574a2e74451172505b3dc0c6a550a4e9917d9e5d428b4d8f8c04f5` | `5b4db173f8c1fc6d2b1fd7de361f1372f96be7494701e20fe47f28a6fb0bd9dc` |
| `social-visual-production` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `d2e0fa0c368f65438e232a19de502a1eded898ba616953ce719c8650191d4f4c` | `dc628b92c3570bf9a301e9035e23e74e011a9aa993ffcdf5195bb077d6aa3307` |
| `subagent-driven-development` | VERIFIED / REVIEWED / 未記錄 | `f8285777a2e2fef8dacfb732628b43f3d5fba679fcc6ec15449b568ed7e4c36e` | `8dd1b8e698edec3700c6d89517dbe96febd3bacd3f6ea21c1a3569c62ea104b5` |
| `systematic-debugging` | VERIFIED / REVIEWED / 未記錄 | `103d52f5e7e3b89c64dec3a752fd178dc47e825a24769dfcd436bb85849483a5` | `808fc5717aa88ad65efff312b11c186294d3e6ee301afb584e2f86599b137787` |
| `talking-head-recut` | VERIFIED / REVIEWED / 未記錄 | `11bcb188268bffd6081766cd44692e39ef6b4ab39ff6576ceffda28b24c6aa4e` | `98f572c6d1195e25653dddf7ee855571125cc46e908619095149a0030af666ff` |
| `test-driven-development` | VERIFIED / REVIEWED / 未記錄 | `ddb472f7ae9ddbee6699f3078a76d96e5cf2673c80b608a529d1d725f0f606a1` | `bf1b8216e523851a411e91d429a7c1c2a173e79d88957bc78e348218d50edd54` |
| `using-git-worktrees` | VERIFIED / REVIEWED / 未記錄 | `3e568b424c6cca2ad130526ce309818bfb8bcd27b0b42ebb807bfe700bfdbbf4` | `8cfb86f121269e8f7f12361e6795c4f6738828340e28964c9229d365666c9edd` |
| `verification-before-completion` | VERIFIED / REVIEWED / 未記錄 | `18263ed61e7280693e66d9dbf71a71b326c84c8b6ee22e3dadd792b48fd1ebad` | `2befe7fc55bcadaa3d97dd9e8efeb633d2561c0ebe74c5a8b17c4d9e7e4520b3` |
| `video` | VERIFIED / REVIEWED / 未記錄 | `3910c362093f9563358e734372ee3394e6fd289b92da051e87a23c0607221976` | `73b777faa3bf2d5eb8dd218df02681881560e46c5355863cd4b93b752b8ebffb` |
| `web-quality-audit` | VERIFIED / REVIEWED / 未記錄 | `11d60f31959c54ce13b90e280a6b14bd373942c40d8c2e9b49eab07650a08f13` | `4c3b04c727c11a819910b28056834ec7ae6e891ce5a16ca216f5a1a490f961a3` |
| `webapp-testing` | VERIFIED / REVIEWED / 未記錄 | `7102e1d5f0edca8deb0ece1fab8937f3cb87fd9629fdee7d85a4472fddf36705` | `8bc27790f6e6dfc2bfa6692326d4518baacf6a31dcc646d963c729adad2f7e34` |
| `writing-plans` | VERIFIED / REVIEWED / 未記錄 | `e34ed63aeb2d28a8ae77ae6eb522cff428329c08047368be82ded3086e0bf544` | `48508f44bbfd7d24b029fbf3a314f3cd14c9615599059366e922f47b8dc08cf2` |
| `writing-skills` | VERIFIED / REVIEWED / 未記錄 | `90a66b0884d42d5c3eb974d145516fd0bbf6de3c69e10702643b26bfacc362c0` | `d34db5c8aed6a4e0440132bd0613aace70a693ec7819d5637ad77481d8e10d1b` |
| `zh-hk-copy-craft` | VERIFIED / PACKAGE_REVIEWED / LIVE_NOT_RUN | `eb1042c07ce2cfde9066f18fec28f0126c76ff646f6f4cf18a79ec8ea43bd792` | `9515ddb049c8fabf4384dae0bcbbcde7bc43e779eb0467a20c2c6b01f3ca0517` |

## 附錄 D. 現行 agents 同 skills of agent

### 8 個角色、三平台對照

以下係 roles.json／adapter 設定值，唔係今輪逐個派工後觀察到嘅 model。所有固定 route 仍受 high-or-above 政策約束；重要研究、架構、實作及 review 必須按實際 work_class 使用 Astra，唔可因角色預設 Terra 就降級。Cursor 保持 Auto／inherit，唔指定隱藏 backend。

| 角色 | 責任（來源 metadata） | Claude 設定 | Codex 設定 | Cursor | 固定預載 skills |
| --- | --- | --- | --- | --- | --- |
| `pw-researcher` | Research primary sources and return cited facts, inferences and unknowns. Do not edit source. | claude-sonnet-5 / high | gpt-5.6-terra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-architecture-advisor` | Compare architectures and risks against the approved scope; no code edits. | claude-opus-5 / high | gpt-6-astra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-design-director` | Recommend the single approved visual direction; no implementation until a writer contract exists. | claude-opus-5 / high | gpt-6-astra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-marketing-content-specialist` | Draft/edit approved content using claims and voice. Never invent proof; delegated source changes require a writer contract. | claude-sonnet-5 / high | gpt-5.6-terra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-independent-reviewer` | Review the pinned SHA independently; report substantiated findings with file/line. Do not change source or bless your own implementation. | claude-opus-5 / high | gpt-6-astra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-release-verifier` | Inspect fresh deterministic evidence. Report not-run checks. Do not merge, publish or deploy. | claude-sonnet-5 / high | gpt-6-astra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-isolated-code-worker` | Write only inside an approved isolated worktree. Use the runner task contract and return changes/evidence. No nested dispatch, push, merge, credentials or network expansion. | claude-sonnet-5 / high | gpt-5.6-terra / high | inherit / Auto | 無；每個 phase 選 |
| `pw-skill-curator` | Inspect upstream identity, references, scripts, license and evals. Do not install while acting as a read-only subagent. Main-session installer performs approved writes. | claude-sonnet-5 / high | gpt-5.6-terra / high | inherit / Auto | 無；每個 phase 選 |

主 session 身份：`control-tower`、`integration-owner`。Aliases：`debugger` → `isolated-code-worker:debug`；`security-advisor` → `independent-reviewer:security`；`marketing-strategist` → `marketing-content-specialist:strategy`。

### 實際 24 份 adapters：權限與位置

| 平台 | Adapter | Model／effort 欄位 | 工具／權限欄位 | Skills 欄位 |
| --- | --- | --- | --- | --- |
| codex | [pw-architecture-advisor](<C:/Users/phili/.codex/agents/pw-architecture-advisor.toml>) | gpt-6-astra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-design-director](<C:/Users/phili/.codex/agents/pw-design-director.toml>) | gpt-6-astra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-independent-reviewer](<C:/Users/phili/.codex/agents/pw-independent-reviewer.toml>) | gpt-6-astra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-isolated-code-worker](<C:/Users/phili/.codex/agents/pw-isolated-code-worker.toml>) | gpt-5.6-terra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-marketing-content-specialist](<C:/Users/phili/.codex/agents/pw-marketing-content-specialist.toml>) | gpt-5.6-terra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-release-verifier](<C:/Users/phili/.codex/agents/pw-release-verifier.toml>) | gpt-6-astra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-researcher](<C:/Users/phili/.codex/agents/pw-researcher.toml>) | gpt-5.6-terra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| codex | [pw-skill-curator](<C:/Users/phili/.codex/agents/pw-skill-curator.toml>) | gpt-5.6-terra / high | {"sandbox_mode": "read-only"} | 無固定預載 |
| claude | [pw-architecture-advisor](<C:/Users/phili/.claude/agents/pw-architecture-advisor.md>) | claude-opus-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| claude | [pw-design-director](<C:/Users/phili/.claude/agents/pw-design-director.md>) | claude-opus-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| claude | [pw-independent-reviewer](<C:/Users/phili/.claude/agents/pw-independent-reviewer.md>) | claude-opus-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| claude | [pw-isolated-code-worker](<C:/Users/phili/.claude/agents/pw-isolated-code-worker.md>) | claude-sonnet-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| claude | [pw-marketing-content-specialist](<C:/Users/phili/.claude/agents/pw-marketing-content-specialist.md>) | claude-sonnet-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| claude | [pw-release-verifier](<C:/Users/phili/.claude/agents/pw-release-verifier.md>) | claude-sonnet-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| claude | [pw-researcher](<C:/Users/phili/.claude/agents/pw-researcher.md>) | claude-sonnet-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep,WebSearch,WebFetch"} | 無固定預載 |
| claude | [pw-skill-curator](<C:/Users/phili/.claude/agents/pw-skill-curator.md>) | claude-sonnet-5 / high | {"maxTurns": 20, "permissionMode": "plan", "tools": "Read,Glob,Grep"} | 無固定預載 |
| cursor | [pw-architecture-advisor](<C:/Users/phili/.cursor/agents/pw-architecture-advisor.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-design-director](<C:/Users/phili/.cursor/agents/pw-design-director.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-independent-reviewer](<C:/Users/phili/.cursor/agents/pw-independent-reviewer.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-isolated-code-worker](<C:/Users/phili/.cursor/agents/pw-isolated-code-worker.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-marketing-content-specialist](<C:/Users/phili/.cursor/agents/pw-marketing-content-specialist.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-release-verifier](<C:/Users/phili/.cursor/agents/pw-release-verifier.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-researcher](<C:/Users/phili/.cursor/agents/pw-researcher.md>) | inherit / — | {"readonly": true} | 無固定預載 |
| cursor | [pw-skill-curator](<C:/Users/phili/.cursor/agents/pw-skill-curator.md>) | inherit / — | {"readonly": true} | 無固定預載 |

Codex adapters 用 read-only；Claude 用 plan + Read/Glob/Grep（researcher 另有 WebSearch/WebFetch）；Cursor readonly=true。source writer 必須另經具體工作合約／隔離 runner，以上全域角色唔直接取得寫權。

### 下一版可採用嘅「角色 → 按需 skills」配搭（純提案）

| 角色 | 任務成立時先選 | 唔固定預載嘅理由 |
| --- | --- | --- |
| researcher | research；需要正式長篇先 deep-research；claims 任務配 evidence-ledger | 研究範圍及證據量每次不同 |
| architecture-advisor | brainstorming、codebase-design；複雜 domain 先 domain-modeling | 先讀 repo，再決定要幾多設計程序 |
| design-director | 一個 repo style lead＋中文排版規格；有動畫再選對應 leaf | 避免多個風格來源同時控制同一畫面 |
| marketing-content-specialist | 按目標揀 product-marketing／customer-research／copywriting／copy-editing；香港內容配 zh-hk-copy-craft | 定位、研究、寫稿、修稿係不同任務 |
| independent-reviewer | 依 diff 類型揀 review／security／web quality leaves | 新 context＋pinned evidence，唔自行實作 findings |
| release-verifier | release-gate＋repo acceptance；有 browser 流程先 webapp-testing | release 標準屬該 repo，唔有一套到處都適用 |
| isolated-code-worker | 選一個 execution 方法；bug 用 systematic-debugging；行為改動配 TDD；完成驗證 | 工具／可寫路徑由實際 contract 決定 |
| skill-curator | 供應鏈審查清單＋license／scripts／network／source pin；維護才 writing-skills | 新候選未過審查前唔執行其 scripts |

以上名稱指向附錄 B／C 嘅入口；將來真正 dispatch 時仍要直接提供該 agent 能開啟嘅絕對 SKILL.md 路徑及本輪角色。呢張配搭表本身唔算 dispatch。

## 附錄 E. 舊 repo 保存嘅 library、agents 同安裝紀錄

以下係歷史設計，保留方便遷移比較。舊資料中 medium、balanced、restore custom、global style 等字樣 **唔符合或唔代表現行政策**；唔可直接用呢份附錄重新部署。

### 15 個舊 agent–skill 配搭

| 平台／agent | 舊 model／effort | 權限 | 固定預載 skills（原紀錄） | Trigger |
| --- | --- | --- | --- | --- |
| claude / `researcher` | sonnet / medium | read-only | evidence-first-research&#124;deep-research | current/niche/disputed research |
| claude / `marketing-strategist` | sonnet / high | read-only | product-marketing&#124;customer-research&#124;content-strategy&#124;cro&#124;site-architecture | positioning/audience/CRO |
| claude / `writing-editor` | sonnet / high | read-only | copywriting&#124;copy-editing&#124;zh-hant-register&#124;claim-boundary-editor | approved copy and register |
| claude / `solution-architect` | opus / high | read-only | — | architecture/migration |
| claude / `creative-director` | opus / high | read-only | — | visual critique |
| claude / `debugger` | sonnet / high | write-scoped | systematic-debugging&#124;test-driven-development&#124;verification-before-completion | reproducible failures |
| claude / `skill-curator` | sonnet / high | read-only | skill-supply-chain-review | external skill audit |
| codex / `explorer` | balanced / medium | read-only | — | execution-path mapping |
| codex / `architect` | strongest-general / high | read-only | — | architecture review |
| codex / `test_analyst` | balanced / high | read-only | — | test analysis |
| codex / `reviewer` | strongest-general / high | read-only | independent-code-review | independent review |
| codex / `release_auditor` | strongest-general / xhigh | read-only | release-audit | go/no-go |
| codex / `skill_auditor` | balanced / high | read-only | codex-skill-supply-chain-review | skill audit |
| cursor / `visual-verifier` | inherit / high-if-supported | read-only | — | visual QA |
| cursor / `browser-qa` | inherit / medium/high | read-only | — | browser QA |

| 平台 | 舊 agent 定義來源 | Model／effort 欄位 | Skills 欄位 |
| --- | --- | --- | --- |
| codex | [architect](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/codex/architect.toml>) | gpt-5.6-sol / high | — |
| codex | [explorer](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/codex/explorer.toml>) | gpt-5.6-terra / medium | — |
| codex | [release_auditor](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/codex/release-auditor.toml>) | gpt-5.6-sol / xhigh | — |
| codex | [reviewer](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/codex/reviewer.toml>) | gpt-5.6-sol / high | — |
| codex | [skill_auditor](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/codex/skill-auditor.toml>) | gpt-5.6-terra / high | — |
| codex | [test_analyst](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/codex/test-analyst.toml>) | gpt-5.6-terra / high | — |
| claude | [creative-director](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/creative-director.md>) | opus / high | — |
| claude | [debugger](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/debugger.md>) | sonnet / high | systematic-debugging；test-driven-development；verification-before-completion |
| claude | [marketing-strategist](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/marketing-strategist.md>) | sonnet / high | product-marketing；customer-research；content-strategy；cro；site-architecture |
| claude | [researcher](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/researcher.md>) | sonnet / medium | evidence-first-research；deep-research |
| claude | [skill-curator](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/skill-curator.md>) | sonnet / high | skill-supply-chain-review |
| claude | [solution-architect](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/solution-architect.md>) | opus / high | — |
| claude | [writing-editor](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/claude/writing-editor.md>) | sonnet / high | copywriting；copy-editing；zh-hant-register；claim-boundary-editor |
| cursor | [browser-qa](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/cursor/browser-qa.md>) | inherit / — | — |
| cursor | [visual-verifier](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/agents/cursor/visual-verifier.md>) | inherit / — | — |

### 27 項 GLOBAL-SKILLS-MATRIX 原紀錄

| Skill | 舊 scope／位置 | Consumers／invocation | Owner／stage | 舊 status／notes |
| --- | --- | --- | --- | --- |
| `grill-me` | global；~/.claude/skills | Claude,Cursor；manual | Claude main；Day 1 | keep；Requires grilling |
| `grilling` | global；~/.claude/skills | Claude,Cursor；dependency | Claude main；Day 1 | keep；Primitive for grill-me |
| `hallmark` | global；~/.claude/skills | Claude,Cursor；manual | Claude strategy / Cursor audit only；Day 1 | keep；Study/audit; no normal production writing in Claude |
| `impeccable` | global；~/.claude/skills | Claude,Cursor；manual | Cursor production；Day 1 | keep；Install full folder with scripts/references |
| `frontend-design` | global；~/.claude/skills | Claude,Cursor；narrow-auto | Cursor；Day 1 | keep；Neutral baseline |
| `deep-research` | global；~/.claude/skills | Claude；agent-preloaded | researcher；Day 1 | keep；— |
| `content-strategy` | global；~/.claude/skills | Claude；agent-preloaded | marketing-strategist；Day 1 | keep；— |
| `copywriting` | global；~/.claude/skills | Claude；agent-preloaded | copywriter-zh；Day 1 | keep；— |
| `cro` | global；~/.claude/skills | Claude；agent-preloaded | marketing-strategist；Day 1 | keep；— |
| `hk-tw-marketing` | global；~/.claude/skills | Claude,Cursor；agent-preloaded | copywriter-zh；Day 1 | restore custom；Back up full folder first |
| `humanizer-zh` | global；~/.claude/skills | Claude；agent-preloaded | copywriter-zh；Day 1 | restore custom；Fix description before use |
| `systematic-debugging` | global；~/.claude/skills | Claude,Cursor；agent-preloaded | debugger；Day 1 | keep；— |
| `test-driven-development` | global；~/.claude/skills | Claude,Cursor；agent-preloaded | debugger；Day 1 | keep；— |
| `verification-before-completion` | global；~/.claude/skills | Claude,Cursor；agent-preloaded | debugger；Day 1 | keep；— |
| `vercel-react-best-practices` | global；~/.claude/skills | Claude,Cursor；narrow-auto | Cursor；Day 1 | keep；Next/React only |
| `vercel-composition-patterns` | global；~/.claude/skills | Claude,Cursor；narrow-auto | Cursor；Day 1 | keep；Next/React only |
| `minimalist-ui` | global style library；~/.claude/skills | Claude,Cursor；manual | style lab；restore after smoke tests | keep；One base style per lane |
| `industrial-brutalist-ui` | global style library；~/.claude/skills | Claude,Cursor；manual | style lab；restore after smoke tests | keep；One base style per lane |
| `high-end-visual-design` | global style library；~/.claude/skills | Claude,Cursor；manual | style lab；restore after smoke tests | keep；One base style per lane |
| `gpt-taste` | global style library；~/.claude/skills | Claude,Cursor；manual | style lab；restore after smoke tests | keep；Do not combine with other base style skills |
| `apple-design` | global interaction library；~/.claude/skills | Claude,Cursor；manual | style lab；optional | keep；Interaction philosophy, not universal authority |
| `emil-design-eng` | global interaction library；~/.claude/skills | Claude,Cursor；manual | style lab；optional | keep；Detail philosophy |
| `redesign-existing-projects` | none；archive | none；off | none；never | archive；Unsafe fabrication guidance and redundant |
| `lconcept-discovery` | project；&lt;repo&gt;/.claude/skills | Claude,Cursor；manual | Claude main；project start | keep；Docs only |
| `lconcept-style-lab` | project；&lt;repo&gt;/.claude/skills | Claude,Cursor；manual | Claude main；after Gate 1 | keep；No code in Claude |
| `lconcept-case-study` | project；&lt;repo&gt;/.claude/skills | Claude,Cursor；manual | Claude content；after evidence | keep；Evidence-bound |
| `lconcept-release-review` | project；&lt;repo&gt;/.agents/skills | Codex；explicit manual | Codex；release | keep；Do not implicitly invoke |

### 25 個 custom skill source

呢度係 source folder 清單；唔代表每項已安裝。description 係來源節錄，完整內容由連結開啟。

| Source skill | 用途節錄 | Frontmatter | Folder／scripts／references 數量 |
| --- | --- | --- | --- |
| [capability-router](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/capability-router/SKILL.md>) | Use at the start of substantial, ambiguous, high-risk, research-heavy, design-heavy, or multi-stage work to recommend the smallest useful model, skill, agent, advisor, or second-harness route. Do not use for tr… | parsed | 2 / 0 / 1 |
| [claim-boundary-editor](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/claim-boundary-editor/SKILL.md>) | Review public-facing factual language and keep every claim inside its evidence, permission, date, scope, and uncertainty boundary. Use for websites, proposals, case studies, reports, bios, awards, metrics, and … | parsed | 1 / 0 / 0 |
| [codex-delegate](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/codex-delegate/SKILL.md>) | Delegate a bounded exploration, independent code review, release audit, or explicitly transferred implementation worktree to Codex. Requires user confirmation and preserves one-write-owner rules. | parsed | 2 / 0 / 0 |
| [codex-project-bootstrap](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/codex-project-bootstrap/SKILL.md>) | Codex-primary project bootstrap. Interviews one question at a time, creates project instructions/profile, chooses minimal project packs under `.agents/skills`, and stops before implementation. | parsed | 2 / 0 / 0 |
| [codex-skill-supply-chain-review](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/codex-skill-supply-chain-review/SKILL.md>) | Codex-specific read-only inspection of third-party agent skills before installation. Reviews provenance, commit, license, scripts, permissions, network, prompt injection, path access, dependencies, and duplicat… | parsed | 2 / 0 / 0 |
| [codex-task-router](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/codex-task-router/SKILL.md>) | Use when a Codex request needs routing by ownership mode, model or effort, skill, specialist, or approval checkpoint. | parsed | 1 / 0 / 0 |
| [evidence-first-research](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/evidence-first-research/SKILL.md>) | Evidence-led method for current, niche, disputed, or high-stakes questions. Frames the decision, prioritizes primary sources, separates fact from inference, reconciles disagreements, and reports unresolved gaps… | parsed | 1 / 0 / 0 |
| [handoff](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/handoff/SKILL.md>) | Create a concise repository-grounded handoff for another agent or fresh session when explicitly requested. Records approved decisions, exact state, evidence, and next scope without copying private reasoning or … | parsed | 2 / 0 / 0 |
| [independent-code-review](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/independent-code-review/SKILL.md>) | Independent read-only review of a diff, branch, commit, or uncommitted change. Finds correctness, security, regression, test, accessibility, and performance risks without editing or redesigning. | parsed | 2 / 0 / 0 |
| [project-bootstrap](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/project-bootstrap/SKILL.md>) | Create a minimal project AI profile before implementation by interviewing the user one question at a time, choosing a primary harness/write owner, selecting only relevant skill packs, and generating project ins… | parsed | 2 / 0 / 0 |
| [prototype-spike](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/prototype-spike/SKILL.md>) | Build or plan a disposable, time-boxed prototype that answers one explicit feasibility, interaction, architecture, or design question. Label it throwaway and define the decision and stop condition first. | parsed | 2 / 0 / 0 |
| [release-audit](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/release-audit/SKILL.md>) | Explicit read-only release-candidate audit across build, tests, routes, metadata, accessibility, performance, forms, links, redirects, secrets, private-source leakage, placeholders, and unsupported claims. | parsed | 2 / 0 / 0 |
| [skill-pack-manager](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/skill-pack-manager/SKILL.md>) | Enable, disable, install, update, or remove a declared skill pack after source audit and user approval. Maintains the install lock, avoids duplicate names, and respects global versus project scope. | parsed | 2 / 0 / 0 |
| [skill-supply-chain-review](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/skill-supply-chain-review/SKILL.md>) | Inspect a complete third-party skill repository or folder before installation. Review provenance, license, scripts, network actions, permissions, prompt injection, dependency, path, and duplicate-name risk. Ret… | parsed | 1 / 0 / 0 |
| [style-atmospheric-cinematic](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-atmospheric-cinematic/SKILL.md>) | Explore an atmospheric-cinematic direction using light, depth, sequence, sound/motion potential, and visual tension while preserving usability and performance. Principles only. | parsed | 2 / 0 / 0 |
| [style-editorial-minimal](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-editorial-minimal/SKILL.md>) | Explore an editorial-minimal direction built on typographic hierarchy, asymmetry, deliberate whitespace, restrained surfaces, and image-led storytelling. Principles only; no fixed fonts or colors. | parsed | 2 / 0 / 0 |
| [style-industrial-brutalist](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-industrial-brutalist/SKILL.md>) | Explore an industrial-brutalist direction using explicit structure, hard contrast, mechanical rhythm, raw material cues, and purposeful utility. Principles only; no fixed fonts or colors. | parsed | 2 / 0 / 0 |
| [style-lanes](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-lanes/SKILL.md>) | Plan two or three bounded, deliberately different visual directions from one approved brief. Keep content, imagery, proof, CTA, and prototype scope fixed; assign references by role and use exactly one style pre… | parsed | 2 / 0 / 0 |
| [style-playful-tactile](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-playful-tactile/SKILL.md>) | Explore a playful-tactile direction using approachable shapes, physical feedback, controlled surprise, and human-scale detail without becoming childish or toy-like. Principles only. | parsed | 2 / 0 / 0 |
| [style-premium-luxury](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-premium-luxury/SKILL.md>) | Explore a premium-luxury direction through material restraint, exceptional typography, art direction, pacing, and selective detail. Principles only; never assume gold, serif, dark mode, glass, or large shadows. | parsed | 2 / 0 / 0 |
| [style-technical-utilitarian](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/style-technical-utilitarian/SKILL.md>) | Explore a technical-utilitarian direction optimized for clarity, system behavior, dense information, and operational confidence. Principles only. | parsed | 2 / 0 / 0 |
| [voice-profile-builder](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/voice-profile-builder/SKILL.md>) | Build a project-local writing voice profile from approved authentic samples. Use only when the user explicitly wants a reusable personal or brand voice; never infer a voice from random chat or AI-edited materia… | parsed | 2 / 0 / 0 |
| [web-media-contract](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/web-media-contract/SKILL.md>) | Manual workflow for prominent website images, background video, animated media, blend modes, posters, responsive crops, and reduced-motion fallbacks. Use when a website direction relies on media as a structural… | parsed | 2 / 0 / 0 |
| [website-production-flow](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/website-production-flow/SKILL.md>) | 未解析；description 含未加引號的冒號 | invalid-yaml | 2 / 0 / 0 |
| [zh-hant-register](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/custom-skills/zh-hant-register/SKILL.md>) | 未解析；description 含未加引號的冒號 | invalid-yaml | 1 / 0 / 0 |

### 舊 INSTALL-LOCK：保留來源與 verdict，唔當作現行 deployment

| 項目／平台 | Scope／destination | 來源與固定 SHA | 舊 verdict／license／日期 |
| --- | --- | --- | --- |
| `hallmark` / claude | global；~/.claude/skills/hallmark | Nutlope/hallmark；`13ac0ec7e148655948100b6396439e481361d690`；skills/hallmark | CONDITIONAL PASS (blocking condition = the directive-mandated manual-flag patch; discharged at install)；MIT (repo-root LICENSE copied into the installed folder)；2026-08-31 |
| `frontend-design` / claude | global；~/.claude/skills/frontend-design | anthropics/skills；`3b3fad96af16a10759d930941b4520ba0c40edae`；skills/frontend-design | PASS；Apache-2.0 (per-skill LICENSE.txt ships in folder)；2026-08-31 |
| `grill-me` / claude | global；~/.claude/skills/grill-me | mattpocock/skills；`6654f6b60cd9d5be8b54c6fafe44346dabeb3b76`；skills/productivity/grill-me | PASS；MIT (repo-root LICENSE)；2026-08-31 |
| `grilling` / claude | global；~/.claude/skills/grilling | mattpocock/skills；`6654f6b60cd9d5be8b54c6fafe44346dabeb3b76`；skills/productivity/grilling | PASS；MIT (repo-root LICENSE)；2026-08-31 |
| `decide` / claude | global；~/.claude/skills/decide | coreyhaines31/makerskills；`33cb3870685a34522d91287869aef62170bdbcf7`；skills/decide | CONDITIONAL PASS (sole meaningful condition = manual flag; coincides with ACTIVE-GLOBAL-PROFILE's declared end state for decide, so discharged at install)；MIT (repo-root LICENSE copied into the installed folder)；2026-08-31 |
| `product-marketing` / claude | global；~/.claude/skills/product-marketing | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/product-marketing | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `customer-research` / claude | global；~/.claude/skills/customer-research | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/customer-research | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `content-strategy` / claude | global；~/.claude/skills/content-strategy | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/content-strategy | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `copywriting` / claude | global；~/.claude/skills/copywriting | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/copywriting | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `copy-editing` / claude | global；~/.claude/skills/copy-editing | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/copy-editing | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `cro` / claude | global；~/.claude/skills/cro | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/cro | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `site-architecture` / claude | global；~/.claude/skills/site-architecture | coreyhaines31/marketingskills；`e55de886fe7580ec75cdb7ded5092b33f7d4ed58`；skills/site-architecture | CONDITIONAL PASS (see marketingskills batch note below)；MIT (repo-root LICENSE copied into each installed folder)；2026-08-31 |
| `impeccable` / claude | global；~/.claude/skills/impeccable | pbakaus/impeccable；`b0594c72d18006b5865c70eb3a97e8b04064e600`；plugin/skills/impeccable | CONDITIONAL_PASS_LOCAL_SAFE_CORE；Apache-2.0 (repo-root LICENSE and NOTICE.md copied into the installed folder)；2026-08-31 |

完整歷史 patches／advisory notes 仍留喺 [INSTALL-LOCK.yml](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/docs/ai/INSTALL-LOCK.yml>)。舊 lock 有改 upstream frontmatter 嘅紀錄；今次重建以目前「上游原檔不改」規則處理，唔複製舊 patch 習慣。

## 附錄 F. 平台內建與 plugins：檔案、設定、session 分開

### Codex system（6）同 Cursor bundled（26）

#### Codex system

| 名稱／入口 | 用途節錄 | 今輪可見程度 |
| --- | --- | --- |
| [imagegen](<C:/Users/phili/.codex/skills/.system/imagegen/SKILL.md>) | Generate or edit raster images when the task benefits from AI-created bitmap visuals such as photos, illustrations, textures, sprites, mockups, or transparent-background cutouts. Use when Codex should create a … | session 可見 |
| [openai-docs](<C:/Users/phili/.codex/skills/.system/openai-docs/SKILL.md>) | Use for Codex models/pricing, scheduled tasks, skills, settings, setup, troubleshooting, customization, automations, and self-knowledge—including 'you,' 'your,' 'this app,' or 'this coding agent' when they refe… | session 可見 |
| [plugin-creator](<C:/Users/phili/.codex/skills/.system/plugin-creator/SKILL.md>) | Create and scaffold plugin directories for Codex with a required `.codex-plugin/plugin.json`, optional plugin folders/files, valid manifest defaults, and personal-marketplace entries by default. Use when Codex … | session 可見 |
| [review-agent](<C:/Users/phili/.codex/skills/.system/review-agent/SKILL.md>) | Perform a read-only, defect-first review of a specified code change and return every actionable finding. Use when another agent delegates review of uncommitted changes, a base-branch diff, a commit, or custom r… | 磁碟可見；未核實 native 載入 |
| [skill-creator](<C:/Users/phili/.codex/skills/.system/skill-creator/SKILL.md>) | Create or update a Codex skill with appropriately scoped instructions and any needed supporting resources. | session 可見 |
| [skill-installer](<C:/Users/phili/.codex/skills/.system/skill-installer/SKILL.md>) | Install Codex skills into $CODEX_HOME/skills from a curated list or a GitHub repo path. Use when a user asks to list installable skills, install a curated skill, or install a skill from another repo (including … | session 可見 |

#### Cursor bundled

| 名稱／入口 | 用途節錄 | 今輪可見程度 |
| --- | --- | --- |
| [automate](<C:/Users/phili/.cursor/skills-cursor/automate/SKILL.md>) | Use this skill to create Cursor Automations. | 磁碟可見；未核實 native 載入 |
| [autopilot](<C:/Users/phili/.cursor/skills-cursor/autopilot/SKILL.md>) | Keep a PR merge-ready by triaging comments, resolving clear conflicts, and fixing CI in a loop. | 磁碟可見；未核實 native 載入 |
| [canvas](<C:/Users/phili/.cursor/skills-cursor/canvas/SKILL.md>) | A Cursor Canvas is a live React app that the user can open beside the chat. You MUST use a canvas when the agent produces a standalone analytical artifact — quantitative analyses, billing investigations, securi… | 磁碟可見；未核實 native 載入 |
| [create-hook](<C:/Users/phili/.cursor/skills-cursor/create-hook/SKILL.md>) | Create Cursor hooks. Use when you want to create a hook, write hooks.json, add hook scripts, or automate behavior around agent events. | 磁碟可見；未核實 native 載入 |
| [create-rule](<C:/Users/phili/.cursor/skills-cursor/create-rule/SKILL.md>) | Create Cursor rules for persistent AI guidance. Use when you want to create a rule, add coding standards, set up project conventions, configure file-specific patterns, create RULE.md files, or asks about .curso… | 磁碟可見；未核實 native 載入 |
| [create-skill](<C:/Users/phili/.cursor/skills-cursor/create-skill/SKILL.md>) | Create Cursor Agent Skills. Use when authoring a new skill or asking about SKILL.md structure. | 磁碟可見；未核實 native 載入 |
| [create-subagent](<C:/Users/phili/.cursor/skills-cursor/create-subagent/SKILL.md>) | Create custom subagents for specialized AI tasks. Use when you want to create a new type of subagent, set up task-specific agents, configure code reviewers, debuggers, or domain-specific assistants with custom … | 磁碟可見；未核實 native 載入 |
| [deploy-with-vercel](<C:/Users/phili/.cursor/skills-cursor/deploy-with-vercel/SKILL.md>) | Link this repository to a Vercel project and deploy it using the Vercel MCP tools. | 磁碟可見；未核實 native 載入 |
| [goal](<C:/Users/phili/.cursor/skills-cursor/goal/SKILL.md>) | Set a goal that Cursor will pursue to completion. | 磁碟可見；未核實 native 載入 |
| [loop](<C:/Users/phili/.cursor/skills-cursor/loop/SKILL.md>) | Run a prompt or skill in this session on a recurring or variable interval (e.g. /loop 5m /foo). | 磁碟可見；未核實 native 載入 |
| [migrate-to-skills](<C:/Users/phili/.cursor/skills-cursor/migrate-to-skills/SKILL.md>) | Convert 'Applied intelligently' Cursor rules (.cursor/rules/*.mdc) and slash commands (.cursor/commands/*.md) to Agent Skills format (.cursor/skills/). Use when you want to migrate rules or commands to skills, … | 磁碟可見；未核實 native 載入 |
| [new-repo](<C:/Users/phili/.cursor/skills-cursor/new-repo/SKILL.md>) | Create a Cursor-hosted repo for the current project and push it. Use when a project has no git remote yet and the user asks to create a repo on Cursor, push the project to Cursor, or set up a Cursor-hosted remo… | 磁碟可見；未核實 native 載入 |
| [onboard](<C:/Users/phili/.cursor/skills-cursor/onboard/SKILL.md>) | Use /onboard for a focused Cursor onboarding flow that learns basic preferences, picks a first goal, and routes the user to the right next action. | 磁碟可見；未核實 native 載入 |
| [origin](<C:/Users/phili/.cursor/skills-cursor/origin/SKILL.md>) | Install, sign in, update, or repair the origin CLI for repos hosted on Cursor (origin.cursor.com). Use when the CLI is missing or outdated, git push/pull fails to authenticate against origin.cursor.com, or the … | 磁碟可見；未核實 native 載入 |
| [rename-chat](<C:/Users/phili/.cursor/skills-cursor/rename-chat/SKILL.md>) | Rename the current chat to match its focus. Use only when the user invokes /rename-chat. Optional text after the command steers the title. | 磁碟可見；未核實 native 載入 |
| [review](<C:/Users/phili/.cursor/skills-cursor/review/SKILL.md>) | Review code changes with the Bugbot or Security Review subagent. | 磁碟可見；未核實 native 載入 |
| [review-bugbot](<C:/Users/phili/.cursor/skills-cursor/review-bugbot/SKILL.md>) | Review code changes with Bugbot subagent. | 磁碟可見；未核實 native 載入 |
| [review-security](<C:/Users/phili/.cursor/skills-cursor/review-security/SKILL.md>) | Review code changes with Security Review subagent. | 磁碟可見；未核實 native 載入 |
| [sdk](<C:/Users/phili/.cursor/skills-cursor/sdk/SKILL.md>) | Guide users building apps, scripts, CI pipelines, or automations on top of the Cursor SDK - TypeScript (`@cursor/sdk`) or Python (`cursor-sdk` / `cursor_sdk`). Use when the user mentions integrating, installing… | 磁碟可見；未核實 native 載入 |
| [share](<C:/Users/phili/.cursor/skills-cursor/share/SKILL.md>) | Save, back up, or share the current project on Cursor — creates a repo (a saved, versioned copy that isn't public) even for users who have never used git, handling all setup automatically. Use when the user ask… | 磁碟可見；未核實 native 載入 |
| [shell](<C:/Users/phili/.cursor/skills-cursor/shell/SKILL.md>) | Runs the rest of a /shell request as a literal shell command. Use only when the user explicitly invokes /shell and wants the following text executed directly in the terminal. | 磁碟可見；未核實 native 載入 |
| [split-to-prs](<C:/Users/phili/.cursor/skills-cursor/split-to-prs/SKILL.md>) | Split current work into small reviewable PRs. Use when the user asks to split a chat, set of changes, branch, or PR. | 磁碟可見；未核實 native 載入 |
| [statusline](<C:/Users/phili/.cursor/skills-cursor/statusline/SKILL.md>) | Configure a custom status line in the CLI. Use when the user mentions status line, statusline, statusLine, CLI status bar, prompt footer customization, or wants to add session context above the prompt. | 磁碟可見；未核實 native 載入 |
| [update-cli-config](<C:/Users/phili/.cursor/skills-cursor/update-cli-config/SKILL.md>) | View and modify Cursor CLI configuration settings in ~/.cursor/cli-config.json. Use when the user wants to change CLI settings, configure permissions, switch approval mode, enable vim mode, toggle display optio… | 磁碟可見；未核實 native 載入 |
| [update-cursor-settings](<C:/Users/phili/.cursor/skills-cursor/update-cursor-settings/SKILL.md>) | Modify Cursor/VSCode user settings in settings.json. Use when you want to change editor settings, preferences, configuration, themes, font size, tab size, format on save, auto save, keybindings, or any settings… | 磁碟可見；未核實 native 載入 |
| [visualize](<C:/Users/phili/.cursor/skills-cursor/visualize/SKILL.md>) | Use /visualize for creating compact charts, diagrams, or other visuals inline as part of the conversation itself. It chooses among Markdown tables, Mermaid, inline HTML, and other supported in-transcript forms.… | 磁碟可見；未核實 native 載入 |

### Config 明文 plugin flags

true 只代表呢份設定記 enabled；冇列出亦唔一定停用，因為平台可以用另外嘅 runtime／marketplace 機制提供。今輪 session 確實有 remote Superpowers、Cloudflare、Security、Data、Adobe 等 skills，但唔全喺下面 flags 出現。

| 平台 | Plugin ID | 設定 enabled |
| --- | --- | --- |
| codex | `browser@openai-bundled` | true |
| codex | `build-web-apps@openai-curated` | true |
| codex | `build-web-data-visualization@openai-curated` | true |
| codex | `chrome-devtools-mcp@claude-plugins-official` | true |
| codex | `chrome@openai-bundled` | true |
| codex | `claude-code-setup@claude-plugins-official` | true |
| codex | `claude-md-management@claude-plugins-official` | true |
| codex | `code-review@claude-plugins-official` | true |
| codex | `code-simplifier@claude-plugins-official` | true |
| codex | `codex-app-tools@openai-bundled` | true |
| codex | `codex@openai-codex` | true |
| codex | `computer-use@openai-bundled` | true |
| codex | `context7@claude-plugins-official` | true |
| codex | `documents@openai-primary-runtime` | true |
| codex | `frontend-design@claude-plugins-official` | true |
| codex | `github@claude-plugins-official` | true |
| codex | `github@openai-curated` | true |
| codex | `google-drive@openai-curated` | true |
| codex | `pdf@openai-primary-runtime` | true |
| codex | `playwright@claude-plugins-official` | true |
| codex | `presentations@openai-primary-runtime` | true |
| codex | `receipts@claude-plugins-official` | true |
| codex | `security-guidance@claude-plugins-official` | true |
| codex | `skill-creator@claude-plugins-official` | true |
| codex | `spreadsheets@openai-primary-runtime` | true |
| codex | `stripe@claude-plugins-official` | true |
| codex | `superpowers@claude-plugins-official` | false |
| codex | `superpowers@openai-curated` | false |
| codex | `template-creator@openai-primary-runtime` | true |
| codex | `typescript-lsp@claude-plugins-official` | true |
| codex | `unified-computer-use@openai-bundled` | true |
| codex | `visualize@openai-bundled` | true |
| claude | `chrome-devtools-mcp@claude-plugins-official` | true |
| claude | `claude-code-setup@claude-plugins-official` | true |
| claude | `claude-md-management@claude-plugins-official` | true |
| claude | `code-review@claude-plugins-official` | true |
| claude | `code-simplifier@claude-plugins-official` | true |
| claude | `codex@openai-codex` | true |
| claude | `github@claude-plugins-official` | false |
| claude | `playwright@claude-plugins-official` | true |
| claude | `receipts@claude-plugins-official` | true |
| claude | `skill-creator@claude-plugins-official` | true |
| claude | `stripe@claude-plugins-official` | true |
| claude | `superpowers@claude-plugins-official` | false |
| claude | `typescript-lsp@claude-plugins-official` | true |

### Claude plugin registration 所記版本

| Plugin ID | Scope／version | Git commit（如記錄） | Install path |
| --- | --- | --- | --- |
| `chrome-devtools-mcp@claude-plugins-official` | user / 1.8.0 | `8d8cf1299db9d9f371c1f278ccc3e598df22c615` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0>) |
| `claude-code-setup@claude-plugins-official` | user / 1.0.0 | `未記錄` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/claude-code-setup/1.0.0>) |
| `claude-md-management@claude-plugins-official` | user / 1.0.0 | `未記錄` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/claude-md-management/1.0.0>) |
| `code-review@claude-plugins-official` | user / 0120fb83da5d | `ffbd6d5a9514c3e05363596161d98cb0f8798f5b` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/code-review/0120fb83da5d>) |
| `code-simplifier@claude-plugins-official` | user / 1.0.0 | `未記錄` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/code-simplifier/1.0.0>) |
| `codex@openai-codex` | user / 1.0.5 | `80c31f99570876c3ef40327838b0a2ca1ae2cd9c` | [本機來源](<C:/Users/phili/.claude/plugins/cache/openai-codex/codex/1.0.5>) |
| `github@claude-plugins-official` | user / 0120fb83da5d | `ffbd6d5a9514c3e05363596161d98cb0f8798f5b` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/github/0120fb83da5d>) |
| `playwright@claude-plugins-official` | user / 0120fb83da5d | `ffbd6d5a9514c3e05363596161d98cb0f8798f5b` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/playwright/0120fb83da5d>) |
| `receipts@claude-plugins-official` | user / 0120fb83da5d | `ffbd6d5a9514c3e05363596161d98cb0f8798f5b` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/receipts/0120fb83da5d>) |
| `security-guidance@claude-plugins-official` | local / 2.0.7 | `未記錄` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/security-guidance/2.0.7>) |
| `skill-creator@claude-plugins-official` | user / 0120fb83da5d | `ffbd6d5a9514c3e05363596161d98cb0f8798f5b` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/skill-creator/0120fb83da5d>) |
| `stripe@claude-plugins-official` | user / 0.6.4 | `453dacd48aac27d751aa3cb7e410256efb3fcfca` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4>) |
| `superpowers@claude-plugins-official` | user / 6.3.0 | `b62616fc12f6a007c6fd5118146821d748da0d33` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0>) |
| `typescript-lsp@claude-plugins-official` | user / 1.0.0 | `未記錄` | [本機來源](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/typescript-lsp/1.0.0>) |

### 全部 plugin cache skills（240 份）

以下每份 SKILL.md 都列出，按平台＋package/version 分組。舊版本、disabled plugin、`plugin-backup-*` 都保留喺盤點；唔因為出現呢度就載入。description 係最多 210 字元節錄，方便搜尋，唔係全部原始技能內容。

#### codex — 196 份，32 個 cache package/version

##### `claude-plugins-official/chrome-devtools-mcp/1.9.0` — 7 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [a11y-debugging](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/a11y-debugging/SKILL.md>) | Uses Chrome DevTools MCP for accessibility (a11y) debugging and auditing based on web.dev guidelines. Use when testing semantic HTML, ARIA labels, focus states, keyboard navigation, tap targets, and color contr… |
| [chrome-devtools-cli](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/chrome-devtools-cli/SKILL.md>) | Use this skill to write shell scripts or run shell commands to automate tasks in the browser or otherwise use Chrome DevTools via CLI. |
| [chrome-devtools](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/chrome-devtools/SKILL.md>) | Uses Chrome DevTools via MCP for efficient debugging, troubleshooting and browser automation. Use when debugging web pages, automating browser interactions, analyzing performance, or inspecting network requests… |
| [cookie-debugging](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/cookie-debugging/SKILL.md>) | Uses Chrome DevTools MCP for inspecting, debugging, and testing cookies, session state, authentication issues, and cookie consent compliance. Use when diagnosing 401/403 errors, authentication redirects, sessio… |
| [debug-optimize-lcp](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/debug-optimize-lcp/SKILL.md>) | Guides debugging and optimizing Largest Contentful Paint (LCP) using Chrome DevTools MCP tools. Use this skill whenever the user asks about LCP performance, slow page loads, Core Web Vitals optimization, or wan… |
| [memory-leak-debugging](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/memory-leak-debugging/SKILL.md>) | Diagnoses and resolves memory leaks in JavaScript/Node.js applications. Use when a user reports high memory usage, OOM errors, or wants to capture, compare, or inspect heap snapshots with Chrome DevTools MCP me… |
| [troubleshooting](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.9.0/skills/troubleshooting/SKILL.md>) | Uses Chrome DevTools MCP and documentation to troubleshoot connection and target issues. Trigger this skill when list_pages, new_page, or navigate_page fail, or when the server initialization fails. |

##### `claude-plugins-official/claude-code-setup/1.0.0` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [claude-automation-recommender](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/claude-code-setup/1.0.0/skills/claude-automation-recommender/SKILL.md>) | Analyze a codebase and recommend Claude Code automations (hooks, subagents, skills, plugins, MCP servers). Use when user asks for automation recommendations, wants to optimize their Claude Code setup, mentions … |

##### `claude-plugins-official/claude-md-management/1.0.0` — 2 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [source-command-revise-claude-md](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/claude-md-management/1.0.0/.codex-plugin/migrated-command-skills/source-command-revise-claude-md/SKILL.md>) | Update CLAUDE.md with learnings from this session |
| [claude-md-improver](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/claude-md-management/1.0.0/skills/claude-md-improver/SKILL.md>) | Audit and improve CLAUDE.md files in repositories. Use when user asks to check, audit, update, improve, or fix CLAUDE.md files. Scans for all CLAUDE.md files, evaluates quality against templates, outputs qualit… |

##### `claude-plugins-official/frontend-design/local` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [frontend-design](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/frontend-design/local/skills/frontend-design/SKILL.md>) | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't read as templated defaults. |

##### `claude-plugins-official/receipts/local` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [receipts](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/receipts/local/skills/receipts/SKILL.md>) | Generate a personal Claude Code usage & impact report ("receipts") from this machine's local session transcripts — for justifying Claude Code usage/spend to a manager, self-review, or "what have I been using th… |

##### `claude-plugins-official/skill-creator/local` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [skill-creator](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/skill-creator/local/skills/skill-creator/SKILL.md>) | Create new skills, modify and improve existing skills, and measure skill performance. Use when users want to create a skill from scratch, edit, or optimize an existing skill, run evals to test a skill, benchmar… |

##### `claude-plugins-official/stripe/0.9.2` — 11 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [source-command-explain-error](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/.codex-plugin/migrated-command-skills/source-command-explain-error/SKILL.md>) | Explain Stripe error codes and provide solutions with code examples |
| [source-command-test-cards](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/.codex-plugin/migrated-command-skills/source-command-test-cards/SKILL.md>) | Display Stripe test card numbers for various testing scenarios |
| [connect-recommend](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/connect-recommend/SKILL.md>) | Use this skill when the user asks about Stripe Connect configuration, charge patterns, Dashboard access, or how to get started with Connect, is building a marketplace, platform, multi-vendor store, gig platform… |
| [connect-required-verification-information](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/connect-required-verification-information/SKILL.md>) | Use this skill when the user asks what information a Stripe Connect connected account must provide for verification, onboarding, KYC, or account requirements; when they need to compare requirements between conn… |
| [stripe-apps](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/stripe-apps/SKILL.md>) | Use when building, modifying, or reviewing a Stripe App — or when the user describes something that implies one (e.g. "add a panel to the customer page", "customize my Stripe Dashboard", "react to Stripe events… |
| [stripe-best-practices](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/stripe-best-practices/SKILL.md>) | Guides Stripe integration decisions across development and test environment planning (separate sandboxes vs the shared test mode sandbox), API selection (Checkout Sessions vs PaymentIntents), Connect platform s… |
| [stripe-directory](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/stripe-directory/SKILL.md>) | Identifies external providers, merchants, nonprofits, platforms, APIs, and software services, and resolves the documented way to engage them — to pay, donate, subscribe, book, provision, or integrate with them.… |
| [stripe-docs](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/stripe-docs/SKILL.md>) | Use when the user or agent needs to read, search, or look up Stripe documentation or API reference. Prefer this over curl or WebFetch for any docs.stripe.com content. Use to fetch gated documentation. |
| [stripe-pay](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/stripe-pay/SKILL.md>) | Helps users send funds to another Stripe business, transfer money to a Stripe Profile handle or network ID, or ask whether an agent can pay a Stripe business. Use Stripe Directory to find or verify a recipient … |
| [stripe-projects](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/stripe-projects/SKILL.md>) | Use when the user wants to provision infrastructure or third-party services using Stripe Projects. Triggers: "I need a database", "set up auth", "add caching", "give me a Postgres", "provision Redis", "I need h… |
| [upgrade-stripe](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/skills/upgrade-stripe/SKILL.md>) | Guide for upgrading Stripe API versions and SDKs |

##### `claude-plugins-official/superpowers/6.3.0` — 14 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [brainstorming](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/brainstorming/SKILL.md>) | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. |
| [dispatching-parallel-agents](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/dispatching-parallel-agents/SKILL.md>) | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| [executing-plans](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/executing-plans/SKILL.md>) | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| [finishing-a-development-branch](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/finishing-a-development-branch/SKILL.md>) | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work |
| [receiving-code-review](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/receiving-code-review/SKILL.md>) | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement… |
| [requesting-code-review](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/requesting-code-review/SKILL.md>) | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| [subagent-driven-development](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/subagent-driven-development/SKILL.md>) | Use when executing implementation plans with independent tasks in the current session |
| [systematic-debugging](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/systematic-debugging/SKILL.md>) | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| [test-driven-development](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/test-driven-development/SKILL.md>) | Use when implementing any feature or bugfix, before writing implementation code |
| [using-git-worktrees](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/using-git-worktrees/SKILL.md>) | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback |
| [using-superpowers](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/using-superpowers/SKILL.md>) | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions |
| [verification-before-completion](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/verification-before-completion/SKILL.md>) | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before as… |
| [writing-plans](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/writing-plans/SKILL.md>) | Use when you have a spec or requirements for a multi-step task, before touching code |
| [writing-skills](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/writing-skills/SKILL.md>) | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

##### `openai-bundled/computer-use/26.915.31945` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [computer-use](<C:/Users/phili/.codex/plugins/cache/openai-bundled/computer-use/26.915.31945/skills/computer-use/SKILL.md>) | Control Windows apps from ChatGPT |

##### `openai-bundled/plugin-backup-3TPOdL/browser` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [control-in-app-browser](<C:/Users/phili/.codex/plugins/cache/openai-bundled/plugin-backup-3TPOdL/browser/26.903.71938/skills/control-in-app-browser/SKILL.md>) | Control the in-app Browser for opening, navigating, inspecting visible or interactive page state, clicking, typing, screenshots, and local web testing. It can have existing signed-in sessions. For semantic oper… |

##### `openai-bundled/visualize/1.0.38` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [visualize](<C:/Users/phili/.codex/plugins/cache/openai-bundled/visualize/1.0.38/skills/visualize/SKILL.md>) | Create visualizations and interactive tools directly in conversation. Proactively use to show how something works; explore 'what happens when', 'what changes', or 'help me understand'; compare or inspect; creat… |

##### `openai-codex/codex/1.0.6` — 3 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [codex-cli-runtime](<C:/Users/phili/.codex/plugins/cache/openai-codex/codex/1.0.6/skills/codex-cli-runtime/SKILL.md>) | Internal helper contract for calling the codex-companion runtime from Claude Code |
| [codex-result-handling](<C:/Users/phili/.codex/plugins/cache/openai-codex/codex/1.0.6/skills/codex-result-handling/SKILL.md>) | Internal guidance for presenting Codex helper output back to the user |
| [gpt-5-4-prompting](<C:/Users/phili/.codex/plugins/cache/openai-codex/codex/1.0.6/skills/gpt-5-4-prompting/SKILL.md>) | Internal guidance for composing Codex and GPT-5.4 prompts for coding, review, diagnosis, and research tasks inside the Codex Claude Code plugin |

##### `openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0` — 6 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [adobe-batch-edit-photos](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0/skills/adobe-batch-edit-photos/SKILL.md>) | Apply consistent photo adjustments across a set of images so they look like they were edited together. Use this skill whenever the user says "make my photos look cohesive", "give all these the same style", "app… |
| [adobe-create-mockups](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0/skills/adobe-create-mockups/SKILL.md>) | Use when a user wants to see their logo, design, or sketch on a product or scene mockup — mugs, t-shirts, business cards, hats, phone screens, posters, billboards, or similar. Triggers on "create mockups", "sho… |
| [adobe-create-social-variations](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0/skills/adobe-create-social-variations/SKILL.md>) | Resize, crop, or export any image or video into platform-ready social media assets using Adobe Creative Cloud tools. Use this skill when a user wants to prepare a photo, image, or video for one or more social p… |
| [adobe-design-from-template](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0/skills/adobe-design-from-template/SKILL.md>) | Create any visual design using Adobe Express templates — flyers, posters, social media posts (Instagram, Facebook, LinkedIn), business cards, invitations, greeting cards, resumes, cover letters, brochures, news… |
| [adobe-edit-quick-cut](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0/skills/adobe-edit-quick-cut/SKILL.md>) | Create a punchy sizzle reel from a video using Adobe Quick Cut. Use this skill whenever a user wants to cut, trim, or shorten a video into highlights — including phrases like "make a sizzle reel", "make a highl… |
| [adobe-retouch-portraits](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/app-69312da8e4dc81919370cb86fd172b6c/8.0.0/skills/adobe-retouch-portraits/SKILL.md>) | Bulk-retouch a folder of portrait photos using Adobe tools — designed for wedding photographers and event photographers who need fast, walk-away batch processing. Use this skill when the user says "retouch my p… |

##### `openai-curated-remote/cloudflare/0.1.2` — 9 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [agents-sdk](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/agents-sdk/SKILL.md>) | Build AI agents on Cloudflare Workers using the Agents SDK. Load when creating stateful agents, durable workflows, real-time WebSocket apps, scheduled tasks, MCP servers, or chat applications. Covers Agent clas… |
| [building-ai-agent-on-cloudflare](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/building-ai-agent-on-cloudflare/SKILL.md>) | Builds AI agents on Cloudflare using the Agents SDK with state management, real-time WebSockets, scheduled tasks, tool integration, and chat capabilities. Generates production-ready agent code deployed to Worke… |
| [building-mcp-server-on-cloudflare](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/building-mcp-server-on-cloudflare/SKILL.md>) | Builds remote MCP (Model Context Protocol) servers on Cloudflare Workers with tools, OAuth authentication, and production deployment. Generates server code, configures auth providers, and deploys to Workers. Us… |
| [cloudflare](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/cloudflare/SKILL.md>) | Comprehensive Cloudflare platform skill covering Workers, Pages, storage (KV, D1, R2), AI (Workers AI, Vectorize, Agents SDK), networking (Tunnel, Spectrum), security (WAF, DDoS), and infrastructure-as-code (Te… |
| [durable-objects](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/durable-objects/SKILL.md>) | Create and review Cloudflare Durable Objects. Use when building stateful coordination (chat rooms, multiplayer games, booking systems), implementing RPC methods, SQLite storage, alarms, WebSockets, or reviewing… |
| [sandbox-sdk](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/sandbox-sdk/SKILL.md>) | Build sandboxed applications for secure code execution. Load when building AI code execution, code interpreters, CI/CD systems, interactive dev environments, or executing untrusted code. Covers Sandbox SDK life… |
| [web-perf](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/web-perf/SKILL.md>) | Analyzes web performance using Chrome DevTools MCP. Measures Core Web Vitals (FCP, LCP, TBT, CLS, Speed Index), identifies render-blocking resources, network dependency chains, layout shifts, caching issues, an… |
| [workers-best-practices](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/workers-best-practices/SKILL.md>) | Reviews and authors Cloudflare Workers code against production best practices. Load when writing new Workers, reviewing Worker code, configuring wrangler.jsonc, or checking for common Workers anti-patterns (str… |
| [wrangler](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/cloudflare/0.1.2/skills/wrangler/SKILL.md>) | Cloudflare Workers CLI for deploying, developing, and managing Workers, KV, R2, D1, Vectorize, Hyperdrive, Workers AI, Containers, Queues, Workflows, Pipelines, and Secrets Store. Load before running wrangler c… |

##### `openai-curated-remote/codex-security/0.1.24` — 15 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [assess-patch-risk](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/assess-patch-risk/SKILL.md>) | Assess an immutable patch artifact's program impact, regression risk, and auto-merge eligibility. Use for generated patch files, provider pull-request diffs, or commit ranges when reviewers need evidence about … |
| [attack-path-analysis](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/attack-path-analysis/SKILL.md>) | Use when Codex is already in the attack-path-analysis phase of a security scan or the user explicitly asks to trace a security finding from source to sink and calibrate severity. Do not use as the primary trigg… |
| [deep-security-scan](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/deep-security-scan/SKILL.md>) | Use when the user asks for a deep, exhaustive, multi-pass, or variance-reducing repository-wide or scoped-path Codex Security scan. Run repeated complete independent Standard scans with the Codex Security deep-… |
| [define-security-policy](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/define-security-policy/SKILL.md>) | Define, review, or update SECURITY.md guidance for a repository or component. Use when the user wants to clarify what Codex Security should review, what is out of scope, which security properties must hold, or … |
| [finding-discovery](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/finding-discovery/SKILL.md>) | Use when Codex is already in the finding-discovery phase of a security scan or the user explicitly asks to discover candidate security findings in a repository or code change. Do not use as the primary trigger … |
| [fix-finding](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/fix-finding/SKILL.md>) | Use when the user explicitly asks to fix and verify a validated or plausible security finding. Do not use as the primary trigger for full PR, commit, branch, patch, or repository scans. |
| [propose-security-hardening](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/propose-security-hardening/SKILL.md>) | Develop evidence-backed structural and architectural security hardening proposals from vulnerability disclosures, supplied findings, incident or assessment documents, source code, or a completed Codex Security … |
| [security-diff-scan](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/security-diff-scan/SKILL.md>) | Review a pull request, commit, branch diff, or working-tree patch for security vulnerabilities. |
| [security-scan](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/security-scan/SKILL.md>) | Use for a standard, single-pass security audit of an entire repository or a scoped path, package, folder, or submodule with no diff to review. This is the default repository scan. Do not use for PR, commit, bra… |
| [threat-model](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/threat-model/SKILL.md>) | Use when Codex is already in the threat-modeling phase of a security scan, the user explicitly invokes $threat-model, or the user explicitly asks to create, update, or persist a repository threat model. Do not … |
| [track-findings](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/track-findings/SKILL.md>) | Track validated Codex Security findings in Linear, Jira, GitHub issues, or draft GitHub security advisories. Use it for one finding or an explicitly selected batch of up to 25 findings tracked as Linear, Jira, … |
| [triage-finding](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/triage-finding/SKILL.md>) | Use when the user supplies or imports existing security findings, vulnerability reports, or security/vulnerability Jira/Linear tickets from scanners, advisories, GitHub, Atlassian Rovo, Linear, or similar backl… |
| [validation](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/validation/SKILL.md>) | Use when Codex is already in the validation phase of a security scan or the user explicitly asks to determine whether one or more candidate security findings are valid. Do not use as the primary trigger for ful… |
| [verify-fix](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/verify-fix/SKILL.md>) | Use only when the user explicitly requests verification that a security fix remediates a reported vulnerability. Do not invoke automatically while implementing fixes, reviewing ordinary code changes, or running… |
| [vulnerability-writeup](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/codex-security/0.1.24/skills/vulnerability-writeup/SKILL.md>) | Turn vulnerability notes, disclosure reports, PoCs, source code, or Codex Security findings into self-contained, sceptically validated, natural-sounding vulnerability reports. Use for one vulnerability or a dis… |

##### `openai-curated-remote/data-analytics/1.0.9` — 20 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [analyze-data-quality](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/analyze-data-quality/SKILL.md>) | Investigate whether structured datasets and query results are trustworthy enough to use. Use for underlying data-quality risks such as freshness, grain, missingness, duplicates, broken joins, schema drift, and … |
| [build-dashboard](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/build-dashboard/SKILL.md>) | Build or update a source-backed interactive dashboard for monitoring, exploration, and operational decisions from connected data, uploaded spreadsheets, CSVs, or other structured sources. |
| [build-report](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/build-report/SKILL.md>) | Build polished analytical reports for executive, product, business, or technical audiences. Use when the task needs a durable narrative answer supported by inspectable evidence. |
| [convert-to-doc](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/convert-to-doc/SKILL.md>) | Create a polished DOCX or Google Doc from an existing Data app. |
| [convert-to-slides](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/convert-to-slides/SKILL.md>) | Create a polished PowerPoint or Google Slides deck from an existing Data app. |
| [create-data-context](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/create-data-context/SKILL.md>) | Create, update, or share reusable context for analysis, reports, and dashboards, including tool preferences, look and feel, analysis practices, and data definitions. Use when asked to remember a working instruc… |
| [design-kpis](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/design-kpis/SKILL.md>) | Design KPI frameworks, metric definitions, targets, guardrails, and measurement plans for product or business decisions. Use when success metrics, drivers, guardrails, targets, or the measurement approach need … |
| [gather-business-context](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/gather-business-context/SKILL.md>) | Gather business context from connected or provided sources so downstream analysis starts with the right framing. Use when an analytical question depends on missing context, such as what a metric means, what cha… |
| [index](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/index/SKILL.md>) | Use Data for analysis, metric definitions and diagnostics, KPI reporting, data quality checks, market sizing, and evidence-based product or business decisions; creating, updating, validating, exporting, or shar… |
| [jupyter-notebooks](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/jupyter-notebooks/SKILL.md>) | Create, edit, or validate reproducible SQL or Python notebooks. Use for notebooks, SQL/Python scratchpads, reproducible exploration, audit trails, or runnable companions where the analysis should be reviewable … |
| [kpi-reporting](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/kpi-reporting/SKILL.md>) | Prepare KPI readouts, scorecards, WBR/MBR/QBR updates, and executive summaries from quantitative business or product metrics; use when the task is to report status, compare against targets, explain validated dr… |
| [market-sizing](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/market-sizing/SKILL.md>) | Estimate market, segment, or opportunity size with transparent assumptions and uncertainty. Use for TAM/SAM/SOM, sizing scenarios, or comparing the scale of possible opportunities. |
| [metric-diagnostics](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/metric-diagnostics/SKILL.md>) | Diagnose why a metric changed or differs from expectation. Use when the task is to identify likely drivers of a metric movement, anomaly, gap, or discrepancy. |
| [product-business-analysis](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/product-business-analysis/SKILL.md>) | Analyze product or business data to support a decision or recommendation. Use when a decision depends on metric-backed evidence, such as choosing a direction, prioritizing an opportunity, evaluating a change, s… |
| [publish-artifact-to-sites](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/publish-artifact-to-sites/SKILL.md>) | Publish an existing Data report or dashboard to Sites, automatically for web/cloud tasks or when the user requests publication. |
| [report-to-pdf](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/report-to-pdf/SKILL.md>) | Create a polished PDF from an existing Data dashboard or report. |
| [schedule-refresh-jobs](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/schedule-refresh-jobs/SKILL.md>) | Create or update recurring cloud refresh jobs for an existing Data dashboard or report, including requests to keep it up to date. |
| [share-artifact-summary](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/share-artifact-summary/SKILL.md>) | Share or provide a concise Data dashboard, report, chart, or component summary. |
| [validate-data](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/validate-data/SKILL.md>) | Validate analysis methodology, sources, calculations, visuals, and conclusions, including report and dashboard completeness, usability, and supported repairs. |
| [visualize-data](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/data-analytics/1.0.9/skills/visualize-data/SKILL.md>) | Design, build, revise, and verify quantitative charts and figures while authoring reports, dashboards, notebooks, and other durable artifacts. Do not use for inline chat charts. |

##### `openai-curated-remote/google-drive/0.1.16` — 5 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [google-docs](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/google-drive/0.1.16/skills/google-docs/SKILL.md>) | Prompt- and template-complete Google Docs creation and editing with explicit-instruction-authoritative structural preservation, including semantic roles, relationships, comparison dimensions, and instructed ext… |
| [google-drive-comments](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/google-drive/0.1.16/skills/google-drive-comments/SKILL.md>) | Write, reply to, and resolve Google Drive comments on Docs, Sheets, Slides, and Drive files with evidence-backed location context. Use when the user asks to leave comments, review a file with comments, respond … |
| [google-drive](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/google-drive/0.1.16/skills/google-drive/SKILL.md>) | Use connected Google Drive as the single entrypoint for Drive, Docs, Sheets, and Slides work. Use when the user wants to find, fetch, organize, share, export, copy, or delete Drive files, or summarize and edit … |
| [google-sheets](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/google-drive/0.1.16/skills/google-sheets/SKILL.md>) | Analyze and edit connected Google Sheets with range precision. Use when the user wants to create Google Sheets, find a spreadsheet, inspect tabs or ranges, search rows, plan formulas, create or repair charts, c… |
| [google-slides](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/google-drive/0.1.16/skills/google-slides/SKILL.md>) | Route Google Slides authoring requests and derive a design system from a native template or reference deck. Use this skill when the user provides an existing native Google Slides deck as a template, reference, … |

##### `openai-curated-remote/hyperframes/0.1.2` — 5 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [gsap](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/hyperframes/0.1.2/skills/gsap/SKILL.md>) | GSAP animation reference for HyperFrames. Covers gsap.to(), from(), fromTo(), easing, stagger, defaults, timelines (gsap.timeline(), position parameter, labels, nesting, playback), and performance (transforms, … |
| [hyperframes-cli](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/hyperframes/0.1.2/skills/hyperframes-cli/SKILL.md>) | HyperFrames CLI tool — hyperframes init, lint, inspect, preview, render, transcribe, tts, doctor, browser, info, upgrade, compositions, docs, benchmark. Use when scaffolding a project, linting, validating, insp… |
| [hyperframes-registry](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/hyperframes/0.1.2/skills/hyperframes-registry/SKILL.md>) | Install and wire registry blocks and components into HyperFrames compositions. Use when running hyperframes add, installing a block or component, wiring an installed item into index.html, or working with hyperf… |
| [hyperframes](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/hyperframes/0.1.2/skills/hyperframes/SKILL.md>) | Create video compositions, animations, title cards, overlays, captions, voiceovers, audio-reactive visuals, and scene transitions in HyperFrames HTML. Use when asked to build any HTML-based video content, add c… |
| [website-to-hyperframes](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/hyperframes/0.1.2/skills/website-to-hyperframes/SKILL.md>) | Capture a website and create a HyperFrames video from it. Use when: (1) a user provides a URL and wants a video, (2) someone says "capture this site", "turn this into a video", "make a promo from my site", (3) … |

##### `openai-curated-remote/openai-templates/0.1.1` — 20 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [artifact-template-analytics-dashboard](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-analytics-dashboard/SKILL.md>) | Create a spreadsheet using the Analytics Dashboard template and its retained reference file. Use when the user selects or names Analytics Dashboard. Monitor acquisition, engagement, retention, revenue, and conv… |
| [artifact-template-business-review](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-business-review/SKILL.md>) | Create a presentation using the Business Review template and its retained reference file. Use when the user selects or names Business Review. Review business performance, KPIs, segment results, strategic priori… |
| [artifact-template-design-report](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-design-report/SKILL.md>) | Create a document using the Design Report template and its retained reference file. Use when the user selects or names Design Report. Produce design reports with an executive summary, key findings, implications… |
| [artifact-template-experiment-analysis](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-experiment-analysis/SKILL.md>) | Create a document using the Experiment Analysis template and its retained reference file. Use when the user selects or names Experiment Analysis. Analyze experiments with hypotheses, methodology, results, inter… |
| [artifact-template-financial-budget](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-financial-budget/SKILL.md>) | Create a spreadsheet using the Financial Budget template and its retained reference file. Use when the user selects or names Financial Budget. Model actuals, budget and scenario forecasts, variances, cash runwa… |
| [artifact-template-investment-committee-memo](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-investment-committee-memo/SKILL.md>) | Create a document using the Investment Committee Memo template and its retained reference file. Use when the user selects or names Investment Committee Memo. Prepare investment committee memos with the thesis, … |
| [artifact-template-legal-memorandum](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-legal-memorandum/SKILL.md>) | Create a document using the Legal Memorandum template and its retained reference file. Use when the user selects or names Legal Memorandum. Draft legal memoranda with the issue, brief answer, relevant facts, an… |
| [artifact-template-market-trends-report](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-market-trends-report/SKILL.md>) | Create a presentation using the Market Trends Report template and its retained reference file. Use when the user selects or names Market Trends Report. Communicate market or industry trends, supporting evidence… |
| [artifact-template-minimal-letterhead](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-minimal-letterhead/SKILL.md>) | Create a document using the Minimal Letterhead template and its retained reference file. Use when the user selects or names Minimal Letterhead. Write professional business letters with sender, recipient, messag… |
| [artifact-template-operating-calendar](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-operating-calendar/SKILL.md>) | Create a spreadsheet using the Operating Calendar template and its retained reference file. Use when the user selects or names Operating Calendar. Plan annual and monthly operating milestones, campaigns, launch… |
| [artifact-template-operating-review](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-operating-review/SKILL.md>) | Create a presentation using the Operating Review template and its retained reference file. Use when the user selects or names Operating Review. Run weekly operating reviews with scorecards, functional updates, … |
| [artifact-template-project-kickoff](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-project-kickoff/SKILL.md>) | Create a presentation using the Project Kickoff template and its retained reference file. Use when the user selects or names Project Kickoff. Align teams on project goals, scope, roles, milestones, risks, and t… |
| [artifact-template-project-tracker](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-project-tracker/SKILL.md>) | Create a spreadsheet using the Project Tracker template and its retained reference file. Use when the user selects or names Project Tracker. Manage workstreams, tasks, owners, status, priority, dates, launch pu… |
| [artifact-template-sales-pipeline](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-sales-pipeline/SKILL.md>) | Create a spreadsheet using the Sales Pipeline template and its retained reference file. Use when the user selects or names Sales Pipeline. Track opportunities, stages, owners, deal sizes, probabilities, forecas… |
| [artifact-template-simple-dark-mode](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-simple-dark-mode/SKILL.md>) | Create a presentation using the Simple Dark Mode template and its retained reference file. Use when the user selects or names Simple Dark Mode. Create clean dark-mode presentations with bold typography, simple … |
| [artifact-template-simple-light-mode](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-simple-light-mode/SKILL.md>) | Create a presentation using the Simple Light Mode template and its retained reference file. Use when the user selects or names Simple Light Mode. Create clean light-mode presentations with spacious typography, … |
| [artifact-template-strategy-memorandum](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-strategy-memorandum/SKILL.md>) | Create a document using the Strategy Memorandum template and its retained reference file. Use when the user selects or names Strategy Memorandum. Present strategic context, choices, rationale, risks, milestones… |
| [artifact-template-system-design](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-system-design/SKILL.md>) | Create a document using the System Design template and its retained reference file. Use when the user selects or names System Design. Document system architecture, requirements, components, data flows, APIs, tr… |
| [artifact-template-team-alignment](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-team-alignment/SKILL.md>) | Create a presentation using the Team Alignment template and its retained reference file. Use when the user selects or names Team Alignment. Facilitate team offsites and planning with context, goals, priorities,… |
| [artifact-template-three-statement-forecast](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/openai-templates/0.1.1/skills/artifact-template-three-statement-forecast/SKILL.md>) | Create a spreadsheet using the Three-Statement Forecast template and its retained reference file. Use when the user selects or names Three-Statement Forecast. Build an integrated income statement, balance sheet… |

##### `openai-curated-remote/plugin-management/0.1.0` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [plugin-management](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/plugin-management/0.1.0/skills/plugin-management/SKILL.md>) | Discover and suggest relevant plugins, inspect app permissions and dependencies, and manage plugin connections or removal. Use when the user asks about plugins or when a task would materially benefit from an ex… |

##### `openai-curated-remote/sites/0.1.65` — 3 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [sites-building](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/sites/0.1.65/skills/sites-building/SKILL.md>) | Use Sites when the user wants a complete website built for them, such as a landing page, portfolio, dashboard, portal, tracker, hub, or internal tool, or wants to modify a website built with Sites. Do not use f… |
| [sites-hosting](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/sites/0.1.65/skills/sites-hosting/SKILL.md>) | Host websites with Sites. Use after `sites-building` to publish new sites and edits, for requested website publishing or deployment, or for hosting management. A project containing `.openai/hosting.json` uses S… |
| [sites-preview-troubleshooting](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/sites/0.1.65/skills/sites-preview-troubleshooting/SKILL.md>) | Diagnose and recover failed supervised sites-preview sessions after sites-building. Applies only to the managed-linux execution profile, not portable previews. |

##### `openai-curated-remote/superpowers/6.4.1` — 15 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [brainstorming](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/brainstorming/SKILL.md>) | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. |
| [diagnosing-superpowers](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/diagnosing-superpowers/SKILL.md>) | Use when a superpowers session went wrong and your human partner wants to know why — repeated work, ignored plans, stumbles, poor results, a skill that didn't fire, "it took too long", "why is it so expensive",… |
| [dispatching-parallel-agents](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/dispatching-parallel-agents/SKILL.md>) | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| [executing-plans](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/executing-plans/SKILL.md>) | Use when executing an implementation plan in the current session as the implementer yourself — your human partner chose inline execution, or no subagent tool is available |
| [finishing-a-development-branch](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/finishing-a-development-branch/SKILL.md>) | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work |
| [receiving-code-review](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/receiving-code-review/SKILL.md>) | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement… |
| [requesting-code-review](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/requesting-code-review/SKILL.md>) | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| [subagent-driven-development](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/subagent-driven-development/SKILL.md>) | Use when executing implementation plans with independent tasks in the current session |
| [systematic-debugging](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/systematic-debugging/SKILL.md>) | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| [test-driven-development](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/test-driven-development/SKILL.md>) | Use when implementing any feature or bugfix, before writing implementation code |
| [using-git-worktrees](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/using-git-worktrees/SKILL.md>) | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback |
| [using-superpowers](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/using-superpowers/SKILL.md>) | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions |
| [verification-before-completion](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/verification-before-completion/SKILL.md>) | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before as… |
| [writing-plans](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/writing-plans/SKILL.md>) | Use when you have a spec or requirements for a multi-step task, before touching code |
| [writing-skills](<C:/Users/phili/.codex/plugins/cache/openai-curated-remote/superpowers/6.4.1/skills/writing-skills/SKILL.md>) | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

##### `openai-curated/build-web-apps/bd2122cb` — 6 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [frontend-app-builder](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-apps/bd2122cb/skills/frontend-app-builder/SKILL.md>) | Use for new frontend applications, dashboards, games, creative websites, hero sections, and visually driven UI from scratch, or when the user explicitly asks for a redesign/restyle/modernization. Builds from cl… |
| [frontend-testing-debugging](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-apps/bd2122cb/skills/frontend-testing-debugging/SKILL.md>) | Use when testing, debugging, or making targeted improvements to rendered frontend apps through the Build Web Apps or web dev plugin: local dev servers, UI regressions, interaction bugs, console errors, responsi… |
| [react-best-practices](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-apps/bd2122cb/skills/react-best-practices/SKILL.md>) | React and Next.js performance optimization guidelines from Vercel Engineering. This skill should be used when writing, reviewing, or refactoring React/Next.js code to ensure optimal performance patterns. Trigge… |
| [shadcn](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-apps/bd2122cb/skills/shadcn-best-practices/SKILL.md>) | Manages shadcn components and projects — adding, searching, fixing, debugging, styling, and composing UI. Provides project context, component docs, and usage examples. Applies when working with shadcn/ui, compo… |
| [stripe-best-practices](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-apps/bd2122cb/skills/stripe-best-practices/SKILL.md>) | Guides Stripe integration decisions — API selection (Checkout Sessions vs PaymentIntents), Connect platform setup (Accounts v2, controller properties), billing/subscriptions, Treasury financial accounts, integr… |
| [supabase-postgres-best-practices](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-apps/bd2122cb/skills/supabase-best-practices/SKILL.md>) | Postgres performance optimization and best practices from Supabase. Use this skill when writing, reviewing, or optimizing Postgres queries, schema designs, or database configurations. |

##### `openai-curated/build-web-data-visualization/bd2122cb` — 18 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [accessibility-and-inclusive-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/accessibility-and-inclusive-visualization/SKILL.md>) | Make data visualizations accessible and inclusive. Use when the user needs chart or diagram accessibility guidance, text alternatives for complex visuals, color and contrast review, keyboard support, reduced-mo… |
| [canvas2d-data-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/canvas2d-data-visualization/SKILL.md>) | Render data visualizations with Canvas2D. Use when the visualization needs high mark counts, fast redraws, immediate-mode rendering, custom hit testing, or a hybrid Canvas plus SVG or HTML architecture. |
| [d3-data-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/d3-data-visualization/SKILL.md>) | Build custom data visualizations with D3. Use when the user needs SVG or DOM-based charts, rich annotation, domain-native contextual backgrounds, data joins, custom scales or interactions, scroll-driven SVG sce… |
| [dashboards-and-real-time-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/dashboards-and-real-time-visualization/SKILL.md>) | Design dashboards and live visualization systems. Use when the user needs monitoring views, streaming charts, coordinated interactions, downsampling, or performance-aware operational visualization. |
| [data-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/data-visualization/SKILL.md>) | Route web data visualization work. Use when the user needs chart choice, visual critique, dashboards, maps or geospatial views, Gantt timelines, UML/software diagrams, scrollytelling, reports or exports, testin… |
| [gantt-chart-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/gantt-chart-visualization/SKILL.md>) | Design, critique, route, and implement Gantt charts and schedule visualizations. Use when the user mentions Gantt charts, project schedules, roadmaps with task spans, milestones, dependencies, predecessors, cri… |
| [geospatial-and-cartographic-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/geospatial-and-cartographic-visualization/SKILL.md>) | Design geospatial and cartographic visualizations. Use when the user needs help deciding whether to use a map, choosing projections or basemaps, building choropleths or symbol maps, or implementing thematic map… |
| [grammar-of-graphics-and-declarative-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/grammar-of-graphics-and-declarative-visualization/SKILL.md>) | Build data visualizations with declarative grammars. Use when the user needs Vega-Lite, Vega, Observable Plot, or grammar-of-graphics reasoning, especially for tabular charts that do not require bespoke renderi… |
| [node-link-and-diagram-layout](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/node-link-and-diagram-layout/SKILL.md>) | Choose and apply automatic layout strategies for node-link diagrams and connected-node visuals. Use when the user asks how to auto-arrange nodes, reduce line crossings, route edges, avoid overlaps, stabilize la… |
| [react-and-nextjs-data-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/react-and-nextjs-data-visualization/SKILL.md>) | Integrate data visualizations into React and Next.js applications. Use when the user needs chart components, UML-like or architecture diagram components, React integration patterns, Next.js client or server bou… |
| [reports-pdfs-and-slide-automation](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/reports-pdfs-and-slide-automation/SKILL.md>) | Lay out and export data-rich reports and documents. Use when the user needs report structure, figure packaging, PDFs, PowerPoint or Google Slides automation, or programmatic insertion of visualizations, UML-lik… |
| [scrollytelling-and-parallax-data-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/scrollytelling-and-parallax-data-visualization/SKILL.md>) | Design and implement parallax scrolling and scrollytelling data visualizations. Use when the user asks for parallax scrolling, scrollytelling, scroll-driven timelines, sticky graphics, Scrollama, ScrollTrigger,… |
| [statistical-and-uncertainty-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/statistical-and-uncertainty-visualization/SKILL.md>) | Design statistically honest and uncertainty-aware visualizations. Use when the user needs help showing distributions, intervals, confidence, missingness, sampling effects, or analytical rigor in charts and dash… |
| [testing-data-visualizations](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/testing-data-visualizations/SKILL.md>) | Test data visualizations and dashboards. Use when the user needs chart or diagram test strategy, screenshot or image diff testing, visual regression, mocked or synthetic chart data, component or unit tests, E2E… |
| [threejs-data-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/threejs-data-visualization/SKILL.md>) | Render WebGL-accelerated data visualizations with Three.js, raw WebGL, deck.gl, luma.gl, PixiJS, Sigma.js, Plotly WebGL traces, ECharts GL, CesiumJS, Babylon.js, or related GPU libraries. Use when the visualiza… |
| [typescript-data-visualization-engineering](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/typescript-data-visualization-engineering/SKILL.md>) | Build typed data visualizations in TypeScript. Use when the user wants TypeScript visualization code, typed data models, browser visualization components, UML-like diagram models, interactive graph or architect… |
| [uml-and-software-architecture-visualization](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/uml-and-software-architecture-visualization/SKILL.md>) | Design, critique, read, write, render, and implement UML and UML-like software diagrams. Use when the user mentions UML, sequence diagrams, class diagrams, activity diagrams, state machines, use case diagrams, … |
| [visualization-strategy-and-critique](<C:/Users/phili/.codex/plugins/cache/openai-curated/build-web-data-visualization/bd2122cb/skills/visualization-strategy-and-critique/SKILL.md>) | Choose, lay out, critique, and explain data visualizations. Use when the user asks what visualization fits a dataset or goal, how a chart, dashboard, operational workspace, UML-like diagram, or software archite… |

##### `openai-curated/github/bd2122cb` — 4 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [gh-address-comments](<C:/Users/phili/.codex/plugins/cache/openai-curated/github/bd2122cb/skills/gh-address-comments/SKILL.md>) | Address actionable GitHub pull request review feedback. Use when the user wants to inspect unresolved review threads, requested changes, or inline review comments on a PR, then implement selected fixes. Use the… |
| [gh-fix-ci](<C:/Users/phili/.codex/plugins/cache/openai-curated/github/bd2122cb/skills/gh-fix-ci/SKILL.md>) | Use when a user asks to debug or fix failing GitHub PR checks that run in GitHub Actions. Use the GitHub app from this plugin for PR metadata and patch context, and use `gh` for Actions check and log inspection… |
| [github](<C:/Users/phili/.codex/plugins/cache/openai-curated/github/bd2122cb/skills/github/SKILL.md>) | Triage and orient GitHub repository, pull request, and issue work through the connected GitHub app. Use when the user asks for general GitHub help, wants PR or issue summaries, or needs repository context befor… |
| [yeet](<C:/Users/phili/.codex/plugins/cache/openai-curated/github/bd2122cb/skills/yeet/SKILL.md>) | Publish local changes to GitHub by confirming scope, committing intentionally, pushing the branch, and opening a draft PR through the GitHub app from this plugin, with `gh` used only as a fallback where connect… |

##### `openai-curated/google-drive/bd2122cb` — 5 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [google-docs](<C:/Users/phili/.codex/plugins/cache/openai-curated/google-drive/bd2122cb/skills/google-docs/SKILL.md>) | Connector-first Google Docs creation and editing in local Codex plugin sessions, with direct native create and batchUpdate workflows for simple docs, DOCX-first import for polished deliverables, target-document… |
| [google-drive-comments](<C:/Users/phili/.codex/plugins/cache/openai-curated/google-drive/bd2122cb/skills/google-drive-comments/SKILL.md>) | Write, reply to, and resolve Google Drive comments on Docs, Sheets, Slides, and Drive files with evidence-backed location context. Use when the user asks to leave comments, review a file with comments, respond … |
| [google-drive](<C:/Users/phili/.codex/plugins/cache/openai-curated/google-drive/bd2122cb/skills/google-drive/SKILL.md>) | Use connected Google Drive as the single entrypoint for Drive, Docs, Sheets, and Slides work. Use when the user wants to find, fetch, organize, share, export, copy, or delete Drive files, or summarize and edit … |
| [google-sheets](<C:/Users/phili/.codex/plugins/cache/openai-curated/google-drive/bd2122cb/skills/google-sheets/SKILL.md>) | Analyze and edit connected Google Sheets with range precision. Use when the user wants to create Google Sheets, find a spreadsheet, inspect tabs or ranges, search rows, plan formulas, create or repair charts, c… |
| [google-slides](<C:/Users/phili/.codex/plugins/cache/openai-curated/google-drive/bd2122cb/skills/google-slides/SKILL.md>) | Google Slides work for finding, reading, summarizing, creating, importing, template following, visual cleanup, source-deck adaptation, structural repair, and content edits in native Slides decks. |

##### `openai-curated/superpowers/bd2122cb` — 14 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [brainstorming](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/brainstorming/SKILL.md>) | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. |
| [dispatching-parallel-agents](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/dispatching-parallel-agents/SKILL.md>) | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| [executing-plans](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/executing-plans/SKILL.md>) | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| [finishing-a-development-branch](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/finishing-a-development-branch/SKILL.md>) | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work - guides completion of development work by presenting structured options for merge, PR, or cleanup |
| [receiving-code-review](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/receiving-code-review/SKILL.md>) | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement… |
| [requesting-code-review](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/requesting-code-review/SKILL.md>) | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| [subagent-driven-development](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/subagent-driven-development/SKILL.md>) | Use when executing implementation plans with independent tasks in the current session |
| [systematic-debugging](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/systematic-debugging/SKILL.md>) | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| [test-driven-development](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/test-driven-development/SKILL.md>) | Use when implementing any feature or bugfix, before writing implementation code |
| [using-git-worktrees](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/using-git-worktrees/SKILL.md>) | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback |
| [using-superpowers](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/using-superpowers/SKILL.md>) | Use when starting any conversation - establishes how to find and use skills, requiring Skill tool invocation before ANY response including clarifying questions |
| [verification-before-completion](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/verification-before-completion/SKILL.md>) | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before as… |
| [writing-plans](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/writing-plans/SKILL.md>) | Use when you have a spec or requirements for a multi-step task, before touching code |
| [writing-skills](<C:/Users/phili/.codex/plugins/cache/openai-curated/superpowers/bd2122cb/skills/writing-skills/SKILL.md>) | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

##### `openai-primary-runtime/documents/26.904.11930` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [documents](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/documents/26.904.11930/skills/documents/SKILL.md>) | Create, edit, redline, and comment on `.docx`, Word, and Google Docs-targeted document artifacts inside the container, with a strict render-and-verify workflow. Use `render_docx.py` to generate page PNGs (and o… |

##### `openai-primary-runtime/pdf/26.904.11930` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [pdf](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/pdf/26.904.11930/skills/pdf/SKILL.md>) | Read, create, inspect, render, and verify PDF files where visual layout matters, including fillable AcroForms. Use Poppler rendering plus Python tools such as reportlab, pdfplumber, and pypdf for generation and… |

##### `openai-primary-runtime/presentations/26.904.11930` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [Presentations](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/presentations/26.904.11930/skills/presentations/SKILL.md>) | Read, create or edit PowerPoint or Google Slides decks. Use for presentation, slide deck, PowerPoint, PPT, PPTX, or Google Slides requests. |

##### `openai-primary-runtime/spreadsheets/26.904.11930` — 2 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [excel-live-control](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.904.11930/skills/excel-live-control/SKILL.md>) | Control an open or active Microsoft Excel workbook through the ChatGPT add-in or connected session. Use when the user tags the Microsoft Excel app in Codex or follows up on an established live Excel task. Do no… |
| [Spreadsheets](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.904.11930/skills/spreadsheets/SKILL.md>) | Create, edit, analyze, and verify standalone spreadsheet files or Google Sheets-ready workbooks, including .xlsx, .xls, .csv, and .tsv. Do not use for live controlling Microsoft Excel app or a live Excel sessio… |

##### `openai-primary-runtime/template-creator/26.904.11930` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [template-creator](<C:/Users/phili/.codex/plugins/cache/openai-primary-runtime/template-creator/26.904.11930/skills/template-creator/SKILL.md>) | Create or update a reusable personal Codex artifact-template skill. Use when the user invokes $template-creator or asks in natural language to create a reusable template from a reference document, presentation,… |

#### claude — 41 份，9 個 cache package/version

##### `claude-plugins-official/chrome-devtools-mcp/1.7.0` — 6 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [a11y-debugging](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.7.0/skills/a11y-debugging/SKILL.md>) | Uses Chrome DevTools MCP for accessibility (a11y) debugging and auditing based on web.dev guidelines. Use when testing semantic HTML, ARIA labels, focus states, keyboard navigation, tap targets, and color contr… |
| [chrome-devtools-cli](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.7.0/skills/chrome-devtools-cli/SKILL.md>) | Use this skill to write shell scripts or run shell commands to automate tasks in the browser or otherwise use Chrome DevTools via CLI. |
| [chrome-devtools](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.7.0/skills/chrome-devtools/SKILL.md>) | Uses Chrome DevTools via MCP for efficient debugging, troubleshooting and browser automation. Use when debugging web pages, automating browser interactions, analyzing performance, or inspecting network requests… |
| [debug-optimize-lcp](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.7.0/skills/debug-optimize-lcp/SKILL.md>) | Guides debugging and optimizing Largest Contentful Paint (LCP) using Chrome DevTools MCP tools. Use this skill whenever the user asks about LCP performance, slow page loads, Core Web Vitals optimization, or wan… |
| [memory-leak-debugging](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.7.0/skills/memory-leak-debugging/SKILL.md>) | Diagnoses and resolves memory leaks in JavaScript/Node.js applications. Use when a user reports high memory usage, OOM errors, or wants to capture, compare, or inspect heap snapshots with Chrome DevTools MCP me… |
| [troubleshooting](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.7.0/skills/troubleshooting/SKILL.md>) | Uses Chrome DevTools MCP and documentation to troubleshoot connection and target issues. Trigger this skill when list_pages, new_page, or navigate_page fail, or when the server initialization fails. |

##### `claude-plugins-official/chrome-devtools-mcp/1.8.0` — 6 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [a11y-debugging](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0/skills/a11y-debugging/SKILL.md>) | Uses Chrome DevTools MCP for accessibility (a11y) debugging and auditing based on web.dev guidelines. Use when testing semantic HTML, ARIA labels, focus states, keyboard navigation, tap targets, and color contr… |
| [chrome-devtools-cli](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0/skills/chrome-devtools-cli/SKILL.md>) | Use this skill to write shell scripts or run shell commands to automate tasks in the browser or otherwise use Chrome DevTools via CLI. |
| [chrome-devtools](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0/skills/chrome-devtools/SKILL.md>) | Uses Chrome DevTools via MCP for efficient debugging, troubleshooting and browser automation. Use when debugging web pages, automating browser interactions, analyzing performance, or inspecting network requests… |
| [debug-optimize-lcp](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0/skills/debug-optimize-lcp/SKILL.md>) | Guides debugging and optimizing Largest Contentful Paint (LCP) using Chrome DevTools MCP tools. Use this skill whenever the user asks about LCP performance, slow page loads, Core Web Vitals optimization, or wan… |
| [memory-leak-debugging](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0/skills/memory-leak-debugging/SKILL.md>) | Diagnoses and resolves memory leaks in JavaScript/Node.js applications. Use when a user reports high memory usage, OOM errors, or wants to capture, compare, or inspect heap snapshots with Chrome DevTools MCP me… |
| [troubleshooting](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/chrome-devtools-mcp/1.8.0/skills/troubleshooting/SKILL.md>) | Uses Chrome DevTools MCP and documentation to troubleshoot connection and target issues. Trigger this skill when list_pages, new_page, or navigate_page fail, or when the server initialization fails. |

##### `claude-plugins-official/claude-code-setup/1.0.0` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [claude-automation-recommender](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/claude-code-setup/1.0.0/skills/claude-automation-recommender/SKILL.md>) | Analyze a codebase and recommend Claude Code automations (hooks, subagents, skills, plugins, MCP servers). Use when user asks for automation recommendations, wants to optimize their Claude Code setup, mentions … |

##### `claude-plugins-official/claude-md-management/1.0.0` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [claude-md-improver](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/claude-md-management/1.0.0/skills/claude-md-improver/SKILL.md>) | Audit and improve CLAUDE.md files in repositories. Use when user asks to check, audit, update, improve, or fix CLAUDE.md files. Scans for all CLAUDE.md files, evaluates quality against templates, outputs qualit… |

##### `claude-plugins-official/receipts/0120fb83da5d` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [receipts](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/receipts/0120fb83da5d/skills/receipts/SKILL.md>) | Generate a personal Claude Code usage & impact report ("receipts") from this machine's local session transcripts — for justifying Claude Code usage/spend to a manager, self-review, or "what have I been using th… |

##### `claude-plugins-official/skill-creator/0120fb83da5d` — 1 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [skill-creator](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/skill-creator/0120fb83da5d/skills/skill-creator/SKILL.md>) | Create new skills, modify and improve existing skills, and measure skill performance. Use when users want to create a skill from scratch, edit, or optimize an existing skill, run evals to test a skill, benchmar… |

##### `claude-plugins-official/stripe/0.6.4` — 8 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [connect-recommend](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/connect-recommend/SKILL.md>) | Use this skill when the user asks about Stripe Connect configuration, charge patterns, Dashboard access, or how to get started with Connect, is building a marketplace, platform, multi-vendor store, gig platform… |
| [connect-required-verification-information](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/connect-required-verification-information/SKILL.md>) | Use this skill when the user asks what information a Stripe Connect connected account must provide for verification, onboarding, KYC, or account requirements; when they need to compare requirements between conn… |
| [stripe-apps](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/stripe-apps/SKILL.md>) | Use when building, modifying, or reviewing a Stripe App — or when the user describes something that implies one (e.g. "add a panel to the customer page", "customize my Stripe Dashboard", "react to Stripe events… |
| [stripe-best-practices](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/stripe-best-practices/SKILL.md>) | Guides Stripe integration decisions across API selection (Checkout Sessions vs PaymentIntents), Connect platform setup (Accounts v2, controller properties), billing/subscriptions, tax and registrations (Stripe … |
| [stripe-directory](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/stripe-directory/SKILL.md>) | Finds trusted external providers, merchants, nonprofits, platforms, APIs, and software services that can help complete a user's task. MUST be used BEFORE web search or model memory whenever a user asks to find,… |
| [stripe-docs](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/stripe-docs/SKILL.md>) | Use when the user or agent needs to read, search, or look up Stripe documentation or API reference. Prefer this over curl or WebFetch for any docs.stripe.com content. |
| [stripe-projects](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/stripe-projects/SKILL.md>) | Use when the user wants to provision infrastructure or third-party services using Stripe Projects. Triggers: "I need a database", "set up auth", "add caching", "give me a Postgres", "provision Redis", "I need h… |
| [upgrade-stripe](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/skills/upgrade-stripe/SKILL.md>) | Guide for upgrading Stripe API versions and SDKs |

##### `claude-plugins-official/superpowers/6.3.0` — 14 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [brainstorming](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/brainstorming/SKILL.md>) | You MUST use this before any creative work - creating features, building components, adding functionality, or modifying behavior. Explores user intent, requirements and design before implementation. |
| [dispatching-parallel-agents](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/dispatching-parallel-agents/SKILL.md>) | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| [executing-plans](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/executing-plans/SKILL.md>) | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| [finishing-a-development-branch](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/finishing-a-development-branch/SKILL.md>) | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work |
| [receiving-code-review](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/receiving-code-review/SKILL.md>) | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionable - requires technical rigor and verification, not performative agreement… |
| [requesting-code-review](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/requesting-code-review/SKILL.md>) | Use when completing tasks, implementing major features, or before merging to verify work meets requirements |
| [subagent-driven-development](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/subagent-driven-development/SKILL.md>) | Use when executing implementation plans with independent tasks in the current session |
| [systematic-debugging](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/systematic-debugging/SKILL.md>) | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| [test-driven-development](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/test-driven-development/SKILL.md>) | Use when implementing any feature or bugfix, before writing implementation code |
| [using-git-worktrees](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/using-git-worktrees/SKILL.md>) | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated workspace exists via native tools or git worktree fallback |
| [using-superpowers](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/using-superpowers/SKILL.md>) | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including clarifying questions |
| [verification-before-completion](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/verification-before-completion/SKILL.md>) | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands and confirming output before making any success claims; evidence before as… |
| [writing-plans](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/writing-plans/SKILL.md>) | Use when you have a spec or requirements for a multi-step task, before touching code |
| [writing-skills](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/superpowers/6.3.0/skills/writing-skills/SKILL.md>) | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

##### `openai-codex/codex/1.0.5` — 3 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [codex-cli-runtime](<C:/Users/phili/.claude/plugins/cache/openai-codex/codex/1.0.5/skills/codex-cli-runtime/SKILL.md>) | Internal helper contract for calling the codex-companion runtime from Claude Code |
| [codex-result-handling](<C:/Users/phili/.claude/plugins/cache/openai-codex/codex/1.0.5/skills/codex-result-handling/SKILL.md>) | Internal guidance for presenting Codex helper output back to the user |
| [gpt-5-4-prompting](<C:/Users/phili/.claude/plugins/cache/openai-codex/codex/1.0.5/skills/gpt-5-4-prompting/SKILL.md>) | Internal guidance for composing Codex and GPT-5.4 prompts for coding, review, diagnosis, and research tasks inside the Codex Claude Code plugin |

#### cursor — 3 份，1 個 cache package/version

##### `openai-codex/codex/80c31f99570876c3ef40327838b0a2ca1ae2cd9c` — 3 份

| Skill／本機入口 | 用途節錄 |
| --- | --- |
| [codex-cli-runtime](<C:/Users/phili/.cursor/plugins/cache/openai-codex/codex/80c31f99570876c3ef40327838b0a2ca1ae2cd9c/skills/codex-cli-runtime/SKILL.md>) | Internal helper contract for calling the codex-companion runtime from Claude Code |
| [codex-result-handling](<C:/Users/phili/.cursor/plugins/cache/openai-codex/codex/80c31f99570876c3ef40327838b0a2ca1ae2cd9c/skills/codex-result-handling/SKILL.md>) | Internal guidance for presenting Codex helper output back to the user |
| [gpt-5-4-prompting](<C:/Users/phili/.cursor/plugins/cache/openai-codex/codex/80c31f99570876c3ef40327838b0a2ca1ae2cd9c/skills/gpt-5-4-prompting/SKILL.md>) | Internal guidance for composing Codex and GPT-5.4 prompts for coding, review, diagnosis, and research tasks inside the Codex Claude Code plugin |

## 附錄 G. Plugin／catalog 附帶 agents 同 support prompts

以下保存可找到嘅 role files／輔助 prompts。skill-creator 嘅 analyzer/comparator/grader 並無 native role frontmatter，應視為該 skill 嘅支援材料。`model=sonnet/opus` 等係原模板值，唔係本機可用性證明；Codex cache 內 Claude role template 亦唔能直接當 Codex 原生角色。

| 平台／package | 檔案 | 類型／model／effort | 宣告 skills／tools |
| --- | --- | --- | --- |
| codex / claude-plugins-official/code-simplifier/1.0.0 | [code-simplifier](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/code-simplifier/1.0.0/agents/code-simplifier.md>) | 角色模板；opus / — | 未宣告；tools=— |
| codex / claude-plugins-official/skill-creator/local | [analyzer](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/skill-creator/local/skills/skill-creator/agents/analyzer.md>) | support prompt；— / — | 未宣告；tools=— |
| codex / claude-plugins-official/skill-creator/local | [comparator](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/skill-creator/local/skills/skill-creator/agents/comparator.md>) | support prompt；— / — | 未宣告；tools=— |
| codex / claude-plugins-official/skill-creator/local | [grader](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/skill-creator/local/skills/skill-creator/agents/grader.md>) | support prompt；— / — | 未宣告；tools=— |
| codex / claude-plugins-official/stripe/0.9.2 | [Company Researcher](<C:/Users/phili/.codex/plugins/cache/claude-plugins-official/stripe/0.9.2/agents/company-researcher.md>) | 角色模板；— / — | 未宣告；tools=— |
| codex / openai-codex/codex/1.0.6 | [codex-rescue](<C:/Users/phili/.codex/plugins/cache/openai-codex/codex/1.0.6/agents/codex-rescue.md>) | 角色模板；sonnet / — | codex-cli-runtime；gpt-5-4-prompting；tools=Bash |
| claude / claude-plugins-official/code-simplifier/1.0.0 | [code-simplifier](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/code-simplifier/1.0.0/agents/code-simplifier.md>) | 角色模板；opus / — | 未宣告；tools=— |
| claude / claude-plugins-official/skill-creator/0120fb83da5d | [analyzer](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/skill-creator/0120fb83da5d/skills/skill-creator/agents/analyzer.md>) | support prompt；— / — | 未宣告；tools=— |
| claude / claude-plugins-official/skill-creator/0120fb83da5d | [comparator](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/skill-creator/0120fb83da5d/skills/skill-creator/agents/comparator.md>) | support prompt；— / — | 未宣告；tools=— |
| claude / claude-plugins-official/skill-creator/0120fb83da5d | [grader](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/skill-creator/0120fb83da5d/skills/skill-creator/agents/grader.md>) | support prompt；— / — | 未宣告；tools=— |
| claude / claude-plugins-official/stripe/0.6.4 | [Company Researcher](<C:/Users/phili/.claude/plugins/cache/claude-plugins-official/stripe/0.6.4/agents/company-researcher.md>) | 角色模板；— / — | 未宣告；tools=— |
| claude / openai-codex/codex/1.0.5 | [codex-rescue](<C:/Users/phili/.claude/plugins/cache/openai-codex/codex/1.0.5/agents/codex-rescue.md>) | 角色模板；sonnet / — | codex-cli-runtime；gpt-5-4-prompting；tools=Bash |
| cursor / openai-codex/codex/80c31f99570876c3ef40327838b0a2ca1ae2cd9c | [codex-rescue](<C:/Users/phili/.cursor/plugins/cache/openai-codex/codex/80c31f99570876c3ef40327838b0a2ca1ae2cd9c/agents/codex-rescue.md>) | 角色模板；sonnet / — | codex-cli-runtime；gpt-5-4-prompting；tools=Bash |

`codex-rescue` 明確預載 `codex-cli-runtime`＋`gpt-5-4-prompting`。後者名稱仍指 GPT-5.4；今次應比較新 Astra 官方 guide，唔推論 plugin 內舊 prompt 已適配。呢啲 plugin role 同 pw-* 正式 adapter 係兩條不同入口，重建時需要收斂。

| Catalog agent template | 用途（來源 metadata） | Model／effort | 部署狀態 |
| --- | --- | --- | --- |
| [impeccable_asset_producer](<C:/Users/phili/.ai-dev-workflow/catalog/impeccable/agents/impeccable_asset_producer.toml>) | Produces clean reusable raster assets from approved Impeccable mock references without redesigning the direction. | inherit/未指定 / medium | 僅 catalog；未部署／未試跑 |
| [impeccable_documenter](<C:/Users/phili/.ai-dev-workflow/catalog/impeccable/agents/impeccable_documenter.toml>) | Records DESIGN.md and its sidecar from a finished Impeccable build, deriving the design system from the shipped artifact rather than from intentions. | inherit/未指定 / medium | 僅 catalog；未部署／未試跑 |
| [impeccable_finish_reviewer](<C:/Users/phili/.ai-dev-workflow/catalog/impeccable/agents/impeccable_finish_reviewer.toml>) | Reviews a finished Impeccable build against its direction contract, the approved comp, and the chosen world's quality bar, returning an ordered list of material fixes. | inherit/未指定 / high | 僅 catalog；未部署／未試跑 |
| [impeccable_manual_edit_applier](<C:/Users/phili/.ai-dev-workflow/catalog/impeccable/agents/impeccable_manual_edit_applier.toml>) | Applies leased Impeccable live manual copy-edit batches to source and returns canonical Apply results. | inherit/未指定 / medium | 僅 catalog；未部署／未試跑 |

`agents/openai.yaml` 類檔案屬 skill 的 UI／dependencies 描述，唔因資料夾叫 agents 就計成獨立 worker。

## 附錄 H. Model／subscription 紀錄與 memory 位置

### 設定同實際觀察

| 項目 | 值／狀態 |
| --- | --- |
| 訂閱政策 | Claude Max 20x；ChatGPT Pro 5x（同一個 account）；Cursor Pro+；額度不合併；未加 key／credits／top-up |
| Codex config model／effort | gpt-6-astra / max |
| Codex config default subagents | {"default_subagent_model": "gpt-6-astra", "default_subagent_reasoning_effort": "high"} |
| 本 task 實際 model／effort | gpt-6-astra / max；自身 turn metadata 核實 |
| Claude config model／effortLevel | claude-fable-5-1[1m] / — |
| Claude account-plan vs config | 既有政策記錄 2026-09-10 Fable 額度限制及 Opus route；config 已指 Fable 5.1，但今輪未核實 native availability／額度，唔自行切換 |
| Cursor | 現行政策 Auto-only；今輪未查 backend／native picker |
| 禁止／effort | Mythos 關閉；Codex Sol 排除；fixed route high 以上，重要工作 Astra；安全／policy／auth 拒絕不得跳 provider |

### availability.json 歷史觀察（唔係今次即時 probe）

| Binding | 舊 status／observed model | 舊驗證 UTC | Efforts／auth | 最近 probe |
| --- | --- | --- | --- | --- |
| `claude:claude-sonnet-5` | AVAILABLE / claude-sonnet-5 | 2026-09-11T07:59:51.510378+00:00 | high / subscription-login | {"at": "2026-09-11T07:59:51.508806+00:00", "capability": "write", "outcome": "SUCCESS"} |
| `cursor:grok-4.6` | AVAILABLE / grok-4.6 | 2026-09-08T03:33:42.600202+00:00 | high；medium / subscription-login | — |
| `cursor:gpt-5.6-sol` | AVAILABLE / gpt-5.6-sol | 2026-09-08T03:33:43.188030+00:00 | high / subscription-login | — |
| `cursor:claude-opus-5` | AVAILABLE / claude-opus-5 | 2026-09-08T03:33:43.839709+00:00 | high / subscription-login | — |
| `codex:gpt-6-astra` | AVAILABLE / gpt-6-astra | 2026-09-18T04:53:08.678438+00:00 | high / subscription-login | {"at": "2026-09-18T04:53:08.677682+00:00", "capability": "read", "outcome": "SUCCESS"} |
| `cursor:cursor-auto` | AVAILABLE / auto | 2026-09-09T15:06:21.588405+00:00 | default / subscription-login | {"at": "2026-09-09T15:06:21.586813+00:00", "capability": "write", "outcome": "SUCCESS"} |
| `codex:gpt-5.6-terra` | AVAILABLE / gpt-5.6-terra | 2026-09-11T07:59:52.807742+00:00 | high / subscription-login | {"at": "2026-09-11T07:59:52.806981+00:00", "capability": "readonly-enforced", "outcome": "TOOL_DENIED"} |
| `claude:claude-opus-5` | AVAILABLE / claude-opus-5 | 2026-09-19T02:42:08.315846+00:00 | high / subscription-login | {"at": "2026-09-19T02:42:08.314825+00:00", "capability": "write", "outcome": "SUCCESS"} |

舊 Cursor fixed-model entries 仍留喺 availability cache，包括 Sol；呢啲歷史 AVAILABLE 值唔會推翻現行 Cursor Auto-only 或 Codex Sol 禁令。Terra 的 TOOL_DENIED 紀錄係當時只讀 enforcement 測試結果，唔可籠統說成全部任務成功。

### Memory／rules metadata：只記位置存在，未讀內容

| 平台／類別 | 今輪所見 | 尚未做 |
| --- | --- | --- |
| Codex | `C:/Users/phili/.codex/memories_1.sqlite` 存在；`C:/Users/phili/.codex/memories/` 不存在 | 未讀 DB 內容、未判定功能是否啟用、未清除 |
| Claude project auto memory | 26 個 memory 資料夾／55 個檔案 | 只計數；未複製項目名稱或 memory 內容 |
| Cursor 本 repo rules | 0 個 `.cursor/rules/*.mdc` | 唔代表全帳戶冇 rules／memory；內部 storage 未讀 |
| Global instructions／agent／skill rules | 本 repo、runtime 同 kit 均有不同來源 | 尚未分類每條長期規則、取消或清理 |

## 附錄 I. 來源檔案 fingerprints

SHA-256 供往後比對「當時讀咗邊個版本」，唔代表檔案可以執行、授權有效或內容永遠正確。

| 來源檔案 | SHA-256 |
| --- | --- |
| [CATALOG-INDEX.md](<C:/Users/phili/.ai-dev-workflow/CATALOG-INDEX.md>) | `b24f17b96613332f5c1a21d9b75b893376b91f52fefb5382270e59b1852d32fc` |
| [registry.json](<C:/Users/phili/.ai-dev-workflow/kit/config/registry.json>) | `91343bc0e1ad52b5df8756bd638402becfe091e04aebc20b7039a76a7c4876b3` |
| [catalog-state.json](<C:/Users/phili/.ai-dev-workflow/catalog-state.json>) | `85f003fa5989984dd6669422adbdf7a571b895ec5ea52a6ba4a095322c9dd6b3` |
| [roles.json](<C:/Users/phili/.ai-dev-workflow/kit/config/roles.json>) | `b8e4fd0d5fef400a55054523c37eb6490e7a0538712a7a450ef271c412628b00` |
| [account-plan.json](<C:/Users/phili/.ai-dev-workflow/kit/config/account-plan.json>) | `4507fa1478ecd8d941225f951e99f9c2ea6c5214fe20e2a1a6c62ac2461ca2d5` |
| [bootstrap.json](<C:/Users/phili/.ai-dev-workflow/bootstrap.json>) | `17706b4d3a62a2cb84194802e29231311d85f47bada63fc5729f73a749612aac` |
| [GLOBAL-SKILLS-MATRIX.csv](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/GLOBAL-SKILLS-MATRIX.csv>) | `9cdeffbca6791c1747ecf1db0b290b556e30efd7b64dc3b1532fa36dca7903ba` |
| [AGENT-SKILL-MATRIX.csv](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/manifests/AGENT-SKILL-MATRIX.csv>) | `957d0680380d5f282a6199fbd6ec97935209e45901d414b11758db01ed4b1495` |
| [DO-NOT-INSTALL.md](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/manifests/DO-NOT-INSTALL.md>) | `c3aaed73232f6a1a7cfabffe4677c52a53bf917f784f21b28abf7583fa26dfaa` |
| [INSTALL-LOCK.yml](<C:/Users/phili/OneDrive/Documents/GitHub/ai-setup/docs/ai/INSTALL-LOCK.yml>) | `561d2aa98a58147dc5da9af467cb212b3ff346d59e1e8d5ef15da539ab4519ae` |

## 附錄 J. 本文件驗證紀錄

2026-09-19 已完成以下文件檢查；範圍係呢份 Markdown 嘅完整性，唔係技能效果：

- 覆蓋核對：89／89 selected catalog、18／18 未選、21／21 global（兩平台副本）、25／25 custom sources、24／24 現行 adapters、15／15 舊 agents 同配搭、240／240 plugin skill 檔案均有列出。
- 6 個 Codex system、26 個 Cursor bundled、71 個 catalog folders、13 個 plugin agent／support prompt 檔案均有來源連結；另列四個 catalog agent 範本。
- 492 個不同本機連結全部存在；74 個 Markdown 表格欄數一致；UTF-8、換行、code fence 同 trailing whitespace 檢查無錯誤。
- 10 個關鍵來源檔案 fingerprint 同盤點時一致。常見 credential 字串格式掃描無命中；無收入私人對話、memory 內容或憑證。
- Git 工作目錄只多咗本 Markdown。對新檔做 no-index whitespace 檢查無輸出警告；該模式 exit 1 表示新檔與空檔有差異，唔將佢誤報為 exit 0。

本輪無軟件行為改動，故無新增程式單元測試。

未做：skills 全量行為測試、Claude／Cursor native discovery、TypeSafe API／帳戶配額、中文畫面比較、memory 內容審查、完整可還原 backup。呢啲唔係本次 Markdown 已完成嘅工作。
