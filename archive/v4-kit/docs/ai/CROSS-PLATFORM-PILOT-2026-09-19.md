# Codex → Claude → Codex 實測結果 — 2026-09-19

**結果：文件級交接、獨立 review、修正及本機驗收已完成。正式日常 runner 尚未補上 reviewer 入口。**

## Philip 只需要先睇呢段

- 今次真係由 Codex Astra 準備，再經現有 Claude Max 登入交畀 Fable 5.1 review，最後由 Codex 修正；你毋須自己複製兩邊對話。
- Fable 用約 95 秒完成 review，提出五項意見。捉到預留嘅一個問題，亦發現第一版本機檢查漏咗兩個 `--efforts medium high` 範例。
- Codex 核對後修正成立嘅問題，對「一定要改返 Opus」嘅建議作部分反駁：角色預設同本次明確選定嘅模型係兩回事。
- 文件修改只有兩份、七行替換；驗收通過。改動留喺隔離 worktree，主 repo 只保存呢份報告及 patch。
- 中途需要一次具體資料分享批准。你回覆「批准呢個交接包，繼續測試」後，已完成原本被擋住嘅測試；目前冇待批事項。
- **建議方向：日常繼續一個主平台＋按需派工，重要改動先加另一平台 review。** 呢次支持保留跨平台 review；單一文件測試未足以證明每個任務都值得跨平台，亦未證明多平台同時寫 code 嘅效益。

你唔需要讀晒下面技術證據；留畀之後嘅 AI 接手核對。

## 實測範圍與資料批准

