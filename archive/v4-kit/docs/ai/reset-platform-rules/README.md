# 整體 workflow reset — 三平台規則候選

日期：2026-09-19。狀態：**已準備候選內容及差異；未部署。**

## Philip 只需先睇呢段

主線係成套 workflow reset：CLAUDE.md、AGENTS.md、Cursor User Rules、agents／model routing、global／repo／catalog skills，以及 memory。GED 資料已保存；網站設計、prototype 選擇及派工先擱置，完成核心設定及原生核對後再作驗收。

今次將先前單一 global 草稿落成三平台可比較嘅候選：
- Claude：移除同共用規則衝突嘅 Sonnet-first 日常預設；Fable／Sonnet／Opus 使用條件保持一致。
- Codex：保留同一份共用規則，補上「保持主目標、試點不能取代主線」，減少已授權範圍內嘅重複確認。
- Cursor：保持 Auto；日常可以單平台完成，跨平台係有用途先選；User Rules 需原生載入驗證。
- 所有平台：保留 high effort、訂閱／費用界線、writer／reviewer 隔離、外部 writer 合約、資料分享及真實驗收要求。

**呢個係設定候選包，未改目前 runtime、正式 templates、agents、skills 或 memory。** 舊 reset-vnext 草稿及其驗收記錄保留原樣；有關 global 正文，以呢個較具體候選作下一輪 diff 起點，不代表已批准安裝。

## 現況及具體發現

| 範圍 | 今次實際核對 | 還欠 |
| --- | --- | --- |
| Codex global | ~/.codex/AGENTS.md 同 ~/.ai-dev-workflow/global/AGENTS.md 位元組相同；仍係舊版；家目錄未見 AGENTS.override.md | 把候選經 installer 同步部署，再用新 session 核對載入及行為 |
| Claude global | ~/.claude/CLAUDE.md import 共用規則，但 addendum 仍寫 Sonnet daily／Fable 另批 | 共用規則與 addendum 一起修改；核對使用中 Claude 版本及 import／AGENTS 探索行為 |
| Cursor | 有 source template 及 ~/.ai-dev-workflow/CURSOR-USER-RULE.txt 待貼文字 | **未讀到 Cursor Settings 當前 User Rules**；存在文字檔不等於已貼入或生效 |
| 安裝來源 | bootstrap 記錄 source_root 為 ai-setup2、kit 3.2.3 | 來源 templates、package checksums、installer preview、已安裝副本及原生狀態一致 |
| 工作目錄 | 今個 Codex task cwd 仍係 ai-setup；kit 真正來源係 ai-setup2 | 以明確絕對路徑工作，不能只因 task 顯示嘅 folder 就混用兩套來源 |
| Skills／agents／memory | 先前分類及 memory 提案仍未部署 | 載入去重、agent routing、逐檔保留／archive／replace、平台 memory 原生控制 |

文字衝突係已確認嘅設定問題；未證明係所有舊 workflow 失敗嘅根因。

## 候選檔案及落點

| 本包檔案 | 合併入 source 後嘅用途 |
| --- | --- |
| [GLOBAL-AGENTS.md](source-templates/GLOBAL-AGENTS.md) | templates/GLOBAL-AGENTS.md；installer 產生共用 global 及 Codex AGENTS.md |
| [CLAUDE-ADDENDUM.md](source-templates/CLAUDE-ADDENDUM.md) | templates/CLAUDE-ADDENDUM.md；installer 產生 Claude CLAUDE.md 嘅平台差異 |
| [CURSOR-USER-RULE.txt](source-templates/CURSOR-USER-RULE.txt) | templates/CURSOR-USER-RULE.txt；之後透過已核實支援嘅 Cursor 原生入口套用 |
| [Codex 完整預覽](native-previews/codex-AGENTS.preview.md) | 展示替換 STATE 路徑後實際要載入嘅正文 |
| [Claude 完整預覽](native-previews/claude-CLAUDE.preview.md) | 展示共用檔案 import 及新 addendum；不是聲稱 Claude 已載入 |
| [來源及 runtime 差異](CHANGES.diff) | 比較 source templates、Codex／Claude runtime、Cursor 待貼文字；不冒充 Cursor Settings 現值 |
| [基線記錄](BASELINE.json) | 來源、runtime 及候選 hash，供之後檢查 drift；不含 memory 原文／憑證 |
| [文件檢查](VALIDATION.json) | UTF-8、渲染關係、路徑、必要界線及基線保護；非模型行為驗收 |

## 官方載入方式核對

- Codex 在啟動時探索 global 及 repo AGENTS；global override 可能取代一般 AGENTS。因此改 source template 並不代表既有 session 已更新，部署後要重新核對。[OpenAI 官方 AGENTS 指引](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- Claude 支援 CLAUDE.md import；官方建議清楚、精簡及移除互相矛盾嘅指令。Import 仍消耗 context，唔因搬去另一檔就當節省咗 token。當前文件亦列出 AGENTS 支援條件，需按安裝版本核對。[Claude 官方 memory／instructions 指引](https://code.claude.com/docs/en/memory)
- Cursor User Rules 經 Customize → Rules 配置，與 repo AGENTS.md／.cursor/rules 不同。呢份待貼文字唔能證明設定已生效；驗收要針對 Agent Chat，唔推算到 Tab 或 Inline Edit。[Cursor 官方 Rules 指引](https://cursor.com/docs/rules)

此處係 2026-09-19 嘅針對性載入核對；較早模型 prompting、skills 同工具研究留喺 reset-vnext 及 SKILLS-DISCOVERY 文件，沒有聲稱今日重讀所有官方文章。

## 正確執行次序

1. **對齊規則及 source：** review 呢個候選差異；與實際 agent config／routing、repo template 一起檢查，避免只改三份文字就聲稱完成。
2. **修正部署路徑：** 現有 activate-core 仍處理 15 個 global-method，bootstrap 另放 6 個 controller。先讓 installer 支援已選分層，再檢查 package／preview／rollback，否則下次安裝會帶回舊佈局。
3. **備份及套用設定：** 每份非空檔先存本機 .local-backups；來源、檔案、原生設定分開記錄；不用未知批次 overwrite。
4. **原生驗收：** Codex／Claude／Cursor 各自在新 session 驗證必要規則、真實 model／effort／訂閱、skills 發現及有界限行為；沒測過嘅平台列未測。Antigravity 另做 probe。
5. **Memory 整理：** 根據現有提案及逐檔內容核對，用 keep／archive／replace 清單處理重複或過期紀錄；穩定偏好保留，時效性狀態加日期。不要直接刪內部資料庫或順便清其他 project。
6. **GED 驗收：** 核心設定生效後，再用 GED 做單平台、需要時 dispatch、最後有理由先跨平台嘅實際驗收。

呢個候選包不執行上述步驟 2–6；只完成步驟 1 嘅三平台正文及可比較差異。現有 kit 執行界線仍然有效。沒有把 scope-proposal.json 當可直接執行嘅安裝計劃。

## 同既有資料連接

- [全局／repo／catalog 逐項分層](../reset-vnext/SKILL-SCOPE-REVIEW.md)
- [Memory reset 提案](../reset-vnext/MEMORY-RESET-PROPOSAL.md)
- [整體技能研究](../SKILLS-DISCOVERY-2026-09-19.md)

上述文件係 reference；Philip 不需要逐份讀完先可以繼續。主 agent 負責整合成實際設定、差異及可驗收結果。

