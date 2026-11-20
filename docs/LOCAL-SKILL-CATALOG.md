# 本地下載 skills 選用指南 — 2026-09-20

來源：`C:/baidunetdiskdownload`。174 份 SKILL.md，按整個 package 的相對檔名及 SHA-256 去重後 **170 個候選**；另有 1 個不完整 Autoresearch plugin 參考。四對完整重複是 ab-testing、analytics、cro、copywriting，保留兩個來源位置及分類。

每個候選都有獨立來源卡及原檔快照；以 `local-` 名稱隔開，**不覆蓋現有同名已審 skills**。今次逐項了解用途、預期輸出與重疊；不是全部程式／references／授權已完成安裝審查，也未比較實際成品。Local SHA-256 固定本次下載身份，不能證明它等於官方最新版。

## 第二輪選用結論

**入庫不代表全部有用或全部驗收。** 今次把170項逐一標成下列選用狀態，另加一輪只讀獨立覆核，完整讀10份問題／重疊／候選原文。未逐一跑全部程式或比較成品。

| 狀態 | 數量 | 用法 |
|---|---:|---|
| 優先候選 | 10 | 優先按真實任務比較，未證明效果 |
| 按需候選 | 70 | 需要相應輸出時才挑選 |
| 風格參考 | 65 | 只供風格材料，不作主設計方法 |
| 方法參考 | 1 | 明確要求的發想才用 |
| 待修正 | 3 | 公式／tokens修正及驗證前不採用 |
| 封存／不推薦 | 21 | 退出日常推薦，保留來源可恢復 |

67個typeui包包括65個風格參考及2個待修正（bold、matrix）。封存包括17個已有同名來源的本地候選、speech、transcribe、content-humanizer、competitor-alternatives；**不是17份全部相同或較差的判定**。另外不完整Autoresearch plugin亦退出日常推薦。原始下載與upstream快照均保留，沒有刪私人檔。

paid-acquisition-plan暫停採用公式；marketing-council只作模擬觀點發想。所有本地來源仍未達完整安裝審查；標「優先候選」不解除這個界線。逐項理由已寫入來源卡，見 [審視記錄](../evidence/catalog-triage/2026-09-20/review.json)。

## 我會優先從邊度揀

- 客戶網站／活動服務：customer-journey-map、proposal-writer、messaging-framework；網站文案／SEO 先比較既有已審來源。
- Social／剪片：creator-brand-kit → short-form-script／hook-writer → content-repurposer，按任務需要選，並非強制順序。
- 數據工具：dashboard-brief、data-quality-audit、metric-tree-builder；需要真正分析及交付時優先已有原生 Data／PDF／Notebook 工具。
- 67 個 typeui 風格包只作明確選中方向的參考。先看真實網站、品牌素材及中文內容，再抽選 tokens；不把一堆 presets 同時載入或當成獨特設計的證明。

## 明確保留的限制

- speech／transcribe 原版需 OpenAI 模型 API：`HOLD_ACCOUNT_POLICY`，不按現行訂閱約定啟用。
- paid-acquisition-plan 的 CAC 公式缺明確時間及單位：`HOLD_METHOD_CHECK`，採用前重算。
- youtube-full 依賴 TranscriptAPI；competitor-profiling 指定 Firecrawl／DataForSEO。收藏不表示服務已接通或收費已批准。
- content-humanizer 的詞頻分數不是 AI 作者偵測證據；不能為「人味」捏造個人經驗。中文效果未驗。
- Autoresearch 本地缺 skills／scripts 等入口：`HOLD_INCOMPLETE_PACKAGE`；保留專項 benchmark 方法參考，不重建日常中央 kit。
- 資料夾中的 AI玄學文件及其他無關 PDF 未納入。來源有提及其他 skills／plugins，不代表它們同時安裝。

## 逐項用途

以下為用途審視後的本地記錄，未經實際使用驗收。每行連結可看原檔、身份、依賴及個別注意。

### 行銷／電商（61 個主要記錄）

