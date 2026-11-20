# 你日常點用

你唔需要讀晒成份參考手冊。先睇呢頁；catalog 係你同 agent 有需要時查嘅工具箱。

## 日常起步
以 Codex／Claude 為主；Antigravity 按需要加入。Cursor 已於 2026-10-01 退出受管理 workflow，唔再係派工或安裝目標。原有程式、訂閱、MCP、專案同歷史資料保留，詳見 [退出範圍](CURSOR-RETIREMENT-2026-10-01.md)。
直接喺你想用嘅平台打開 project folder，講清楚想做到甚麼、已有甚麼、點樣判斷完成。普通工作由同一個 agent 做完同驗證。
新項目或重要方向先傾選擇；已答過嘅決定唔再問。Skills 用嚟補能力，唔係每件事都行嘅十步流程。

| 平台 | 建議用途 | 預設安排 |
|---|---|---|
| Codex | development、工具網站、重要 debug、架構、整理研究 | 跟你起手揀嘅 Astra／GPT-6.1 Sol 同 effort；主要 worker Luna/high，較複雜有界線任務 GPT-6.1 Sol/medium；重要 reviewer Astra/high |
| Claude | 需要長文推敲、內容協作、另一角度覆核、原生 development | 可直接 Fable 5.1／Opus 5.5 起手；普通 worker Sonnet5.5/medium；native reviewer inherit/high |
| Antigravity | Google 原生 agent／瀏覽器工作、按需 Gemini 研究與視覺意見 | 先驗證實際可用 Gemini high 路線；唔係每個項目必經 |

呢個係工作分工建議，唔係模型能力排名。你可以單用任何一個平台完成項目。額度各自計；唔用 API billing 補訂閱。

## 何時加 agent
有一項可以獨立完成嘅工作，先值得派出去。例如主 agent 改功能時，另一位只讀調查一個 bug；或者由 worker 改一組有明確界線嘅檔案。
主 agent 可按已同意範圍自行安排有用嘅同平台派工，唔使你逐次提出；重要決策同整合仍由主 agent 負責。緊密相依或很小嘅工作直接做。共用角色係 `pw-worker` 同 `pw-reviewer`，Codex 另有 `pw-worker-sol` 供較複雜子任務選用；researcher、designer、SEO 等係任務職責，需要長期專門配置先落 repo。
兩個 writer 唔同時改同一 checkout。要並行寫 code 就分 worktree、分檔案、逐個整合。唔需要三個平台一齊開先叫完整 workflow。

## 何時跨平台
正常工作喺起手平台完成。有需要先跨平台：Claude 主線可交 Astra 做 review／Luna 做 worker；Codex 主線可交 Fable5.1 做 review／Sonnet5.5 做 worker。起手主 agent 始終負責決策、整合同交付，唔變成兩個大腦爭同一任務。
交接寫低目標、revision/diff、owner、可改範圍、skills 路徑、已跑檢查、問題同下一步。由主平台收到結果後整合；唔好來回無限覆核。
跨平台未跑過嘅路線必須標示未驗證。由主 agent 留一份短 checkpoint；交出實際改動或固定快照，唔只係 HEAD 同檔名清單。資料分享要涵蓋今次具體範圍。

## Global／repo／catalog
Global 放語言溝通、模型與帳戶界線、少量通用工作方法。Repo 放會因項目而改嘅知識：stack、測試、設計、中文排版、品牌聲線、SEO、內容證據、影片流程、數據／交易驗證。
Catalog 收起唔常用嘅專業技能，保留來源、用途、審核與版本。先按任務挑已審、適用嘅內容讀取；需要持久啟用時，按授權範圍加入 repo。現時只保留 grilling 做 global skill；九個舊程序方法收返 catalog，原文仍在。規劃、debug、測試、review 同派工繼續由原生 agent 按全局約定處理。Skill 個數唔等於能力數；現行一個唔代表已證明最優。三組小型比較兩邊都過，未見短版 debug／完成核實候選有額外增益；保留候選，暫不加常駐。grilling 已用 Codex／Claude 原生設定控制明確叫用，其他平台效果分開驗。

## Skills 點揀、你點知道有冇用

2026-09-20 已確認：**先講選擇同原因，普通工作直接繼續；交付時講實際用過甚麼。** 呢個要求適用於 global、repo、catalog 按需讀取及 plugin skills。唔靠你逐個識名先有控制。

| 時候 | 你會見到 |
|---|---|
| 選用前 | 名稱、用途、點解適合今次；有重疊候選先解釋主要分別，來源撞名就附來源 |
| 工作途中 | 只有新增技能或重要轉向先補充；普通授權工作通知後繼續，影響方向／方法／成本嘅未定選擇先傾 |
| 交付時 | 實際用咗邊啲、幫到哪部分／有咩限制；只讀過比較、未採用同有冇執行 scripts 分清楚 |
| 有派工 | 主 agent 整合接收者回報及可見證據；畀過路徑唔當已用，無法核實就標明 |

