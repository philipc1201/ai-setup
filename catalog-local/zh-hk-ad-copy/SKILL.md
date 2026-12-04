---
name: zh-hk-ad-copy
description: 為香港讀者寫或改 FB/IG 廣告文案（主文、【】標題、優惠、CTA）同 Google 搜尋廣告（標題、描述），分 12 個行業，根據 984 個香港 Meta 廣告、531 個 Google 搜尋廣告同 28 個得獎個案歸納。亦用於品牌 campaign 諗創意手法。語體、用詞同事實規則跟 zh-hk-copy；出圖跟 zh-hk-ad-poster。
---

# 香港廣告文案

用喺 Meta 廣告主文、標題、優惠字眼、CTA，Google 搜尋廣告標題同描述，或者品牌 campaign 嘅文案方向。

## 做法

1. 讀 [references/social-ads.md](references/social-ads.md)：語體、開頭、結構、優惠、信任、CTA、高分同低分廣告嘅分別、法規提示。
   Google 搜尋廣告改讀 [references/search-ads.md](references/search-ads.md)：搜尋字眼先行、標題分段、描述第一句、各行業分別。
   要決定廣告做乜（優惠、介紹、收 lead、活動），讀 [references/categories.md](references/categories.md)。
2. 按客戶行業讀 [references/industries.md](references/industries.md) 對應嗰節。
3. 品牌 campaign、節日或者周年活動，加讀 [references/award-ideas.md](references/award-ideas.md)。
4. 寫字跟 `zh-hk-copy`：用詞、保住事實、交付格式以佢為準。唯一分別係 FB/IG 廣告預設口語，emoji 同 ✅ bullet 可以用，但要克制；Google 搜尋廣告預設書面語，唔用 emoji。
5. 要出圖就交畀 `zh-hk-ad-poster`；圖上嘅字同主文要分開寫，圖上字要短。

## 規則

- 價錢、折扣、門檻、日期、名額、牌照號碼、條款只用客戶提供嘅資料，一字不改。冇資料就唔寫，喺備註問。
- 套語（名額有限、限時、送完即止）後面要跟具體內容。
- 一個廣告一個主 CTA。
- 金融、醫療、醫美嘅法定聲明同療效字眼，以客戶同最新法例為準。
- 唔好照搬其他廣告嘅原句、口號或者諧音梗。

## 更新資料

`scripts/` 有 Meta 廣告資料庫抽取程式（`meta_extract.js`，喺瀏覽器頁面執行）、304 個行業關鍵字（`keywords.csv`，頭 60 個係第一輪）、逐個廣告分類欄位（`ad_schema.md`）同統計腳本（`aggregate_ads.py`）。

收集方法：用內置瀏覽器打開 `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=HK&media_type=all&search_type=keyword_exact_phrase&q=<關鍵字>`，等載入、捲兩次，執行 `meta_extract.js`，即場按 `ad_schema.md` 分類，只儲分類結果。唔使登入，唔好撳廣告。每個 agent 用自己嘅分頁，速度放慢。原始廣告文字唔好儲入 repo。

Google 搜尋廣告：透明度中心冇公開 API，經 Apify 抽取，要 `APIFY_TOKEN` 環境變數（Apify 免費額度每月 $5；連運算費實際每個 Google 廣告約 $0.005，Meta 約 $0.007）。`google_ads_apify.py run <domains.json> <out_dir>` 逐個網域抽（`domains.json` 係 `[行業, 網域]` 列表），`google_prepare.py` 將有中文字嘅保留文字、冇嘅下載廣告圖片再分批，agent 用 Read 讀圖按 `google_schema.md` 分類，最後用 `aggregate_ads.py` 統計。actor 自帶嘅 OCR 讀唔到中文，要保持關閉。第三方 actor 欄位會變，先用 `schema` 指令核對。

Meta 都可以經 Apify 大量抽：`meta_ads_apify.py run keywords.csv <out_dir> --skip N --per-keyword N`，再 `prepare` 分批。分類時按 `ad_schema.md` 尾段標記品牌、公司、網站、行業、類別同係咪香港廣告主；地區揀香港只代表喺香港播放，台灣、澳門、內地廣告主要剔走。`build_master.py` 將各輪結果合併成一份 CSV 總表。原始數據同總表放喺 repo 外面。