| 候選 | 選用狀態 | 用途 | 適用／預期輸出 |
|---|---|---|---|
| [ab-testing](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-ab-testing/SKILL.md>) | 封存／不推薦 | 設計有假設、樣本量及觀察期限的 A/B 實驗 | 想比較兩個方案前；實驗設計、指標與記錄模板 |
| [account-plan](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-account-plan/SKILL.md>) | 按需候選 | 整理重點客戶關係、續約風險及增長機會 | 客戶管理／大客發展；客戶關係圖、90 日行動表 |
| [ad-creative](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-ad-creative/SKILL.md>) | 封存／不推薦 | 按角度大量產出及迭代廣告文案 | 已有產品定位，要測試廣告概念；標題、主文、格式限制及變體 |
| [ads](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-ads/SKILL.md>) | 封存／不推薦 | 設計付費廣告架構、受眾、出價及優化 | 廣告 campaign 規劃；投放方案、文案及量度方式 |
| [ai-seo](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-ai-seo/SKILL.md>) | 封存／不推薦 | 檢查內容被 AI 搜尋擷取和引用的機會 | 需要 AI 搜尋曝光研究；可見度檢查、內容結構建議 |
| [analytics](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-analytics/SKILL.md>) | 封存／不推薦 | 規劃 GA4／GTM 等事件追蹤與歸因 | 網站／產品需要可靠量度；事件命名、tracking plan、驗證步驟 |
| [aso](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-aso/SKILL.md>) | 按需候選 | 審視 App Store／Google Play 上架頁 | 提升 app 商店曝光與轉換；metadata、圖片、評分診斷與優先清單 |
| [campaign-analytics](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-campaign-analytics/SKILL.md>) | 按需候選 | 用本地 JSON 計算廣告歸因、漏斗及 ROI | 已有 campaign 數據要分析；Python 分析報告／JSON |
| [churn-prevention](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-churn-prevention/SKILL.md>) | 按需候選 | 設計取消流程、挽留及付款失敗回收 | SaaS 流失問題；取消流程、挽留策略及追蹤指標 |
| [co-marketing](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-co-marketing/SKILL.md>) | 按需候選 | 選擇互補品牌及設計聯合推廣 | 需要 partnership marketing；合作對象條件、campaign 及分工 |
| [cold-email](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-cold-email/SKILL.md>) | 按需候選 | 撰寫 B2B 潛客開發電郵與跟進序列 | 已確定潛客與銷售目的；主旨、個人化正文及跟進稿 |
| [competitive-analysis](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-competitive-analysis/SKILL.md>) | 按需候選 | 比較競爭者功能、定位與策略影響 | 產品／市場策略研究；競品檔案、比較矩陣與建議 |
| [competitive-intelligence-monitor](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-competitive-intelligence-monitor/SKILL.md>) | 按需候選 | 整理競品新動態及上次以來變化 | 週／月競品情報簡報；有來源的變更摘要與行動建議 |
| [competitor-alternatives](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-competitor-alternatives/SKILL.md>) | 封存／不推薦 | 製作競品替代及比較頁 | 需要 SEO 比較內容；競品資料、頁面文案及比較矩陣 |
| [competitor-profiling](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-competitor-profiling/SKILL.md>) | 按需候選 | 從網址建立有來源的競品檔案 | 先搜集競品資料再做策略；每個競品的定位／功能／價格／SEO 檔案 |
| [competitors](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-competitors/SKILL.md>) | 按需候選 | 規劃 alternative／vs 類比較內容 | 產品比較落地頁；競品資料與模組化比較文案 |
| [conversion-rate-optimization](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-conversion-rate-optimization/SKILL.md>) | 按需候選 | 把頁面摩擦診斷轉成排序實驗 | 需要嚴謹 CRO 測試計劃；啟發式審查、ICE 假設及樣本設計 |
| [copywriting](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-copywriting/SKILL.md>) | 封存／不推薦 | 撰寫網站銷售文案、價值主張及 CTA | 已知受眾、產品與頁面目標；分區文案與標題／CTA 替代稿 |
| [cro](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-cro/SKILL.md>) | 封存／不推薦 | 診斷行銷頁及表單的轉換摩擦 | 已有網站要改善查詢／轉換；優先問題、quick wins、測試想法 |
| [customer-journey-map](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-customer-journey-map/SKILL.md>) | 優先候選 | 整理由認識到採用及推薦的客戶旅程 | 服務／網站體驗規劃；觸點、行動、痛點及改善機會圖 |
| [customer-research](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-customer-research/SKILL.md>) | 封存／不推薦 | 綜合訪談、回饋及公開社群需求 | 需要有證據的受眾理解；主題分析、原話庫、persona／JTBD |
| [directory-submissions](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-directory-submissions/SKILL.md>) | 按需候選 | 規劃產品目錄站登錄與曝光次序 | 推廣 SaaS／AI 工具；目錄優先清單、提交素材及排期 |
| [email-campaign](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-email-campaign/SKILL.md>) | 按需候選 | 撰寫培育、上線或 onboarding 電郵序列 | 需要多封連貫 marketing email；每封主旨、preview、正文及發送時點 |
| [free-tools](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-free-tools/SKILL.md>) | 按需候選 | 評估用免費小工具吸客的可行性 | 想做 calculator／generator 招徠客戶；工具選題、MVP、SEO 與 lead capture 方案 |
| [go-to-market](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-go-to-market/SKILL.md>) | 按需候選 | 整理產品定位及上市溝通材料 | 由產品 brief 建立 GTM 內容；定位句、訊息支柱、利益映射及 use cases |
| [growth-experiment-backlog](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-growth-experiment-backlog/SKILL.md>) | 按需候選 | 建立並排序增長實驗假設 | 管理一輪增長測試；ICE／PXL backlog、量度及完成條件 |
| [launch](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-launch/SKILL.md>) | 按需候選 | 規劃公開發布、beta／waitlist 與後續宣傳 | 準備產品／功能上市；發布階段、渠道與時間表 |
| [lead-magnets](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-lead-magnets/SKILL.md>) | 按需候選 | 設計換取訂閱／查詢的實用資源 | 需要電子書、模板或 checklist 引流；資源大綱、落地頁與交付方式 |
| [lifecycle-crm-plan](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-lifecycle-crm-plan/SKILL.md>) | 按需候選 | 規劃按行為觸發的客戶 lifecycle 訊息 | onboarding、再互動、winback；分眾、trigger、訊息、時間及排除規則 |
| [marketing-council](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-marketing-council/SKILL.md>) | 方法參考 | 以公開理論模擬多種行銷觀點 | 需要對同一策略作多角度討論；清楚標示模擬的顧問觀點與綜合 |
| [marketing-funnel-plan](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-marketing-funnel-plan/SKILL.md>) | 按需候選 | 規劃全漏斗指標、渠道與改善重點 | 需要由曝光到留存的整體策略；漏斗表、最大流失點及90日焦點 |
| [marketing-loops](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-marketing-loops/SKILL.md>) | 按需候選 | 定義可重複的 marketing 檢查循環 | 有明確 cadence 及資料來源才考慮；循環規格、觸發與輸出；不自動建立排程 |
| [marketing-psychology](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-marketing-psychology/SKILL.md>) | 按需候選 | 把行為科學模型用於行銷分析 | 檢查決策摩擦／說服策略；模型解釋與情境建議 |
| [messaging-framework](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-messaging-framework/SKILL.md>) | 優先候選 | 统一品牌價值主張、證據及用語 | 多渠道／多人需一致表達；message house、proof points、詞彙表 |
| [offers](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-offers/SKILL.md>) | 按需候選 | 設計產品方案、價值組合、保證及付款安排 | 已有產品，要調整賣法；offer 設計及診斷 |
| [onboarding](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-onboarding/SKILL.md>) | 按需候選 | 改善註冊後第一段體驗與啟動 | 用戶註冊後未感受到價值；引導流程、空狀態文案及啟動指標 |
| [paid-acquisition-plan](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-paid-acquisition-plan/SKILL.md>) | 待修正 | 規劃付費獲客預算、渠道及測試 | 需要投放前經濟模型與規劃；獲客計劃、creative tests、scale／kill 條件 |
| [partnership-proposal](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-partnership-proposal/SKILL.md>) | 按需候選 | 撰寫 B2B 合作提案 | 共同推廣／經銷／技術合作；雙方利益、商業條款及責任草稿 |
| [paywalls](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-paywalls/SKILL.md>) | 按需候選 | 設計應用內升級畫面及功能限制提示 | freemium／trial 轉付費；觸發時機、升級文案與流程 |
| [popups](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-popups/SKILL.md>) | 按需候選 | 規劃彈窗／banner 的內容及出現條件 | 需要特定轉換提示；targeting、頻率、版式及文案 |
| [pricing](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-pricing/SKILL.md>) | 按需候選 | 研究付費意願、包裝與價格呈現 | 定價決策及 pricing page；研究方法、方案層級及頁面建議 |
| [pricing-strategy](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-pricing-strategy/SKILL.md>) | 按需候選 | 整理 SaaS 定價模型、分級與推出策略 | 設計或調整產品定價；value metric、tiers、變更計劃 |
| [product-marketing](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-product-marketing/SKILL.md>) | 封存／不推薦 | 建立可重用的產品行銷背景 | 需要避免反覆重講產品與受眾；產品定位、ICP、差異與語調文件 |
| [programmatic-seo](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-programmatic-seo/SKILL.md>) | 按需候選 | 用模板及真實資料規劃大量 SEO 頁面 | 目錄／地區／整合比較頁；keyword pattern、頁面模板及品質規則 |
| [proposal-writer](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-proposal-writer/SKILL.md>) | 優先候選 | 把客戶問題寫成銷售提案／工作範圍 | 客戶報價／網站或活動 proposal；問題、方案、交付、價錢與下一步草稿 |
| [prospecting](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-prospecting/SKILL.md>) | 按需候選 | 尋找並篩選符合 ICP 的潛在客戶 | 準備 B2B／本地商戶開發名單；有來源、訊號與信心標示的候選表 |
| [referral-program-design](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-referral-program-design/SKILL.md>) | 按需候選 | 設計轉介紹機制、獎勵及反濫用 | 構思 referral／邀請 loop；流程、激勵、viral math 假設及指標 |
| [referrals](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-referrals/SKILL.md>) | 按需候選 | 規劃 referral／affiliate 運作及優化 | 已有用戶或合作夥伴帶客；方案、訊息、量度及啟動清單 |
| [retention-loop-design](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-retention-loop-design/SKILL.md>) | 按需候選 | 把啟動行為連到持續使用習慣 | 產品留存／再互動設計；留存診斷、行為 loop 及觸發策略 |
| [revops](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-revops/SKILL.md>) | 按需候選 | 規劃 lead 評分、分配及行銷銷售交接 | CRM／營收流程整理；lifecycle、routing、SLA 及資料規範 |
| [sales-battlecard](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-sales-battlecard/SKILL.md>) | 按需候選 | 製作特定競品的一頁銷售對照卡 | 銷售準備及異議處理；差異、問答、競品優勢與應對 |
| [sales-enablement](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-sales-enablement/SKILL.md>) | 按需候選 | 製作 pitch、one-pager、demo 及銷售材料 | 為銷售團隊準備內容；簡報大綱、講稿、異議表及案例 brief |
| [sales-forecasting-model](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-sales-forecasting-model/SKILL.md>) | 按需候選 | 整理 pipeline 營收預測與情境 | 需要 sales forecast 架構；階段模型、三種情境與假設記錄 |
| [schema](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-schema/SKILL.md>) | 按需候選 | 產生並驗證網站 JSON-LD 結構化資料 | 已有真實頁面內容需 markup；schema 片段及驗證清單 |
| [seo-audit](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-seo-audit/SKILL.md>) | 封存／不推薦 | 檢查技術、索引、頁內及內容 SEO | 網站流量／可搜尋性診斷；有證據、影響及修正次序的審查 |
| [seo-content-brief](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-seo-content-brief/SKILL.md>) | 按需候選 | 把 keyword 與搜尋意圖轉成文章 brief | SEO 寫作前規劃；大綱、競品缺口、內鏈及 metadata |
| [signup](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-signup/SKILL.md>) | 按需候選 | 改善註冊／試用流程的摩擦 | 註冊漏斗流失；欄位、步驟、錯誤處理及測試建議 |
| [site-architecture](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-site-architecture/SKILL.md>) | 封存／不推薦 | 規劃網站層級、導航、URL 及內鏈 | 新站架構／重整導航；頁面樹、Mermaid sitemap、內鏈策略 |
| [sms](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-sms/SKILL.md>) | 按需候選 | 規劃 SMS／MMS 訊息流程與文案 | 已取得適當同意的短信 marketing；序列、時點及量度；地區規則需另核 |
| [social-ad-campaign](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-social-ad-campaign/SKILL.md>) | 按需候選 | 規劃社媒付費 campaign 及素材文案 | Meta／LinkedIn／TikTok 等投放準備；受眾、ad sets、預算、文案及量度 |
| [user-research-synthesis](<C:/Users/phili/.ai-dev-workflow/catalog/local-commerce-user-research-synthesis/SKILL.md>) | 按需候選 | 把用戶訪談及問卷綜合成主題 | 已有研究素材要整理；附原話與頻率的洞察、痛點及建議 |

