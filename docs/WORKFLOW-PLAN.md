# Philip 日後實際使用嘅 AI workflow 計劃

現行模型見 [2026-10-01 更新](MODEL-ROUTING-2026-10-01.md)；平台以 Codex／Claude 為主、Antigravity 按需，Cursor 已[退出受管理 workflow](CURSOR-RETIREMENT-2026-10-01.md)；以下有日期嘅驗收段落保留歷史意義。

2026-09-20 基礎驗收紀錄：核心設定及已約定基礎驗收完成，三項原生跟進已交齊；現行狀態以 [RESET-STATUS](RESET-STATUS.md) 為準。個人 model／effort 優先，skill 使用前通知／交付回報；Codex／Claude 明確叫用有平台設定，Cursor／Antigravity 首輪叫用已有用戶回報，原生 enforcement 差異仍分開記。真實維護工具多 writer／Claude 覆核見 [最新協作](WORKFLOW-FOLLOWUP-20260920.md)。Cursor 歷史 memory 清理未知，無待用戶再操作；以下較早驗收保留當時意義。
2026-09-20 native 收尾：Philip 已批准指定資料範圍；Claude Max／目前 Fable 5.1 high 兩個原生合成測試完成，設定核對亦已更新並通過。Cursor／Antigravity 新對話回覆已收到；平台 skill 可見性差異及 Cursor 歷史 memory 限制見 [RESET-STATUS.md](RESET-STATUS.md)；舊數字保留原本驗收意義。
日期：2026-09-19。狀態：**Philip 已同意繼續落實；設定與 kit 精簡已部署並完成下述驗證。真實項目、並行 writer、媒體成品與跨平台 review 仍按工作需要驗收。**

目標：用現有訂閱完成 development、網站／工具、剪片、圖像、social media、SEO、廣告／趨勢研究及 algo trading 研究。日常易開始、少重講、有實際交付；按需要用 dispatch／第二平台。

已採用架構：一個項目有一個當前主 agent；原生平台執行，項目檔案保存事實與進度。Skills 按需求選；日常不依賴自製 kit。設定維護程式逐項按價值決定去留。

依據：Philip 在本次對話的要求與已答決定、現有來源／原生驗收、[skills 研究](ai/SKILLS-DISCOVERY-2026-09-19.md)、下文列出的官方文件。現況另見 [RESET-STATUS.md](RESET-STATUS.md)，清單另見 [WORKFLOW-REFERENCE.md](WORKFLOW-REFERENCE.md)。

## 先讀呢一頁

**你打開項目，講目標；主 agent 準備好需要嘅背景、安排工作、做到可檢視成果，再交代驗證。** 你唔使記 kit 指令、逐個點 skill，或者輪流開多個平台。

| 情況 | 你要做 | 主 agent 要做 |
|---|---|---|
| 新項目 | 講目的、你已有嘅資料、希望得到甚麼 | 先看實際素材／環境，只問會改變結果嘅決定；給一個推薦方向 |
| 已有項目 | 打開資料夾，講今次要做甚麼 | 讀現況、保留既有成果，完成有界線的改動 |
| 普通小任務 | 直接交代要求 | 同一平台完成，按改動作足夠驗證 |
| 大任務 | 確認真正重要的方向 | 拆成可交付部分；只將可獨立工作交出去，自己繼續主線 |
| 需要第二意見 | 說明想覆核的問題，或接受主 agent 的具體建議 | 提供接收者讀得懂的範圍及固定版本，收回結果後整合 |
| 暫停／換 task／換平台 | 說明要繼續甚麼 | 留一份短 checkpoint，下一個 session 不重問已決定資料 |

**Kit 決定：日常流程完全不需要 kit；不繼續維護一套中央 workflow 產品。** 規則、catalog、模板與回復資料保留。同步／備份／回復等有用維護功能只留 source；日常命令與 runtime 程式副本已退役。詳細去留見第 4 節。

Philip 已補充：**同平台派工交主 agent 按需要安排，重要方向由主 agent 負責；影片希望 AI 實際剪埋，AI 先建議剪法，再一齊傾方向。** 影片工具到時按素材、輸出同修改需要選，唔固定全局引擎。自主派工及實際交付原則已同步；媒體方向留在項目模板與指引，CapCut 接駁未安裝。

