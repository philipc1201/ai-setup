# 剪片 skill catalog — 2026-09-20

**最新：Higgsfield改寫版已完成圖片→短片有限實測，共36.5 credits。** [結果與選用入口](HIGGSFIELD-ADAPTATION.md)。原MuAPI快照保留；下列首次入庫狀態不等於今天全部功能已測。

五個指定 GitHub 來源已納入按需 catalog。呢頁係選用指南，唔係五套必經程序。部分 repo 係技能集合／plugin，唔等於一個可以即時運行嘅 skill。

| 來源 | 我建議點用 | 今次入庫狀態 |
|---|---|---|
| [Seedance 2.0 prompt](https://github.com/dexhunter/seedance2-skill) | 先用嚟整理分鏡、運鏡、時間同素材引用；適合產品廣告／生成補鏡 | 純文字來源已審，中英原文完整保留；可按需引用，未試生成效果 |
| [video-use](https://github.com/browser-use/video-use) | 有對白素材嘅逐字稿剪輯、揀 take、字幕與 preview；值得優先做小試 | 執行相關源碼已審；原版依賴 ElevenLabs 雲端轉錄，Windows／繁中／cache 要適配；阻擋直接啟用 |
| [成峰 Videocut](https://github.com/Agentchengfeng/chengfeng-videocut-skills) | 中文口播、字幕修正及剪輯工作台候選 | Plugin 集合，保留來源卡及完整固定快照；外置 Runtime／雲端 ASR／部分 bundle 未完成審查；未安裝 |
| [Generative Media Skills](https://github.com/samuraigpt/generative-media-skills) | 生成 B-roll／產品廣告，或雲端長片抽精華 | MuAPI 技能集合；選中剪片路線已檢視，其餘待按需審查；有另外收費及素材上傳依賴；未啟用 |
| [Lottie / text-to-lottie](https://github.com/diffusionstudio/lottie) | 動態字卡、logo、lower-thirds、解說圖及 web animation | 完整固定來源已缓存，文字／player／export 路線部分審查；未裝 player／渲染；不是完整剪輯器 |

## 按工作揀

- **現有訪談／口播剪短片**：先比較既有 `reels-cut`／`cut-silences` 同 `video-use`。後者可先評估用現成逐字稿，避免一開始就增加另一個轉錄服務。廣東話及繁中必須用真實小樣驗收。
- **文字／數據動畫、片頭、活動介紹**：繼續按項目揀 HyperFrames／Remotion；需要數學／解說動畫才評估 `video-use` 內附 Manim。呢四個新來源唔改寫現有選擇。
- **生成不存在嘅補鏡／產品廣告**：Seedance prompt 方法值得先用；模型／服務／付費方案到真正需要生成時再揀。MuAPI 只係一條候選接入路線，唔係必需中間層。
- **想有中文剪輯工作台**：再試成峰完整 plugin/runtime 路線。唔將單一 SKILL.md 當已接通剪輯器，亦唔假設 Codex plugin 裝好就等於 Claude Code 可用。

## 首批四個來源已做甚麼

固定 Git commit、下载來源、核對每個檔案嘅 Git blob identity、保留 LICENSE／NOTICE、加入四個 catalog 記錄及本地來源。兩個集合用清楚標示嘅本地來源卡；原文留喺 `upstream/`，冇改寫上游 SKILL.md。

`seedance2-prompt` 嘅來源及文字內容已完整審查。`video-use` 嘅執行相關 source 與引用文件由同平台唯讀 reviewer 審查；宣傳素材／外部依賴唔當作已驗。成峰及 MuAPI 明確保留部分審查狀態。證據及檔案清單見 [review.json](../evidence/video-catalog/2026-09-20/review.json)。

Catalog 只供發現及按需選用：**冇新增全域 skill、冇改 agents／模型、冇裝 runtime／MCP／依賴、冇存憑證、冇上傳影片、冇付費調用。** 今次未渲染影片，唔聲稱任何一套已實測較靚或較快。

## 用之前留意

**Seedance**：純文字方法唔需 API；上游寫死嘅時長／解像度／真人臉部限制等，要喺實際用時核對所選平台最新官方說明。中文版本係簡中，香港用語跟 project brief，唔改上游原文。

**video-use**：原版 Scribe 上傳完整抽出音訊及消耗 credits；本機 rendering 唔代表全流程本機。逐字稿 cache 冇驗素材內容，Windows 路徑、繁中字型／斷句、SRT 編碼均有待驗事項。上游安裝章節要求全域 symlink／寫 `.env` 等，唔屬入 catalog 授權。

**成峰**：技能間共享 plugin scripts/references，又依賴外部 Runtime。更新檢查、Runtime 下載及 ASR 需要分別評估；原版中文介面唔證明廣東話／繁中字幕品質。保留 Apache-2.0／NOTICE，第三方素材與依賴另查。

**MuAPI**：本地素材可能自動上傳；README 宣稱 CLI 統一接入，但部分實作仍直接 `curl` 同讀 `MUAPI_KEY`，與 `MUAPI_API_KEY` 路線並存。Windows 環境及整條呼叫鏈要先核對。唔因為新增 catalog 就購買 credits 或安裝帳戶管理 MCP。

## 本地入口

- [整體 catalog](C:/Users/phili/.ai-dev-workflow/CATALOG-INDEX.md)
- [Seedance 中英原文與選用注意](C:/Users/phili/.ai-dev-workflow/catalog/seedance2-prompt/CATALOG-NOTES.md)
- [video-use 適配注意](C:/Users/phili/.ai-dev-workflow/catalog/video-use/CATALOG-NOTES.md)
- [成峰來源卡](C:/Users/phili/.ai-dev-workflow/catalog/chengfeng-videocut/SKILL.md)
- [MuAPI 來源卡](C:/Users/phili/.ai-dev-workflow/catalog/generative-media-skills/SKILL.md)

真正開剪片項目時，主 agent 先簡短交代選邊個、原因同依賴，再按已授權範圍做。涉及新服務／素材外傳／收費才處理具體選擇；唔需要每次重做四個來源嘅比較。


## Lottie 補充

[Lottie 來源卡](<C:/Users/phili/.ai-dev-workflow/catalog/diffusionstudio-lottie/SKILL.md>) 的 source 固定在 `3c72912fad543897f90045ed4d355813837927fc`，全部 80 個 Git blob identity 已核對。適合做圖形動畫素材，再按需要接 HyperFrames／Remotion／剪輯器。已看的 export 是 JSON／images／fonts ZIP；沒有驗證 MP4 或透明影片直接輸出。需測繁中字型、長文字溢出、實際播放器及合成。MIT 根目錄授權已看；完整 player／其餘 recipes／外部依賴未全審。

## Generative Media Skills 可否改用 Higgsfield？

**可以保留構思方法，再改用 Higgsfield 生成；原版 MuAPI 程式不能只換 key／網址就用。** 分鏡、鏡頭語言、產品廣告構思通常可沿用；實際模型能力及 prompt 仍要按所選服務調整。上傳、模型 ID、參數、job polling、錯誤處理和輸出格式需要另一個接入層。MuAPI 長片抽精華、ASR、重構圖等，不可假設 Higgsfield 逐項等效。

按 2026-09-20 官方資料，Higgsfield **CLI／MCP 用現有帳戶 plan credits、不需 API key**；**website Unlimited 不適用 CLI／MCP**。獨立 API 則是另一帳戶／key／美元預付餘額，與網頁訂閱分開。[官方 CLI 說明](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli)、[API 與 MCP／CLI 分別](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api)。

對 Codex／Claude Code，建議先評估官方 CLI＋對應 skills，利用其原生執行路線，另保留這個 catalog 中有用的創意方法；不必先改寫整套 MuAPI。CLI 是官方對 coding agents 的建議，[MCP 頁面亦有入口](https://higgsfield.ai/mcp)。若主要想用網頁 Unlimited，先看具體方案及 web route。以上是首次入庫時的選型建議；其後已沿用本機既有CLI及登入完成有限實測，詳見 [Higgsfield改寫報告](HIGGSFIELD-ADAPTATION.md)。沒有重裝CLI，仍未作供應商畫質比較。
