# PHILIP：實機紀錄覆核、版本收斂及 Cursor Auto 決定

日期：2026-09-08。這是一份來源導向審核與主機整合指令，**不是新安裝包，亦未修改你的真實環境**。

## 你只需要做一件事

將同一資料夾內 `01-PASS-TO-CLAUDE.md` 交畀正在維護 `ai-setup2` 的 Claude Code。由 Claude 沿用本機已修復分支作唯一 writer；Codex 做獨立 delta review。不要再把 3.2.0 全覆蓋到已部署環境。

## 一、先修正現況，避免做返已做過的事

本次讀取三份新上載紀錄，並解析兩份 JSONL 全部記錄；抽出可見對話和相關工具結果，未將 thinking/signature 當證據。另檢查附上的3.2.0 ZIP及其中關鍵程式。文字匯出和JSONL涵蓋時間不同，按事件、版本與紀錄層級判讀，不把較早的pending當最新狀態。

| 事項 | 紀錄實際支持 | 不能推論 |
|---|---|---|
| 本機部署 | Claude後續紀錄稱3.0.10已部署，49個runtime檔核對一致 | 不能代表今天再次讀取真實home仍完全相同 |
| 最新prepared | 3.0.12文件／測試／runtime證據修正齊備，等待Codex覆核；未部署 | 不能寫成3.0.12已獨立驗收或已上機 |
| 上游審核 | Claude記錄45/45 catalog review完成；60 REVIEWED + 8 PACKAGE_REVIEWED | 不能說全部上游未審；亦不能把REVIEWED寫成功能已測 |
| Vercel兩項 | 當時仍因license未找到／未確認，保持NOT_FETCHED | 未重新取來源，不作最新license法律結論 |
| Codex Astra | Claude記錄原生session證實Astra、xhigh、read-only、訂閱登入 | 不外推至medium/high、writer權限、其他surface或今次仍可用 |
| Cursor | 舊固定模型驗收有部分真實工具拒絕，部分只有不寫入／讀檔 | 不代表Auto已驗收，或所有模型都被平台阻止寫入 |

主要定位：第一份JSONL原始第145行；第二份第146、381、701行。詳細來源雜湊見 `evidence/PROVENANCE.json`。

3.0.12尤其重要：R11-01已用「更正 → 凍結證據 → 重新binding → 另開addendum」處理；R11-02已將model自行不寫、工具拒絕、檔案沒變及操作者推論分開。這是正確改進，應保留，不重開同一finding假裝未修。

## 二、真正的大問題是兩條版本線，不能只比較數字大小

本機修復線：3.0.0 → 3.0.12，使用 `engine/`、`workflow.py`、本機來源收據及Windows回歸。

ChatGPT reference線：3.1 → 3.2，使用 `system/wfcore/`、`wf.py`、另一套schema。

3.2有可互換brain和Cursor Auto的設計，但**不代表已包含本機3.0.x所有修復**。本次對3.2附檔作8個小型獨立探針：5個預期未滿足，3個對照成立。這不是整套系統失敗率，更不是3.0.12的測試結果。

| 探針 | 3.2實際觀察 |
|---|---|
| P01 | accepted之後加入`__pycache__/unreviewed-marker.txt`，hash不變，但檔案仍被promote至兩個active mirrors |
| P02 | 已審核的custom版本更新刪除resource，promote後舊active resource仍殘留 |
| P03 | 純scope函式不將`.CLAUDE/settings.json`配對至`.claude/**`；本次在Linux測函式，非Windows實機越界測試 |
| P04 | 底層authorize接受沒有真實檔案／hash的文字evidence |
| P05 | 固定route的底層authorize接受明確requested/served model mismatch |
| C01 | 一旦提供evidence hash，內容被改會被拒絕 |
| C02 | 批准後改scope使receipt失效 |
| C03 | 已批准Cursor Auto可保留unknown backend，不會因未公開model而被拒 |

測試只用了臨時source/home/repo及惰性文字標記，沒有下載上游、呼叫模型、寫真實home或修改原ZIP。P04/P05是library consumer測試，不冒稱已走完原生CLI或付費模型鏈。

裁決：以本機修復線作落筆基礎，把3.2的角色拓撲及Auto需求移植過去，而不是拿3.2程式覆蓋host。

## 三、Cursor只用Auto：廢止舊細分，不廢止安全及驗收

最新使用者決定取代：Grok／Sol／Opus line 1/2、逐角色固定model、Cursor high/medium/xhigh矩陣、必須`requested_model == observed_model`的全域比較，以及memory裏「Auto parked／不要用Auto」的現行建議。

舊紀錄保留為歷史，不可抹掉。active policy及memory需標成已被最新決定取代。

新規則：

- Cursor主工作session選Auto；其custom subagents用平台支持的`inherit`或省略model，無固定effort/speed suffix。
- 不將`auto`偽裝成底層模型ID，亦不假設原生subagent YAML接受`model:auto`。
- Auto驗收的是selector、surface、登入路徑、權限、scope、產出與測試，不逐個猜測Grok/Sol/Opus。
- backend可能未公開或每turn不同，記錄unknown即可；有官方可見metadata則原樣記錄，不能拿模型自述冒充平台證據。
- Auto路由正常變化不等於固定model被替換；兩種binding使用不同schema及驗證分支。
- 不因Auto而允許API key、overage、忽略安全拒絕、放寬寫入、重試遭禁止內容。
- 客戶若限制provider／資料地區，而Auto無法證明相容，停下討論資料安排；不假裝Auto保證相容。

