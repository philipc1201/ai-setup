# Skills 分層審閱 v0.2 — 2026-09-19

Philip 已同意按用途、重複與觸發重新分層。此檔完成建議審閱，沒有批准或執行 runtime 搬移。原先四個 global 草案撤回。

## 先睇呢幾點

- 21 個現有個人入口：暫建議 10 個通用方法保留 global；其餘 11 個入口留 catalog 按需，當中包括 1 個手動 alias。數量係分類結果，唔係配額。
- 13 個入口與本機 Superpowers 6.4.1 同名：6 個 SKILL.md bytes 相同，7 個不同；不代表整包相同或後者已通過替換驗收。
- 舊 `writing-skills` 第 12 行兩條 Markdown 相對引用指向不存在嘅 `../using-superpowers/references/codex-tools.md`、`gemini-tools.md`。舊 `executing-plans` 亦提及同一個未部署嘅相鄰 references 目錄；本輪未修正。
- 現有核心啟動程式會安裝整個 global-method 分類，bootstrap 另裝 global-control。搬 runtime 之前要先改及測 installer，否則可能重裝回來。
- 目前沒有新舊配置行為 A/B 或使用頻率數據。保留常用方法係根據 Philip 描述嘅開發＋dispatch 使用方式作建議。

## 逐項用途與分層

「Global」指可按需發現；「Catalog → repo」指從來源庫選到相關項目，唔係自動複製到所有 repo。

| Skill | 建議位置 | 判斷與調整 |
|---|---|---|
| `brainstorming` | Global 按需 | 跨項目決策方法；收窄 any creative work 觸發，沿用已批准 scope，唔逐個小步再問。 |
| `capability-router` | Catalog 按需 | 控制器留 catalog／ai-setup2；global 保留短索引入口。現有 kit 依賴未替換前不移除。 |
| `cross-platform-handoff` | Catalog 按需 | 依需要選；保留已跑通嘅文件交接經驗，避免為用盡訂閱而交接。 |
| `dispatching-parallel-agents` | Global 按需 | 對 Philip 常用單平台＋dispatch 有用；每份任務交代 owner、範圍、skills 路徑及回傳。 |
| `evidence-ledger` | Catalog → repo | 從 catalog 選到品牌／媒體／研究 repo；方法可重用，真實資料留該項目。 |
| `executing-plans` | Catalog 按需 | 新舊同名版本差異很大；先比對整包及實測。每個 phase 只選一個執行方法。 |
| `external-code-worker` | Catalog 按需 | 保留 isolated writer 合約；不能把 writer runner 當只讀 reviewer 入口。 |
| `finishing-a-development-branch` | Catalog 按需 | 保留整合方法；commit／push／merge／清理必須跟當次授權，不由技能文字授權。 |
| `grill-me` | Catalog／手動 alias | 只係指向 grilling 嘅入口；保留可選 alias，唔另計獨立能力；各平台 invocation 要驗。 |
| `grilling` | Global 按需 | 保留訪談方法；按 Philip 偏好一題一題，事實由 agent 自行查；唔自動開多輪訪談。 |
| `project-kickoff` | Catalog 按需 | 初始化屬低頻方法；放設定工具 repo／catalog，保留不覆寫已有 governance 嘅界線。 |
| `receiving-code-review` | Global 按需 | 保留查證、反駁及修正方法；review 意見唔自行擴大修改授權。 |
| `release-gate` | Catalog → repo | 方法留 catalog，再按交付物選到 repo；通用誠實驗證仍留 global。 |
| `requesting-code-review` | Global 按需 | 保留 review 入口；指定 baseline／實際 diff 同 reviewer 範圍，避免固定 HEAD~1 漏改動。 |
| `subagent-driven-development` | Catalog 按需 | 成本同 review 輪數較高；按需要選，唔因有 subagent 工具就自動採用。 |
| `systematic-debugging` | Global 按需 | 跨開發項目重用根因調查；修正與實測範圍跟實際問題。 |
| `test-driven-development` | Global 按需 | 經常用於網站／工具；範圍限定行為代碼，依 repo 風險決定完整／focused regression。 |
| `using-git-worktrees` | Global 按需 | 保留工作隔離；優先 native 工具，唔重複建立；原文 commit 提示不能覆蓋具體授權要求。 |
| `verification-before-completion` | Global 按需 | 保留證據要求；證據類型跟交付物，文件用 parse／links，UI 要真實畫面。 |
| `writing-plans` | Global 按需 | 保留可交接計劃；細緻度跟任務需要，唔強制每步寫完整程式或自動 commit。 |
| `writing-skills` | Catalog → repo | 專用作者方法；兩條 runtime 相對引用缺檔，先處理來源完整性；與原生 skill-creator 擇適用者。 |

