# 出圖 prompt 骨架

寫法綜合自 freestylefly/awesome-gpt-image-2（case 223、230、236、355、400）、ai-boost/awesome-image-video-prompts（餐廳開業海報、campaign grid、golden thread）、GPT-Image2-Skill 嘅 craft.md，同一個客戶項目四輪實測。只借結構，冇抄原文。

## 次序

1. **比例同安全區**：第一句講。`Vertical 4:5 poster, 1080x1350.` 9:16 加：`keep the top 10% and bottom 12% free of any text`。要留位畀 logo 就講明邊個角留空。
2. **品牌風格錨**：一段固定文字，每張圖都原文照貼，嚟自 `brands/<品牌>.md`。系列感靠呢段。
3. **主體同構圖**：一個主角物件；講明佢佔幾多畫面、放喺邊；講明留白比例（`large calm negative space, at least 40%`）。
4. **逐行文字**：每段字用引號寫死，逐行講位置、字體類別、大小、顏色。
5. **材質、光、色板**：分開三句寫，唔好淨係寫「高級」。色板用 hex，限 3 至 5 色，加 restrained。
6. **避免清單**：短，唔好太長（太多負面描述會有反效果）。

## 文字段範本

```
TEXT IN IMAGE (Traditional Chinese 繁體字, Hong Kong forms, render every character exactly as given, verbatim, correct and complete strokes, no other text anywhere):
[MAIN TITLE] "<標題>" ... <字體類別>, <位置>, <大細>.
[SUBTITLE] "<副題>" in a refined Chinese serif, <顏色>, widely letterspaced, under the title.
[INFO BLOCK, four short centered lines near the bottom, clean modern Chinese serif poster lettering, <顏色>]
line 1 slightly larger: "<日期>" / line 2: "<時間>" / line 3: "<地點>" / line 4: "<聯絡>".
Numbers and Latin words must be rendered exactly.
```

## 字體類別點寫

- 宋體／明體：`a high-contrast Chinese serif (思源宋體 / Source Han Serif, Heavy)`，用喺權威、傳統。
- 黑體：`a heavy Chinese sans (思源黑體 / Source Han Sans, Bold)`，用喺現代、直接。
- 書法：唔好寫字體名，寫筆觸：`hand-brushed Chinese calligraphy, visible brush entry and exit strokes, dry-brush texture, correct stroke structure`。要邊種就講明行書、楷書。
- 唔好用：italic、uppercase、monospace 呢類拉丁字概念描述中文字。

## 避免清單（起點）

`Avoid: simplified characters, malformed or invented characters, pinyin, extra slogans or extra text, watermark, any logo, fantasy glow effects, cartoon style, cluttered layout.` 再加品牌自己要避嘅嘢（例如：dark backgrounds, flowers, feminine decoration）。

## 物件上面嘅假字

羅盤、書本、招牌、卷軸呢類物件，模型會自己畫一堆假中文字。要明寫唔准有字，改用圖案：例如羅盤寫 `rings engraved only with fine radial tick marks, thin concentric grooves and the eight I Ching trigram bar symbols (absolutely no characters, letters or glyphs on the compass)`。已出嘅圖用 `--image` 改圖：`Edit image 1. Keep unchanged: <構圖、標題、所有字>. Change only: <物件>, remove every engraved character ...`，實測可以保留晒原本嘅字。

## 模型揀法（物件上要有真字時）

2026-11-28 同一個羅庚 prompt 比較五個模型：`gpt_image_2_6`（非 Flare）最準，排啱二十四山；`gpt_image_2_6_flare`、`nano_banana_2_1`、`nano_banana_pro`、`seedream_5_5` 都排錯。物件上嘅字要準，就用 `gpt_image_2_6`，同埋將物件上嘅字減到最少（只留一圈大字），其餘用刻度、點、符號代替。一般海報 Flare 已經夠，平啲（0.75 對 2 credits）。

## 系列

同一個 campaign 嘅幾張圖：風格錨同文字段一樣，只換主體同構圖。prompt 尾加 `consistent series look, but not identical layouts`。

## 引擎路線用嘅背景 prompt

唔要任何字：`absolutely no text, no letters, no logo, no watermark`。講明邊度要留平靜、低細節嘅位畀排字（`top third calm and empty`、`bottom 35% low detail`）。