來源：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`。

固定基線：`105c119d890d1b9bf6cbac489732a24961f99cdd`。

隔離分支：`codex/workflow-review-pilot-20260919`。

隔離 worktree：`C:/Users/phili/AppData/Local/Temp/ai-workflow-review-pilot-20260919-01/worktree`。

範圍：`02-NATIVE-VERIFY.md` 與 `docs/ACCOUNT-ROUTING.md` 嘅 effort 一致性及必要路由澄清。第一稿刻意保留原有 line 13 `--effort medium`，作受控交接測試；呢個 finding 唔當作模型自發發現新缺陷。

Claude 只獲准接收一個已準備好嘅資料包及其中兩份 skill 嘅獨立副本。資料包 27,917 bytes，SHA-256：

`cbe441f2c04848d17ecf129f301152a634dbe1b3c4461050610b484f9cdb5219`

內容包括兩份草稿全文、角色／effort 摘要，以及 `cross-platform-handoff`、`verification-before-completion`。不含憑證、memory 或客戶資料。資料包標題保留準備時嘅 pending 字樣，但執行 prompt 及 consent record 已指明你之後嘅明確批准；原包保持不變。

## 觀察到嘅結果

| 項目 | 結果與界線 |
|---|---|
| Codex 主控 | task 平台 metadata 記錄 `gpt-6-astra`／`max`；登入檢查回覆 `Logged in using ChatGPT` |
| Claude 登入 | CLI 2.1.260；`claude.ai`、`firstParty`、`max`；原生初始化記 `apiKeySource=none` |
| 指定檔案 probe | 16.88 秒，exit 0；真實 Read 指定 fixture，返回正確 token |
| 正式 review | 94.85 秒，exit 0；init 與主要 assistant message 都係 `claude-fable-5-1` |
| Effort | CLI 接受明確 `--effort high`；冇聲稱另有 backend effort 遙測 |
| 實際讀取 | 三次 Read：兩份已批准 skill 副本及 REVIEW-PAYLOAD.md；無額外來源讀取呼叫 |
| 原生工具 | 只提供 Read／Glob／Grep；MCP 清單空；`permission_denials=[]` |
| 只讀結果 | review 前後 150 個 tracked source 檔案 hash 相同，批准資料包 hash 相同 |
| Reviewer 意見 | 五項，逐項由 Codex 核對後決定處理；詳見下表 |
| 最終本機驗收 | kit `COMMANDS_PASSED`；本機 checker `PASS`；patch 對主 repo 基線 `git apply --check` 通過 |

「沒有改檔」係本次觀察，唔等於已測過平台拒絕越界寫入。今次冇嘗試寫入攻防或 OS 隔離測試。

Claude usage 另列 `claude-haiku-4-5-20251001` 輔助用量；用途與 effort 未核實。主要 reviewer 回覆確實係 Fable，但不能聲稱 CLI 全部內部呼叫都只用 Fable，或所有輔助呼叫都達 high。今次無提供 Agent 工具，亦無指示額外模型派工。

成功 probe 嘅 CLI list-price estimate 為 USD 0.1354765，正式 review 為 USD 0.72680875；呢啲數字唔等於另收 API 費。未核對訂閱 dashboard 實際扣額，首次 timeout 嘅用量亦未知。冇新增 API key、買 credits 或更改 billing 設定。

## 五項意見點處理

| Finding | Codex 核對結果 | 最終處理 |
|---|---|---|
| F1：line 13 writer 範例仍係 medium | 成立；係預留控制問題 | 改 high |
| F2：lines 47–48 record-binding 範例仍含 medium | 成立；第一版 checker 只查單數 `--effort`，漏咗複數 `--efforts` | 兩個範例改 high，擴充本機檢查；修正前確認三行失敗，修正後通過 |
| F3：Fable 與角色預設 Opus 不一致 | 預設 Opus 係事實；「必須先改 roles.json 先能用 Fable」唔成立。`engine/gates.py` 接受符合政策嘅明確 bundle model；今次 Fable bundle 已實際 promote 並成功執行 | 澄清 native 預設、偏好與本次明確路由；保留 Fable 偏好，冇改任何角色 config |
| F4：Terra／Luna 段落缺 effort／binding 條件 | 屬文件澄清；唔把 roles.json 冇 Luna 當作全面禁止 Luna | 補 high 下限，Luna 必須先有實測 binding 並於本次 bundle 選定 |
| F5：reader argv 只列替換旗標 | `engine/workers.py` 本身保留 model／effort，冇證據係 runner 缺陷 | 文件明確講其餘 argv 保留，以及 high 下限 |

另有第一稿已修正嘅 Sonnet／Fable prose 及 ACCOUNT-ROUTING Terra medium。最終兩檔合計七行替換，保留原有 CRLF。Whitespace 檢查只喺該次命令啟用 `cr-at-eol` 並保留其餘標準檢查，冇改 Git 全域或 repo 設定。

## 點解舊 workflow 用起來有阻力

以下係今次有實物證據支持嘅問題，唔係對所有歷史 error 嘅根因判定。

1. **App project 同舊 task 嘅工作目錄唔同步。** project 已指向 ai-setup2，但呢個舊 task metadata 仍係 ai-setup。原生 worktree 工具按舊 repo 解讀新 SHA，返回 invalid reference；其後明確指定正確 repo 建立隔離 worktree。之後新 task 應從 ai-setup2 開始，並先核對實際路徑。
2. **有交接規則，但 reviewer 執行入口未接好。** 現有 `workflow.py prepare/dispatch` 只接受 isolated writer。今次另用受限 Claude CLI 完成 reviewer 入口；唔代表正式 runner 已加入呢個功能。
3. **文件、角色預設與當次 availability 混在一起。** 舊 medium 範例、歷史 Opus quota 路由、Fable 偏好各有不同含義，容易被讀成同一份當前設定。
4. **分享資料範圍要夠具體。** 第一次正式 review 被自動批准審查擋喺啟動之前，因兩份非公開文件未有明確 payload 授權。今次先整理獨立資料包，收到你嘅明確批准後先執行；不能把呢次批准推廣成以後任意文件都可傳送。
5. **工具執行環境亦影響連線。** 最初 probe 在 180 秒停止，只見 init／api_retry；HTTP 診斷見拒絕連線嘅 `127.0.0.1:9`。經正式 sandbox escalation 批准後，同一 Claude 原生限制與同一 Fable probe 成功；無 provider-hop 或繞過拒絕。

因此，新 flow 最值得先做嘅係一個簡單、可重複使用嘅「固定草稿 → 只讀 review → 原 writer 修正 → 驗收」入口。跨平台同時寫 code、更多角色或更多 skills 暫時未有今次測試證據支持其必要性。

## 驗收及尚未測試

本次 review phase 及後續 Codex implementation phase 均用已安裝 kit 3.2.3 執行 validate／approve／promote。後一 phase 取代前一 phase；Claude 結束後先由 Codex 改檔。父 task read/write binding 只代表今次 Desktop tools，唔係 Codex CLI child 嘅能力證明。所有新 availability 記錄只放 pilot-local state。

Fresh acceptance 核對固定基線、兩文件改動範圍、active effort 指令、UTF-8、角色設定及 whitespace；保存原 CRLF 後重新驗收一次。受追蹤嘅其餘檔案保持原樣，主 repo tracked diff 為空。修改前均有本機備份。

尚未測試：正式 reviewer adapter、多人／多 writer 整合、Cursor Auto、Antigravity、TypeSafe、重啟後自動恢復、OS 級拒寫、完整產品 code 交付、渲染／視覺品質及整套平台原生設定。未重跑全套 repository tests，因本次只改文件；歷史 test 成績唔當成本次證據。修正後做本機驗收，冇再送第二輪外部 review。

未 commit、push、合併、部署、清 memory 或更新 global settings。訂閱名稱等超出今次 effort pilot 嘅舊文字仍未全面改寫；Philip 最新陳述係 ChatGPT Pro20、Claude Max20、Cursor Pro+、Google AI Pro，後續 reset 應以此為起點重新核實。

## 保存嘅成果

- [最終修正 patch](C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2/docs/ai/CROSS-PLATFORM-PILOT-2026-09-19.patch)：未套用到主 repo。
- Patch SHA-256：`d4899f33ec84e4608f23956c7cb476bba7dcb3c689a6835e9852be18c49525eb`。
- [原始只讀 review 摘要](C:/Users/phili/AppData/Local/Temp/ai-workflow-review-pilot-20260919-01/approved-review-summary.json)。
- [逐項處理記錄](C:/Users/phili/AppData/Local/Temp/ai-workflow-review-pilot-20260919-01/review-dispositions.json)。
- [最終 fresh acceptance](C:/Users/phili/AppData/Local/Temp/ai-workflow-review-pilot-20260919-01/final-acceptance-crlf.json)。
- [批准嘅資料包](C:/Users/phili/AppData/Local/Temp/ai-workflow-review-pilot-20260919-01/review-share/REVIEW-PAYLOAD.md)。

詳細原生輸出、receipt、備份與隔離 worktree 位於上述 Temp pilot folder，會受系統清理影響。呢份 MD 同 patch 已另存 ai-setup2；冇將原始 session、憑證或 raw backups 放入 repository。
