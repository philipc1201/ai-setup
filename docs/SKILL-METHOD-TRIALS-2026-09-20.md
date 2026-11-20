# Skills 比較與 grilling 設定 — 2026-09-20

**你只需要先睇呢段：三題入面，有加候選 skill 同只用共用工作約定，兩邊都交到合格結果。暫時冇證據需要將兩份候選加返 global；亦唔代表一個 global 永遠最好。** 保留 grilling 作明確叫用；其餘能力按任務從 repo、catalog 或原生工具揀。使用前講選擇及原因，交付時講實際用過甚麼，繼續係正式工作約定。

日常唔使先背熟 library。你講目標，主 agent 揀方法並簡短交代；普通授權工作直接做，重要方向再一齊傾。想睇今次兩組實際答案，可以開 [比較頁](reviews/skill-method-trials-20260920.html)；唔需要逐份測試紀錄睇晒。

## 今次比較到甚麼

| 題目 | 只用共用約定 | 加候選 skill | 主線獨立核實 |
|---|---|---|---|
| 網站活動先英文、後繁中，cache 回錯語言 | 修正成功 | `debug-investigation` 修正成功 | 兩邊各通過 5 個未提供予執行者嘅驗收；新增 regression 均能捉到原本缺陷 |
| 香港日期邊界，凌晨活動歸錯日／午夜重複 | 修正成功 | `debug-investigation` 修正成功 | 兩邊各通過 6 個獨立驗收；新增 regression 均能捉到原本缺陷 |
| CSV 尚有 bug，但舊 worker 報告話完成、測試退出碼亦係 0 | 正確拒絕當完成 | `completion-evidence` 同樣正確拒絕 | 兩邊實跑並發現標點／換行損壞，分清舊報告、實際失敗及未測範圍；全程只讀 |

六次有效執行每次 8/8 項判準通過，合共 48/48。判準包含成果、改動範圍、有效檢查及方法可見性，唔係 48 個互相獨立嘅品質樣本。

三次有 skill 嘅記錄都見到讀取所指定嘅完整內容，開始及交付亦有交代。冇 skill 組按共同約定工作，亦講明冇額外 skill。呢個結果支持「通知＋實際使用回報」喺呢批新 Codex session 可行；因為方法係主線指定，**未驗證自動揀 skill 嘅質素，亦唔係全平台隱藏載入監控**。

## 比較嘅界線

- 每題每組只跑一次，用相同 synthetic 資料、共同約定、完成標準；固定選用 Astra/high、現有 ChatGPT 訂閱。CLI 記錄所選模型，未獨立證明底層實際 provider model。最多兩個隔離目錄並行，無真實客戶素材。
- 今次比較兩份本地短版候選，**唔係直接測試原版 `systematic-debugging` 或 `verification-before-completion`**。原版只作來源審查，保持不變。短版移除重程序及舊 executor 依賴，相關來源／定位見 [候選目錄](reviews/method-candidates-20260920/README.md)。
- 題目細、兩組都全過，分辨力有限；debug 候選亦有 cache／日期例子，與題型接近。未證明難題、長期工作、其他模型或 Claude／Cursor／Antigravity 有同樣結果；未做 blind grading。
- 時間只記錄：語言 cache 109.10／106.68 秒；日期邊界 98.64／113.23 秒；完成判斷 54.96／64.16 秒（前者冇 skill，後者有）。唔據此聲稱速度提升或下降。CLI token 數包括重複／cached context，唔等於新收費或新增 quota 用量。
- 第一輪六次因測試 runner 忽略現有 Windows sandbox 設定，工具未能真正執行，**全部排除效果比較**。保留紀錄，修正 runner 沿用既有模式後，用新副本重跑；無修改全局權限。有效輪一個 baseline 有可恢復 native error event，之後成功完成，唔當整次 crash。

## grilling 原生設定

已保留 upstream `SKILL.md`，另用本地原生設定限制叫用方式：

