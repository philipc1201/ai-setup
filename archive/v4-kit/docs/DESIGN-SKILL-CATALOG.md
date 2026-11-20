# 設計／網站／插畫 skills 選用 — 2026-09-22

本次按 Philip 同意的建議收錄七項，共用 catalog 由 357 增至 364。Emil 現有十三個 skills 全部有對應記錄與來源；其中原有九個保留較早的已審版本，新增四個固定於本次審閱版本。這不是整套 global 安裝。

Codex 和 Claude Code 沿用同一個 C:/Users/phili/.ai-dev-workflow/CATALOG-INDEX.md。來源卡方便發現及選擇，並非平台技能選單出現、成功叫用或成品有效的證據。

## 目前網站／UI 選用偏好 — 2026-09-22

Philip 選擇以 **pbakaus/impeccable（catalog ID: impeccable）作主要設計方法**，不再預設同時載入 standalone frontend-design。這是方法選擇，不是「Philip 嫌棄 frontend-design」或 Impeccable 已贏得同題成品比較的紀錄。frontend-design 原文及目錄記錄保留，明確要求或同意特定替代方案才選用；high-end-visual-design 仍是風格特定候選。

Impeccable 參與構思、UX、排版及改進；Emil 按互動、動態、原型、手機網頁等明確需要補充。MotionSites.dev（signai）、21st、Godly、React Bits／SB Templates 等參考從構思階段就可參與，與 brief、真實內容、品牌及語言要求共同形成方向，並非技能失效後的補救。

這是選用偏好，**沒有新增 global skill、安裝或升級 Impeccable、啟用 hooks、修改上游來源或客戶 repo**。Personal global 仍只有 grilling。使用時查當時 catalog 的來源及限制，再載入相關 playbook；不預設執行整套流程，不重問已定方向，不因技能文字而啟用付費生成或額外權限。小改可直接按既有設計完成。

Cursor 貼用全文：[User Rule](../templates/CURSOR-USER-RULE.txt)。項目開場：[Website project prompt](prompts/website-project-start.txt)。共用規則來源：[GLOBAL-AGENTS.md](../templates/GLOBAL-AGENTS.md)。Claude 的全域 CLAUDE.md 已 import 共用 runtime AGENTS.md，無需重複複製正文；現有 project 的明確選擇仍要尊重。

## Emil：按工作選，避免整套疊加

| Skill | 用途 | 建議 |
|---|---|---|
| emil-design-eng | 整體介面細節及動畫手工 | 選整體方法或窄用途skill，不必全部一起載入 |
| animate | 一個具體web動畫的實作 | 視覺方向已定後使用 |
| animation-vocabulary | 將感覺描述轉成動畫術語 | 討論動態時的參考 |
| apple-design | 手勢、物理感、連續過渡 | 品牌適合才選，不把Apple樣式當通用答案 |
| find-animation-opportunities | 尋找有目的的動態位置 | 現有網站需要改善時 |
| improve-animations | 全站動態盤點及修正計劃 | 大範圍整理，非每次小改都用 |
| review-animations | 專項動畫覆核 | 實際渲染／操作後，按目的判斷例外 |
| pick-ui-library | UI依賴選擇 | 保留現有合適工具，不自動換stack |
| prototype | 一個UI部分的多個實際互動版本 | 適合比較方向；先有品牌與reference |
| mobile-native | 手機web／PWA的觸控、鍵盤及viewport | 新增，網站工作優先候選 |
| ask-sonner | Sonner React通知的設定／排錯 | 新增，選用了Sonner才需要 |
| animate-expo | React Native／Expo動作及手勢 | 新增，原生App項目才需要 |
| write-swift | Swift建模、並行、效能及測試 | 新增，一般網站不需載入 |

上游本次版本為 85e8e2363b713506e1d5b6e07a0eb2da66be1bc3。原有九個仍固定於 d23d7f88a2e21c9e4b1418c7abe420f5c1052ba7：新版本的八份入口增加空白叫用時的開場白，emil-design-eng刪除課程推廣；五份附檔僅換行編碼差異，技術方法不變。已修正九筆registry的過期狀態，未換其原文或改舊review證據。

其規則有審美偏好及情境例外，不能把某種easing／淡入當普世錯誤。繁中文字體、標點、雙語導航及手機斷行仍屬項目規格。prototype只處理一個UI部分，沒有品牌脈絡時仍會退回灰色／system font；其picker有未實測的越界參數與窄屏注意點，實際使用時再驗。

## 三套指定風格圖片來源

### mono-color

[風格參考／程式待修] 單／雙色編輯海報、活動與社交視覺。