## 1. 這份計劃要滿足的原始需要

| Philip 的需要 | 對應設計 |
|---|---|
| 整體 reset，不只改幾個檔案 | 同時審日常步驟、平台分工、skills、agents、記憶與維護；讀到新規則只是其中一層驗收 |
| 現實以單平台為主，最多加 dispatch | 單平台就是完整路線；派工要節省時間、保護主 context 或增加有用覆核 |
| 曾在 Chat mode 設計得太理想，落地很多錯 | 以本機版本、原生載入及真實任務為證據；Chat 討論的決定落回項目檔案，再實測 |
| 已花很多心力做 cross-platform | 保留可追溯交接經驗；跨平台是否值得取決於新成果，之前投入不構成繼續保留的理由 |
| 原始訂閱包含 ChatGPT Pro、Claude Max 20x、Cursor Pro+、Google AI Pro | 現行 workflow 使用 Codex／Claude，Google 按需；Cursor 退出唔等於取消訂閱。各自核對額度，不為用盡訂閱強制輪轉，不加 API 付費後備 |
| 各種工作都會用到 | 第 6 節分開定義開發、媒體、內容、研究與交易研究的成果和驗收 |
| 中文 layout 弱 | 品牌／香港繁中與英文排版留 repo，以真實文字、字體和成品檢查 |
| 不只 style 才放 repo；global 四個是否足夠 | 按用途與作用範圍分層，不按固定數量；stack、SEO、內容證據、媒體、資料方法都可放 repo |
| Skills 選擇似 blackbox，想有控制同知道 A／B 分別 | 選用前講名稱／用途／原因，普通授權工作繼續；交付回報實際使用及限制，尊重項目偏好；用途判斷唔冒充比較證據 |
| 找熱門／新 skills | 沿用已查的 18 組來源；先找需求缺口，再審來源、在項目小試，效果好才擴大 |
| vibe-coding-cn／TypeSafe 有何用途 | 吸收成熟能力重用／任務記錄；TypeSafe 先定位為收集後的結構化判斷候選 |
| 以後大模型更新又要調整 | 第 9 節提供代表任務回歸方式；不以刪清所有記憶／重建控制器作固定儀式 |
| GED 是第一個真實試點 | 先完成工作方式決定，再在 GED 驗；其素材及業務資料留該項目，不搬進 ai-setup2 |

## 2. 日常流程

### 開始：讀現況，再補真正缺的決定

主 agent 先看項目現有資料。通常只要知道目標、受眾、交付物、素材／限制及完成標準；已有答案不重問，能研究的事實自己查。

一次性小工作直接做，不先建一整套項目文件。長期項目才逐步補齊：

- AGENTS.md：這個項目的工作方法、真實檢查方式與限制。
- PROJECT.md：相對穩定的 stack、品牌、語言、資料來源、素材位置、輸出要求與已決定事項。
- .ai/CURRENT.md：當前 owner、完成項、證據、問題及下一步；只有一份現況。
- CLAUDE.md／必要的原生 adapter：引用共同資料；避免幾份各自演化的規則。
- 領域文件／skills：只在重複需要時加入。

媒體、品牌或研究工作資料夾都可用這個安排，不要求每個工作先建 Git repo。客戶資料留對應項目。

### 決定：大方向由主 agent 同你處理

新網站定位、內容策略、架構、交易研究方法、主要視覺方向，需要說明選項及推薦。已授權且方向清晰的工作繼續做，不為每個小步驟再索取批准。

主 agent 應保留自己的判斷。遇到需求矛盾時指出影響，再給可行建議；不把所有判斷丟給你，也不把重要決策交普通 worker。

### 製作：先做一份可檢視的成果

開發先完成一條可用流程；設計先用真實內容做代表畫面；剪片先做代表片段；研究先交帶來源的樣本。初稿應足以讓你判斷方向。

初稿／試片是製作策略，不是每個細節都必須停下等批准的關卡。方向已明確，就持續完成其餘已授權範圍。

### 驗證與交付：檢查實際產物

