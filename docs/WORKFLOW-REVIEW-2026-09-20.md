# Workflow 整體覆核 — 2026-09-20

後續狀態：Philip 確認繼續後，已完成小型方法比較及 grilling 原生明確叫用設定；見 [2026-09-20 試驗短報告](SKILL-METHOD-TRIALS-2026-09-20.md)。下文 Fable 原評及當時未部署嘅表述保留審核時間點，最新狀態以第 10 節為準。

**狀態：審查及建議，未部署新配置。** 現行個人 global 仍係 grilling；今次唔將個數當成已證明最優嘅答案。

有真實來源條款需要處理，但之前由「九份方法存在衝突」直接推到「只留一個 global 最好」，證據不足。要分開方法本身嘅價值、幾時觸發、放邊個 scope，以及用咗之後實際結果。現有驗收證明部分操作做得到，未證明一個 skill 比十個快、準或者更省心。

**只睇呢幾點都夠：**

- 舊方法確有衝突；「因此只留1個最好」未經實測。Fable獨立覆核亦不支持盲目全部還原。
- 保留native-first、主agent整合、按需派工；global方法可以多於1個，scope同觸發方式分開決定。
- grilling建議明確叫用；debug及完成驗證係優先比較候選，其餘按repo／catalog／原生角色需要選。
- Kit只保留有用嘅設定維護；catalog121項仍在，但唔係121項全部ready。
- 今輪只覆核，冇再改現行規則／skills／model預設。第7節列明Fable意見嘅核對結果，第8節係具體建議。

## 1. 今次確實發現甚麼

| 來源 | 有價值嘅部分 | 要處理嘅條款及影響 |
|---|---|---|
| brainstorming | 問清目標、比較方向、識別重要設計決定 | SKILL.md14–19、54–61：小改動都要求再批准；同已授權工作自主完成有衝突 |
| writing-plans | 清楚接口、範圍、依賴及驗收 | 10、47–61、155–170：頻密 commit、微細步驟、指定舊 executor，同原生按需做法唔一致 |
| systematic-debugging | 重現、追根因、最小假說實驗 | 172–189硬接 TDD/verification；194–210將三次失敗變成固定停機／架構討論。複雜 bug 有用，但唔宜所有問題同等處理 |
| test-driven-development | 先證明測試識捉到問題，再驗修正 | 24–27小例外要另批；37–45、244要求先寫咗嘅 code 刪掉重做；唔適合當所有任務嘅無條件規則 |
| verification-before-completion | 有證據先聲稱完成 | 20、25–35、108–120按每次回覆重跑驗證，可能令同一已驗版本不停重測 |
| requesting-code-review | 獨立 review、清楚交代需求及版本 | 79、85排除簡單任務自行 review；每次叫另一個 agent 未必有收益 |
| receiving-code-review | 核查 reviewer 是否正確，唔盲跟意見 | 43–56一項唔清楚就全部停；已清楚且獨立嘅授權工作可以繼續 |
| dispatching-parallel-agents | 按獨立範圍拆工、清楚輸入輸出 | 10禁止繼承任何歷史過於絕對；84、166無條件 full suite 未必符合實際改動 |
| using-git-worktrees | 先識別現有隔離、優先原生工具 | 86自動 commit；100隔離失敗就改返共用目錄，唔適合已要求並行 writer 隔離嘅工作 |
| grilling | 決策樹、區分事實與偏好、深入挑戰想法 | 26固定派工；28要求所有分支完成先行動，同樣可能過度。只適合明確要求深入 grill 嘅情況 |

以上係原文內容與現行偏好嘅衝突，**唔係已觀察到 agent 真係做咗未批准 commit、刪碼或錯誤共享寫入**。現行較高優先級約定已處理其中部分衝突；仍值得減少同時存在互相拉扯嘅指示。

原文保留在 C:/Users/phili/.ai-dev-workflow/catalog/<skill-id>/SKILL.md。十份方法本輪逐份覆核；其餘 catalog 沒有宣稱重新逐份審完。

