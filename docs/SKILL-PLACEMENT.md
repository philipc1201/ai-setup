# Skills 放邊度

| 位置 | 適合放甚麼 | 例子 |
|---|---|---|
| Global methods | 大部分項目都適用、冇特定品牌／stack | grilling：明確要求 grill／stress-test 時使用；其他通用原則留 global rules |
| Repo 常駐 | 項目反覆需要、可明確按檔案／工作觸發 | React／Next規範、測試、部署限制、API contract、資料來源 |
| Repo 專業 | 同目標、品牌或內容強相關 | design lead、繁中／英文排版、品牌文案、SEO／GEO、a11y、活動案例證據、影片節奏、trading 回測 |
| Catalog 按需 | 偶爾使用或多個互斥選擇 | 其他設計風格、CRO、ads、競品研究、特定媒體工具、特殊安全審計 |
| 原生工具／plugin | 真正提供執行能力，不只是長提示 | browser、PDF、Adobe、image generation、spreadsheets；是否有費用另行確認 |
| Legacy／禁止 | 舊中央控制器，或 DO-NOT-INSTALL 項目 | 舊六個控制 skills 須先改寫；禁止名單不能因 trending 而復活 |

完整檢视十份方法後，只保留 grilling global；九份長程序方法移去 catalog，避免強制批准、commit、刪碼重寫及重測。計劃、測試、review、隔離及派工仍保留在原生工作約定。Global 數量不是配額。使用量證明某個 repo 能力跨多個項目都常用，先考慮升 global；反之減少。
保留 upstream 原文，已授權範圍優先於「重複批准、每次 commit、永遠啟動全部方法」等程序要求。一次小型 JSON 原生修改已直接完成、冇額外文件；這只驗該場景。若其他實際工作仍被某方法干擾，將該方法移到 catalog 按需用，不繼續疊加相反規則。

## 研究所得，而非盲裝排行榜
完整候選比較留喺 docs/ai/SKILLS-DISCOVERY-2026-09-19.md。新候選仍然係 dormant／待審核，冇聲稱已安裝。

- vibe-coding-cn：可用嘅係先找成熟組件、清楚 task notes、按目標驗收。自動裝 skills／tmux 調度唔作全局骨架；唔整套搬入。
- Context Engineering：優先吸收精簡上下文、檔案交接、合理拆任務；唔再新增控制塔。
- last30days：可作近期討論研究候選；先分清資料來源、登入、付費 API，同可重現程度。
- HyperFrames／Remotion／CapCut：工具按當次素材、輸出、修改同批量需要選；常用工程方法才留影片 repo；中文字體、字幕安全區、實際 rendered video 另驗收。
- ML4T 類方法：放 algo trading repo；時間切分、資料洩漏、交易成本、out-of-sample、paper/live 分開記錄。
- 中文設計：先有真實中英文內容、字體及行長要求，再選 design skill；中文唔係英文版做完再塞字。文字保護檢查不能代替語義同視覺覆核。
- SEO／social／ads：內容證據、受眾與平台限制放 repo；熱門題材係需更新嘅研究資料，唔寫成永久 memory。

## TypeSafe
先將它定位為「收集後嘅分類、抽取或評分」候選。它本身不等於跨平台廣告爬蟲。
大量品牌廣告／熱門討論要先有合法可用嘅來源、時間範圍、去重、來源連結、指標與人工抽樣。之後先評估 TypeSafe 是否比現有模型／規則更省力。
未安裝 TypeSafe skill、未加 API key、未新增付費服務。下一個小試驗應比較少量公開資料嘅分類結果同成本，不承諾找出「流量密碼」。

## 來源與治理
Catalog metadata 只允許推薦；安裝前仍查完整 source／references／scripts／license，pin SHA。
禁止項目：hk-tw-marketing、humanizer-zh、redesign-existing-projects、gpt-taste、image-to-code、full-output-enforcement、claude-handoff。

## 2026-09-20 狀態更新

Catalog 已增至 121 條記錄，新增 14 個候選見 [清單](ai/CATALOG-EXPANSION-2026-09-20.md)，冇新增 global 或安裝第三方 package。TypeSafe 已获今次使用 key 授權並驗到只讀認證；未保存 key、未跑分類，詳見 [connection status](TYPESAFE-CONNECTION.md)。前文未加 key 的描述係初次 reset 狀態。


## 剪片來源補充 — 2026-09-20

四個指定來源已入 video-production catalog，現有 164 條保留，總數 168；personal global 仍只有 grilling。Seedance 純文字方法可按需引用；video-use 要適配，成峰／MuAPI 保留待審候選。見 [剪片 catalog 選用指南](VIDEO-SKILL-CATALOG.md)。來源收錄唔代表 plugin／runtime 安裝或成片效果驗收。


## 下載庫／網站來源擴充 — 2026-09-20

Catalog 由 168 增至 356：新增 170 個本地 skill 候選、16 個網站 repo 參考、1 個 Lottie project＋skill 來源、1 個不完整 Autoresearch plugin 參考。Global 仍只有 grilling；沒有新增 repo activation。來源卡與原文分開，保留已審同名來源，不混淆用途理解、安裝審查與成品驗收。

入口：[本地 170 項選用指南](LOCAL-SKILL-CATALOG.md)、[網站工程／模板指南](WEBSITE-REPO-CATALOG.md)、[剪片與 Higgsfield 選型](VIDEO-SKILL-CATALOG.md)。


## 選用整理與Higgsfield實測

Catalog現有357條來源記錄：新增可按需用的generative-media-higgsfield改寫版，global仍只grilling。22個本地來源（含不完整plugin）封存／退出正常推薦；67個typeui包改為65個風格參考＋2個待修正。這是推薦收窄，不是刪除原檔。16個Git保留工程／模板分類；各項用途、選用狀態與限制見本地及網站指南。


## Emil／視覺素材補充 — 2026-09-22

總數364。Emil13項已齊備：原有9個保留已審版本，補入mobile-native、ask-sonner、animate-expo、write-swift。mono-color、muji-style-skill、saas-illustration作指定風格來源卡；mono-color程式另列待修。全部按需，global仍只有grilling，沒有repo啟用。[選用指南](DESIGN-SKILL-CATALOG.md)。
