# 客戶網站：Reference、訂閱與設計流程

訂閱／價格研究截至2026-09-20，以下研究表不是目前帳戶或接駁狀態。設計方法偏好更新：2026-09-22。目前MotionSites.dev（signai）及21st接駁證據見 [SIGNAI-CONNECTION.md](SIGNAI-CONNECTION.md) 和 [21ST-CONNECTION.md](21ST-CONNECTION.md)；MotionSites.dev不要與下文研究的Motionsites.ai混為同一服務。尚未完成付費帳戶成品效果比較。

Philip 已表明願意為更靚、更適合品牌、更有效率嘅成果付費。設計資源選型應比較實際價值，收費本身唔係扣分項。以下係參考指引，唔會自動變更全局規則、模型路由、帳戶或付費設定。

**建議先揀甚麼**

| 優先次序 | 資源 | 已核實公開價格（USD） | 付費得到甚麼／適用條件 |
|---|---|---|---|
| 1：AI 主動研究 reference | Mobbin Pro | $120/年，標示等值 $10/月；並非已核實月付 | 官方 MCP 可搜尋 screens、flows、website sections，並向 agent 提供圖片預覽。亦涵蓋網站，唔限 mobile apps。 |
| 2：元件取得及整合 | 21st Builder | $72/年，標示等值 $6/月 | 無限 code/prompt copies、component installs；官方 MCP/CLI。React/Tailwind 項目最直接受惠。 |
| 選配：Philip 親自挑視覺方向 | Land-book Pro | $9 月付；或 $72/年 | 網站及 section 搜尋、filters、boards、mobile previews、舊版本及 screenshot download。適合品牌／公司／作品集網站。 |
| 選配：特定完整方向或動效 | Motionsites.ai | $129/3個月；$279/年；目前 lifetime 促銷 $399 | prompt、sections、backgrounds、MCP；季度方案有每日 3 次 prompt copies 限制。只喺真係選中適合項目嘅方向時購買。 |
| 免費補充 | Uiverse / Galaxy | 免費，MIT | HTML/CSS 或 Tailwind 細部元件，例如 buttons、forms、cards、loaders。 |

