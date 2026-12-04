---
name: zh-hk-ad-poster
description: 為香港品牌做繁體中文社交廣告圖同海報（FB/IG 4:5、9:16、1:1），用 Higgsfield 或 Codex 出圖，或者 AI 出背景再用 HTML 引擎排真字。包括品牌錨、出圖 prompt 骨架、版面招式、logo 疊加、逐字檢查同安全區。品牌資料放 brands/。
---

# 香港繁中廣告海報

由一份已定嘅文案同品牌，出一組可以直接落 Meta 廣告嘅圖。文案未定就先用 `zh-hk-ad-copy` 同 `zh-hk-copy`；投放計劃用 `social-ad-campaign`；出圖指令細節以 `image-gen-cli` 為準。

## 開工前

1. 讀 `brands/<品牌>.md`。冇就照 `brands/_template.md` 開一份，填品牌色、字體性格、主體物件、要避開嘅嘢、logo 檔案位置。顏色同語氣以客戶網站同現有素材為準，唔好估。
2. 定好今次所有出現喺圖上嘅字，逐行寫低。日期、時間、價錢、電話要同客戶確認過。冇確認嘅資料唔好放上圖。
3. 揀路線：

| 路線 | 幾時用 | 代價 |
|---|---|---|
| **AI 出字**：整張圖連字由模型畫 | 標題要書法或者美術字；字少（標題 2 至 8 字，資料 4 行內） | 每張都要逐字核；改一個字要重出 |
| **AI 背景 + 引擎排字**：模型畫冇字嘅背景，`engine/` 用真字體排字同 logo | 資料多、要常改日期價錢、要 A/B 多個文案版本 | 字體受電腦已裝字體限制；書法感要另外處理 |

兩條路都可以喺同一個 campaign 混用：主視覺用 AI 出字，資料更新版用引擎。

## 出圖 prompt

跟 [prompt 骨架](references/prompt-skeleton.md) 寫，次序固定：比例同安全區 → 品牌風格錨 → 主體同構圖 → 逐行文字 → 材質、光、色板 → 避免清單。版面點排可以由 [版面招式](references/layout-moves.md) 揀一招，唔好自己即場發明。

Higgsfield 要記住：

- `higgsfield.cmd` 會喺換行位截斷 prompt，後面所有參數都會冇咗（實測：出咗 1:1 低質素圖）。**prompt 一定要壓成一行**，例如 `P="$(tr '\r\n' '  ' < prompt.txt)"`。
- `gpt_image_2_6_flare`、`--quality high --resolution 2k`：4:5 出 1792x2240，9:16 出 1520x2688，每張約 0.75 credits（2026-11-28 實測）。
- 每張獨立一個 `generate create`，平行跑，唔好用 `--batch_size`。

## logo 同後製

logo 唔交俾 AI 畫，一定用原檔疊上去：`python -I scripts/add_logo.py in.png out.jpg <tl|tc|tr> <高度比例> <頂部比例> <logo.png>`（logo 路徑寫喺 `brands/<品牌>.md`）。深色底而 logo 係黑色時，先轉色或者揀淺色背景。

## 交付前檢查

逐項做 [QA 清單](references/qa.md)。最少：放大逐字核中文同數字、9:16 上 14% 同下 20% 冇重要資料、logo 冇遮字、冇模型自己加嘅字。

## 已知限制

- 模型偶然會將繁體字畫成簡體（例如「針」），要逐字睇；同一張圖重出一次通常會改正。睇唔清楚時，就裁出嗰個字放大再判斷。
- 健康、財富保證、預測災難嘅字眼唔好上廣告圖（Meta／Google 政策）。
- 呢份 skill 嘅數值喺 2026-11-28 用一個客戶項目實測，其他品牌未驗證。