開發看功能及必要的 regression；畫面看實際 render／操作；影片看及聽成片；研究核來源、日期、計算和推論。

交付列出成果、實際檢查、限制與可接續狀態。Commit、push、發布、廣告投放、live trading 等另按已授權範圍處理。完成一般工作不自動觸發另一平台 review。

## 3. 平台與協作

### 主平台選擇

這是適合 Philip 的工作分配建議，不是未經測試的模型排名。

| 平台 | 建議何時選 | 用法 |
|---|---|---|
| Codex | 開發、工具網站、重要 debug、AI 設定維護；本輪 reset 主平台 | 跟Philip起手揀嘅 Astra／GPT-6.1 Sol 同 effort；主要 worker Luna/high，較複雜有界線任務 GPT-6.1 Sol/medium；重要 reviewer Astra/high |
| Claude | 長文／品牌內容推敲、研究綜合、development，或值得付出第二次運算的覆核 | 可直接 Fable 5.1／Opus 5.5 起手；普通 worker Sonnet5.5/medium；native reviewer inherit/high |
| Antigravity | Google 原生工具有具體幫助，或需要 Gemini 的另一種分析／視覺意見 | 按需使用；執行前確認所選模型、帳戶與工具權限 |

已在某平台做得順，就由它完成。需要切換才交接。ChatGPT／Claude 的一般 Chat 可用來傾方向，但安裝、可用性及工程完成以真正工作環境為準。

### 同平台派工

Philip 已選擇由主 agent 在有收益時安排同平台派工，不必每次等 Philip 提出。重要方向仍由主 agent 負責。建議起步一次只加一個幫手；有第二項真正獨立的工作再增加，不以「所有 agent 都忙」為目標。

合適情況：只讀調查、範圍固定的普通實作、獨立核查。遇到彼此依賴、同改一批核心檔案、或主 agent 很快能完成的工作，就直接做。

主 agent 留在主線工作；子 agent 回傳結果後才整合。任務交接寫清目標、版本／現有 diff、owner、可改／保護範圍、相關 skill 路徑、驗收與停止條件。

| 工作 | 所有權安排 |
|---|---|
| 並行讀取／研究 | 各自有清楚問題，回傳來源與發現，不改 source |
| 並行寫 code | 每個 writer 獨立 checkout／worktree、不同路徑；主 agent 審查 diff 再整合 |
| 圖像／影片／文件變體 | 各自輸出不同檔案／資料夾；只由一個 owner 合併或編輯母檔 |
| Review | 固定受審版本，只回問題與證據；reviewer 不順手改 source |

共用 worker／reviewer 角色繼續沿用，Codex 加一個 pw-worker-sol 作較複雜子任務選擇；不建立另一套 agent 階級。pw-worker 處理普通有界線程式工作，pw-reviewer 處理獨立只讀 review。設計師、SEO researcher、剪輯等按任務分工；有穩定需要才做 repo agent。