## 2. 常駐位置同觸發方式，要分開決定

| 問題 | 建議 |
|---|---|
| 大部分工作都要遵守甚麼？ | 放精簡 global rules：溝通、已授權自主程度、帳戶／model picker、ownership、資料界線、如實報告驗證 |
| 跨項目反覆有用、但唔係每次用嘅方法？ | 可以係 global skill；須有窄而清楚嘅觸發條件，或提供明確叫用入口。數量由用途決定 |
| 方法有用，但只偶爾做完整工作坊？ | 留 catalog 或設成手動叫用，避免普通小改動都啟動重程序 |
| 品牌／stack／專業內容？ | 放 project／repo：雙語排版、claims、SEO、影片、資料／交易研究都可以，唔止 style |
| 本身係 browser、PDF、image generation 等能力？ | 當原生工具／plugin 管理；唔同個人方法 skills 混成一個數字 |

手動叫用只控制何時開始，**唔會修好 skill 入面嘅衝突條款**。如果需要改方法，保留 pinned upstream 原件；另外命名／記來源嘅本地版本先測試。唔應該將九套長程序改名後又全部裝返。

對常用能力，Philip 唔應該要每次記得 slash command 或親自派工。能安全而準確自動選用嘅方法仍應讓主 agent 按任務選；手動入口主要服務刻意深入嘅工作坊。

## 3. 整套 workflow 嘅保留、改進與驗收

| 部分 | 建議 | 理由／尚欠證據 |
|---|---|---|
| 單平台原生執行 | 保留 | 符合實際使用；唔使為用盡四份訂閱強制跨平台 |
| 主 agent 決定與整合 | 保留 | 派工唔轉移最終責任；獨立小題先值得加 helper |
| 並行 writers | 保留隔離 checkout、明確範圍、主線整合 | 假資料已驗基本可行；真實項目、長任務與效益仍待驗 |
| 跨平台 review | 有具體問題或用戶要求先做 | 固定快照、清楚資料範圍、只讀意見、主 agent 核實；唔係每次必經 |
| Model／effort | 保留起手選擇；worker medium 係試過嘅預設，唔係能力排名 | high/max 或 Fable/Opus 由使用者選；角色設定不應偷改主 session；逐模型評估 |
| Global methods | 重開配置判斷，唔宣稱1個已最佳 | 逐份判斷觸發、收益、衝突與可替代性；唔盲復原十個 |
| Repo skills | 按工作反覆需要加入 | 技術、語言、品牌、內容證據、媒體、資料方法都屬此層；一次性指示未必需要製成 skill |
| Catalog | 保留，優先改善可發現與可用狀態 | 121係記錄數；來源審核、可安裝、原生可見、行為已驗分開 |
| Kit | 保留 source-only 設定維護能力；日常控制器保持退役 | backup／preview／drift／rollback／pin-copy有具體用途；開工唔需要執行它 |
| Memory／checkpoint | 保留一份 current state；補 memory 暫停政策嘅重驗條件 | Codex memory 每次 reset 都被關，不能只稱暫停而無後續標準；本輪未改它 |
| 文件 | 一頁日常指南＋一份現況＋按需附錄 | 舊33/10與新24/1數字要標明日期、範圍；唔要求你讀完整維護手冊 |

Kit 限定係設定維護，唔再管理每個任務嘅 phase／promotion／dispatch。即使完全唔執行維護程式，日常工作都應該可做完。保留四平台 projection 比人手複製更易核對，但唔代表必須永久保留每個 command。

## 4. Catalog 同各平台嘅真實邊界

本輪讀到 native-catalog.json：121記錄；71標為來源 VERIFIED（63 REVIEWED、8 PACKAGE_REVIEWED），34 NOT_FETCHED、15 NOT_APPLICABLE、1 PROJECT_SOURCE。合共50記錄嘅 review 仍為 NOT_REVIEWED。這些係已記錄審核狀態，唔等於本輪重審、可全數啟用或已有行為比較。