目前Cursor官方頁明確說Auto可逐request選模型、實際身分可能隱藏，custom subagent預設inherit。見 `evidence/OFFICIAL-SOURCES.md`。不假設Auto免費、一定更便宜，亦不要求Philip再揀一個新的細分模式。

## 四、值得保留的修復，以及下一層改善

### 設定必須走到消費端

`approval_policy=untrusted`、`features list --profile`、`cursor_line1`未被discovery消費，都展示同一類問題：原稿、生成檔、解析成功、實際執行，不是同一件事。

保留本機已驗證的`on-request`設定與正負config probes。用當前CLI能力檢查有效參數，記錄Desktop、互動CLI、headless worker各自effective profile；不能因建立了pw profile就聲稱全部使用。不要一併改掉不同意義的repository `trust_level=untrusted`。

### 證據採每次run的不可變快照

3.0.12的凍結規則值得保留。可再工程化：先完成一個probe包，再計算digest與binding；後續觀察另開run-id/addendum。小型機讀binding連到已封存證據，不連到仍會追加的日誌。新增失敗驗收要失效相應權限，不能沿用先前AVAILABLE；輸入格式錯誤不應無故撤銷既有證據。

把`MODEL_DECLINED`、`TOOL_DENIED`、`NO_WRITE_ATTEMPT`、`UNCHANGED_FILES`、`POSTCHECK_REJECTED`、`OPERATOR_OBSERVATION`分開。四個讀檔probe沒有寫入，不等於四次寫入被拒。

### 安裝是交易，不是逐個抄檔

保留Windows大小寫、3.11 reparse/junction、防止ignored未校驗檔案流入、全部新目標及父路徑預檢、失敗不留半套、stale managed resources清理。審核檔案集合、hash集合、copy集合必須同源。更新舊檔前先驗證整個write/delete plan及所有conflicts，成功後才commit管理狀態；失敗可復原。

### 主機阻擋不是靠換工具繞過

Claude auto permission classifier曾擋home寫入及CLI calls。拆解診斷只用於辨認哪個動作需要正規批准，不能變成規避機制。由操作者採平台支援的單次批准／可信installer執行；不要要求開放整個Bash、停hooks或換provider避拒絕。

### 檢查啟動環境，不再把所有延遲怪到模型

JSONL的最新resume記錄有Chrome DevTools、PDF viewer、Playwright連線timeout，以及GitHub MCP 401；另有hook timeout。這證明該次session有整合健康問題，不證明每次都如此或account被入侵。

建議task-scoped MCP：一般kit審核只載必要本機/Git工具；UI工作才啟用選中的browser工具；其他provider需要時再開。先檢查重複plugin、stale auth header及hook所有者，未批准不修改憑證或安全設定。非必要MCP掛掉不應阻塞無關local工作；必需工具掛掉明確停止該task。

### Review精準化，而不是少測試

原紀錄有全套244測試兩個Python版本後，再重跑control/browser，再跨平台從頭跑；小effort改動亦走近似全套。另有睡眠令60秒子程序拖至長時間、review wrapper超時。

建議：開發做targeted red/green；候選release一次完整必要matrix；reviewer驗原始finding、風險相鄰邊界和實際adapterdiff。只有程式或影響面改變，才擴大重跑。docs更正不能挾帶engine改動；由change classifier决定測試範圍。

保留每個中止/失敗run，不覆蓋。睡眠/外層timeout標INTERRUPTED，不當pass亦不當產品bug；只有相同source hash與環境指紋下，已完成shard結果才可重用。symlink skipped可標LIMITED（對應功能不可驗收/不可啟用），不能寫成所有測試全過。

## 五、Skill matrix不需要再加一輪

本次新增skills：0。保留現有matrix與已核實來源收據。

來源審核報告指出Impeccable的live-copy agent、hook-admin/pin、credential forwarding及unsandboxed建議與你的policy有衝突。這不是惡意判決，但不能因REVIEWED就直接可執行。保留可理解用途的catalog條目，危險modes維持受限；只在具體模式經審核、工具/子派工/網絡/資料權限可控時啟用。環境旗標不是安全沙箱，fake-image模式不能當真輸出。

Hallmark缺外部token resource及deep-research缺team依賴，應記成模式/依賴限制。Vercellicense待確認只阻擋該能力，不阻擋其他已就緒project。這是按能力啟用，不是把整個skill庫清空或重審。

## 六、保留兩種主控，改善你的日常操作

Cross-Claude：Claude/Fable 5.1主控 → Cursor Auto寫code → Codex/Astra獨立review。

Cross-Codex：Codex/Astra主控 → Cursor Auto寫code → Claude/Fable 5.1獨立review。

Single-Claude/Single-Codex：parent保留整合權，需要時派獨立worktree writer／read-only advisor。不要把Auto推廣成Claude/Codex的model selector，亦不改動Mythos OFF。

所有入口讀同一份registry/index/來源狀態。操作者只需開project、講目標及模式；能力包一次批准，不逐個問skill或每個已授權步驟重問。角色/風格/重大scope改變才新gate。

## 七、交付界線

本次已完成：三份紀錄對照、3.2參考碼聚焦測試、Auto政策、host整合指令及驗收矩陣。

未完成且不冒稱：沒有直接讀到你本機完整3.0.12 source，沒有遠端修改home，沒有合併兩條分支，沒有實際跑Cursor Auto或三帳戶驗收。整合指令會先在host讀真實狀態，保留既有收據與成功修復，再一次性移植Auto及必要機制。

不要將此包當starter pack安裝；只用`01-PASS-TO-CLAUDE.md`在現有設定庫續做。