來源：[Mobbin pricing](https://mobbin.com/pricing)、[21st plans](https://21st.dev/plans)、[Land-book Pro](https://land-book.com/pro)、[Motionsites.ai plans](https://motionsites.ai/unlimited)、[Galaxy](https://github.com/uiverse-io/galaxy)。

建議起步組合：Mobbin Pro + 21st Builder，年付合共 USD 192，等值每月 USD 16。若加 Land-book Pro 年付，合共 USD 264/年，等值每月 USD 22；實際係年付承諾，並非呢個價錢逐月扣款，稅項／結帳價另核實。如果目前項目以原生 HTML/CSS 為主，先用 Mobbin + Galaxy，21st 等遇到有價值嘅元件需要先買。

21st Builder + AI 現列 $180/年，另含 hosted generation credits。第一輪先用 Builder 配現有主 agent：先衡量素材存取嘅價值；需要另外嘅生成／迭代體驗再比較 +AI。呢個係功能分工判斷，唔係禁止推薦付費生成工具。

Motionsites 亦列 prompt packs，公開頁顯示 $49 及 2–10 downloads；各 pack 金額、MCP 包含範圍要喺選中 pack 後核實。免費帳戶可先開 3 個免費 prompts。官方計劃寫明可用於 personal/client work；具體素材及再分發條款仍按所選商品。唔將同名嘅 motionsites.org、motionsite.ai 或第三方重新上載庫當成同一服務。

**Galaxy 同 MCP 嘅關係**

Galaxy 係 Uiverse 官方 UI 元件 archive，README 建議喺 Uiverse 網站以視覺方式瀏覽。官方 repo 包括 HTML 元件分類，並非「好多 MCP」嘅集合。今次未見該 repo 提供官方 MCP server。

搜到嘅 [Fabi-SPL/uiverse-mcp](https://github.com/Fabi-SPL/uiverse-mcp) 係第三方包裝：作者文件描述將 Galaxy clone 到本機、建立索引，再提供搜尋及取得 HTML/CSS 嘅工具。今次只讀文件；未完成全源碼／依賴審查，未安裝，唔當成 Uiverse 官方產品或已驗收工具。

可以先直接查官方 Uiverse／Galaxy，等反覆搜尋確實有需要，先審查一個接駁。元件選好後仍要配合品牌調整、檢查互動及保留 MIT 所需 copyright / permission notice。[Galaxy licence](https://github.com/uiverse-io/galaxy/blob/main/LICENSE)

**MCP 先接甚麼**

| MCP / 接入方式 | 角色 | 今次狀態 |
|---|---|---|
| Mobbin 官方 MCP | 搵真實畫面、流程、website sections，讓 agent 睇 reference | 優先連接候選；官方功能已核實，Philip 帳戶未實測 |
| 21st 官方 MCP | 搜尋並取得 component prompt/code | 第二候選；按網站技術及元件需要使用 |
| Motionsites 官方 MCP | 取得已授權完整設計 prompts | 買咗相關服務、選中用途後再接 |
| Uiverse 第三方 MCP | 本機索引 Galaxy 元件 | 待完整審查；先用官方資料源已可做研究 |
| Land-book | 人手挑選 reference / 原站 URL | 未核實官方 MCP；不承諾自動爬庫 |
| Open Design / Framesmith / UI-Architect | 額外設計工作台、畫布或資源推薦 | 保留候選，今次唔加入日常必經流程 |

Mobbin 官方 MCP 文件列 search_screens、search_flows、search_sections；結果包含可供 agent 閱讀嘅 preview image，同高解像 image URL。Pro 已支援 MCP，以 OAuth 授權；REST API 係另一個範圍，唔需要為 MCP 而升級 Team。[MCP features](https://docs.mobbin.com/mcp/features)、[MCP introduction](https://docs.mobbin.com/mcp/introduction)、[MCP/API 分界](https://docs.mobbin.com/overview)

額度以更新文件為準：截至核實日仍屬 beta；官方預告 2026-10-05 起約六個月 grace period。Pro 每月 300 credits；standard screen、flow、section searches 為 0 credits，Deep Search 會用 credits。唔寫成永久無限。實際連接時再查當日限額。[AI credits](https://docs.mobbin.com/ai-credits)

MCP 解決取得資料嘅便利性；設計方向、品牌適合度同最終質素仍由主 agent 同 Philip 判斷。唔因為工具多而將全部工具固定啟用。

**每個客戶嘅實際流程**

1. **寫清楚內容同目標。** 訪客、主要行動、要建立嘅信任、客戶真正有嘅素材／成果、語言、內容維護方式及技術限制。先用真實內容，避免一開始就塞相同 hero、三張卡、數字牆同 CTA。
2. **針對性搵 reference。** 初步揀約 6–10 個，收窄成 3–5 個可解釋用途嘅 reference。除了同行，亦可參考編輯設計、年報、展覽導視、印刷物等相關視覺語言。數量係研究起點，唔係每個項目嘅強制門檻。
3. **每個 reference 寫一句借鑑原因。** 記原站 URL、頁面／位置、適用目的、想借鑑嘅構圖／字體／內容節奏／互動，以及需要避開嘅部分。圖片、logo、文案及其他素材嘅使用權另處理。
4. **提出兩個有差異嘅方向。** 差異至少涉及資訊重點、字體／密度、相片運用或互動方式；單純換顏色唔算。每個方向說明適合邊類訪客及如何呈現品牌。
5. **用真實內容做一小段可操作頁面。** 同一份中英文內容，包含 hero、代表性內容區同一個重要操作，檢查 desktop/mobile。先由呢個切片判斷方向，再擴展全站。
6. **建立該項目嘅設計約定。** 記錄獲選 reference、版面節奏、中文字體／英文搭配、色彩、間距、相片比例、button/icon 規則同 motion 使用條件；整合入現有設計文件即可。
7. **落地及驗收。** 選用元件後統一品牌樣式，實際檢查導航、表單、鍵盤操作、中英長文字、mobile、reduced motion、效能及內容準確性。來源庫提供元件唔等於完成項目驗收。

少量修改可以直接做，毋須每次重跑整套研究。

**點樣處理「罐頭感」**

Skill 可以協助方法同品質，但寬泛嘅 brief、反覆套用同一批 presets、原封不動混合熱門元件，都容易導致相似結果。付費共享 library 亦唔會自動帶來獨有設計。

主 agent 要令以下幾項喺畫面上睇得出：

- 客戶自己嘅內容、案例、相片或原創圖像，決定頁面結構同視覺重心。
- 由品牌特質推導字體、留白、相片裁切同內容節奏，而唔只係換 logo／顏色。
- 有一至兩個切合業務嘅特色安排，例如案例敘事、服務關係圖或適當互動；唔為效果而加效果。
- 中英排版分別用真實長度測試，處理中文字級／行高／換行，同英文標題比例。
- 基本操作可以保持熟悉；有辨識度唔代表每個 button 都要奇形怪狀。
- Reference 各自有清楚借鑑用途，避免整頁照搬，亦避免將互不相容風格拼埋。

額外預算亦可用於品牌字體授權、真實攝影、原創插畫、短片或設計師 art direction。呢類投入係值得比較嘅選項；今次未研究具體供應商／報價。

**點樣公平比較付費方案**

揀一個真實 brief，以相同內容、頁面範圍及近似時間投入比較：
- A：現有設計方法 + 精選網站參考。
- B：同一 brief + 選定付費 reference／元件／prompt 資源。

由 Philip 同主 agent 睇實際畫面：品牌辨識度、內容層次、中英 mobile 表現、修改方便程度、製作時間。亦記清楚使用咗邊個來源、係參考定用咗 code、額外依賴及費用。工具嘅自評分數、stars 或宣傳圖都唔等於贏咗比較。

**放入現有 workflow 嘅方式**

- **Global working agreement：** 保留主 agent 責任、skill 選擇交代、授權範圍同驗證原則；唔固定任何客戶嘅風格。
- **Catalog／reference index：** 分清 skill、gallery、component、prompt、MCP；記官方來源、費用、技術要求、授權、審查／實測狀態。URL 唔等於已安裝 skill。
- **客戶 repo：** 記該項目實際選用嘅方向、來源、品牌／語言規則、元件及版本。可用現有 PROJECT／設計文件，唔需另起中央控制系統。
- **每次使用前：** 主 agent 簡短講來源、用途同點解揀；重大方向先討論，普通已授權工作通知後繼續。
- **交付時：** 分清實際應用嘅 skills、參考資料同工具；交代貢獻及未驗證限制。

Philip 目前選擇 pbakaus/impeccable 作網站／UI 的預設主要設計方法；不再預設同時載入 standalone frontend-design，後者保留在 catalog 作明確選用的替代。Emil 按需要補充，high-end-visual-design 按風格另選。Skills 可以參與美學構思，與 MotionSites.dev、21st、Godly、React Bits／SB Templates 等 reference 配合；不把它們一概降為技術閘。這是選用偏好，不是已驗證的品質排名，亦不把任何整套程序變成每次必經流程；主 agent 負責決策及整合，既定項目選擇優先。詳見 [設計選用指南](DESIGN-SKILL-CATALOG.md)。

**其他來源點處理**

- Lapa / Godly / Awwwards：保留作補充參考。今次未見需要再加 Lapa Pro；Godly 付費 reader plan、Awwwards 當前會員價格未充分核實，唔列入購買建議。
- Magic UI / Aceternity / Kokonut / shadcn：按技術同所選元件查來源及授權。Pro templates 同免費開源 repo 分開處理。
- Promter：選用相關模組協助整理 brief；唔直接用整份生成 prompt 覆蓋現有 AGENTS.md / CLAUDE.md。
- Open Design：完整設計工作台，先有具體功能需要先測試；唔因為支援多平台而重建常駐跨平台接力。

**授權同證據界線**

Reference 訂閱唔係原品牌圖片、logo、文案嘅商用素材授權。Mobbin 官方 MCP 支援有授權嘅使用方式；唔將其內容大量鏡像成私人素材庫或重新分發。Land-book 條款限制 bots/crawlers/scrapers，較合適做 Philip 挑 reference 再提供原站連結嘅路線。[Mobbin terms](https://mobbin.com/terms)、[Land-book terms](https://land-book.com/terms-of-service)

本輪完成：官方資料研究、Galaxy README/licence 核對、現有個人 catalog 查閱、以上建議整合。未完成：帳戶內連接測試、付費內容使用比較、任何 MCP 完整安裝審查。無購買、登入、憑證儲存、改 runtime、改客戶網站或發布。無額外套用 skill；reference/subscription 部分有同平台 agent 只讀研究，唔當成獨立成品驗收。
