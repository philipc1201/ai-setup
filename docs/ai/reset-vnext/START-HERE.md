# Philip 新 workflow：候選版 v0.2

狀態：設定草稿與本機網站驗收。未取代現有 global、agents、skills 或 memory。

## 日常點用

**你講目標，主 agent 做到有可驗收結果。** 今次 reset 由 Codex Astra 主控；其他 project 可以在開工時選 Claude。途中只喺會改變方向、費用、分享範圍或不可逆操作時再問你。

1. 大部分工作：同一平台完成，先讀與任務相關嘅 repo 資料。
2. 有互不依賴嘅部分：主 agent 分派清楚範圍；每個 writer 有獨立 worktree，主 agent 負責整合。
3. 重要改動／難解問題：按需要交另一平台只讀 review，再由原 writer 修正。
4. 完成：交付成果、實測結果、仍未驗證部分；有畫面就真係打開操作一次。

唔以 agent 數量、skills 數量或三平台齊開作成功指標；記錄你要介入幾次、是否返工、交付是否可用。

## 設定放邊

| 位置 | 放甚麼 |
|---|---|
| Global | 香港繁中溝通、授權及費用界線、模型路由底線、誠實驗收；少量通用方法 |
| Repo | 產品事實、技術、啟動／測試方法、品牌與中文排版、當前工作狀態、專用 skills |
| Catalog | 集中保留版本、來源與適用條件；按需要部署到 global 或 repo，唔係另一個互斥使用範圍 |
| 平台 plugin | 文件、圖片、瀏覽器等原生工具；用該平台方式管理，唔手動刪 cache 當卸載 |

撤回 v0.1「只留四個 global」建議。逐項檢查現有 21 個入口後，暫建議 10 個通用方法保留 global 按需發現，其餘 11 個入口保留 catalog，其中包括手動 alias 同適合再選到 repo 嘅方法。呢個數字係分類結果，唔係上限或已測最佳配置；平台原生／plugin skills 另計。詳見 [逐項分層審閱](SKILL-SCOPE-REVIEW.md)。

技術棧、測試、品牌內容、SEO、影片與數據流程都按 repo 選。Style skills 同樣按 repo 選，一個畫面／階段只設一個 design lead。中文文案、中文字體、長標題、按鈕斷行、手機版實際畫面分開驗收；唔靠換另一個風格 skill 當完成。

## 你現有四個平台

Codex 或 Claude 做當次主控；另一個按需要覆核。Cursor 保留 Auto，適合你直接在 IDE 參與實作。Antigravity 先做獨立試驗入口，共用 project brief 同 repo 驗收條件；完成自身 native probe 後先加入派工。TypeSafe 暫列研究／分類輔助候選，唔做核心必經步驟或廣告資料收集器。

## 今輪可睇嘅成果

- [中文網站／工具測試](canary-web/README.md)：示例內容排程，新增、組合篩選、空結果、長中文及手機操作。
- [Global 候選規則](GLOBAL-RULES.candidate.md)：供下一輪比較及部署審閱。
- [Repo 候選規則](PROJECT-RULES.candidate.md)：每個 project 只補自己的真實資料。
- [Skills／agents 分層及安裝方式](PLACEMENT.md)：包括同名來源問題。
- [21 個入口逐項審閱](SKILL-SCOPE-REVIEW.md)：用途、觸發、建議位置同來源差異。
- [vibe-coding-cn 可借用內容](VIBE-CODING-TAKEAWAYS.md)：方法與兩個技能嘅取捨。
- [Memory 清理範圍](MEMORY-RESET-PROPOSAL.md)：目前全部只係提案，刪除數為零。
- [Reviewer 入口下一步](REVIEWER-ENTRY.md)：具體功能與驗收界線。
- [本輪驗收記錄](ACCEPTANCE.md)：機械檢查、畫面、平台證據分開。

網站通過唔等於新 global 已經生效，亦唔等於已證明新 flow 比舊 flow 快。部署後要用同一組任務再比較人工介入、返工同耗時。

設計依據：精簡、準確觸發與按需讀取，參考 [OpenAI Astra skills 指引](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)；Fable 指引支持明確完成範圍、進度及針對性修改，見 [官方 prompting 頁](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1)。具體分層、平台分工與驗收案例係今輪建議；四個 global 限額已撤回。