### 內容／社媒／媒體（25 個主要記錄）

| 候選 | 選用狀態 | 用途 | 適用／預期輸出 |
|---|---|---|---|
| [algorithmic-art](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-algorithmic-art/SKILL.md>) | 按需候選 | 用 p5.js 參數與 seeded randomness 創作 | 流場／粒子／生成藝術；可互動 HTML／JS 視覺 |
| [canvas-design](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-canvas-design/SKILL.md>) | 封存／不推薦 | 創作靜態海報及平面圖像 | 單張藝術視覺／海報；PNG／PDF 與設計方向 |
| [community-marketing](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-community-marketing/SKILL.md>) | 按需候選 | 規劃社群定位、頻道及互動 | 品牌／產品社群經營；90日策略、channel 架構與健康指標 |
| [content-humanizer](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-content-humanizer/SKILL.md>) | 封存／不推薦 | 檢查制式英文表達及套用品牌語調 | 已有草稿要改善聲音與節奏；修改稿及前後比較；評分不是 AI 鑑定 |
| [content-repurposer](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-content-repurposer/SKILL.md>) | 優先候選 | 把一份內容改寫成多平台格式 | 文章／影片二次分發；thread、post、newsletter、carousel／短片稿 |
| [content-strategy](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-content-strategy/SKILL.md>) | 封存／不推薦 | 規劃內容支柱、主題群及優先次序 | 想決定持續製作哪些內容；topic clusters、內容表及渠道方向 |
| [copy-editing](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-copy-editing/SKILL.md>) | 封存／不推薦 | 按清晰度、說服力及新鮮度編修文案 | 已有 marketing 草稿；修訂稿及問題分析 |
| [creator-brand-kit](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-creator-brand-kit/SKILL.md>) | 優先候選 | 整理創作者定位、受眾與語調 | 建立個人品牌／頻道方向；一頁品牌定位、content pillars、bio |
| [creator-media-kit](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-creator-media-kit/SKILL.md>) | 按需候選 | 整理創作者贊助提案及合作資料 | 接洽品牌 sponsorship；media kit、rate card 及 outreach 草稿 |
| [emails](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-emails/SKILL.md>) | 按需候選 | 設計 lifecycle 電郵自動流程的內容 | 歡迎、培育及再互動序列；trigger、exit、時序及逐封文案 |
| [go-to-market-planner](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-go-to-market-planner/SKILL.md>) | 按需候選 | 規劃分級上市及跨團隊活動 | 產品／功能發布協作；GTM 計劃、責任表及 launch day 清單 |
| [hook-writer](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-hook-writer/SKILL.md>) | 優先候選 | 為文章／短片／電郵寫多角度開場 | 已有主題，要比較開頭；8–12 個 hook 與適用平台及理由 |
| [image](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-image/SKILL.md>) | 封存／不推薦 | 規劃 marketing 圖像及生成提示 | 產品圖、社媒圖、hero 或 mockup；圖像 brief／prompt；生成服務另選 |
| [launch-readiness](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-launch-readiness/SKILL.md>) | 按需候選 | 整理發布前各部門準備程度 | 真正產品上線前檢查；blockers、負責人、風險及 Go 建議 |
| [marketing-ideas](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-marketing-ideas/SKILL.md>) | 按需候選 | 按資源及目標提出推廣點子 | 需要適合情境的渠道／活動靈感；點子、原因、起步步驟與資源需求 |
| [marketing-plan](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-marketing-plan/SKILL.md>) | 按需候選 | 以 AARRR 組織完整多章行銷計劃 | 需要完整客戶／產品 marketing plan；13章計劃、預算、渠道與量度 |
| [newsletter-writer](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-newsletter-writer/SKILL.md>) | 按需候選 | 按創作者語調寫一期 newsletter | 已有主題或筆記；主旨、preview、完整一期與 CTA |
| [press-release](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-press-release/SKILL.md>) | 按需候選 | 整理一項真實公告成新聞稿 | 活動／公司發布消息；標題、導語、正文、背景與媒體聯絡欄 |
| [public-relations](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-public-relations/SKILL.md>) | 按需候選 | 規劃媒體曝光、採訪 pitch 及 press kit | 公關宣傳策略；media list 規格、pitch 草稿及量度 |
| [short-form-script](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-short-form-script/SKILL.md>) | 優先候選 | 為 15–60 秒直式短片安排節奏 | Reels／Shorts／TikTok 內容策劃；時間碼、旁白、畫面／B-roll、字幕及 CTA |
| [social](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-social/SKILL.md>) | 封存／不推薦 | 規劃社交內容、日曆及 listening | 品牌日常社媒／話題研究；posts、content calendar、回應優先表 |
| [speech](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-speech/SKILL.md>) | 封存／不推薦 | 以 OpenAI Audio API 合成旁白 | 只供認識 TTS 路線；現行帳戶規則不啟用；語音檔；原版需模型 API key |
| [transcribe](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-transcribe/SKILL.md>) | 封存／不推薦 | 以 OpenAI API 轉錄及標註說話者 | 只供認識 ASR 路線；現行帳戶規則不啟用；逐字稿／speaker labels；需模型 API |
| [video](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-video/SKILL.md>) | 封存／不推薦 | 按需求比較程式影片、生成片及 avatar 路線 | 剪片／生成項目前期選擇；製作 brief、鏡頭 prompt 與流程建議 |
| [youtube-full](<C:/Users/phili/.ai-dev-workflow/catalog/local-content-youtube-full/SKILL.md>) | 按需候選 | 用 TranscriptAPI 搜尋 YouTube 及讀字幕 | 影片研究／頻道清單；逐字稿、搜尋／playlist 資料；外部服務另計 |