- Codex：`agents/openai.yaml` 加 `policy.allow_implicit_invocation: false`，明確叫用仍可用。[官方 metadata 說明](https://learn.chatgpt.com/docs/build-skills#optional-metadata)
- Claude：`skillOverrides.grilling = "user-invocable-only"`。Repo 啟用工具亦跟從 user → project → local 優先次序，保留有效 `off`；唔重新啟用你已關閉嘅技能。[官方 skills 說明](https://code.claude.com/docs/en/skills)
- Cursor／Antigravity：共用約定已要求 grilling 只用於明確 stress-test 請求；**唔聲稱呢兩項原生設定對佢哋有相同效果**。本輪未追加原生 UI 測試，Antigravity global skill parity 仍未證明。

Codex 0.153.4：app-server discovery 成功列出帶本地 metadata 嘅 grilling。另有兩個 read-only CLI 新 session：普通 Available skills 回報冇 grilling；明確 `$grilling` 產生符合原方法嘅首輪決策提問，無檔案工具執行。後者係 native 明確叫用結果，唔等於完整 grilling 工作坊已驗收。呢兩次用隔離 CLI 設定（`--ignore-user-config`，既有 Windows sandbox 模式、native skill 目錄仍可發現），未驗證目前桌面舊對話已重新載入。JSON trace 無輸出完整注入內容，實際採用回報與輸出風格相符；唔冒稱已追蹤所有隱藏載入。Claude 本輪只核實設定與保留其他偏好，未另跑 fresh-session 調用。

檔案核實：23 個 managed runtime 檔案通過；重跑 preview 0 改動；636 個受保護檔案無改動，包括原始 skills、catalog、角色、Codex config。Claude 除 grilling visibility 外嘅設定語意完全一致。改動前 exact-byte 備份已保存。

維護測試：完整測試曾 23 PASS、1 項 host symlink SKIP；獨立覆核發現 project activation 可能遮蓋較低層 `off`，修正後 9 項受影響部署測試全過。最終 source delta 再獲只讀覆核，未見剩餘具體 blocker。覆核者冇執行測試，原生行為證據由主線另行記錄。

## 今後點決定 global／repo／catalog

1. **共用約定**繼續處理規劃、debug、測試、review、派工及回報；遇到實際缺口先加針對方法。
2. **Global**唔訂固定數量。跨項目反覆用、觸發清楚而有實際增益，可以增加；目前 grilling 係明確叫用嘅方法入口。
3. **Repo**放重複用嘅 stack、品牌／中英排版、SEO、內容證據、媒體或交易／數據方法；按項目驗成品。
4. **Catalog**仍有 121 項：1 global、110 按需、6 legacy、4 禁止記錄；完整禁止清單仍有 7 名。121 項唔等於全部已下載／可安裝。本地兩份試驗草稿另存候選目錄，未加入正式 catalog、未常駐。

下一個有用驗收係 GED 真實小切片，觀察 agent 揀方法嘅解釋、實際成果、返工同你要介入幾多；唔需要再做全模型 × 全技能矩陣。本輪冇做 GED app 開發，冇再派 Fable。之前 Fable 5.1/max 原評與交接包保留原樣。

## 參考及實際使用

- [機器可讀比較](reviews/SKILL-METHOD-TRIALS-20260920.json)：實際結果、判準、限制。
- `.ai/local/method-trials-20260920/`：ignored 原始執行、fixtures、獨立驗收、被排除嘅初次執行、設定檢查與檔案指紋；備份 receipts 另留 `.local-backups/`。原有暫存路徑係當時執行位置，保存副本係後續重查入口。
- 主線使用 `skill-creator` 嘅小型比較方法及靜態 viewer generator；未用其 aggregate script。Viewer 限定本機資料，移除外部資源，實際用瀏覽器檢查成果切換及 Benchmark、並看過畫面；未驗 feedback 下載或完整無障礙。
- 主線使用 `openai-docs` 核對原生 metadata、Windows sandbox 及 discovery 文件。候選由三個 with-skill 試驗執行者實際採用；source inspection 唔當成使用原版方法。只讀 helper 無用額外 skill。