## 觸發條件與反例

以下係下一輪實測預期，並非已通過嘅模型測試；原文未改。

| Skill | 應使用 | 不應由此觸發 |
|---|---|---|
| `brainstorming` | 有多個合理產品／架構方向，需要比較取捨。 | 已同意方向內嘅小修正。 |
| `capability-router` | 新 workflow／項目需要揀能力組合或產生 kit bundle。 | 每個小任務都重做模式選擇及新批准。 |
| `cross-platform-handoff` | 確實轉另一平台處理指定 phase 或 review。 | 同一平台內直接完成或普通原生派工。 |
| `dispatching-parallel-agents` | 已同意派工方法，有兩項以上可獨立處理工作。 | 任務共用寫入位置或前一步未完成就無法開工。 |
| `evidence-ledger` | 品牌宣稱、素材權利、客戶要求需要追溯。 | 每個普通程式改動都建立媒體權利清單。 |
| `executing-plans` | 明確選用一套計劃執行方法時。 | 普通 native 執行已能完成嘅短工作。 |
| `external-code-worker` | 外部 Claude／Codex CLI 要做已批准嘅 bounded 修改。 | 同平台原生 worker 或只讀 reviewer。 |
| `finishing-a-development-branch` | 確實準備整合／交付一條開發分支。 | 每次回覆完結。 |
| `grill-me` | Philip 明確使用手動捷徑。 | 模型自行推薦為第二個訪談引擎。 |
| `grilling` | 需求或重要取捨未清，或 Philip 明確要求 grill。 | 可由檔案／官方資料查到嘅事實，或已答過嘅決定。 |
| `project-kickoff` | 新 repo 首次設定，或既有設定要有控制地合併。 | 已初始化項目嘅每個 task。 |
| `receiving-code-review` | 收到具體 review findings，要核實及處理。 | 一般閒談或冇新 findings 嘅重複覆核。 |
| `release-gate` | 網站／內容／影片到真正交付驗收階段。 | 所有普通中途任務或僅解釋概念。 |
| `requesting-code-review` | 有重要改動、可獨立覆核嘅完成階段或使用者要求。 | 每個細小修正都另外開 reviewer。 |
| `subagent-driven-development` | 已選逐 task worker＋review 嘅大型或可拆解計劃。 | 普通單平台 inline，或只係兩項獨立研究。 |
| `systematic-debugging` | 可重現 bug、失敗測試或意外行為。 | 純資料蒐集、正常輸出或改一段文案。 |
| `test-driven-development` | 改變可測軟件行為嘅功能、bugfix 或重構。 | 純文案、文件、無行為影響設定及圖像審美。 |
| `using-git-worktrees` | 平行 writer、需要隔離嘅修改或既有 worktree 要確認。 | 純讀取研究、細小原地修改，或已在合適 worktree。 |
| `verification-before-completion` | 準備聲稱完成、修好或通過。 | 把所有任務都變成同一套 full test suite。 |
| `writing-plans` | 已定方向且有跨檔案、相依步驟或交接需要。 | 單一小改動已清楚點做。 |
| `writing-skills` | 維護／建立 skills 時，尤其 ai-setup2。 | 用既有 skill 完成一般網站或內容工作。 |

## 同名來源要點