### 數據／分析（17 個主要記錄）

| 候選 | 選用狀態 | 用途 | 適用／預期輸出 |
|---|---|---|---|
| [ab-test-readout](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-ab-test-readout/SKILL.md>) | 按需候選 | 解讀已完成 A/B 實驗 | 有兩組結果要作決策；lift、信心區間、風險與建議 |
| [chart-data-extractor](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-chart-data-extractor/SKILL.md>) | 按需候選 | 從圖表圖片讀取近似數值 | 只有圖表截圖、沒有原始表格；數據表、信心及可重建圖表資料 |
| [cohort-analysis](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-cohort-analysis/SKILL.md>) | 按需候選 | 定義 cohort 並比較留存、LTV 及行為 | 分析不同入組時段／渠道；cohort 表、曲線、假設及介入重點 |
| [dashboard-brief](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-dashboard-brief/SKILL.md>) | 優先候選 | 把商業問題整理成 dashboard 規格 | 動手建儀表板之前；KPI、圖表、篩選、資料與版面 brief |
| [dask](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-dask/SKILL.md>) | 按需候選 | 參考 Dask 分散式及超記憶體資料處理 | pandas／NumPy 資料超出單機記憶體；處理程式／scheduler 與分區建議 |
| [data-analysis-standard](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-data-analysis-standard/SKILL.md>) | 按需候選 | 用問題、假設及信心整理產品數據分析 | 解釋指標變化／漏斗下降；分析敘事、根因假設及行動 |
| [data-pipeline-spec](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-data-pipeline-spec/SKILL.md>) | 按需候選 | 設計 ETL／ELT 資料管道規格 | 新資料匯入／轉換工作流；來源、轉換、目的地、SLA、錯誤處理 |
| [data-quality-audit](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-data-quality-audit/SKILL.md>) | 優先候選 | 找缺值、重複、範圍及新鮮度問題 | 分析前判斷資料是否可信；品質分項、檢查證據與優先修正表 |
| [jupyter-notebook](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-jupyter-notebook/SKILL.md>) | 按需候選 | 建立或編輯可重現 notebook | 探索／實驗／教學筆記；ipynb 範本與內容；已有原生同類可優先 |
| [metric-tree-builder](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-metric-tree-builder/SKILL.md>) | 優先候選 | 把北極星指標拆成可行動 driver tree | 想知道結果由哪些輸入推動；指標公式、樹及待量度項 |
| [metrics-framework](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-metrics-framework/SKILL.md>) | 按需候選 | 建立 KPI／North Star／AARRR／HEART 架構 | 新產品／團隊指標設計；層級、定義、量度及 leading indicators |
| [pdf](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-pdf/SKILL.md>) | 按需候選 | PDF 讀取、建立與版面檢查參考 | 需要 PDF 提取／排版；PDF／文字提取；優先既有原生 PDF 工具 |
| [polars](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-polars/SKILL.md>) | 按需候選 | 參考 Polars 表達式、lazy query 及 ETL | 大型表格處理或 pandas 遷移；DataFrame 程式與效能注意 |
| [product-health-analysis](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-product-health-analysis/SKILL.md>) | 按需候選 | 對照目標解讀產品健康度 | 例行產品數據檢查；RAG 狀態、趨勢與優先行動 |
| [retention-analysis](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-retention-analysis/SKILL.md>) | 按需候選 | 分析留存、流失及活躍行為 | 想查用戶為何不再回來；留存 snapshot、相關性及改善假設 |
| [scikit-learn](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-scikit-learn/SKILL.md>) | 按需候選 | 機器學習前處理、訓練及評估參考 | 分類／迴歸／分群實驗；pipeline 與評估程式；不是交易策略驗證 |
| [sql-query-explainer](<C:/Users/phili/.ai-dev-workflow/catalog/local-data-sql-query-explainer/SKILL.md>) | 按需候選 | 解釋、撰寫及檢視 SQL | 查詢理解、效能或文件化；註解 SQL、輸出欄位與假設 |