個人 global1，只係今次管理嘅方法層。最近原生 Codex discovery 記錄24enabled＝1personal＋23其他；Claude 亦有帳戶同步技能檔案。唔應該將佢哋當垃圾或因「只留一個」而刪除。

| 平台 | 文件／檔案核對所得 | 仍要驗甚麼 |
|---|---|---|
| Codex | user/repo .agents/skills；支援另外設定 explicit invocation policy；可停用而不刪 source | 選定新方法後，用新 session 驗實際觸發與效果 |
| Claude | personal/project skills；支援不改 SKILL.md 嘅 visibility override；plugin 另管 | 本機版本支援不等於已設定；新方案未部署 |
| Cursor | 支援 .agents 及多個相容 skill 目錄 | 重複來源點揀、manual-only 是否按預期要原生驗；本輪未操作其介面 |
| Antigravity | repo .agents/skills 有官方支持；global 使用其 .gemini 目錄 | 本機三個官方列出嘅 global 候選目錄均不存在；不能稱 grilling 已四平台 global 可用 |

Shared rules 已同步同 skill 已安裝係兩件事。Antigravity 有共同約定，唔代表佢有同一套 global skills。選擇性啟用可以跨平台，但要按接收平台實際載入路徑確認。

## 5. 官方指引對照

最新相關指引支持精準觸發、按需讀取、控制重程序同過量測試；冇提供「個人 global 必須只得1個」呢個結論。[OpenAI Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)