| 方法 | 比較到嘅差異 | 建議 |
|---|---|---|
| dispatching、finishing、receiving-review、debugging、worktrees、verification | 六個入口檔逐 byte 相同 | 整包 scripts／references 及平台 discovery 核實後，每個平台選一個 provider |
| brainstorming | 6.4.1 新增意圖確認、分階段 spec／plan 批准要求 | 保留有用設計方法；按已批准 scope 同 Philip 指示處理，不能額外疊批准儀式 |
| executing-plans | 舊版有 subagent 工具就引導 SDD；新版明確支援當前會話 inline，最後集中 review | 名稱相同但方法已變，不能當一般檔案去重；先驗證合適版本 |
| requesting-code-review | baseline 範例改為提及 merge-base | 每次用真實基線及變更範圍，唔盲用固定 HEAD~1 |
| subagent-driven-development | 路由支援 inline 選擇，腳本範例加 bash interpreter | 要連同 scripts、模型限制及當前 Windows 執行路徑驗證 |
| test-driven-development | 新版增加全套測試要求 | 依 repo 風險及已同意驗收範圍，不把文件改動變成 behavior TDD |
| writing-plans | 新版加 review focus 及不同 execution handoff | 可借漏測風險檢查；已選模式不重問，原文不改 |
| writing-skills | 新版 scripts 明確帶 interpreter，舊 runtime 另有兩條缺檔引用 | 工具維護工作才選；先確認完整包及原生 skill-creator 重複範圍 |

Codex 本次會話可見 personal 與 Superpowers 兩組名稱；Claude 只檢查本機 personal 副本，未重跑 native discovery；Cursor／Antigravity 未在本輪驗。不能從 plugin cache 存在推斷每個平台都已啟用。

Provider 建議：先保留現有已審來源，唔盲目升級或停用整個 plugin。釐清整包依賴後再按平台選唯一預期來源；Claude 嘅副本唔因 Codex 有 plugin 就一起刪除。上游 `superpowers:*` 引用同普通相對路徑都要可解析，registry ID 存在本身唔足夠。

## Repo 選用例子

| 工作 | 適合由 catalog 選入嘅方法 | Repo 自己要提供 |
|---|---|---|
| 網站／工具 | 一個 design lead、按需 `webapp-testing`，有中文內容再選 `zh-hk-copy-craft` | 真實 stack、啟動／test／build、產品 flow、中文與手機要求 |
| SEO 網站 | technical `seo` 或策略 `seo-audit`，按任務選；分析追蹤才加 `analytics` | 網址、受眾、頁面目標、事件定義、量度期間 |
| Social／廣告圖片 | `copywriting` 或 `copy-editing`、`social-visual-production`；廣告工作再選 `ad-creative` | 品牌事實、素材、授權、渠道尺寸、批准文案 |
| 剪片 | 按影片選 `reels-cut`／HyperFrames／已審可用 leaves | 原片、剪輯意圖、字幕格式、export profile、成片驗收 |
| Algo trading／數據 | 專用流程暫以 repo 規格／腳本建立；沒有宣稱新增現成 skill | 資料版本、回測規格、時間切分與結果檢查 |
| AI 工具維護 | 按需要選 `writing-skills`／原生 skill-creator、kickoff／router | source pins、安裝規則、native probes、升級／回復記錄 |

Catalog 中 VERIFIED 係既有來源狀態，唔等於行為／E2E 通過；NOT_FETCHED 保留未取得狀態。Catalog 亦有 tool profile 同原生能力，唔全部當作可安裝 SKILL.md。

## 本輪證據與限制

[來源／hash 與入口比較](evidence/skill-scope-audit.json) 記錄 21 個入口、兩個 personal runtime 路徑與 plugin 對應、版本差異及引用。實際檢視係入口描述、關鍵流程／依賴摘錄及入口 diff，未重新完整審核每個套件嘅 scripts、license、network actions 或所有 references。檔案相同不證明技能有效。

本輪只更新候選文件，未改 registry、kit source、原始 skills、plugin、agents、memory、模型 picker 或訂閱。所有觸發／平台切換測試列作 NOT_RUN。

參考 [OpenAI Astra skills 指引](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)：準確描述、按需讀取、避免過多重複規則；具體十個方法係本次判斷，唔係官方數目。