### 視覺風格 presets（67 個主要記錄）

| 候選 | 選用狀態 | 用途 | 適用／預期輸出 |
|---|---|---|---|
| [agentic](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-agentic/SKILL.md>) | 風格參考 | 對話式 AI 介面、少量控制及任務結果層級 | AI 工具／助理產品；此風格的 design tokens、元件規範及 QA 建議 |
| [ant](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-ant/SKILL.md>) | 風格參考 | 企業資料密集介面、規整網格與狀態規範 | 內部工具／後台；此風格的 design tokens、元件規範及 QA 建議 |
| [application](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-application/SKILL.md>) | 風格參考 | 紫色頂部導航、卡片式開發工具 dashboard | 應用管理控制台；此風格的 design tokens、元件規範及 QA 建議 |
| [artistic](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-artistic/SKILL.md>) | 風格參考 | 高對比、表現型字體與藝術化構圖 | 創意作品／展覽頁；此風格的 design tokens、元件規範及 QA 建議 |
| [bento](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-bento/SKILL.md>) | 風格參考 | 不同尺寸卡片組成模組化網格 | 功能展示／摘要頁；此風格的 design tokens、元件規範及 QA 建議 |
| [bold](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-bold/SKILL.md>) | 待修正 | 粗重字體、高對比及強視覺層級 | 品牌主視覺／宣傳頁；此風格的 design tokens、元件規範及 QA 建議 |
| [brutalism](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-brutalism/SKILL.md>) | 風格參考 | 裸露結構、反常規構圖與粗獷視覺 | 明確要求 brutalist 方向的項目；此風格的 design tokens、元件規範及 QA 建議 |
| [cafe](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-cafe/SKILL.md>) | 風格參考 | 暖棕色、柔和字體及輕鬆閱讀節奏 | 咖啡店／生活品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [claude](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-claude/SKILL.md>) | 風格參考 | 暖紙色、近黑墨色與研究刊物式排版 | 知識／長文品牌；非 Claude 設定；此風格的 design tokens、元件規範及 QA 建議 |
| [claymorphism](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-claymorphism/SKILL.md>) | 風格參考 | 圓潤、膨脹黏土感及柔軟立體表面 | 輕鬆玩味產品；此風格的 design tokens、元件規範及 QA 建議 |
| [clean](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-clean/SKILL.md>) | 風格參考 | 留白、可讀字體與有限色彩 | 資訊與功能優先的介面；此風格的 design tokens、元件規範及 QA 建議 |
| [codex](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-codex/SKILL.md>) | 風格參考 | 大面積黑白、低裝飾及膠囊互動形狀 | 極簡品牌介面；非 Codex agent；此風格的 design tokens、元件規範及 QA 建議 |
| [colorful](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-colorful/SKILL.md>) | 風格參考 | 鮮明多色、漸層與高視覺刺激 | 青春／創意品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [contemporary](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-contemporary/SKILL.md>) | 風格參考 | 當代極簡、bento 與深色模式方向 | 現代產品宣傳；此風格的 design tokens、元件規範及 QA 建議 |
| [corporate](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-corporate/SKILL.md>) | 風格參考 | 品牌一致、規整網格與正式企業感 | 企業／機構網站；此風格的 design tokens、元件規範及 QA 建議 |
| [cosmic](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-cosmic/SKILL.md>) | 風格參考 | 科幻、霓虹與空間感視覺概念 | 科技／宇宙題材；此風格的 design tokens、元件規範及 QA 建議 |
| [creative](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-creative/SKILL.md>) | 風格參考 | 有表情的展示字體與玩味圖形 | 創意 landing page；此風格的 design tokens、元件規範及 QA 建議 |
| [dashboard](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-dashboard/SKILL.md>) | 風格參考 | 深色雲平台感、模組網格與資料層級 | 監控／生產力 dashboard；此風格的 design tokens、元件規範及 QA 建議 |
| [dithered](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-dithered/SKILL.md>) | 風格參考 | 有限色彩及點陣抖色質感 | 復古／實驗視覺；此風格的 design tokens、元件規範及 QA 建議 |
| [doodle](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-doodle/SKILL.md>) | 風格參考 | 手寫字與不規則塗鴉線條 | 親切、非正式品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [dramatic](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-dramatic/SKILL.md>) | 風格參考 | 戲劇性高對比與非常規大構圖 | 作品展示／品牌故事；此風格的 design tokens、元件規範及 QA 建議 |
| [editorial](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-editorial/SKILL.md>) | 風格參考 | 雜誌網格、襯線字與閱讀節奏 | 文章／文化出版；此風格的 design tokens、元件規範及 QA 建議 |
| [elegant](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-elegant/SKILL.md>) | 風格參考 | 精細字體、少量色彩與優雅留白 | 講究氣質的服務品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [energetic](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-energetic/SKILL.md>) | 風格參考 | 粗邊、幾何形、高對比與動感字體 | 活動／運動宣傳；此風格的 design tokens、元件規範及 QA 建議 |
| [enterprise](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-enterprise/SKILL.md>) | 風格參考 | 資料工作流、清楚層級及拖放介面方向 | 企業應用；未提供拖放功能實作；此風格的 design tokens、元件規範及 QA 建議 |
| [expressive](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-expressive/SKILL.md>) | 風格參考 | 大膽配色、玩味圖形與強個性版式 | 有明確個性的品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [fantasy](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-fantasy/SKILL.md>) | 風格參考 | 遊戲式幻想主題、濃色與沉浸視覺 | 娛樂／遊戲宣傳；此風格的 design tokens、元件規範及 QA 建議 |
| [fiction](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-fiction/SKILL.md>) | 風格參考 | 童書卡通、奶油底、粗黑線與飽和色塊 | 兒童／故事品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [flat](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-flat/SKILL.md>) | 風格參考 | 平面幾何與清楚色塊，減少立體裝飾 | 輕量資訊介面；此風格的 design tokens、元件規範及 QA 建議 |
| [friendly](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-friendly/SKILL.md>) | 風格參考 | 柔和粉彩、圓角與親切留白 | 教育／社群產品；此風格的 design tokens、元件規範及 QA 建議 |
| [futuristic](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-futuristic/SKILL.md>) | 風格參考 | 科技字體及前瞻感構圖 | 創新產品宣傳；此風格的 design tokens、元件規範及 QA 建議 |
| [glassmorphism](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-glassmorphism/SKILL.md>) | 風格參考 | 半透明、背景模糊與發光邊緣 | 有層次的輕量視覺效果；此風格的 design tokens、元件規範及 QA 建議 |
| [gradient](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-gradient/SKILL.md>) | 風格參考 | 漸層表面與色彩深度 | 需要漸層語言的品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [immersive](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-immersive/SKILL.md>) | 風格參考 | 連續深綠画布、展覽式互動及遊戲化敘事 | 體驗型專題網站；此風格的 design tokens、元件規範及 QA 建議 |
| [impeccable](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-impeccable/SKILL.md>) | 風格參考 | 奶油與焦橙交替、琥珀色海報式設計 | 平面感品牌頁；非既有 Impeccable 命令套件；此風格的 design tokens、元件規範及 QA 建議 |
| [levels](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-levels/SKILL.md>) | 風格參考 | 減少摩擦、強調清晰與信任的轉換介面 | 簡單落地頁；此風格的 design tokens、元件規範及 QA 建議 |
| [lingo](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-lingo/SKILL.md>) | 風格參考 | Duolingo 式鮮色、圓角與有觸感邊框 | 學習／輕鬆互動產品；此風格的 design tokens、元件規範及 QA 建議 |
| [luxury](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-luxury/SKILL.md>) | 風格參考 | 深色、克制配色及醒目標題 | 奢華品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [material](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-material/SKILL.md>) | 風格參考 | 分層表面、動態主題及 Material 設計概念 | Material 方向介面；非官方元件安裝；此風格的 design tokens、元件規範及 QA 建議 |
| [matrix](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-matrix/SKILL.md>) | 待修正 | 深色 Matrix 科幻、等寬字與數位介面 | 科技／交易視覺概念；此風格的 design tokens、元件規範及 QA 建議 |
| [minimal](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-minimal/SKILL.md>) | 風格參考 | 大量留白、清楚字體及克制配色 | 極簡資訊／品牌頁；此風格的 design tokens、元件規範及 QA 建議 |
| [modern](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-modern/SKILL.md>) | 風格參考 | 現代編輯感、襯線字及低噪音版式 | 軟件／內容產品；此風格的 design tokens、元件規範及 QA 建議 |
| [mono](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-mono/SKILL.md>) | 風格參考 | 等寬字、緊湊密度與 hacker 視覺 | 開發者工具；此風格的 design tokens、元件規範及 QA 建議 |
| [neobrutalism](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-neobrutalism/SKILL.md>) | 風格參考 | 粗邊、鮮明重點色與暖底高對比 | 玩味品牌／宣傳頁；此風格的 design tokens、元件規範及 QA 建議 |
| [neon](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-neon/SKILL.md>) | 風格參考 | 電光霓虹與強烈色彩對比 | 娛樂／夜間視覺；此風格的 design tokens、元件規範及 QA 建議 |
| [neumorphism](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-neumorphism/SKILL.md>) | 風格參考 | 內外陰影形成壓入及浮起的柔軟表面 | 有限度探索觸感 UI；此風格的 design tokens、元件規範及 QA 建議 |
| [pacman](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-pacman/SKILL.md>) | 風格參考 | 像素字、點線邊框與街機色彩 | 復古遊戲主題；此風格的 design tokens、元件規範及 QA 建議 |
| [paper](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-paper/SKILL.md>) | 風格參考 | 印刷紙感、少量顏色與平面排版 | 閱讀／文具題材；此風格的 design tokens、元件規範及 QA 建議 |
| [perspective](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-perspective/SKILL.md>) | 風格參考 | 等角、消失點及分層構圖製造空間深度 | 產品視覺／解說；此風格的 design tokens、元件規範及 QA 建議 |
| [premium](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-premium/SKILL.md>) | 風格參考 | Apple 式精準間距與低噪音產品視覺 | 產品展示；此風格的 design tokens、元件規範及 QA 建議 |
| [professional](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-professional/SKILL.md>) | 風格參考 | 現代商業排版、黃黑電子商店配色 | 商品／企業服務展示；此風格的 design tokens、元件規範及 QA 建議 |
| [publication](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-publication/SKILL.md>) | 風格參考 | 書籍、雜誌及報告的編輯網格 | 出版／長內容；此風格的 design tokens、元件規範及 QA 建議 |
| [refined](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-refined/SKILL.md>) | 風格參考 | 精選襯線字、極簡留白與低調配色 | 精緻服務品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [retro](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-retro/SKILL.md>) | 風格參考 | 懷舊字體與復古高對比配色 | 復古活動／品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [riso](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-riso/SKILL.md>) | 風格參考 | 暖紙底、粉紅與藍色雙色孔版印刷感 | 文化／創意品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [sega](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-sega/SKILL.md>) | 風格參考 | 像素字、硬角、彩色陰影與街機按鈕感 | 遊戲／復古體驗；此風格的 design tokens、元件規範及 QA 建議 |
| [shadcn](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-shadcn/SKILL.md>) | 風格參考 | 黑白、精簡元件與 shadcn 風格規範 | 工具介面；非 shadcn 元件程式庫；此風格的 design tokens、元件規範及 QA 建議 |
| [simple](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-simple/SKILL.md>) | 風格參考 | 低裝飾、清楚字體與直觀版式 | 小型功能頁；此風格的 design tokens、元件規範及 QA 建議 |
| [sketch](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-sketch/SKILL.md>) | 風格參考 | 暖奶油底、青綠重點色及鉛筆手繪邊線 | 插畫／親切服務品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [skeumorphism](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-skeumorphism/SKILL.md>) | 風格參考 | 模仿真實材質與實物的擬物介面 | 有實物操作隱喻的項目；此風格的 design tokens、元件規範及 QA 建議 |
| [sleek](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-sleek/SKILL.md>) | 風格參考 | 簡潔線條、有限配色與輕微互動 | 現代產品頁；此風格的 design tokens、元件規範及 QA 建議 |
| [spacious](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-spacious/SKILL.md>) | 風格參考 | 充裕留白、穩定網格與呼吸感 | 閱讀／品牌展示；此風格的 design tokens、元件規範及 QA 建議 |
| [storytelling](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-storytelling/SKILL.md>) | 風格參考 | 用圖像、文案與互動編排敘事節奏 | 案例／品牌故事；此風格的 design tokens、元件規範及 QA 建議 |
| [terracotta](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-terracotta/SKILL.md>) | 風格參考 | 奶油底、棕色襯線標題與陶土重點色 | 長文／人文品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [tetris](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-tetris/SKILL.md>) | 風格參考 | 積木遊戲色彩、展示字及緊湊節奏 | 遊戲化宣傳；此風格的 design tokens、元件規範及 QA 建議 |
| [vibrant](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-vibrant/SKILL.md>) | 風格參考 | 鮮明暖色與活潑展示字體 | 青春／活力品牌；此風格的 design tokens、元件規範及 QA 建議 |
| [vintage](<C:/Users/phili/.ai-dev-workflow/catalog/local-design-vintage/SKILL.md>) | 風格參考 | 懷舊像素字、舊系統色彩與復古質感 | 1950–1990 年代風格探索；此風格的 design tokens、元件規範及 QA 建議 |

跨分類可用：ab-testing／analytics／cro 亦屬數據；copywriting 亦屬內容。完整別名及 SHA 在 evidence 記錄。

[Autoresearch 不完整副本](<C:/Users/phili/.ai-dev-workflow/catalog/local-plugin-codex-autoresearch/SKILL.md>)。