[來源卡](C:/Users/phili/.ai-dev-workflow/catalog/mono-color/SKILL.md) · [固定上游版本](https://github.com/yanliudesign/mono-color-skill/tree/c8ff70597ddedcd65f21a0b528f6a70c35690b0a)

- Prompt／構圖方法可按明確風格需求參考；附帶參考板 builder 保持 REPAIR_HOLD。
- 來源版 build_design_system_board.py 的 build_svg() 已重現 KeyError: type_poetic；兩個資料驗證器通過並不代表出圖或builder正常。
- 軟件與指示採 MIT；examples 圖片另有限制，只保留原站連結，未複製到 catalog。驗證器需要的原版圖片 fixtures 因此亦未隨庫附送。
- Invented text 預設英文；繁中內容、字體、文字準確度及雙語排版由項目明確指定。
- 預設 Desktop 輸出及自動生成／重試不能覆蓋項目輸出路徑或本次媒體／費用授權。
- 固定兩色及禁CTA等規則只限所選圖片風格，不能當全站設計限制。

### muji-style-skill

[風格參考] 生活品牌、家品、空間與產品的克制自然視覺。

[來源卡](C:/Users/phili/.ai-dev-workflow/catalog/muji-style-skill/SKILL.md) · [固定上游版本](https://github.com/yanliudesign/muji-style-skill/tree/f3d636c402e24f710f21255be4dad15125afd6d2)

- 生成 raster 圖片／prompt／配方，不提供完整網站實作。
- 固定自然色、大幅留白及human trace只適合已選定風格；不把虛構使用痕跡當真實產品證據。
- 保留已確認文字；繁中及雙語字體、斷行未實测；覆蓋作者Desktop預設為項目指定輸出位置。
- 生成／重試須遵守本次工具與費用範圍；不因skill存在而啟用付費provider。
- MIT來源；非MUJI官方，不能把參考當官方素材或品牌背書。

### saas-illustration

[風格參考] 真產品UI卡片配線稿場景的SaaS功能插畫。

[來源卡](C:/Users/phili/.ai-dev-workflow/catalog/saas-illustration/SKILL.md) · [固定上游版本](https://github.com/yanliudesign/saas-illustration/tree/d1655ac4e172c6b86934328b6e6e3897323ac674)

- 固定卡片／線稿／強調色的插畫語言，不能保證網站獨特；不是可用React元件。
- 單accent與三色window dots、無人物構圖與avatar QA、裝飾數量等指示存在矛盾；採用前按brief選一致版本，不反覆付費重試去滿足互斥條件。
- Vector指視覺風格，repo示例是PNG，沒有SVG／分層輸出器。
- 需要準確繁中或產品UI時，正文／數字用可編輯HTML／SVG文字處理；此為本地建議，非上游既有能力。
- 未生成圖時只交prompt或真實文字說明，不依原文建立假PNG占位文件。
- 第三方logo、數字和功能只跟已確認產品事實；沒有Higgsfield接駁或實際出圖驗收。

三份都是已審來源但有選用條件的本地說明卡，未列為直接整包activation通過。先按項目brief選定用途，再讀upstream/SKILL.md；合適的文字方法可在已授權範圍內按需使用，不需要另加中央批准程序。mono-color的壞builder及受限圖片不因選了文字方法而獲准執行／商用。

## 網站工作建議

預設以Impeccable結合brief、品牌素材和真實reference形成方向；需要比較才按明確要求用prototype；特定海報／插畫需求才選上述一套；方向定後才按需要用animate、mobile-native或review-animations。這是選用方式，並非每個項目必經流程。精確中文字、日期、數字和網站互動元素保留為可編輯文字／HTML／SVG；生圖承擔畫面，不聲稱上述來源已提供完整繁中排版能力。

保留上游原文。項目已確認的語言、輸出目錄、品牌事實及本次費用／素材範圍優先；沒有新增帳戶、credentials、外部服務或付費生成。

## 證據界線

- 來源及檔案身份：按固定Git commit逐檔驗證blob和SHA-256。
- 文字與程式審閱：已完成所記錄範圍；詳見下面review證據。
- 結構檢查：七個新入口通過skill-creator檢查；不代表效果驗收。
- mono-color上一輪的兩個資料validator通過，builder函式仍重現KeyError；並非整套可運行通過。
- 未做：新圖片生成、網站視覺比較、原生平台叫用、手機真機、Expo／Swift編譯及效能驗收。
- 本次開始前Codex config.toml已偏離舊managed hash；未改該設定或重設其基準，與本次catalog變更分開。

[審閱與固定版本證據](../evidence/design-catalog/2026-09-22/review.json)