你可以話「今次用 A」、「呢個 repo 優先 B」、「唔好用 C」或「呢兩個先比較」。如果有衝突或唔適用，agent 要解釋。只影響今次嘅留對話；長期偏好同有用成效放返現有 PROJECT.md／CURRENT.md，唔另起全局客戶資料庫。小對話唔需要填表。

例如 SEO 選用前可以話：「今次只處理 metadata／canonical，我建議 seo（web-quality-skills），範圍較貼近；seo-audit（marketingskills）亦有技術檢查，較完整涵蓋業務目標、內容同全站問題排序。今次先用前者，未證明佢全面較好。」呢個係按本機來源嘅用途比較示例，唔係今次有做網站 SEO，亦唔係兩者效果測試。

交付時可以簡短寫：「Skills：A 用於 X，Y 檢查通過；B 只讀作比較，未採用。未測有無 skill 嘅差異。」實際檢查支持交付品質，唔自動證明全部功勞屬於 skill。

比較 A／B 時，先看用途、依賴、指示衝突、語言／項目是否適合。值得長期採用才以相同任務、模型／effort、資料及標準，開 fresh sessions 比較原生 baseline、A、B；記成果、漏項、你要介入幾多及時間。無需每件小事做三組測試。Catalog 保留來源及審核；真正比較過嘅候選才補用途差異、版本、適用範圍同結果，唔替 121 項編造排名。

**可用／已讀／實際採用／執行過工具／證明有效係不同證據。** 原生平台支援明確或自動叫用，但唔保證所有隱藏載入都可見；共用約定要求 agent 主動交代，可見原生紀錄用來佐證。[Codex 調用方式](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills)

Claude 官方亦分開「觸發正確」同「輸出有幫助」，建議 fresh-session baseline 比較。佢嘅 skill-doctor 可看部分技能用量／context 成本，唔係跨平台品質排行榜。[Claude skills](https://code.claude.com/docs/en/skills#evaluate-and-iterate-on-a-skill)

前一輪 seo／seo-audit 只作來源比較；今輪另以三題 fresh Codex sessions 比較原生約定與兩份短版方法，結果、實際用法及限制見 [短報告](SKILL-METHOD-TRIALS-2026-09-20.md)。舊方法來源與整體裁決仍保留於 [完整 review](WORKFLOW-REVIEW-2026-09-20.md)。

## 剪片與其他成品
AI 先建議剪法／視覺方向，重大取捨一齊傾，再出可播放試片、修訂及交成片。保留可重做／修改嘅工程；交付要看及聽實際輸出。
HyperFrames、Remotion、CapCut 按當次素材、輸出、修改及批量需要選；唔固定全局引擎，亦唔預設每項功能已接通。CapCut × Codex 仍未在本機安裝／驗證。
做圖、social、SEO、研究亦以可用成果為完成標準；工具或技能只在實際需要時選。

## 設定維護
日常無 kit 依賴。開工及交接由原生 agent 處理；source 保留有備份、drift 檢查及 rollback 的設定維護功能。唔需要自己記 CLI 指令。詳見 [維護說明](../01-SETUP.md)。

## Memory
必須遵守嘅規則放檔案；memory 只幫回想。舊 workflow memory 可回復封存，客戶事實同項目進度保留。
新模型更新時，先用代表性任務檢查舊技巧仍否有幫助，再調整技能及提示；唔需要每次重建一個中央控制系統。

## 新版用得好嘅標準
你講目標後，agent 能揀適用方法、完成已授權工作、交代實際驗證。只有有用嘅時候先 dispatch 或交接；遇到不明確決定先問你。
完整清單：[WORKFLOW-REFERENCE.md](WORKFLOW-REFERENCE.md)。按題目查：[skills 放置](SKILL-PLACEMENT.md)、[驗收狀態](RESET-STATUS.md)、[官方依據](OFFICIAL-BASIS.md)。


專業 plugins 按需啟用：[PLUGIN-SCOPE.md](PLUGIN-SCOPE.md)。以下係 2026-09-20 歷史驗收：初次 v4 四平台規則已分別確認；Cursor 指定 JSON 修改已核對；Antigravity 原生回答確認派工條文及完成同一修改，帳戶／執行模型仍未獨立核實。一次真實只讀派工／覆核已用於本次維護；並行 writer 假資料整合已驗；GED 真實交付另驗。

歷史紀錄（2026-09-20）：當時 Terra／Sonnet medium 小試通過；唔代表新 GPT-6 路線已驗。現行模型與新測試見 [2026-10-01 模型更新](MODEL-ROUTING-2026-10-01.md)，catalog 現況查共用 index。較早 [官方對齊審查](ALIGNMENT-AUDIT-2026-09-20.md) 同 [平台原生歷史紀錄](PLATFORM-NATIVE-CHECKS.md) 可按需要查。

較早合成驗收：[WORKFLOW-COLLAB-ACCEPTANCE.md](WORKFLOW-COLLAB-ACCEPTANCE.md)。兩個 writer 整合、12 功能測試、43 瀏覽器檢查及 Claude Opus 原生子 reviewer 已完成；GED 真實項目及比較效率尚未驗收。