Claude 原生 subagent 可預載指定 skills，但預載的是完整內容；接收端不應假設擁有主對話歷史。優先給真正需要的路徑及用途，只有反覆需要的小型領域 context 才預載。[Claude subagents](https://code.claude.com/docs/en/sub-agents)

### 跨平台

先問這次交接能得到甚麼：不同工具、不同分析角度、獨立 review，或使用者明確要轉工作台。沒有具體收益，就不切換。

正常工作留喺起手平台。按 2026-10-01 更新後路線，Claude lead 可按需要交 Astra review／Luna worker；Codex lead 可交 Fable5.1 review／Sonnet5.5 worker。所有跨平台 writer 只做獨立有界線工作、使用隔離 checkout，結果由原主線整合；新版本行為仍按實際測試記錄，不預設三平台接力。

交接最少包含一份可獨立讀懂的 brief、source 版本與實際改動、限定資料範圍、相關 rules／skills 路徑、已跑檢查、待答問題及結果回到誰。改動中的 source 要凍結快照或記錄實際 patch 的指紋，不能只給 HEAD 名稱。涉及交給另一 provider 的客戶資料，授權要涵蓋這次具體交接包；先前測試包的批准不會自動涵蓋新素材。

不建立無限往返 review：先一輪找具體問題；有修正才針對受影響內容再驗。平台報成功、看見角色、config 指定模型，均不代替實際完成這次工作。

歷史研究（2026-09-19，非現行平台指引）：Cursor 官方亦指出派工有啟動／context 成本，而且預設共享 checkout；隔離寫入需要明確安排。這支持選擇性派工，不能從功能存在推定愈多 agent 愈快。[Cursor subagents](https://cursor.com/docs/subagents)

## 4. Kit 是否值得存在：逐項 review

### 三個可行選項

| 方案 | 好處 | 代價 | 判斷 |
|---|---|---|---|
| 日常零 kit，配置資料＋少量有證明價值的維護工具 | 工作直接用原生能力；四平台設定仍可追溯／回復 | 少量維護程式仍要有人負責 | **推薦**，每項工具仍可退役 |
| 完全零自製程式 | 沒有 kit 程式需要維護 | 多平台設定、備份、來源比對全靠當次操作；易有不同版本 | 可以做到；如果維護很少、工具沒有省工，可進一步走這條路 |
| 自製 kit 做中央控制 | 流程可集中表達 | 跟各平台版本、帳戶、權限及調度耦合；再造錯誤來源 | 不推薦，亦不符合已選的原生優先方向 |

以下自製程式均要逐項審視；是否保留，取決於它處理了甚麼原生功能尚未處理的實際問題。改名字本身不會減少維護或改善交付。

### 現有功能裁決（來源與 runtime 已按下列決定更新）

| 現有東西 | 檢查所得 | 建議去留 |
|---|---|---|
| 舊 bundle／promotion／phase router／dispatcher | 日常原生規則已明確不要求它們，v4 入口已退役舊命令 | 保持退役，不再開發；歷史資料只供追溯 |
| 規則、catalog、來源 pin／audit、模板 | 即使不跑任何 Python，原生 agent 仍可讀這些檔案 | 保留資料，不綁 kit 執行器 |
| preview／apply | 已處理多平台原檔備份、drift 與交易式替換；現有測試有覆蓋 | 保留於 source，限設定維護用途；只在真有跨平台設定修改時用 |
| rollback | 現有回復 receipts 與備份需要有能讀它們的工具 | 保留最低限度的回復能力，直到備份保留政策另有決定 |
| doctor／verify-package | 能檢查部署／package 一致，不能證明 agent 有做好工作 | 留作設定改動後的檢查；不放日常開工／交付步驟 |
| catalog 命令 | 可用 MD／資料表直接查，不需要常駐程序 | 直接查 index；catalog CLI 已退役，內部產生 index 的功能保留 |
| init | 寫基本模板，不理解真實 stack／素材／既有文件 | 由原生 agent 依實際項目補資料；init CLI 及其模板複製函式已退役 |
| activate | 有來源、license、hash、禁止名單檢查 | 保留於 source：已有實際 pin／審查／drift 防護價值；只作已審核 repo skill 複製選項，不能當唯一通道 |
| handoff | 目前只填 HEAD 和 git status，仍需人／agent 補真正 diff 與任務內容 | 用短 checkpoint／交接文件；handoff CLI 已退役，文字模板保留 |
| runtime native-helper 副本、kit/workflow.py 相容 shim | 多出程式／設定副本，source 的 reset_plan 會重建它們 | 已封存 81 個受管理 kit／helper 檔案，source 不再生成副本；未知檔保留。已驗回復及重跑不重建 |
| 重新發明跨平台 memory server／scheduler | 未有本次真實工作證明缺口 | 不新增，先用項目檔案及平台原生 task 狀態 |

更新後來源：[維護入口](../workflow.py)、[部署與來源審查](../native/deploy.py)。移除前版本有 exact-byte 備份；實際改動及驗證見 [MAINTENANCE-EVIDENCE.json](MAINTENANCE-EVIDENCE.json)。

不能把整個 ~/.ai-dev-workflow 刪掉當成移除 kit：Claude 現仍 import 其中的 global/AGENTS.md，各平台規則亦指向 CATALOG-INDEX.md。那裏亦有來源 cache、備份、回復 receipts 及 evidence；這些與舊執行器要分開處理。

保留工具的驗收：原生平台工作可以完全不呼叫它；設定變更時它確實減少重複步驟並能安全回復；沒有第二份不同版本的政策；其維護成本值得。未達標的功能繼續退役，不為既有投入保留。

本輪已完成上述來源改動及 runtime 同步。保留有用的設定維護能力，沒有新增中央調度／記憶服務。

## 5. Global、repo、catalog、agents 怎樣配

| 位置 | 放甚麼 | 不需要常駐的情況 |
|---|---|---|
| Global rules | 溝通、合作自主程度、帳戶／模型、資料分享、ownership、如實驗證 | 與某品牌／stack／影片輸出綁定的內容 |
| Global methods | 多類工作反覆有用、觸發清楚的方法 | 大量特殊流程、互斥風格、平台專用工具操作 |
| Repo rules／facts | Stack、驗收、中文／英文、品牌、SEO、素材、內容證據、資料／交易研究方法 | 不把這些客戶事實抄去全局 |
| Repo skills | 這個工作重複用的方法／scripts／references | 單次需求可直接給指示，不必每件事都製成 skill |
| Catalog | 可發現的候選／已審 source，列用途、來源、版本、依賴及驗證狀態 | 未經審核項目不等於已可啟用 |
| 原生工具／plugin | 實際執行能力，如讀文件、瀏覽、圖片、媒體工具 | 不為同一能力再裝多個重複入口 |
| Repo agents | 反覆出現且 context／工具／驗收有獨特要求的職責 | 偶爾的研究／設計任務不必先建常駐 agent |

完整重讀十份方法後，現在只保留 grilling global，其餘九項收回 catalog。121 項分為 1 global、110 按需、6 legacy、4 禁止。原生模型和短 working agreement 繼續負責規劃、debug、測試、review、隔離及派工。

已找到強制批准、frequent commits、刪碼重寫、每次報告重測及隔離失敗改回共享 checkout 等衝突，因此轉 catalog，保留 upstream 和備份。這是來源條款審查，並非所有方法已比較行為。

新增 skill 的路徑：發現需求缺口 → 先比較現有能力 → 審完整 source／references／scripts／license 並 pin → 在實際 repo 小試 → 視效果決定常駐或收回 catalog。候選身份、安裝、原生載入、行為效果分開記。

SkillsLLM／GitHub 用作搜尋與發現，不用熱度替代審查。已查的 last30days、Context Engineering、ML4T、Remotion、UI UX Pro Max、Addy 個別方法保留候選；未遇對應工作不用先裝好整套。

### Skills 選擇與回報：已確認

通知唔等於逐次批准。按現有授權選技能，先講名稱、用途、點解適合；新增技能或改重要方向再交代。交付時分清實際採用、只讀比較、工具／scripts 執行、效果未驗證。主 agent 收集派工者嘅實際使用，而唔假定已交路徑就用咗。

Philip 可指定今次或 repo 嘅優先／排除技能；穩定偏好放現有項目文件。按用途推薦與經過 A/B 證明有益分開；只為少量高價值候選做 matched fresh-session 比較。全庫可發現，唔代表全庫常駐或已有品質排名。

操作示例同證據界線見 [日常使用指引：Skills 點揀](WORKFLOW-GUIDE.md#skills-點揀你點知道有冇用)。共用約定屬 agent 行為要求，唔係能攔截所有平台內部載入嘅監控器。六次 fresh Codex CLI 小型比較已見通知／實際使用回報；方法係指定，未驗自動挑選質素或其他平台新 session。文件同步本身仍唔算全部原生行為驗收。

## 6. 按你的工作類型，實際怎樣交付

| 工作 | 起步與製作 | Repo 放甚麼 | 完成要見到甚麼 |
|---|---|---|---|
| Development／工具網站 | 讀 code／需求 → 選方案 → 完成可用流程 → 必要測試與操作 | Stack、指令、資料模型、API、測試、權限、部署限制 | 可運行結果、實際使用路徑、檢查與已知限制 |
| 網站／雙語設計 | 真實內容與素材 → 一個視覺方向 → 中英代表頁 → 擴展版面 | 品牌／claims、字體、語言、responsive、a11y、SEO | 真正 render 的桌面／手機／中英文畫面及互動 |
| 剪片 | 讀素材／逐字稿 → 主題與節奏 → 代表片段 → 完整輸出 | 原片、素材權利、字幕語言、聲畫、輸出比例／規格 | 能觀看及聆聽的成片；必要時附可編輯工程／剪輯清單 |
| 做圖／social visuals | 用途與尺寸 → 真實文案／品牌 → 視覺稿 → 渠道變體 | 品牌資產、香港用語、字體、圖片來源、版本 | 目標尺寸的實際檔案，中文字形／可讀性／裁切已看過 |
| Social media／內容 | 受眾及目的 → 來源研究 → 題材／文案 → 素材配合 → 可發布稿 | 聲線、事實證據、渠道、campaign、素材及發布界線 | 文字與素材對得上，主張有依據，發布另按授權 |
| SEO | 確認網站／資料 → 找具體問題 → 改內容或技術 → 檢查 | 查詢意圖、URL／內容策略、分析來源及日期、schema／indexing 要求 | 做了哪些改動、有何直接證據；排名效果另按時間觀察 |
| 品牌廣告／熱門討論研究 | 定義品牌／市場／日期／來源 → 收集去重 → 抽樣核實 → 分類與洞察 | 來源與時間、平台覆蓋、可用指標、資料及輸出欄位 | 每個結論可追來源，缺哪些平台講清楚，可用來選題 |
| Algo trading 研究 | 研究問題 → 資料與時間切分 → baseline → 成本／洩漏／樣本外檢查 | 資料版本、假設、成本、探索次數、可重現流程 | 可重現研究報告及限制；paper／live 另有驗收和授權 |

### 影片：AI 負責製作，Philip 一齊定剪法

已確認的期待：AI 先看素材與要求，建議敘事、片長、節奏、字幕、畫面風格；Philip 一齊傾好方向後，由 AI 實際完成剪輯／render。工具選擇跟隨影片需要。

1. 先整理素材及來源，說明哪些已看／聽、哪些尚未處理。
2. 給少量具體剪法和一個推薦，例如開場內容、片段先後、保留說話、音樂與字幕策略。
3. 用代表片段出可播放試片，一齊修正方向。
4. AI 完成全片、字幕、聲畫處理及目標比例輸出；保留可重做／修改的 source。
5. 看及聽成片，核字幕、名字、節奏、音量、缺幀與裁切。工具無法處理的部分要及早講清楚，不把文字方案當成已剪好影片。

| 路線 | 計劃中的角色 | 本次證據與限制 |
|---|---|---|
| HyperFrames | HTML／時間軸製作、字幕與動態版面、素材組合 | 有既有 skill 入口；官方提供 preview／本機 render 路線。實際媒體依賴與版本在影片 repo 驗 [官方 quickstart](https://hyperframes.heygen.com/quickstart) |
| Remotion | React／程式化時間軸，適合可重用及批次變體 | 官方有影片元件及 render；尚未本機採用，先核對授權與依賴，再選一個引擎 [Video](https://www.remotion.dev/docs/media/video)、[Render](https://www.remotion.dev/docs/render)、[License](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md) |
| CapCut × Codex | 實拍素材整理、裁切／排序及可編輯初剪稿候選 | 找到官方接駁介紹；本機未安裝／授權／測試，部分進階功能列為後續階段 [官方介紹](https://www.capcut.com/tools/capcut-x-codex) |

CapCut 值得正式評估，不能由官網推定這台機器已接通。官方安裝 skill 的 CDN 連結本次 web 工具未能讀取，完整 source／權限／資料傳送審查尚未完成。下一步可先做不含客戶素材的接駁測試規劃，無需現在安裝或登入。

另外，CapCut 官方指出第三方工程直接匯入有限制，提供先輸出普通影片再匯入的做法；因此不承諾 Remotion／HyperFrames 工程可無損轉成 CapCut timeline。[工程互通說明](https://www.capcut.com/help/how-to-export-pro-project)

現有 HyperFrames skill 對 multi-scene composition 有強制轉場／入場動畫條款。這是其來源的製作取向，未必適合每種剪輯節奏；使用時先在 repo 定清敘事與視覺方向，按已同意範圍選適用方法。不要因裝了某個 skill 就把所有片剪成同一風格。

中文驗收分四種：網站看字體與換行、圖像看字形與小尺寸閱讀、影片看字幕語意與同步、social 看香港語感及事實。先用真實繁中內容做稿；英文設計通過不代表中文版通過。

## 7. vibe-coding-cn、TypeSafe 及趨勢研究怎樣融入

vibe-coding-cn 最有用的借鏡是先找成熟能力，再寫必要整合，及把目標／修改／驗收記錄清楚。這次 kit review 就應按此檢查自製層有沒有必要。auto-skill 與現有 skill-creator 重疊；auto-tmux 的 Windows、權限及四平台控制未驗，不納入基礎流程。[既有上游研究](ai/reset-vnext/VIBE-CODING-TAKEAWAYS.md)

TypeSafe 官方提供 Choice／Score／Noul 這類結構化判斷。把它用於品牌／題材／hook 分類，是對官方能力的應用推論；它不會自行提供全部社交及廣告資料。[TypeSafe introduction](https://docs.typesafe.ai/introduction)

建議第一個趨勢小試：選定一個市場和時間窗，用現有可用來源收集一小批有連結、日期、品牌、題材及可觀察指標的公開項目；先由現有模型加人工抽樣建立分類基準。只有大量重複分類成為實際負擔，才核對 TypeSafe 帳戶功能、資料傳送與成本，決定是否比較。

不把「流量密碼」當保證；報告應給可測試的題材／hook 假設，之後用實際內容表現檢驗。沒有要求現在安裝 TypeSafe／爬蟲、加入 key 或啟用付費 API。

## 8. 從現況走到這套流程

第 1／2 步及第 3 步的規則同步已落地；下表保留完整驗收順序。GED 專案開發尚未開始。

| 次序 | 交付 | 驗收 |
|---|---|---|
| 1. 定清工作方式 | 派工自主程度與 AI 實際剪片已確認；kit 去留及整體流程已定稿 | 能用幾句話說明日常怎開始、何時派工、誰整合、甚麼算交付 |
| 2. 精簡設定維護 | 按第 4 節決定 helper 功能去留，先審引用再改 source；有原檔備份及可回復方式 | 規則／catalog 可直接讀，日常不需 kit 命令；移除程式不破壞 imports 或備份 |
| 3. 校準 globals／agents／memory | 依最終自主程度更新 Codex／Claude 及按需 Google 規則；驗觸發衝突。Cursor memory 查證路線已關閉，毋須再做 setup | 普通小工作不多問批准、不自動 commit、不誤用舊 kit |
| 4. GED 一條真實工作線 | 在 GED 的實際資料上完成一個事先界定的網站成果 | 主平台交到可檢視成果，中英文真實畫面及互動驗過；過程不需 kit |
| 5. 同平台 dispatch | 有適當獨立工作才加一個幫手，主 agent 自己整合 | 沒有重疊寫入，修改合得返，總耗時／返工有合理收益 |
| 6. 跨平台一輪只讀 review | 用固定版本及有範圍的資料做第二意見 | 接收者不需重問已知背景，指出有根據的問題，主平台完成整合 |
| 7. 第二類工作驗證 | 選 Philip 真正要做的剪片／圖像／social 工作 | 成功標準看成品，暴露僅在 coding 測不到的技能及工具缺口 |

第 5／6 步是驗協作是否有幫助，不是 GED 每項功能的新強制關卡。若沒有適合分工的工作，不為測 dispatch 製造假任務；可以在下一個真實獨立任務驗。

每次試點只記少量有用數字：總耗時、Philip 需要介入／重講幾次、具體漏項及返工、最終驗收、額外平台／模型運算。先有單平台基準，再談多 agent 改善；不以檔案數、角色數或 prompt 長度當成績。

## 9. 下次模型大更新

不用自動刪掉所有記憶。保留已核實事實、來源及項目進度；review 舊模型 workaround、重複規則與不再有用的程式。

1. 查與實際使用方式相關的最新官方 model／prompting／skills／agents 變動；記日期與本機版本。
2. 用少量代表工作測：小改動、重要功能／debug、中英文畫面或媒體、來源研究、接續舊工作、必要時派工。
3. 對有疑問的方法比較原生做法與加 skill 的結果，核實是否改善成果或減少返工。
4. 只更新被證據支持的指示／能力，備份、同步，再驗新 session 載入與行為。
5. 有具體反覆痛點且原生工具不足，才提出新工具；不預設要建新 kit。

Astra 官方指出過多或相互矛盾的 skill 描述會增加 context 負擔，且應清楚標示 user 指示與 skill 的優先次序；這支持本計劃逐項檢查，而非純粹改名字。[Astra skills／prompts](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)、[Astra instruction following](https://developers.openai.com/api/docs/guides/latest-model#gpt-6-astra-instruction-following)

Fable 5.1 官方建議清楚界定交付、保留 compaction 後的決定與未完成工作，以及讓主 agent 在子任務運行時繼續有用工作。此處採用適合互動協作的部分；不把 API 專用參數或「用戶不在場」的範例整段照搬。[Fable 5.1 prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1)

## 10. 本次落地與剩餘驗收

已決定：ai-setup2 唯一來源、原生平台優先、單平台是日常主線、重要工作使用既定高階模型、現有訂閱、新 Codex 派工只用 GPT-6（包括 Sol）、不用 Mythos、repo 不只放 style、GED 為第一個真實網站試點。

已落地：日常零 kit；source 保留 preview／apply／rollback／doctor／verify-package／activate；catalog／init／handoff CLI 退役；81 個 runtime 程式／資料副本可回復封存；四平台規則同步自主派工及實際交付原則。跨平台仍先採有範圍的只讀 review。

已補充確認：主 agent 按需要同平台派工、負責重要方向；AI 實際剪片，剪法先建議再一齊傾。CapCut 是已查到官方路線的候選，未在本機驗證。Cursor 歷史 Memories 是否存在仍未驗證，不由 User Rules 空白推定已清理。2026-09-19 重查舊官方 Memories URL 已轉到 Rules 頁，不能要求使用者一定找到舊版 UI，也沒有直接改內部 DB。[現行官方頁](https://cursor.com/docs/rules)

本次新增驗到：18 項維護測試中 17 pass、1 個 symlink skip；89 份原檔備份核對；99 個原生受管理檔案一致；重跑 0 變更。Codex Astra/high 新 session 實際只改假 JSON 的指定標題、保留其他值、無額外文件，並確認自主派工規則。Claude Fable 5.1/high 新 session 只讀確認相同規則與重要決策歸主 agent。一次實際同平台只讀調查及固定內容覆核已完成；Cursor／Antigravity 今次為檔案同步，沿用前一輪原生載入觀察，未冒充新條文 UI 驗收。

尚未驗到：完整真實項目效果、並行 writer 分工／整合、各類中文成品、TypeSafe 效益。GED 仍是下一個真實網站試點。詳細證據見 [MAINTENANCE-EVIDENCE.json](MAINTENANCE-EVIDENCE.json)。

## 2026-09-20 跟進

Philip 已批准按任務分級 effort：普通 worker medium 經兩平台小試通過，lead／重要 review high，複雜工作按需要提高；保留個人 Astra max。Catalog 新增 14 個 dormant records 至 121，global 仍 10；來源完整審核／安裝另驗。TypeSafe 只讀認證 HTTP 200，key 未持久保存，未跑 inference。

[官方對齊與仍有張力的 skills](ALIGNMENT-AUDIT-2026-09-20.md)、[多 writer／跨平台驗收計劃](WORKFLOW-ACCEPTANCE-PLAN.md)、[平台原生歷史紀錄](PLATFORM-NATIVE-CHECKS.md)、[TypeSafe](TYPESAFE-CONNECTION.md)。新 plan 不等於真實項目已驗收。

最新驗收：[WORKFLOW-COLLAB-ACCEPTANCE.md](WORKFLOW-COLLAB-ACCEPTANCE.md)。兩個 writer 整合、12 功能測試、43 瀏覽器檢查及 Claude Opus 原生子 reviewer 已完成；GED 真實項目及比較效率尚未驗收。