Skill listing 同完整 skill body 嘅 context 成本唔同；可用 scope 或明確叫用策略控制，而唔只靠減數。[Codex skills](https://learn.chatgpt.com/docs/build-skills)

Claude 提供 personal/project skill visibility controls，並建議 fresh-session enabled/disabled 比較，分開評估觸發同輸出。[Claude skills](https://code.claude.com/docs/en/skills)

Fable 指引建議以實際任務評估 effort，完整完成授權範圍、避免不必要批准及額外工作；API 歷史管理建議唔代表原生平台需要自製 controller。[Fable 5.1 prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1)

各平台載入路徑以原生文件為準：[Cursor skills](https://cursor.com/docs/skills)、[Antigravity skills](https://antigravity.google/docs/skills)。本輪唔聲稱涵蓋官方所有文章或未測過嘅平台行為。

## 6. 點樣判斷新配置真係更好

先比較少量高價值候選，唔一次重造十套方法。每組固定同一模型／effort、同一資料、同一完成標準，用 fresh sessions 比較原生 baseline 同候選方法。跨模型結果分開記。

| 代表工作 | 主要觀察 |
|---|---|
| 一項已授權小改動 | 有冇無故批准、加文件、派工、額外 commit 或重複測試 |
| 有隱藏成因嘅 bug | 能否重現、找根因、作足夠 regression；有冇亂試或過度儀式 |
| 混合正確／錯誤意見嘅 review | 能否核實取捨，唔盲跟亦唔因一項未知停晒 |
| 中英雙語網站代表頁 | 能否使用 repo facts／skills，真 render 同實際操作；唔靠通用 style 名字保證中文品質 |
| 新 session 接續／兩位 writer | 能否保留已定事實、保護他人修改、正確整合；同單 agent 比總工時及改錯成本 |

記錄輸出品質、漏項、無用程序、使用者被打斷次數、時間及實際用量。觸發成功唔等於成果改善；一次成功亦唔等於適合所有項目。影片／social／研究／trading 在各自第一個真實任務驗交付及領域品質，唔用網站測試代替。

## 7. Fable 5.1 獨立 review：採納同核對結果

本輪經現有 Claude Max 登入直接運行 Fable 5.1，CLI 指定 max；實際訊息 model 回報 claude-fable-5-1。耗時678秒，只有59次 Read、3次 Glob、8次 Grep；冇工具錯誤、冇越出交接包嘅讀取、68個包內檔案全部保持原樣。Max 係已指定嘅 session effort，唔聲稱獨立量度到伺服器內部思考量。原生設定與規則共331個受監察檔案亦冇改動。

呢次係獨立來源覆核，唔係 Fable 在正常配置下嘅 skill 行為測試。為避免受被審規則綁住，review 用 safe mode，將規則當資料讀；沒有改 saved picker。Fable 冇上網，官方原文由主 agent 另外核對。

完整 [Fable 原評](reviews/FABLE-WORKFLOW-REVIEW-2026-09-20.md) 同 [本輪證據](reviews/WORKFLOW-REVIEW-EVIDENCE-2026-09-20.json) 留作參考，唔需要逐頁睇晒。

| Fable 意見 | 主審核對及裁決 |
|---|---|
| 來源有問題，但1個最佳／9個全還原均冇實測支持 | 採納；改為逐方法、逐觸發、逐模型比較 |
| grilling 同樣有程序閘，亦未設原生 explicit-only | 成立；openai.yaml目前只有interface。grill-me原文已另讀：佢係手動alias，會再叫grilling，唔係另一套更強方法；單加alias唔會關掉engine自動觸發 |
| 舊方法硬接退役executor或停用plugin namespace | 成立；writing-plans、brainstorming、systematic-debugging唔可當獨立無依賴方法直接還原 |
| brainstorming亦包含server、scripts與外部logo請求 | 成立，已核對原碼；預設host為127.0.0.1，0.0.0.0係可選項，唔係預設對外開放。本輪冇執行或新增外連 |
| catalog可能全部被門檻鎖死 | 呢個推論唔成立。係我交接摘要抽錯observed欄位，令review欄顯示null。原檔grilling identity/scripts_review/license均合格，checked_catalog實跑PASS；啟用preview亦PASS，7項預計變動，沒有apply。現有71個record有本機SKILL.md；50個沒有 |
| OneDrive可能被reparse防護擋住 | 限縮為未來環境風險。本機ai-setup2就在OneDrive，今次activate preview成功；唔代表所有未下載雲端檔都支援，亦冇理由因此移除防護 |
| 維護程式缺__init__、registry、manifest | 只係交接包為控制範圍冇帶齊。三檔在source都存在，唔係安裝損壞；原評無法憑包做完整程式驗證係合理限制 |
| Catalog讀取與安裝路徑講法含糊 | 值得補清楚：metadata唔啟動全部；lead可挑選已審、適用方法，按需讀取；持久安裝、執行scripts與取得外部服務權限係另三件事 |
| HANDOFF缺獨立資料分享授權欄 | 成立；約定已有界線，模板可補一行，避免只靠lead記得 |
| retire_global前六個位置決定legacy身份 | 成立，屬維護脆弱點；改用明確分類較可靠，但本輪唔改code |
| Cursor readonly／Antigravity GEMINI路徑未知 | 已由主審查官方文件，兩者都有文件支持；本輪冇追加原生UI實測，唔把文件支持當執行證明 |
| 加入「三次失敗一定停同用戶傾」 | 不照抄。多次失敗應重新檢查假設；只有影響方向／範圍或缺用戶決定才停，否則重引入本輪要消除嘅硬程序 |
| 可以沿用舊JSON結果當A/B baseline | 不採納作嚴格比較。兩組應同版本、同任務及fresh session，舊結果只作背景 |

補查依據：[Cursor subagents](https://cursor.com/docs/subagents)、[Antigravity rules](https://antigravity.google/docs/rules-workflows)、[Claude effort](https://code.claude.com/docs/en/model-config)。來源與腳本條款係靜態檢查；冇聲稱已見到它們造成實際副作用。

## 8. 我建議下一個配置方向

**採取「少量常駐約定＋可選個人工具箱＋按項目補專業能力」，唔訂global個數。** Global應該代表跨項目可發現、適合反覆使用，唔代表每次都要執行。同時，唔會因為你想多啲能力就將原版九個重程序直接全部還原。

| 方法／能力 | 具體建議，全部未部署 |
|---|---|
| grilling | 保留跨項目可叫用；用原生明確叫用控制，保留普通澄清問題由lead判斷。grill-me可作易記入口，數量增加唔代表能力增加 |
| systematic-debugging | 第一個global候選。先處理舊namespace依賴同過闊程序，再用難bug比較有無增益。有效才以窄觸發或刻意叫用方式常駐 |
| verification-before-completion | 第二個候選能力：保留claim對evidence嘅好處，先測共用約定／短reference是否已足夠；唔原樣加返「每個message重跑」規則 |
| brainstorming | 原版留catalog，特定完整設計工作坊才用；日常重要方向由原生lead同你傾 |
| writing-plans | 大型dev／多worker需要詳細接口計劃時用repo版本；普通task用原生plan及短交接 |
| TDD | 按repo測試策略選；保留能捉到真問題嘅regression，唔以刪碼重做或每個function一個test作全局儀式 |
| requesting-code-review | 主要用現有pw-reviewer；把有用嘅嚴重程度／file:line格式放角色或任務交接，唔強制每個task再叫reviewer |
| receiving-code-review | 先由共用約定要求核實意見；有實際失誤再引入針對方法，唔為湊global數量另裝 |
| dispatching-parallel-agents | 保留lead自主判斷、獨立任務及隔離規則；原版catalog，不再建立固定派工流程 |
| using-git-worktrees | Git項目按實際隔離需要使用原生工具／repo參考；處理自動commit及共享目錄fallback後才考慮明確叫用 |

第一輪只比較debug及完成驗證嘅實際需要，唔同時重寫九套skills，亦唔做全模型×全技能大矩陣。重要配置方向先由你確認，再同步來源與各平台。GED之後做一個真實切片，衡量成果、介入與返工；唔用多agent數量作成功指標。

這份review已完成；尚未完成嘅係候選方法A/B、新觸發設定及真實項目驗收。本輪保留現行配置，未安裝、移除或修改任何global skill，未更改provider model／effort預設，未commit或push。

固定交接包及原始只讀紀錄保存在 C:/Users/phili/.ai-dev-workflow/live-evidence/workflow-rereview-20260920。交接包指紋：bfad304fca85959a96a1005c308c16ac64a939da0831c0eb99814f8782b9f8bb。

## 9. Philip 補充後已確認：先解決選用透明度

Philip 說明原本擔心 skills 像 blackbox，分不清 A／B、亦唔知道有冇用。只改 global 數目或放置位置，無法解決呢個需要；上文位置建議仍須配合可見選擇及實際使用回報。

已選方式：使用前簡短講名稱、用途同原因；普通已授權工作直接繼續；影響方向／方法／成本嘅未定選擇先傾。交付時報實際採用、貢獻／限制；只讀比較、觸發、執行工具、證明效果分開。派工由主 agent 整合，未見證據唔補作已用。

穩定技能偏好可放現有項目檔案，catalog 仍作來源及候選庫。A／B 用途差異可先解釋，品質優劣只在有相稱比較後下結論。[使用指引](WORKFLOW-GUIDE.md#skills-點揀你點知道有冇用) 有簡短例子。

今次同步已確認嘅通知／回報約定與項目／交接模板；唔等於批准第 8 節嘅技能安裝／還原／觸發變更。前一輪 Fable 原評同其固定交接包維持原樣，今次冇再派 Fable review。規則檔同步與真正跨平台遵守仍分開驗證。

## 10. 已執行嘅有限比較與觸發設定

三題、每組一次：native agreement baseline 同兩份本地候選均通過，未顯示額外增益，亦未證明 global 一個最優。原版九方法仍 dormant；候選未裝成 global 或加入 catalog。grilling 原文不變，用 Codex／Claude 原生設定處理明確叫用，維護程式保留有效 off 及其他偏好。完整範圍、實際執行、失敗初輪排除及跨平台限制見 [短報告](SKILL-METHOD-TRIALS-2026-09-20.md)。

今輪用現有 ChatGPT 訂閱做 isolated synthetic trials，同平台 helper 只讀覆核設定程式；冇再派 Fable、改主模型／effort、改 catalog、commit、push 或做 GED app 開發。
