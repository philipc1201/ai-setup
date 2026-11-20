# 候選設定與網站驗收 — 2026-09-19

結論：候選文件已整理；中文工具的四項功能測試與本輪指定瀏覽器操作通過。**新 global 尚未部署，對工作效率的改善仍未量度。**

## 本輪做咗甚麼

Philip 選擇網站／工具開發作第一組真實驗收。由目前 Codex Astra／max 主 task 單獨實作，無新增外部模型呼叫或 API 收費。輸出只喺新候選資料夾，現有 runtime、原始 skills、角色設定、memory 同 repo tracked files 不變。

Native readonly reviewer 正式入口仍係設計，未實作；上一輪文件級 Fable pilot 的成功不能當作本輪網站已被另一模型覆核。今次無獨立 reviewer，唔聲稱已測新 dispatcher 或整套 reset 已完成。

## 驗收結果

| 項目 | 證據／結果 |
|---|---|
| 先測後寫 | 準備四項 behavior tests；minimal stubs 下四項 assertion 全失敗，再實作至四項通過 |
| 新增內容 | 中文／英文標題保留，清除頭尾空白，資料按指定日期顯示 |
| 錯誤輸入 | 空白標題、空日期、不存在日期、未知平台／狀態被拒絕；瀏覽器空標題保持總數 3，錯誤可見並獲焦點 |
| 組合篩選 | Threads＋已發佈回傳 0 篇及空結果，清除後恢復 4 篇 |
| 日期排序 | 新增 2026-09-20 內容排喺 9 月 21 日前；原輸入陣列不被排序修改 |
| 真實導覽 | 實際 click「＋ 新增內容」，網址變 `#new-post`；無用腳本滾動代替 click |
| 長文字 bug | 375px 畫面：成功提示令 document width 440px；修正換行後同一操作 document width 360px（保留 scrollbar），不超過 viewport |
| 新增後數字 | 總數 4、準備發佈 2，新增標題係清單首項 |
| 標籤及語言 | 六個 input／select／textarea 都有 label，頁面 `lang=zh-HK` |
| 畫面 | 實看 375×812 手機及 1280×800 桌面 viewport 截圖；另於 1280×1000 量度無水平 overflow |
| Console | 修正 favicon 404 後，fresh navigation console errors 0、warnings 0 |
| 機械驗收 | 已安裝 kit validate／approve／promote／acceptance；最終 `COMMANDS_PASSED` |

Node `--test` 第一跑係 `spawn EPERM`，唔計作功能 RED。改用同一 node:test 檔直接執行，先觀察到四個預期 assertion 失敗，再寫實作；沒有放寬 OS sandbox。

整頁截圖曾把 viewport 外嘅 fixed skip link 合成到頁中。DOM 證實該元素未 focus、top=-100px，並非使用者當時畫面；所以不交付該組 full-page 截圖作驗收，改用 viewport 截圖，先確認 scrollY／viewport。手機表單截圖在真實導航 click 後取得。

## 證據檔

- [功能測試結果](evidence/unit-acceptance.json)
- [真實 browser observations](evidence/browser-observations.json)
- [固定 served working-tree 檔案 hashes](evidence/served-state.json)
- [桌面 viewport](evidence/desktop.png)
- [手機頁首 viewport](evidence/mobile.png)
- [手機表單與修正後長文字](evidence/mobile-form.png)
- [修正前 viewport](evidence/mobile-before-fix.png)

Hashes 只識別實際測過嘅 bytes，唔代替視覺或行為判斷。草稿未 commit，因此用基線 SHA 加各檔 hash 記錄實際 served state。

## 設定文件檢查

`scope-proposal.json` v0.2 撤回四個上限，按 21 個入口逐項審閱後建議十個 global 方法、其餘十一個入口 catalog 按需；數量不是最佳化結果。每個 ID 在原 registry 存在，source path／hash 可追溯。`routing.candidate.json` 是候選資料，未寫入 account-plan 或模型 picker。

檢查 JSON 可讀、檔案及相對 links 齊全、展示圖存在、既有來源未修改；已逐段核對費用／effort／禁止模型／拒絕處理等關鍵限制，無把「精簡」當成移除保護條款。

目前程式不會使用候選 JSON 去安裝或派工；它們也不是已獲批准的安裝清單。現有 `activate-core`、平台同名來源與 plugin scope 必須在部署版本中一起處理。

## 未驗收項目

- 未做新 global 與舊 global 的同任務 A/B，不能報稱更省 tokens／更快。
- 未測三平台 native skill discovery、候選 global 方法的獨立行為效益或同名去重生效。
- 未測完整 WCAG、screen reader、所有螢幕／瀏覽器或真機 iOS／Android。
- 未加入資料保存／後端／社交發佈；頁面重新整理會還原示例。
- 未清 memory、卸載 plugin、改 global、commit、push 或部署。

來源與內容決定分開：[OpenAI skills／instructions](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) 支持針對性與按需內容；[Fable prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1) 支持明確 task scope 與 targeted edits。本次具體分層配置、測試頁及 rollout 次序係 Philip 需求下嘅候選設計。

## v0.2 分層修訂

依 Philip 同意嘅方向，重新檢查用途／觸發、比較本機同名來源，更新 START-HERE、PLACEMENT、scope-proposal 同本文件，新增逐項審閱與 vibe-coding-cn 取捨。沒有修改 canary 程式或重跑畫面；先前 UI 證據只適用原先固定 bytes，本輪另檢查其 bytes 維持一致。

本輪機械檢查記錄在 [scope review validation](evidence/scope-review-validation.json)：JSON、21 IDs 完整互斥分層、來源未變、相對文件 links、交付檔案 hashes 同 canary 原 bytes。這些檢查不等於新技能觸發／native discovery 已通過。此階段沒有獨立 agent reviewer。
